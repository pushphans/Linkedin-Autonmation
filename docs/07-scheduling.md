# 07 — Scheduling (Render cron)

The whole pipeline runs automatically on a schedule via a **Render cron job**. A manual trigger is also available (API/UI).

## render.yaml (Render Blueprint)

Place `render.yaml` at the repo root (backend service + cron service share the same env vars):

```yaml
services:
  - type: web
    name: linkedin-api
    runtime: python
    plan: free
    buildCommand: pip install -r backend/requirements.txt
    startCommand: PYTHONPATH=backend uvicorn app.main:app --host 0.0.0.0 --port $PORT
    envVars:
      - key: SUPABASE_URL
        sync: false
      - key: SUPABASE_ANON_KEY
        sync: false
      - key: SUPABASE_SERVICE_ROLE_KEY
        sync: false
      - key: OPENAI_API_KEY
        sync: false
      - key: GOOGLE_CLIENT_ID
        sync: false
      - key: GOOGLE_CLIENT_SECRET
        sync: false
      - key: LINKEDIN_STORAGE_STATE
        sync: false

  - type: cron
    name: linkedin-cron
    runtime: python
    schedule: "0 8 * * *"   # daily at 08:00 UTC
    command: PYTHONPATH=backend python -m app.scheduler
    envVars:
      - key: SUPABASE_URL
        sync: false
      - key: SUPABASE_ANON_KEY
        sync: false
      - key: SUPABASE_SERVICE_ROLE_KEY
        sync: false
      - key: OPENAI_API_KEY
        sync: false
      - key: GOOGLE_CLIENT_ID
        sync: false
      - key: GOOGLE_CLIENT_SECRET
        sync: false
      - key: LINKEDIN_STORAGE_STATE
        sync: false
```

- The cron job runs `PYTHONPATH=backend python -m app.scheduler`, which triggers the workflow with `trigger="schedule"`. Implemented in `backend/app/scheduler.py` (`run_once()`); the concurrency guard skips a run if the last run started less than 60 minutes ago (tracked via the `last_run_at` setting).
- The web service exposes the API used by the Netlify UI.

## Schedule

- Default: daily at 08:00 UTC (change `schedule` in `render.yaml`).
- The pipeline is idempotent (see below), so extra runs are safe.
- Manual run: `POST /api/run` with `{"trigger": "manual"}` (from UI or curl).

## Idempotency (no duplicate applies)

1. **Run identity**: each run gets a `run_id`; the LangGraph thread_id = `run_id`, so a re-run resumes/reuses the same run instead of duplicating work.
2. **Job dedupe**: a job is skipped if an `applications` row exists for the same job (status `already_applied` or `applied`) with the same active resume. Skipped jobs get status `already_applied` (or `skipped` if below threshold/cap).
3. **Contact/message dedupe**: outreach messages are deduped by (contact, channel, message hash) — same message is not sent twice.
4. **Checkpointing**: LangGraph checkpoints (MemorySaver in dev; Postgres/Supabase checkpointer in prod) preserve state across restarts; the scheduled run picks up where it left off.

## Concurrency guard

Before starting a scheduled run, check the last run timestamp (e.g. `settings` key `last_run_at`). If a run started less than N minutes ago, skip the new one (avoid overlapping Playwright browser sessions and Gmail sends).

## Timezone

Render cron uses UTC. Choose a time that suits you; the UI can show run times in your local timezone.
