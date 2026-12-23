# 02 — Architecture

## Component overview

| Component | Host / Repo | Role |
|---|---|---|
| Netlify | Netlify | Static frontend (UI): Dashboard, Resume, Jobs, Applications, Cold Email (outreach), Activity Log. |
| Render (FastAPI) | Render | Backend API (uvicorn) + scheduled run (cron). LangGraph orchestrator lives here. |
| Supabase | Supabase | PostgreSQL database + storage. Persists resumes, jobs, applications, contacts, messages, logs, settings. |
| Playwright (Python) | Render container | Browser automation: LinkedIn login/session, job search, apply buttons, LinkedIn DMs. |
| LangChain / LangGraph / Deep Agents | Python packages | Orchestration (LangGraph) and reasoning (Deep Agents node: resume↔job matching, outreach message drafting). |
| Gmail API | Google Cloud | Cold email sending (from your Gmail) and searching your mailbox for recruiter emails. |
| LLM provider | env var | Model for the Deep Agents node (OpenAI / Google Gemini / Anthropic). |

## High-level diagram

```
+---------------------------+     HTTP      +---------------------------+
| Netlify UI (static site) | <------------> | Render FastAPI backend    |
| - Dashboard               |   JSON/JSON    | - REST API                |
| - Resume upload           |                | - LangGraph workflow      |
| - Jobs / Applications     |                | - Tools (Playwright,      |
| - Cold Email / Activity   |                |   Gmail API, Supabase)    |
+---------------------------+                +------------+--------------+
                                                        |
                                     SQL (Postgres)    v
                                             +---------------------------+
                                             | Supabase                  |
                                             | - resumes                |
                                             | - jobs                   |
                                             | - applications           |
                                             | - outreach_contacts      |
                                             | - outreach_messages      |
                                             | - activity_logs          |
                                             | - settings               |
                                             +------------+--------------+
                                                        |
                                     Playwright (browser) + Gmail API
                                                        v
                                             LinkedIn (login via saved session)
                                             Gmail (send/search email)
```

## Request flow (scheduled run)

```
Render cron (daily, e.g. 08:00 UTC)
  -> POST /api/run { "trigger": "schedule" }
  -> FastAPI starts LangGraph run (thread_id = run_id)
     -> ingest      : load settings + active resume from Supabase
     -> discover_jobs : search_jobs tool (Playwright LinkedIn search)
     -> reason      : Deep Agents node matches jobs vs resume, picks top jobs,
                      finds recruiter contacts, drafts outreach messages
     -> apply_jobs  : for selected jobs, apply_job_on_linkedin tool (Playwright)
     -> outreach    : for contacts, find email/profile (Gmail search / LinkedIn
                      search), send email via Gmail API or DM via LinkedIn
     -> persist     : upsert jobs, applications, contacts, messages, activity logs
  -> run recorded in Supabase; results visible in Netlify UI
```

Manual trigger: same endpoint with `{"trigger": "manual"}`, or a button in the UI.

## Key design decisions

- **LangGraph** owns sequencing (ingest → search → reason → apply/outreach → persist).
- **Deep Agents** (`create_deep_agent`) is used for the autonomous reasoning step (`reason`): it can call tools (search jobs, read resume, search Gmail, search LinkedIn) and decides matches/outreach drafts.
- **Deterministic tool nodes** (`apply_jobs`, `outreach`, `persist`) execute actions; they never rely on LLM instruction-following for consequential operations.
- **Idempotency** is enforced by run_id/thread_id checkpointing + dedupe keys (job URL + resume hash; contact + channel + message hash).

See [05-agent-workflow.md](05-agent-workflow.md) for the graph definition, [04-data-model.md](04-data-model.md) for persistence, [07-scheduling.md](07-scheduling.md) for scheduling.
