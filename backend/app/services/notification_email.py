from app.core.supabase_client import supabase

TABLE = "alma_attorney_emails"


def list_all() -> list[dict]:
    result = supabase.table(TABLE).select("*").order("created_at").execute()
    return result.data or []


def create(name: str, email: str) -> dict:
    result = supabase.table(TABLE).insert({"name": name, "email": email}).execute()
    return result.data[0]


def update(email_id: str, data: dict) -> dict | None:
    updates = {k: v for k, v in data.items() if v is not None}
    if not updates:
        return None
    result = supabase.table(TABLE).update(updates).eq("id", email_id).execute()
    return result.data[0] if result.data else None


def delete(email_id: str) -> bool:
    result = supabase.table(TABLE).delete().eq("id", email_id).execute()
    return bool(result.data)


def get_all_emails() -> list[str]:
    result = supabase.table(TABLE).select("email").execute()
    return [row["email"] for row in (result.data or []) if row.get("email")]
