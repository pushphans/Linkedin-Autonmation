# 08 — Sheet mirror (no web UI in v1)

Version 1 has **no web UI**. The Google Sheet is the mirror you act on.
PostgreSQL is the source of truth; the Sheet is kept in sync with it.

## Sheet tabs

| Tab | Columns |
|---|---|
| **Jobs** | date, company, title, link, score, reason, status, notes |
| **Outreach** | company, person, role, email, subject, body, approve, sent at, reply |
| **Leads** | domain, source, added by |
| **Runs** | run ID, start, found, applied, emailed, errors |

## Sync direction

- **Postgres → Sheet:** every run upserts Jobs, Outreach, Leads and Runs rows so
  the Sheet reflects the database.
- **Sheet → Postgres:** you act on the Sheet — tick `approve` on Outreach rows,
  paste a full job description into Jobs `notes` to rescore, add domains to
  Leads. The app reads these back on the next run.

## Approval workflow

- The first 20 outreach emails are approved **by hand** in the Outreach tab
  (`approve` column). The policy gate holds unapproved emails in the review queue
  while approval is on.
- Automatic sending can be switched on after the first 20.

## Leads tab

- Add company domains you find while browsing Wellfound or the YC directory.
- They are imported on the next run (or immediately via `POST /leads/import`),
  deduped by domain, and fed into Workflow B.

## Google Sheets API

- Authenticated with a **service account**; share the Sheet with the service
  account email.
- One write per run per changed tab; batch upserts to stay within quotas.
