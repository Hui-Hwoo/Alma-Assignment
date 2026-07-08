from datetime import datetime, timezone

from app.core.supabase_client import supabase


def create_lead(
    first_name: str,
    last_name: str,
    email: str,
    resume_storage_path: str,
    resume_original_filename: str,
    resume_content_type: str,
    resume_size_bytes: int,
) -> dict:
    result = (
        supabase.table("alma_leads")
        .insert(
            {
                "first_name": first_name,
                "last_name": last_name,
                "email": email,
                "resume_storage_path": resume_storage_path,
                "resume_original_filename": resume_original_filename,
                "resume_content_type": resume_content_type,
                "resume_size_bytes": resume_size_bytes,
            }
        )
        .execute()
    )
    return result.data[0]


def get_leads() -> list[dict]:
    result = (
        supabase.table("alma_leads")
        .select("*")
        .order("created_at", desc=True)
        .execute()
    )
    return result.data


def get_lead(lead_id: str) -> dict | None:
    result = (
        supabase.table("alma_leads")
        .select("*")
        .eq("id", lead_id)
        .execute()
    )
    return result.data[0] if result.data else None


def get_leads_by_email(email: str) -> list[dict]:
    result = (
        supabase.table("alma_leads")
        .select("*")
        .eq("email", email)
        .order("created_at", desc=True)
        .execute()
    )
    return result.data or []


def update_lead(lead_id: str, data: dict) -> dict | None:
    result = (
        supabase.table("alma_leads")
        .update(data)
        .eq("id", lead_id)
        .execute()
    )
    return result.data[0] if result.data else None


def update_lead_status(lead_id: str, status: str, attorney_id: str) -> dict | None:
    result = (
        supabase.table("alma_leads")
        .update(
            {
                "status": status,
                "reached_out_at": datetime.now(timezone.utc).isoformat(),
                "reached_out_by": attorney_id,
            }
        )
        .eq("id", lead_id)
        .execute()
    )
    return result.data[0] if result.data else None
