# Supabase Migrations

Run migrations in order against your Supabase project using the SQL Editor (Dashboard → SQL Editor) or the Supabase CLI.

## Migration files

| File | Purpose | Environment |
|------|---------|-------------|
| `001_initial_schema.sql` | Tables, trigger, storage bucket | All |
| `002_seed_demo_staff.sql` | Demo staff account (`admin@alma.com` / `admin123456`) | Dev/test only |

## How it works

- **Leads table** (`alma_leads`): stores prospect submissions with resume metadata.
- **Profiles table** (`alma_profiles`): gates attorney access. Only Supabase Auth users with a matching row can use internal APIs.
- **Auto-profile trigger**: when a new user signs up via Supabase Auth, a profile row is automatically created with `role = 'ATTORNEY'`.
- **Storage bucket**: private bucket for resume files. Access is only through backend-generated signed URLs.

## Production vs. development

- **Production**: run only `001_initial_schema.sql`, then create staff accounts manually in Supabase Dashboard.
- **Development/demo**: run both files. The second file seeds a ready-to-use staff account.
