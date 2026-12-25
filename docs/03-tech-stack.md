# 03 — Tech stack

| Concern | Choice | Notes |
|---|---|---|
| Language | Python | 3.11+ |
| Web framework | FastAPI | `POST /runs`, `GET /runs/{id}`, `POST /leads/import`, `POST /kill`, `GET /health` |
| Workflow | LangGraph | One run at a time; Workflows A/B branches; policy gate |
| Database | PostgreSQL | Source of truth; advisory lock for single-run; SQLite fallback for local dev only |
| Email | Gmail SMTP/IMAP (app password) or Gmail API | Read job alerts; send outreach |
| Sheet | Google Sheets API (service account) | Mirror of Jobs/Outreach/Leads/Runs |
| Browser | Playwright | **Only** for `auto` mode (opt-in, capped) |
| Scoring | LLM | Builds resume profile, scores jobs 0–100, drafts messages |
| Startup discovery | Apollo API | Company Search, People Search, Enrichment (email only) |
| Scheduling | Crontab | `0 */2 * * * /path/to/trigger_run.sh` |

## Run location

Your own machine first. Cron runs only while that machine is on. The previous
Render/Netlify deployment target is out of scope for v1.

## Secrets

All credentials live in environment variables / `.env` (gitignored). Never commit
secrets, session files, or the resume to git (see [11-security-privacy.md](11-security-privacy.md)).
