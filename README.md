# Lead Management Application

**Live Demo**: [https://alma-assignment-wine.vercel.app](https://alma-assignment-wine.vercel.app/)

A full-stack lead intake and management application for a legal company. Prospects submit contact info and resumes publicly; authenticated admins review and manage leads internally.

## Architecture

```mermaid
flowchart TB
    subgraph Client
        Browser["Browser"]
    end

    subgraph Vercel
        Frontend["Frontend\n(Next.js)"]
    end

    subgraph Railway
        Backend["Backend\n(FastAPI)"]
    end

    subgraph Supabase
        Auth["Auth\n(JWT / OTP)"]
        DB["PostgreSQL\n(leads, profiles,\nattorney emails)"]
        Storage["Storage\n(resumes bucket)"]
    end

    subgraph Resend
        Email["Email Service\n(prospect confirmation,\nattorney notification)"]
    end

    Browser -->|HTTPS| Frontend
    Frontend -->|REST API| Backend
    Frontend -->|Auth (login, OTP)| Auth
    Backend -->|CRUD| DB
    Backend -->|Upload / Signed URLs| Storage
    Backend -->|JWT verification| Auth
    Backend -->|Send emails| Email
```

**Data flow**:
1. Prospects submit leads via the frontend, which calls the backend REST API.
2. The backend stores lead data in Supabase PostgreSQL, uploads resumes to Supabase Storage, and sends confirmation/notification emails via Resend.
3. Admins log in through Supabase Auth (email/password). Prospects verify identity via Supabase OTP.
4. The backend verifies JWTs against Supabase JWKS for all authenticated endpoints.

## Tech Stack

- **Frontend**: Next.js 16 (App Router, TypeScript, Tailwind CSS)
- **Backend**: FastAPI (Python)
- **Database / Auth / Storage**: Supabase (PostgreSQL, GoTrue JWT, S3-compatible storage)
- **Email**: Resend
- **Deployment**: Vercel (frontend), Railway (backend)

## Project Structure

```
frontend/       # Next.js app — see frontend/README.md
backend/        # FastAPI app — see backend/README.md
docs/           # Design document, setup guide, coding agent usage
```

For setup instructions, environment variables, API reference, and file structure details, see:
- [**Frontend README**](frontend/README.md)
- [**Backend README**](backend/README.md)

## Prerequisites

- Python 3.11+
- Node.js 18+
- Supabase project (database, auth, storage)
- Resend account with a verified sending domain
