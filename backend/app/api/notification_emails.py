from fastapi import APIRouter, Depends, HTTPException, status

from app.core.auth import get_current_attorney
from app.schemas.notification_email import (
    CreateNotificationEmailRequest,
    NotificationEmailListResponse,
    NotificationEmailResponse,
    UpdateNotificationEmailRequest,
)
from app.services import notification_email as service

router = APIRouter(prefix="/notification-emails", tags=["notification-emails"])


@router.get("", response_model=NotificationEmailListResponse)
async def list_notification_emails(attorney: dict = Depends(get_current_attorney)):
    emails = service.list_all()
    return NotificationEmailListResponse(items=emails)


@router.post("", status_code=status.HTTP_201_CREATED, response_model=NotificationEmailResponse)
async def create_notification_email(
    body: CreateNotificationEmailRequest,
    attorney: dict = Depends(get_current_attorney),
):
    if "@" not in body.email:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Invalid email address",
        )
    created = service.create(body.name.strip(), body.email.strip())
    return NotificationEmailResponse(**created)


@router.patch("/{email_id}", response_model=NotificationEmailResponse)
async def update_notification_email(
    email_id: str,
    body: UpdateNotificationEmailRequest,
    attorney: dict = Depends(get_current_attorney),
):
    if body.email and "@" not in body.email:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Invalid email address",
        )
    updated = service.update(email_id, body.model_dump(exclude_none=True))
    if not updated:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Email not found")
    return NotificationEmailResponse(**updated)


@router.delete("/{email_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_notification_email(
    email_id: str,
    attorney: dict = Depends(get_current_attorney),
):
    if not service.delete(email_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Email not found")
