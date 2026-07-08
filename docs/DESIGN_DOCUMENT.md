# Design Document — Alma Lead Management System

## 1. Overview

Alma Lead Management is a full-stack application for a legal company that handles two workflows:

1. **Public Lead Submission** — Prospects submit their contact information and resume through a public form. They receive a confirmation email upon successful submission.
2. **Attorney Dashboard** — Authenticated attorneys log in to review submitted leads, download resumes, mark leads as contacted, and configure notification preferences.

## 2. Architecture

```
┌─────────────────────┐       ┌──────────────────────┐       ┌─────────────────────┐
│                     │       │                      │       │                     │
│   Next.js Frontend  │──────▶│   FastAPI Backend     │──────▶│   Supabase          │
│   (App Router)      │       │   (REST API)         │       │   - PostgreSQL      │
│                     │       │                      │       │   - Auth (JWKS)     │
│   - Landing Page    │       │   - Lead CRUD        │       │   - Storage         │
│   - Apply Form      │       │   - Resume Upload    │       │                     │
│   - Staff Login     │       │   - Email Service    │       └─────────────────────┘
│   - Admin Dashboard │       │   - Auth Middleware   │
│                     │       │                      │       ┌─────────────────────┐
└─────────────────────┘       │                      │──────▶│   Resend            │
                              └──────────────────────┘       │   (Email API)       │
                                                             └─────────────────────┘
```

### Request Flow

**Lead Submission (Public)**:
```
Browser → POST /api/leads (multipart form) → FastAPI validates input
  → Supabase Storage: upload resume to private bucket
  → Supabase DB: insert lead record into alma_leads
  → Resend: send confirmation email to prospect
  → Resend: send notification email to attorneys
  → Return 201 with lead data
```

**Attorney Login**:
```
Browser → Supabase Auth (signInWithPassword) → JWT returned
Browser → GET /api/leads (with JWT) → FastAPI verifies via JWKS → Returns leads
```

## 3. Tech Stack

| Layer       | Technology                          | Rationale                                                    |
| ----------- | ----------------------------------- | ------------------------------------------------------------ |
| Frontend    | Next.js 16, React 19, Tailwind CSS  | App Router for file-based routing; Tailwind for rapid UI     |
| Backend     | FastAPI, Pydantic v2                | Async Python with automatic request validation and OpenAPI   |
| Database    | Supabase (PostgreSQL)               | Managed Postgres with built-in Auth and Storage              |
| Auth        | Supabase Auth + JWKS (ES256)        | ECC P-256 JWT verification via JWKS endpoint; no shared secrets |
| Storage     | Supabase Storage (private bucket)   | Signed URLs for secure, time-limited resume downloads        |
| Email       | Resend                              | Developer-friendly transactional email API                   |

## 4. Data Model

### alma_leads

Stores prospect submissions.

| Column                   | Type              | Description                          |
| ------------------------ | ----------------- | ------------------------------------ |
| id                       | uuid (PK)         | Auto-generated                       |
| first_name               | text              | Prospect's first name                |
| last_name                | text              | Prospect's last name                 |
| email                    | text              | Prospect's email address             |
| resume_storage_path      | text              | Path in Supabase Storage bucket      |
| resume_original_filename | text              | Original uploaded filename           |
| resume_content_type      | text              | MIME type (PDF or DOCX)              |
| resume_size_bytes        | bigint            | File size in bytes                   |
| status                   | alma_lead_status  | PENDING or REACHED_OUT               |
| reached_out_at           | timestamptz       | When the attorney marked contacted   |
| reached_out_by           | uuid (FK)         | Attorney who marked contacted        |
| created_at               | timestamptz       | Submission timestamp                 |
| updated_at               | timestamptz       | Last modification timestamp          |

### alma_profiles

Stores attorney profiles. Automatically created via a database trigger when a new Supabase Auth user is created.

| Column             | Type            | Description                                    |
| ------------------ | --------------- | ---------------------------------------------- |
| id                 | uuid (PK, FK)   | References auth.users                          |
| role               | alma_user_role  | Always ATTORNEY                                |
| notification_email | text            | Email address for new-lead notifications       |
| created_at         | timestamptz     | Profile creation timestamp                     |

### Enums

- **alma_lead_status**: `PENDING`, `REACHED_OUT`
- **alma_user_role**: `ATTORNEY`

### Database Trigger

`on_auth_user_created_alma` — fires after insert on `auth.users`, calls `alma_handle_new_user()` to auto-insert a row into `alma_profiles` with the default `ATTORNEY` role. This means any user who signs up through Supabase Auth automatically gets attorney access.

## 5. Authentication & Authorization

### Flow

1. Attorney enters credentials on the login page.
2. Frontend calls Supabase Auth directly (`signInWithPassword`).
3. Supabase returns a JWT signed with an ES256 (ECC P-256) key.
4. Frontend stores the session via `@supabase/ssr` and sends the JWT as a `Bearer` token to the backend API.
5. Backend verifies the JWT using Supabase's JWKS endpoint (`/auth/v1/.well-known/jwks.json`) via `PyJWKClient`.
6. Backend queries `alma_profiles` to confirm the user has the `ATTORNEY` role.
7. If verification or role check fails, the request is rejected with 401/403.

### Why JWKS over Shared Secret

Supabase's current key infrastructure uses ECC P-256 keys. JWKS-based verification:
- Supports automatic key rotation
- Eliminates shared secrets between services
- Follows the standard OpenID Connect verification pattern

## 6. File Storage

- Resumes are uploaded to a **private** Supabase Storage bucket named `resumes`.
- Files are stored with a UUID-prefixed path to prevent collisions: `{uuid}_{original_filename}`.
- Attorneys access resumes via **signed URLs** generated by the backend, which expire after 120 seconds.
- Upload constraints:
  - Maximum size: 5 MB
  - Allowed types: PDF (`.pdf`), Word (`.docx`)
  - Validated by both file extension and MIME content type

## 7. Email Notifications

Two emails are sent when a new lead is submitted:

1. **Prospect Confirmation** — sent to the prospect's email, confirming receipt of their submission.
2. **Attorney Notification** — sent to all attorneys who have configured a notification email in their profile settings. Falls back to the `ATTORNEY_NOTIFICATION_EMAIL` environment variable if no profiles have emails set.

Emails are sent via **Resend** as background tasks to avoid blocking the API response.

## 8. Backend Structure

```
backend/
├── app/
│   ├── api/
│   │   ├── leads.py           # Lead CRUD endpoints
│   │   └── profile.py         # Attorney profile endpoints
│   ├── core/
│   │   ├── auth.py            # JWT verification via JWKS + role check
│   │   ├── config.py          # Pydantic Settings (env vars)
│   │   └── supabase_client.py # Supabase client singleton
│   ├── schemas/
│   │   ├── lead.py            # Request/response models for leads
│   │   └── profile.py         # Request/response models for profiles
│   ├── services/
│   │   ├── email.py           # Resend email sending
│   │   ├── lead.py            # Lead database operations
│   │   ├── profile.py         # Profile database operations
│   │   └── storage.py         # Resume upload/download/delete
│   └── main.py                # FastAPI app, CORS, router mounting
├── tests/
│   ├── conftest.py            # Fixtures: mock Supabase, ES256 keys
│   ├── test_auth.py           # Auth middleware tests
│   ├── test_create_lead.py    # Lead submission tests
│   ├── test_health.py         # Health endpoint test
│   ├── test_leads_authenticated.py  # Protected endpoint tests
│   └── test_services.py       # Service layer unit tests
├── supabase/
│   ├── migrations/
│   │   ├── 001_initial_schema.sql   # Tables, enums, triggers, storage
│   │   └── 002_seed_demo_staff.sql  # Instructions (see seed_admin.py)
│   └── seed_admin.py               # Creates demo attorney via Admin API
└── requirements.txt
```

## 9. Frontend Structure

```
frontend/
├── src/
│   ├── app/
│   │   ├── page.tsx           # Landing page (hero, practice areas, how-it-works)
│   │   ├── apply/page.tsx     # Public lead submission form
│   │   ├── login/page.tsx     # Staff login page
│   │   ├── admin/leads/page.tsx  # Attorney dashboard
│   │   └── layout.tsx         # Root layout
│   └── lib/
│       ├── api.ts             # Backend API client functions
│       └── supabase.ts        # Supabase browser client (@supabase/ssr)
├── .env.example
├── package.json
└── tsconfig.json
```

## 10. Testing Strategy

- **38 unit/integration tests** covering the backend API and service layers.
- Tests use **mocked Supabase clients** — no external services required to run the test suite.
- JWT verification is tested with **generated ES256 key pairs** that simulate Supabase's JWKS flow.
- Test coverage includes:
  - Health check endpoint
  - JWT validation (valid, expired, missing, wrong role)
  - Lead creation (valid input, missing fields, invalid file types, oversized files)
  - Authenticated endpoints (list leads, get lead, resume URL, status update)
  - Service layer functions (lead CRUD, storage operations, email sending)

## 11. Design Decisions

| Decision | Rationale |
| --- | --- |
| `alma_` table prefix | Avoids conflicts when sharing a Supabase instance with other projects |
| Direct Supabase Auth from frontend | Standard pattern — frontend authenticates directly, backend only verifies tokens |
| Private storage bucket + signed URLs | Resumes contain sensitive data; signed URLs provide time-limited access without exposing storage credentials |
| Background email sending | Email delivery is non-blocking — the API responds immediately while emails send in background tasks |
| Notification email stored in profiles | Attorneys can self-manage notification preferences via the dashboard instead of requiring env var changes |
| Auto-profile trigger | Simplifies onboarding — any new Supabase Auth user automatically gets an attorney profile |
| JWKS verification (ES256) | Matches Supabase's current ECC P-256 key infrastructure; supports key rotation without redeployment |
