# 13 — Roadmap

## Phase 0 — Scaffold (Week 1)

- Create `docs/` (this documentation), root `README.md`.
- Supabase project + schema ([04-data-model.md](04-data-model.md)).
- Backend skeleton: FastAPI + LangGraph workflow skeleton ([05-agent-workflow.md](05-agent-workflow.md)).
- Netlify static UI shell ([08-frontend-ui.md](08-frontend-ui.md)).
- Deploy: Render (web), Render cron (schedule), Netlify.
- Secrets: Supabase keys, LLM key, Gmail creds, LinkedIn storage state path.

## Phase 1 — Resume + manual search (Week 2)

- Resume upload via UI; resume saved (Supabase).
- Job search (tool `search_jobs`) via Playwright LinkedIn search; jobs listed in UI.
- Matching display (LLM scores vs resume) — no auto-apply yet.
- Manual run via API/UI.

## Phase 2 — Auto-apply on LinkedIn (Week 3)

- Apply flow (tool `apply_job_on_linkedin`) via Playwright; status recording (`applied` / `skipped` / `failed` / `already_applied`).
- Scheduled daily run (Render cron) + idempotency (already_applied) ([07-scheduling.md](07-scheduling.md)).
- Applications table in UI.

## Phase 3 — Cold email & outreach (Week 4)

- Contact discovery: from job results, Gmail search (`search_gmail`), LinkedIn search.
- Sending: email via Gmail API (`send_email_via_gmail`) or DM via LinkedIn (`send_linkedin_dm`).
- Drafting via Deep Agents node; messages recorded in `outreach_messages`.
- Cold Email page in UI.

## Phase 4 — Polish (Week 5+)

- Retries, timeouts, better error messages; run history per run_id.
- Monitoring: activity log, run status API.
- Cost controls: caps, dry_run mode, keyword filters.
- Optional: SerpAPI/Tavily web search for job discovery; alternative checkpointer (Postgres).
