# 12 — Deployment Guide

Deploy in this order: Supabase → backend (Render) → frontend (Netlify) → Gmail/LLM secrets → LinkedIn session.

## 0. Prerequisites

- GitHub repo (this repo).
- Accounts: Render, Netlify, Supabase, Google Cloud, LLM provider (OpenAI / Google Gemini / Anthropic).

## 1. Supabase

1. Create a project at supabase.com.
2. Run the SQL in [04-data-model.md](04-data-model.md) (Supabase SQL editor). (For local development without Supabase, use the SQLite fallback in `backend/app/db.py` — see [04-data-model.md](04-data-model.md).)
3. Note `SUPABASE_URL`, `SUPABASE_ANON_KEY`, `SUPABASE_SERVICE_ROLE_KEY`.

## 2. Backend layout (proposed)

```
backend/
  requirements.txt
  render.yaml              # web + cron services (see 07-scheduling.md)
  app/
    main.py                # FastAPI app (REST API)
    scheduler.py           # cron entry: python -m app.scheduler
    graph.py               # LangGraph workflow (see 05-agent-workflow.md)
    db.py                  # SQLite/local DB (Supabase later)
    state.py               # shared LangGraph state
    tools.py               # tool stubs (Playwright/Gmail/LLM not configured yet)
    nodes/                 # LangGraph nodes (ingest, discover_jobs, reason, apply_jobs, outreach, persist)
  scripts/
    linkedin_login.py      # one-time LinkedIn login + storage state
```

`requirements.txt` (versions from [03-tech-stack.md](03-tech-stack.md)):

```text
fastapi
uvicorn
langgraph>=1.3
langchain>=1.7
langchain-core>=1.9
langchain-openai>=1.8
deepagents>=0.7
playwright
google-api-python
psycopg[binary]
pydantic
python-multipart
```

## 3. Deploy backend on Render (Blueprint)

Push the backend folder to GitHub. In Render: **New → Blueprint**, select the repo. The included `render.yaml` creates:
- web service `linkedin-api` (uvicorn) — serves the API.
- cron service `linkedin-cron` (schedule `0 8 * * *`) — runs `python -m app.scheduler`.

Set env vars (see [11-security-privacy.md](11-security-privacy.md)): `SUPABASE_URL`, `SUPABASE_ANON_KEY`, `SUPABASE_SERVICE_ROLE_KEY`, LLM key, Gmail credentials, `LINKEDIN_STORAGE_STATE`.

## 4. Frontend on Netlify

1. In Netlify: **Add new site → Import from Git** → select repo.
2. Build command: `npm run build` (in `frontend/`).
3. Publish directory: `frontend/dist`.
4. Env var: `VITE_API_URL` = Render web service URL (e.g. `https://linkedin-api.onrender.com`). UI pages: Dashboard, Resume, Jobs, Applications, Cold Email (outreach), Activity Log (see [08-frontend-ui.md](08-frontend-ui.md)).

## 5. Gmail / Google Cloud

1. Create a project, enable **Gmail API** and **Google OAuth consent**.
2. Download `credentials.json`; set `GOOGLE_APPLICATION_CREDENTIALS` to its path in Render env, or load it in code.
3. OAuth scopes (see [11-security-privacy.md](11-security-privacy.md)): `gmail.send`, `gmail.readonly`, `userinfo.email`, `openid`.

## 6. LLM

Set one of `OPENAI_API_KEY`, `GEMINI_API_KEY`, `ANTHROPIC_API_KEY` in Render env.

## 7. LinkedIn session (storage state)

1. Run `python scripts/linkedin_login.py` once (headed browser, manual login).
2. Store the file `storage/linkedin.json` (gitignored) or upload it to the Supabase `browser_state` bucket; set `LINKEDIN_STORAGE_STATE` accordingly.

## 8. Verify

```bash
# health
curl https://<render>/api/health

# manual run (from the UI "Run now" or curl)
curl -X POST https://<render>/api/run \
  -H "apikey: $SUPABASE_ANON_KEY" -H "Authorization: Bearer $SUPABASE_ANON_KEY" \
  -H "Content-Type: application/json" -d '{"trigger": "manual"}'
```

Then check Supabase tables (jobs, applications, outreach_contacts, outreach_messages, activity_logs) and the Netlify UI pages.
