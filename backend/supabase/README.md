# Supabase Migrations

Run migrations against your Supabase project using the SQL Editor (Dashboard → SQL Editor) or the Supabase CLI.

## Migration files

| File | Purpose |
|------|---------|
| `001_initial_schema.sql` | Leads table, profiles table, auto-profile trigger, private resumes storage bucket |

## How it works

- **Leads table**: stores prospect submissions with resume metadata.
- **Profiles table**: gates attorney access. Only Supabase Auth users with a matching `profiles` row can use internal APIs.
- **Auto-profile trigger**: when a new user signs up via Supabase Auth, a profile row is automatically created with `role = 'ATTORNEY'`. This simplifies the demo — anyone who signs up can log in. For production, remove the trigger and manage profiles manually.
- **Storage bucket**: private bucket for resume files. Access is only through backend-generated signed URLs.

## Seeding a demo account

After running the migration, create a user for shared demo access:

1. Go to Supabase Dashboard → Authentication → Users → Add User.
2. Enter email and password (e.g., `demo@example.com` / `demo1234`).
3. The trigger automatically creates the profile row — no extra step needed.

For local development or CI, you can also create users via the Supabase Admin API from a seed script.
