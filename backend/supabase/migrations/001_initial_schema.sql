-- Migration 001: Initial schema
-- Run this against your Supabase project via the SQL Editor or CLI.
-- All tables use the "alma_" prefix to avoid conflicts with other projects.

-- =============================================================================
-- Leads
-- =============================================================================

create type alma_lead_status as enum (
  'PENDING',
  'REACHED_OUT'
);

create table alma_leads (
  id uuid primary key default gen_random_uuid(),

  first_name text not null,
  last_name text not null,
  email text not null,

  resume_storage_path text not null,
  resume_original_filename text not null,
  resume_content_type text not null,
  resume_size_bytes bigint not null,

  status alma_lead_status not null default 'PENDING',

  reached_out_at timestamptz,
  reached_out_by uuid references auth.users(id),

  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

create index idx_alma_leads_created_at on alma_leads (created_at desc);

-- =============================================================================
-- Attorney profiles
-- =============================================================================

create type alma_user_role as enum ('ATTORNEY');

create table alma_profiles (
  id uuid primary key references auth.users(id) on delete cascade,
  role alma_user_role not null default 'ATTORNEY',
  created_at timestamptz not null default now()
);

-- =============================================================================
-- Notification emails
-- =============================================================================

create table alma_attorney_emails (
  id uuid primary key default gen_random_uuid(),
  name text not null,
  email text not null,
  created_at timestamptz not null default now()
);

-- Attorney profiles are created manually via the seed script or admin action.
-- Prospects authenticate via Supabase OTP but never get an attorney profile.

-- =============================================================================
-- Storage
-- =============================================================================

insert into storage.buckets (id, name, public)
values ('resumes', 'resumes', false)
on conflict (id) do nothing;
