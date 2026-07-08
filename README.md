# Lead Management Application

A full-stack lead intake and management application for a legal company. Prospects submit contact info and resumes publicly; authenticated attorneys review and manage leads internally.

## Tech Stack

- **Frontend**: Next.js (App Router, TypeScript, Tailwind CSS)
- **Backend**: FastAPI (Python)
- **Database/Auth/Storage**: Supabase
- **Email**: Resend

## Project Structure

```
frontend/       # Next.js app
backend/        # FastAPI app
```

## Prerequisites

- Python 3.11+
- Node.js 18+
- Supabase project (database, auth, storage)
- Resend account

## Supabase Setup

1. Create a new Supabase project.
2. Run the migration file `backend/supabase/migrations/001_initial_schema.sql` in your Supabase SQL Editor. This creates all tables, the auto-profile trigger, and the private storage bucket.
3. Create a demo attorney user in Dashboard → Authentication → Users → Add User. The trigger auto-creates the profile row.

## Backend Setup

```bash
cd backend
cp .env.example .env
# Fill in your Supabase and Resend credentials in .env

python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Backend runs at http://localhost:8000

### Running Tests

```bash
cd backend
source .venv/bin/activate
python -m pytest tests/ -v
```

## Frontend Setup

```bash
cd frontend
cp .env.example .env.local
# Fill in your Supabase and API URL in .env.local

npm install
npm run dev
```

Frontend runs at http://localhost:3000

## Pages

| Path | Description |
|------|-------------|
| `/` | Landing page |
| `/apply` | Public lead submission form |
| `/login` | Attorney login |
| `/admin/leads` | Protected lead management dashboard |

## API Endpoints

| Method | Path | Auth | Purpose |
|--------|------|------|---------|
| `POST` | `/api/leads` | Public | Submit a lead with resume |
| `GET` | `/api/leads` | Attorney | List all leads |
| `GET` | `/api/leads/{id}` | Attorney | Get lead details |
| `GET` | `/api/leads/{id}/resume-url` | Attorney | Get temporary resume URL |
| `PATCH` | `/api/leads/{id}/status` | Attorney | Mark lead as reached out |
| `GET` | `/health` | Public | Health check |
