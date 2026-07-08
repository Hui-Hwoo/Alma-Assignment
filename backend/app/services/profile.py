from app.core.supabase_client import supabase


def get_profile(user_id: str) -> dict | None:
    result = (
        supabase.table("alma_profiles")
        .select("*")
        .eq("id", user_id)
        .execute()
    )
    return result.data[0] if result.data else None
