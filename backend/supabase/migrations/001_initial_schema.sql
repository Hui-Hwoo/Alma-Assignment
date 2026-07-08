-- Migration 001: Initial schema
-- Run this against your Supabase project via the SQL Editor or CLI.

-- =============================================================================
-- Leads
-- =============================================================================

create type lead_status as enum (
  'PENDING',
  'REACHED_OUT'
);

create table leads (
  id uuid primary key default gen_random_uuid(),

  first_name text not null,
  last_name text not null,
  email text not null,

  resume_storage_path text not null,
  resume_original_filename text not null,
  resume_content_type text not null,
  resume_size_bytes bigint not null,

  status lead_status not null default 'PENDING',

  reached_out_at timestamptz,
  reached_out_by uuid references auth.users(id),

  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

create index idx_leads_created_at on leads (created_at desc);

-- =============================================================================
-- Attorney profiles
-- =============================================================================

create type user_role as enum ('ATTORNEY');

create table profiles (
  id uuid primary key references auth.users(id) on delete cascade,
  role user_role not null default 'ATTORNEY',
  created_at timestamptz not null default now()
);

-- Auto-create a profile when a new user signs up.
-- This means any user who can sign up gets attorney access.
-- For tighter control, remove this trigger and insert profiles manually.
create or replace function handle_new_user()
returns trigger as $$
begin
  insert into public.profiles (id) values (new.id);
  return new;
end;
$$ language plpgsql security definer;

create trigger on_auth_user_created
  after insert on auth.users
  for each row execute procedure handle_new_user();

-- =============================================================================
-- Storage
-- =============================================================================

insert into storage.buckets (id, name, public)
values ('resumes', 'resumes', false);
