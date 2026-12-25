# 12 — Deployment guide (own machine)

Version 1 runs on **your own machine**. Cron runs only while that machine is on.
No Render, no Netlify in v1.

## 0. Prerequisites

- Python 3.11+, PostgreSQL (or SQLite fallback for local dev).
- A Gmail account you control (**not** your employer's) with job alerts enabled.
- Google Cloud project with Gmail (SMTP/IMAP app password or API) and Google
  Sheets API + service account.
- Apollo API key (test access first — see Phase 0).
- An LLM API key.

## 1. Install

```bash
python -m venv .venv
. .venv/Scripts/activate        # Windows (PowerShell)
pip install -r backend/requirements.txt
playwright install chromium     # only needed for auto mode (Phase 4)
```

## 2. Configure `.env` (gitignored)

Copy `.env.example` to `.env` and fill in:

```
RUNS_API_KEY=...
DATABASE_URL=postgresql://user:pass@localhost:5432/jobapp
GMAIL_ADDRESS=you@gmail.com
GMAIL_APP_PASSWORD=...
GOOGLE_SHEET_ID=...
GOOGLE_SERVICE_ACCOUNT_JSON=/path/to/service-account.json
APOLLO_API_KEY=...
LLM_API_KEY=...
DRY_RUN=true
LINKEDIN_MODE=assist
```

## 3. Database

```bash
# PostgreSQL: run docs/04-data-model.md SQL, or:
python -m app.migrate            # applies schema (idempotent)
# Local dev without Postgres: SQLite fallback (same tables) is used automatically.
```

## 4. Run the server

```bash
PYTHONPATH=backend uvicorn app.main:app --host 0.0.0.0 --port 8000
```

## 5. Cron

```
0 */2 * * * /path/to/trigger_run.sh
```

`trigger_run.sh` calls `POST /runs` with the API key (see
[07-scheduling.md](07-scheduling.md)).

## 6. Verify

```bash
curl http://localhost:8000/health
curl -X POST http://localhost:8000/runs -H "X-API-Key: $RUNS_API_KEY"
curl http://localhost:8000/runs/<run_id> -H "X-API-Key: $RUNS_API_KEY"
```

Check the Sheet tabs (Jobs/Outreach/Leads/Runs) and the `runs` table. With
`DRY_RUN=true` (default) nothing is sent or submitted — the run logs what it
would have done.

## Phase 0 checks (before building on external services)

Run `python -m app.phase0_check` (or `scripts/phase0_check.py`). It verifies:
Apollo key on Company Search, People Search and one enrichment; a test email to
yourself; one Sheet write; LinkedIn job alerts arriving in Gmail. **Report
failures instead of working around them.**
