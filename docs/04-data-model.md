# 04 — Data model

PostgreSQL is the source of truth. The Google Sheet is a mirror you can act on
(see [08-sheet-mirror.md](08-sheet-mirror.md)). For local development without
PostgreSQL, a SQLite fallback with the same tables is provided.

## Tables and unique keys

| Table | Unique key |
|---|---|
| `companies` | domain |
| `jobs` | source + external ID |
| `contacts` | email |
| `applications` | job |
| `outreach` | contact + channel + sequence step |
| `runs` | run ID |
| `suppression` | email or domain |

## Schema (PostgreSQL)

```sql
create table if not exists companies (
  id uuid primary key default gen_random_uuid(),
  domain text not null unique,
  name text,
  employees_min int,
  employees_max int,
  funding_stage text,
  funding_date date,
  careers_url text,
  created_at timestamptz not null default now()
);

create table if not exists jobs (
  id uuid primary key default gen_random_uuid(),
  source text not null,              -- 'linkedin_alert' | 'apollo' | 'manual'
  external_id text not null,         -- LinkedIn job id, Apollo id, or URL hash
  company_id uuid references companies(id),
  title text not null,
  location text,
  url text,
  score int,                         -- 0..100
  reason text,                       -- one-line LLM reason
  apply_type text,                   -- 'easy_apply' | 'external'
  status text not null default 'queued',  -- queued | applied | needs_review | skipped | failed
  created_at timestamptz not null default now(),
  unique (source, external_id)
);

create table if not exists contacts (
  id uuid primary key default gen_random_uuid(),
  company_id uuid references companies(id),
  name text,
  role text,
  email text unique,
  linkedin_url text,
  enriched boolean not null default false,
  created_at timestamptz not null default now()
);

create table if not exists applications (
  id uuid primary key default gen_random_uuid(),
  job_id uuid not null unique references jobs(id),
  resume_profile text,               -- path to the structured profile file
  status text not null default 'prepared',  -- prepared | applied | needs_review | failed
  applied_at timestamptz,
  error_message text
);

create table if not exists outreach (
  id uuid primary key default gen_random_uuid(),
  contact_id uuid not null references contacts(id),
  channel text not null,             -- 'email' | 'linkedin_note'
  sequence_step int not null default 1,
  subject text,
  body text,
  approved boolean not null default false,
  status text not null default 'draft',  -- draft | approved | sent | replied | bounced | suppressed
  sent_at timestamptz,
  reply_at timestamptz,
  unique (contact_id, channel, sequence_step)
);

create table if not exists runs (
  id uuid primary key,
  started_at timestamptz not null default now(),
  finished_at timestamptz,
  status text not null default 'running',  -- running | completed | failed | killed
  found int not null default 0,
  applied int not null default 0,
  emailed int not null default 0,
  errors jsonb not null default '[]'::jsonb
);

create table if not exists suppression (
  id uuid primary key default gen_random_uuid(),
  email text,
  domain text,
  reason text,
  created_at timestamptz not null default now(),
  unique (email, domain)
);
```

## Indexes

```sql
create index if not exists idx_jobs_source_external on jobs(source, external_id);
create index if not exists idx_jobs_status on jobs(status);
create index if not exists idx_outreach_status on outreach(status);
create index if not exists idx_suppression_email on suppression(email);
create index if not exists idx_suppression_domain on suppression(domain);
```

## Row semantics

- `companies` → every company discovered (Apollo or pasted), deduped by domain.
- `jobs` → every job found by either workflow, deduped by `source + external ID`.
- `contacts` → the one or two people chosen per company (founder/CTO/eng head/HR).
- `applications` → one row per job; `prepared` in assist mode, `applied` in auto
  mode, `needs_review` when an Easy Apply question is unknown.
- `outreach` → one row per (contact, channel, sequence step); follow-ups are
  step 2, only sent 5 days later and only without a reply.
- `runs` → one row per run; counts and errors for the Sheet Runs tab.
- `suppression` → opt-outs and bounces; never emailed again.
