from fastapi import APIRouter, Depends, HTTPException, status

from app.core.auth import get_current_attorney
from app.schemas.profile import ProfileResponse
from app.services import profile as profile_service

router = APIRouter(prefix="/profile", tags=["profile"])


@router.get("", response_model=ProfileResponse)
async def get_profile(attorney: dict = Depends(get_current_attorney)):
    profile = profile_service.get_profile(attorney["user_id"])
    if not profile:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Profile not found")
    return ProfileResponse(**profile)
