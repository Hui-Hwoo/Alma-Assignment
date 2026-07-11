# Backend — Lead Management API

FastAPI application that handles lead submission, resume storage, attorney authentication, and email notifications via Supabase and Resend.

## File Structure

```
backend/
├── app/
│   ├── main.py                  # FastAPI app entry point, CORS middleware, router registration
│   ├── api/                     # Route handlers (request/response layer)
│   │   ├── leads.py             # Lead CRUD — public submission, prospect updates, attorney management
│   │   ├── notification_emails.py  # Attorney notification email CRUD (admin-only)
│   │   └── profile.py           # Get current attorney profile
│   ├── core/                    # App-wide configuration and auth
│   │   ├── auth.py              # JWT verification via JWKS; two dependencies: get_current_attorney, get_current_prospect
│   │   ├── config.py            # Pydantic Settings — loads env vars
│   │   └── supabase_client.py   # Shared Supabase client instance
│   ├── schemas/                 # Pydantic request/response models
│   │   ├── lead.py              # Lead create, list, detail, status update schemas
│   │   ├── notification_email.py  # Notification email CRUD schemas
│   │   └── profile.py           # Profile response schema
│   └── services/                # Business logic (database and external service calls)
│       ├── email.py             # Sends prospect confirmation and attorney notification emails via Resend
│       ├── lead.py              # Lead table operations (create, list, update, status change)
│       ├── notification_email.py  # alma_attorney_emails table operations
│       ├── profile.py           # alma_profiles table lookup
│       └── storage.py           # Resume upload/download/delete via Supabase Storage
├── supabase/
│   ├── migrations/
│   │   └── 001_initial_schema.sql  # Creates all tables (alma_leads, alma_profiles, alma_attorney_emails) and storage bucket
│   └── seed_admin.py            # Creates the admin user via Supabase Admin API (not raw SQL)
├── tests/
│   ├── conftest.py              # Test fixtures — mock Supabase client, JWT key pair, auth helpers
│   ├── test_auth.py             # Auth dependency tests (missing token, wrong key, non-attorney role, etc.)
│   ├── test_create_lead.py      # Lead submission tests (validation, file upload, DB failure cleanup)
│   ├── test_health.py           # Health check endpoint test
│   ├── test_leads_authenticated.py  # Attorney-authenticated endpoint tests (list, get, resume URL, status update)
│   └── test_services.py         # Unit tests for email and storage services
├── Dockerfile                   # Production container for Railway deployment
├── requirements.txt             # Python dependencies
├── .env.example                 # Template for required environment variables
└── .env                         # Local env vars (not committed)
```

## Setup

### 1. Supabase

1. Create a Supabase project at [supabase.com](https://supabase.com).
2. Go to **SQL Editor** and run `supabase/migrations/001_initial_schema.sql`. This creates:
   - `alma_leads` — prospect submissions
   - `alma_profiles` — links Supabase auth users to the ATTORNEY role
   - `alma_attorney_emails` — attorney email addresses that receive new-lead notifications
   - `resumes` storage bucket (private)
3. Seed the admin account:
   ```bash
   cd backend
   python supabase/seed_admin.py
   ```
   This creates the admin user (`admin@alma.com` / `admin123456`) through the Supabase Admin API and inserts the corresponding attorney profile row.

### 2. Resend

1. Create a [Resend](https://resend.com) account and generate an API key.
2. Verify your sending domain in the Resend dashboard (emails are sent from `noreply@<your-domain>`).

### 3. Environment Variables

```bash
cp .env.example .env
```

Fill in the values:

| Variable | Where to find it |
|----------|-----------------|
| `SUPABASE_URL` | Supabase dashboard → Settings → API |
| `SUPABASE_SERVICE_ROLE_KEY` | Supabase dashboard → Settings → API (service_role key) |
| `RESEND_API_KEY` | Resend dashboard → API Keys |
| `FRONTEND_URL` | Your frontend URL (e.g. `http://localhost:3000`) |
| `CORS_ORIGINS` | Comma-separated allowed origins (e.g. `http://localhost:3000`) |

### 4. Run Locally

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

The API runs at http://localhost:8000. Interactive docs at http://localhost:8000/docs.

### 5. Run Tests

```bash
source .venv/bin/activate
python -m pytest tests/ -v
```

## API Endpoints

| Method | Path | Auth | Description |
|--------|------|------|-------------|
| `POST` | `/api/leads` | Public | Submit a lead with resume upload |
| `GET` | `/api/leads` | Attorney | List all leads |
| `GET` | `/api/leads/{id}` | Attorney | Get lead details |
| `GET` | `/api/leads/{id}/resume-url` | Attorney | Get a signed resume download URL |
| `PATCH` | `/api/leads/{id}/status` | Attorney | Mark lead as REACHED_OUT |
| `GET` | `/api/leads/my` | Prospect (OTP) | Get own leads by verified email |
| `PUT` | `/api/leads/{id}` | Prospect (OTP) | Update own lead |
| `GET` | `/api/notification-emails` | Attorney | List notification emails |
| `POST` | `/api/notification-emails` | Attorney | Add a notification email |
| `PATCH` | `/api/notification-emails/{id}` | Attorney | Update a notification email |
| `DELETE` | `/api/notification-emails/{id}` | Attorney | Remove a notification email |
| `GET` | `/api/profile` | Attorney | Get current attorney profile |
| `GET` | `/health` | Public | Health check |
