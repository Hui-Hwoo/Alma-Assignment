import logging
import os
from uuid import uuid4

from fastapi import APIRouter, BackgroundTasks, Depends, File, Form, HTTPException, Request, UploadFile, status

from app.core.auth import get_current_attorney, get_current_prospect
from app.core.config import settings
from app.core.rate_limit import limiter
from app.schemas.lead import (
    LeadCreateResponse,
    LeadDetailResponse,
    LeadListResponse,
    ResumeUrlResponse,
    StatusUpdateRequest,
    StatusUpdateResponse,
)
from app.services import email as email_service
from app.services import lead as lead_service
from app.services import storage

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/leads", tags=["leads"])


@router.post("", status_code=status.HTTP_201_CREATED, response_model=LeadCreateResponse)
@limiter.limit("5/minute")
async def create_lead(
    request: Request,
    background_tasks: BackgroundTasks,
    first_name: str = Form(...),
    last_name: str = Form(...),
    email: str = Form(...),
    resume: UploadFile = File(...),
):
    # Validate required text fields
    if not first_name.strip():
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="first_name must not be empty")
    if not last_name.strip():
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="last_name must not be empty")
    if not email.strip():
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="email must not be empty")
    if "@" not in email:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="email must contain @")

    # Validate resume extension
    _, extension = os.path.splitext(resume.filename or "")
    extension = extension.lower()
    if extension not in settings.RESUME_ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Resume extension must be one of {sorted(settings.RESUME_ALLOWED_EXTENSIONS)}",
        )

    # Validate content type
    if resume.content_type not in settings.RESUME_ALLOWED_CONTENT_TYPES:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Resume content type must be one of {sorted(settings.RESUME_ALLOWED_CONTENT_TYPES)}",
        )

    # Read and validate file size
    content = await resume.read()
    if len(content) > settings.RESUME_MAX_SIZE_BYTES:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"Resume must be at most {settings.RESUME_MAX_SIZE_BYTES} bytes",
        )

    # Check if a lead with this email already exists
    existing = lead_service.get_leads_by_email(email.strip())
    if existing:
        existing_lead = existing[0]
        old_resume_path = existing_lead["resume_storage_path"]

        resume_path = storage.upload_resume(existing_lead["id"], content, extension)
        updated = lead_service.update_lead(
            existing_lead["id"],
            {
                "first_name": first_name.strip(),
                "last_name": last_name.strip(),
                "resume_storage_path": resume_path,
                "resume_original_filename": resume.filename or "",
                "resume_content_type": resume.content_type or "",
                "resume_size_bytes": len(content),
            },
        )
        background_tasks.add_task(storage.delete_resume, old_resume_path)
        return LeadCreateResponse(**updated)

    # Upload resume to storage
    lead_id = str(uuid4())
    resume_path = storage.upload_resume(lead_id, content, extension)

    # Create lead in database
    try:
        lead = lead_service.create_lead(
            first_name=first_name.strip(),
            last_name=last_name.strip(),
            email=email.strip(),
            resume_storage_path=resume_path,
            resume_original_filename=resume.filename or "",
            resume_content_type=resume.content_type or "",
            resume_size_bytes=len(content),
        )
    except Exception as exc:
        logger.error("Failed to create lead in database, cleaning up resume", exc_info=True)
        storage.delete_resume(resume_path)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create lead",
        ) from exc

    # Send emails in the background
    background_tasks.add_task(email_service.send_prospect_confirmation, email.strip(), first_name.strip())
    background_tasks.add_task(
        email_service.send_attorney_notification, first_name.strip(), last_name.strip(), email.strip()
    )

    return LeadCreateResponse(**lead)


@router.get("/my", response_model=LeadListResponse)
async def get_my_leads(prospect: dict = Depends(get_current_prospect)):
    """Prospect-authenticated: get all leads matching the verified email."""
    leads = lead_service.get_leads_by_email(prospect["email"])
    return LeadListResponse(items=leads)


@router.get("/my/{lead_id}/resume-url", response_model=ResumeUrlResponse)
async def get_my_resume_url(lead_id: str, prospect: dict = Depends(get_current_prospect)):
    """Prospect-authenticated: get a signed URL for a lead's resume, if owned by the prospect."""
    lead = lead_service.get_lead(lead_id)
    if not lead:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Lead not found")
    if lead["email"] != prospect["email"]:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You can only view your own resumes")

    url = storage.generate_signed_url(lead["resume_storage_path"], settings.RESUME_URL_EXPIRY_SECONDS)
    return ResumeUrlResponse(url=url, expires_in=settings.RESUME_URL_EXPIRY_SECONDS)


@router.put("/{lead_id}", response_model=LeadCreateResponse)
async def update_lead(
    lead_id: str,
    background_tasks: BackgroundTasks,
    prospect: dict = Depends(get_current_prospect),
    first_name: str = Form(...),
    last_name: str = Form(...),
    email: str = Form(...),
    resume: UploadFile | None = File(None),
):
    """Prospect-authenticated: update a lead owned by the verified email."""
    lead = lead_service.get_lead(lead_id)
    if not lead:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Lead not found")

    if lead["email"] != prospect["email"]:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You can only update your own leads")

    if not first_name.strip():
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="first_name must not be empty")
    if not last_name.strip():
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="last_name must not be empty")
    if not email.strip():
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="email must not be empty")
    if "@" not in email:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="email must contain @")

    update_data: dict = {
        "first_name": first_name.strip(),
        "last_name": last_name.strip(),
        "email": email.strip(),
    }

    if resume and resume.size and resume.size > 0:
        _, extension = os.path.splitext(resume.filename or "")
        extension = extension.lower()
        if extension not in settings.RESUME_ALLOWED_EXTENSIONS:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=f"Resume extension must be one of {sorted(settings.RESUME_ALLOWED_EXTENSIONS)}",
            )
        if resume.content_type not in settings.RESUME_ALLOWED_CONTENT_TYPES:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=f"Resume content type must be one of {sorted(settings.RESUME_ALLOWED_CONTENT_TYPES)}",
            )
        content = await resume.read()
        if len(content) > settings.RESUME_MAX_SIZE_BYTES:
            raise HTTPException(
                status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                detail=f"Resume must be at most {settings.RESUME_MAX_SIZE_BYTES} bytes",
            )

        old_path = lead["resume_storage_path"]
        new_path = storage.upload_resume(lead_id, content, extension)
        update_data["resume_storage_path"] = new_path
        update_data["resume_original_filename"] = resume.filename or ""
        update_data["resume_content_type"] = resume.content_type or ""
        update_data["resume_size_bytes"] = len(content)

        background_tasks.add_task(storage.delete_resume, old_path)

    updated = lead_service.update_lead(lead_id, update_data)
    if not updated:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to update lead")

    return LeadCreateResponse(**updated)


@router.get("", response_model=LeadListResponse)
async def list_leads(attorney: dict = Depends(get_current_attorney)):
    leads = lead_service.get_leads()
    return LeadListResponse(items=leads)


@router.get("/{lead_id}", response_model=LeadDetailResponse)
async def get_lead(lead_id: str, attorney: dict = Depends(get_current_attorney)):
    lead = lead_service.get_lead(lead_id)
    if not lead:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Lead not found")
    return LeadDetailResponse(**lead)


@router.get("/{lead_id}/resume-url", response_model=ResumeUrlResponse)
async def get_resume_url(lead_id: str, attorney: dict = Depends(get_current_attorney)):
    lead = lead_service.get_lead(lead_id)
    if not lead:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Lead not found")

    url = storage.generate_signed_url(lead["resume_storage_path"], settings.RESUME_URL_EXPIRY_SECONDS)
    return ResumeUrlResponse(url=url, expires_in=settings.RESUME_URL_EXPIRY_SECONDS)


@router.patch("/{lead_id}/status", response_model=StatusUpdateResponse)
async def update_lead_status(
    lead_id: str,
    body: StatusUpdateRequest,
    attorney: dict = Depends(get_current_attorney),
):
    lead = lead_service.get_lead(lead_id)
    if not lead:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Lead not found")

    if lead["status"] == "REACHED_OUT":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Lead has already been reached out to",
        )

    updated = lead_service.update_lead_status(lead_id, body.status, attorney["user_id"])
    if not updated:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to update lead status")

    return StatusUpdateResponse(**updated)
