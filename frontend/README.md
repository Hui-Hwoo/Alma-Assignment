# Frontend — Lead Management UI

Next.js application providing the public lead submission flow and the authenticated admin dashboard.

## File Structure

```
frontend/src/
├── app/
│   ├── layout.tsx              # Root layout (Inter font, metadata)
│   ├── page.tsx                # Landing page — services, how it works, CTAs
│   ├── globals.css             # Tailwind CSS global styles
│   ├── apply/
│   │   ├── page.tsx            # Public lead submission form (name, email, resume upload)
│   │   └── update/
│   │       └── page.tsx        # OTP-based prospect flow — verify email, view/edit own leads
│   ├── login/
│   │   └── page.tsx            # Admin login (Supabase email/password auth)
│   └── admin/
│       ├── leads/
│       │   └── page.tsx        # Lead management dashboard — list, view resumes, mark as contacted
│       └── settings/
│           └── page.tsx        # Attorney notification email CRUD (add/edit/remove)
└── lib/
    ├── api.ts                  # Backend API client — all fetch calls to FastAPI
    └── supabase.ts             # Supabase browser client (auth via @supabase/ssr)
```

## Pages

| Path | Access | Description |
|------|--------|-------------|
| `/` | Public | Landing page |
| `/apply` | Public | Lead submission form with resume upload |
| `/apply/update` | Prospect (OTP) | Verify email via OTP code, then view/edit submitted leads |
| `/login` | Public | Admin login |
| `/admin/leads` | Admin | Lead management dashboard |
| `/admin/settings` | Admin | Manage attorney notification emails |

## Setup

### Environment Variables

```bash
cp .env.example .env.local
```

| Variable | Description | Where to find it |
|----------|-------------|-----------------|
| `NEXT_PUBLIC_SUPABASE_URL` | Supabase project URL | Supabase dashboard → Settings → API |
| `NEXT_PUBLIC_SUPABASE_ANON_KEY` | Supabase anonymous/public key | Supabase dashboard → Settings → API |
| `NEXT_PUBLIC_API_BASE_URL` | Backend API URL | `http://localhost:8000` for local dev |

### Run Locally

```bash
npm install
npm run dev
```

The app runs at http://localhost:3000. Requires the backend to be running for API calls.

### Build

```bash
npm run build
npm start
```

### Deployment

Deployed on Vercel with root directory set to `frontend`. Environment variables must be configured in the Vercel project settings.
