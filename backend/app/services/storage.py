import logging
from uuid import uuid4

from app.core.supabase_client import supabase

logger = logging.getLogger(__name__)

BUCKET = "resumes"


def upload_resume(lead_id: str, file_content: bytes, extension: str) -> str:
    path = f"{lead_id}/{uuid4()}{extension}"
    supabase.storage.from_(BUCKET).upload(path, file_content)
    return path


def generate_signed_url(storage_path: str, expires_in: int) -> str:
    response = supabase.storage.from_(BUCKET).create_signed_url(storage_path, expires_in)
    return response["signedURL"]


def delete_resume(storage_path: str) -> None:
    try:
        supabase.storage.from_(BUCKET).remove([storage_path])
    except Exception:
        logger.warning("Failed to delete resume at %s", storage_path, exc_info=True)
