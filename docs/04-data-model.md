# 04 — Data Model (Supabase)

All tables live in the `public` schema of the Supabase Postgres database. Run the SQL below in the Supabase SQL editor (or via `supabase db push`).

## Local SQLite fallback

For local development without Supabase, the same schema is available as a SQLite file via `backend/app/db.py` (`init_db(path)`, default `backend/data/app.db`).

```sql
-- Active resume per run (resume uploaded from the UI)
create table if not exists public.resumes (
  id uuid primary key default gen_random_uuid(),
  file_name text not null,
  file_path text,
  content text,
  is_active boolean not null default false,
  created_at timestamptz not null default now()
);

-- Jobs discovered from job search
create table if not exists public.jobs (
  id uuid primary key default gen_random_uuid(),
  title text not null,
  company text,
  url text unique,
  source text,
  location text,
  score numeric,
  match_reason text,
  discovered_at timestamptz not null default now()
);

-- One row per application attempt (what was applied, and the result)
create table if not exists public.applications (
  id uuid primary key default gen_random_uuid(),
  job_id uuid references public.jobs(id),
  resume_id uuid references public.resumes(id),
  run_id text,
  status text not null default 'pending',  -- pending | applied | skipped | failed | already_applied
  applied_at timestamptz,
  error_message text,
  raw_payload jsonb default '{}'::jsonb
);

-- Recruiters/contacts discovered from job results, Gmail search, or LinkedIn search
create table if not exists public.outreach_contacts (
  id uuid primary key default gen_random_uuid(),
  name text,
  email text,
  linkedin_url text,
  company text,
  source text,
  found_at timestamptz not null default now()
);

-- Cold email / DM sends (channel = email | linkedin_dm)
create table if not exists public.outreach_messages (
  id uuid primary key default gen_random_uuid(),
  contact_id uuid references public.outreach_contacts(id),
  channel text not null,
  subject text,
  body text,
  status text not null default 'sent',  -- sent | failed | pending
  sent_at timestamptz,
  run_id text,
  error_message text
);

-- Activity log for every run/action
create table if not exists public.activity_logs (
  id bigint generated always as identity primary key,
  run_id text,
  level text not null,  -- info | warn | error
  message text not null,
  created_at timestamptz not null default now()
);

-- Key/value settings (e.g. max_applies_per_day, keywords, dry_run)
create table if not exists public.settings (
  key text primary key,
  value text
);

-- Indexes
create index if not exists idx_jobs_url on public.jobs(url);
create index if not exists idx_applications_job_id on public.applications(job_id);
create index if not exists idx_applications_status on public.applications(status);
create index if not exists idx_outreach_messages_contact_id on public.outreach_messages(contact_id);
create index if not exists idx_activity_logs_run_id on public.activity_logs(run_id);
```

## Storage (files)

- Resume files are stored in the Supabase Storage bucket `resumes` (path recorded in `resumes.file_path`).
- The LinkedIn browser storage state (login session) can also be stored in a bucket `browser_state` (path recorded in `settings` under key `linkedin_storage_state_path`).

## Row semantics (what "kaha kya apply kar diya" means)

- `jobs` → every job found by search (deduped by URL).
- `applications` → one row per apply attempt for a job, with `status`:
  - `applied` — apply submitted successfully on LinkedIn.
  - `already_applied` — same job + same resume already applied in a previous run (idempotent skip).
  - `skipped` — job below match threshold / user cap reached.
  - `failed` — apply attempt errored (with `error_message`).
- `outreach_contacts` → recruiters found via job results, Gmail search, or LinkedIn search.
- `outreach_messages` → cold email / DM sends, with `channel` (`email` | `linkedin_dm`) and `status` (`sent` | `failed` | `pending`).
- `activity_logs` → one row per run/action (level: info/warn/error).
