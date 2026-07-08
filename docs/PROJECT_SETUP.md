# Project Setup Guide

## Source Code

**GitHub Repository**: [https://github.com/Hui-Hwoo/Alma-Assignment](https://github.com/Hui-Hwoo/Alma-Assignment)

```bash
git clone https://github.com/Hui-Hwoo/Alma-Assignment.git
cd Alma-Assignment
```

## Prerequisites

| Tool       | Version   | Purpose                            |
| ---------- | --------- | ---------------------------------- |
| Python     | 3.11+     | Backend runtime                    |
| Node.js    | 18+       | Frontend runtime                   |
| npm        | 9+        | Frontend package manager           |
| Supabase   | —         | Database, Auth, and File Storage   |
| Resend     | —         | Transactional email delivery       |

## 1. Supabase Setup

1. Create a new project at [supabase.com](https://supabase.com).
2. Open the **SQL Editor** in the Supabase dashboard.
3. Run the schema migration — paste and execute the contents of:
   ```
   backend/supabase/migrations/001_initial_schema.sql
   ```
   This creates:
   - `alma_leads` table (lead submissions)
   - `alma_profiles` table (attorney profiles with notification email)
   - `alma_handle_new_user()` trigger (auto-creates a profile when a user signs up)
   - `resumes` private storage bucket
4. Seed the demo staff account by running the seed script from the backend directory:
   ```bash
   cd backend
   source .venv/bin/activate
   python supabase/seed_admin.py
   ```
   This creates a test attorney user via the Supabase Admin API:
   | Field    | Value              |
   | -------- | ------------------ |
   | Email    | admin@alma.com     |
   | Password | admin123456        |

   > **Note**: Do not seed auth users via direct SQL inserts into `auth.users`.
   > Supabase's GoTrue auth engine requires internal columns that change between versions.

5. Collect the following from **Settings > API** in the Supabase dashboard:
   - **Project URL** (e.g., `https://xxxxx.supabase.co`)
   - **anon (public) key**
   - **service_role (secret) key**

## 2. Resend Setup

1. Create an account at [resend.com](https://resend.com).
2. Generate an API key from the [API Keys page](https://resend.com/api-keys).
3. (Optional) Verify a custom domain for production email delivery. During development, Resend provides a test domain.

## 3. Backend Setup

```bash
cd backend

# Create and activate virtual environment
python -m venv .venv
source .venv/bin/activate        # macOS/Linux
# .venv\Scripts\activate         # Windows

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
```

Edit `backend/.env` with your credentials:

```env
# Supabase (Settings > API)
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_SERVICE_ROLE_KEY=your-service-role-key

# Resend
RESEND_API_KEY=re_your_resend_key

# Attorney notification fallback (optional if using dashboard settings)
ATTORNEY_NOTIFICATION_EMAIL=attorney@example.com

# Frontend URL for CORS and email links
FRONTEND_URL=http://localhost:3000
CORS_ORIGINS=http://localhost:3000
```

Start the backend:

```bash
uvicorn app.main:app --reload
```

The API is available at **http://localhost:8000**. Verify with:

```bash
curl http://localhost:8000/health
# {"status": "ok"}
```

## 4. Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Configure environment
cp .env.example .env.local
```

Edit `frontend/.env.local`:

```env
# Supabase (Settings > API)
NEXT_PUBLIC_SUPABASE_URL=https://your-project.supabase.co
NEXT_PUBLIC_SUPABASE_ANON_KEY=your-anon-key

# Backend API
NEXT_PUBLIC_API_BASE_URL=http://localhost:8000
```

Start the frontend:

```bash
npm run dev
```

The application is available at **http://localhost:3000**.

## 5. Running Tests

```bash
cd backend
source .venv/bin/activate
python -m pytest tests/ -v
```

All 38 tests should pass. Tests use mocked Supabase clients and ES256 JWT key pairs, so no external services are needed.

## 6. Application Pages

| URL              | Description                                  |
| ---------------- | -------------------------------------------- |
| `/`              | Public landing page                          |
| `/apply`         | Lead submission form (public)                |
| `/login`         | Staff login page                             |
| `/admin/leads`   | Attorney dashboard — view and manage leads   |

## 7. API Endpoints

| Method  | Path                         | Auth     | Description                     |
| ------- | ---------------------------- | -------- | ------------------------------- |
| `POST`  | `/api/leads`                 | Public   | Submit a new lead with resume   |
| `GET`   | `/api/leads`                 | Attorney | List all leads                  |
| `GET`   | `/api/leads/{id}`            | Attorney | Get lead details                |
| `GET`   | `/api/leads/{id}/resume-url` | Attorney | Get signed resume download URL  |
| `PATCH` | `/api/leads/{id}/status`     | Attorney | Update lead status              |
| `GET`   | `/api/profile`               | Attorney | Get attorney profile            |
| `PATCH` | `/api/profile`               | Attorney | Update notification email       |
| `GET`   | `/health`                    | Public   | Health check                    |
