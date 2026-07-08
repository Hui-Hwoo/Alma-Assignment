# Lead Management Application

**Live Demo**: [https://alma-assignment-wine.vercel.app](https://alma-assignment-wine.vercel.app/)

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
2. Run `backend/supabase/migrations/001_initial_schema.sql` in your Supabase SQL Editor — creates tables, trigger, and storage bucket.
3. Seed the demo staff account (skip in production):
   ```bash
   cd backend
   source .venv/bin/activate
   python supabase/seed_admin.py
   ```

### Demo Staff Credentials

```
Email:    admin@alma.com
Password: admin123456
```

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
