"""
Seed script: Create the demo admin attorney account via Supabase Admin API
and insert the corresponding attorney profile.

Usage:
    python supabase/seed_admin.py

Reads SUPABASE_URL and SUPABASE_SERVICE_ROLE_KEY from .env in the backend directory.
"""

import os
import sys
import httpx
from dotenv import load_dotenv

load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL")
SERVICE_ROLE_KEY = os.getenv("SUPABASE_SERVICE_ROLE_KEY")

ADMIN_EMAIL = "admin@alma.com"
ADMIN_PASSWORD = "admin123456"

if not SUPABASE_URL or not SERVICE_ROLE_KEY:
    print("Error: SUPABASE_URL and SUPABASE_SERVICE_ROLE_KEY must be set in .env")
    sys.exit(1)

headers = {
    "apikey": SERVICE_ROLE_KEY,
    "Authorization": f"Bearer {SERVICE_ROLE_KEY}",
    "Content-Type": "application/json",
}

# Step 1: Create the auth user
resp = httpx.post(
    f"{SUPABASE_URL}/auth/v1/admin/users",
    headers=headers,
    json={
        "email": ADMIN_EMAIL,
        "password": ADMIN_PASSWORD,
        "email_confirm": True,
    },
)

if resp.status_code == 200:
    user = resp.json()
    user_id = user["id"]
    print(f"Auth user created.")
    print(f"  ID:       {user_id}")
    print(f"  Email:    {ADMIN_EMAIL}")
    print(f"  Password: {ADMIN_PASSWORD}")
elif resp.status_code == 422 and "already been registered" in resp.text:
    print(f"Auth user {ADMIN_EMAIL} already exists — skipping user creation.")
    # Look up existing user ID
    resp = httpx.get(
        f"{SUPABASE_URL}/auth/v1/admin/users",
        headers=headers,
        params={"filter": f"email eq {ADMIN_EMAIL}"},
    )
    users = resp.json().get("users", [])
    user_id = next((u["id"] for u in users if u["email"] == ADMIN_EMAIL), None)
    if not user_id:
        print("Error: Could not find existing user ID.")
        sys.exit(1)
else:
    print(f"Error creating auth user: {resp.status_code}")
    print(resp.text)
    sys.exit(1)

# Step 2: Create the attorney profile
resp = httpx.post(
    f"{SUPABASE_URL}/rest/v1/alma_profiles",
    headers={**headers, "Prefer": "return=representation"},
    json={"id": user_id, "role": "ATTORNEY"},
)

if resp.status_code == 201:
    print(f"Attorney profile created.")
elif resp.status_code == 409 or (resp.status_code == 400 and "duplicate" in resp.text.lower()):
    print(f"Attorney profile already exists — skipping.")
else:
    print(f"Warning: Could not create attorney profile: {resp.status_code}")
    print(resp.text)

print(f"\nDone. Login with: {ADMIN_EMAIL} / {ADMIN_PASSWORD}")
