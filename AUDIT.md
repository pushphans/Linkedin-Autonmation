# AUDIT — Job Application Automation PRD

Read of the whole codebase on 2026-12-25, marked against the PRD
("Job Application Automation"). Verdict per module: **keep**, **refactor**,
**rewrite**, or **delete**, with a one-line reason.

Legend: the PRD's v1 drops the web UI, moves state to PostgreSQL, replaces the
single `/api/run` with `POST /runs` (202 + advisory lock), adds a policy gate,
kill switch, caps, and Sheet mirror. Modules are judged against that target.

## Root

| File | Verdict | Reason |
|---|---|---|
| `README.md` | refactor | Points at the old UI/Render/SQLite story; rewrite around PRD endpoints, Postgres, own-machine cron. |
| `AGENTS.md` | refactor | Commands/layout describe the old tree; update to new schema, `/runs`, policy gate, Phase plan. |
| `render.yaml` | delete | PRD v1 runs on your own machine with a crontab `POST /runs`, not a Render web+cron blueprint. |
| `pytest.ini` | keep | `pythonpath=backend`, `testpaths=backend/tests` still valid. |
| `.gitignore` | refactor | Add `storage/`, `*.session`, resume/profile/fixed-answer files, `.env` so no secrets/session/resume get committed. |
| `skills-lock.json`, `.agents/` | keep | Skill tooling, unrelated to the PRD. |
| `PRD Job Application Automation.md` | keep | The spec driving this work. |

## backend/app

| Module | Verdict | Reason |
|---|---|---|
| `__init__.py` | keep | Package marker. |
| `main.py` | rewrite | PRD API is `POST /runs` (202+409 advisory lock), `GET /runs/{id}`, `POST /leads/import`, `POST /kill`, `GET /health`; the old `/api/*` surface and inline graph run do not match. |
| `db.py` | rewrite | PRD source of truth is PostgreSQL with tables `companies/jobs/contacts/applications/outreach/runs/suppression`; current SQLite schema (resumes/jobs/applications/outreach_*/activity_logs/settings) must be replaced, SQLite kept only as a local fallback. |
| `graph.py` | rewrite | New graph: Workflow A (LinkedIn alerts→apply queue), Workflow B (startups→Apollo/pasted), match+draft, policy gate, actions, records; the old single ingest→persist chain does not fit. |
| `state.py` | rewrite | PipelineState must carry runs/companies/contacts/outreach/policy-decision shape, not the old jobs/selected_jobs/messages shape. |
| `scheduler.py` | delete | PRD scheduling is an external crontab hitting `POST /runs` every 2h; the in-process 60-min guard is replaced by the PostgreSQL advisory lock. |
| `nodes/ingest.py` | rewrite | Becomes resume-profile + fixed-answers loading (parse PDF → profile file), not "load active resume from SQLite". |
| `nodes/discover_jobs.py` | rewrite | Split into Workflow A (parse LinkedIn job-alert emails from Gmail) and Workflow B (Apollo Company Search / pasted domains); the single `search_jobs` stub is gone. |
| `nodes/reason.py` | rewrite | PRD scoring is LLM 0–100 against the parsed resume profile with a one-line reason, threshold 70; not keyword-overlap matching. |
| `nodes/apply_jobs.py` | rewrite | Easy Apply is opt-in `auto` mode only (off by default, cap 5/day); assist mode only queues. Current "call tool if easy_apply" logic inverts the default. |
| `nodes/outreach.py` | rewrite | Workflow B outreach with approval gate, per-company 30-day dedupe, follow-up rules, suppression list; current "email HR contact" is too thin. |
| `nodes/persist.py` | rewrite | Persist to PostgreSQL + mirror to Google Sheet (Jobs/Outreach/Leads/Runs tabs), not SQLite rows + CSV. |
| `applyflow.py` | refactor | `verify_resume`, `is_easy_apply`, `find_hr_contact`, `draft_cold_email` are reusable; `job_matches_resume`/`select_jobs_for_resume` keyword matching is replaced by LLM scoring. |
| `applications.py` | refactor | `should_skip_application` concept stays, but the unique key becomes `source + external ID` and `job` per the PRD table. |
| `jobs.py` | refactor | `dedupe_jobs` stays; extend to dedupe by `source + external ID` and by company domain for leads. |
| `resumes.py` | refactor | Keep record helpers; add a resume **parser** that writes a structured profile file (skills, experience, projects, target titles, locations) and a separate fixed-answers file. |
| `config.py` | rewrite | PRD config is `DRY_RUN` (default true), `LINKEDIN_MODE=assist`, min score 70, caps (5 auto-apply/day, 10 emails/day, 1/company/30d, 1 follow-up, 3 enrichment credits/day); old `max_applies_per_day/dry_run/keywords` is insufficient. |
| `tools.py` | rewrite | Real integrations: Gmail SMTP/IMAP (app password) or Gmail API, Google Sheets service account, Apollo Company/People/Enrichment, Playwright only for `auto` mode. Stubs stay but signatures change. |
| `exports.py` | delete | CSV export is replaced by the Google Sheets mirror (Jobs/Outreach/Leads/Runs tabs). |

## backend/tests

| Test | Verdict | Reason |
|---|---|---|
| `test_main.py` | rewrite | Health/run-status assertions move to `/health`, `/runs`, `/runs/{id}`. |
| `test_api_*.py` (config, cors, outreach, reads, resumes, resume_upload, run, runs) | rewrite/delete | Old `/api/*` surface is replaced; CORS test may survive if UI stays, but v1 drops the UI. |
| `test_db.py` | rewrite | New Postgres/SQLite schema (companies/jobs/contacts/applications/outreach/runs/suppression). |
| `test_graph.py` | rewrite | New Workflow A/B + policy-gate graph. |
| `test_scheduler.py` | delete | Scheduler module is deleted; concurrency is the advisory lock. |
| `test_applyflow.py` | refactor | Keep resume-verify/easy-apply/contact/email tests; drop keyword-matching tests (LLM scoring replaces them). |
| `test_applications.py`, `test_jobs.py`, `test_resumes.py`, `test_config.py`, `test_tools.py` | refactor | Align with new keys, config, parser, and tool signatures. |

## frontend

| Path | Verdict | Reason |
|---|---|---|
| `frontend/` (all pages, api.ts, tests) | delete | PRD: "Out of scope for version 1: a web UI." The Sheet is the act-on mirror; no React app in v1. |

## docs

| Doc | Verdict | Reason |
|---|---|---|
| `docs/01-vision.md` … `docs/13-roadmap.md`, `docs/README.md` | rewrite | Old spec describes UI/Render/Supabase/LinkedIn-bot story; replace with PRD architecture (Postgres, `/runs`, policy gate, Workflows A/B, Sheet mirror, caps, kill switch, Phase 0–4). |

## Summary counts

- keep: 5 (`__init__.py`, `pytest.ini`, `skills-lock.json`, `.agents/`, PRD file)
- refactor: 9 (`README.md`, `AGENTS.md`, `applyflow.py`, `applications.py`, `jobs.py`, `resumes.py`, `.gitignore`, + tests refactor set)
- rewrite: 16 (`main.py`, `db.py`, `graph.py`, `state.py`, `config.py`, `tools.py`, all `nodes/*`, all docs, test rewrites)
- delete: 4 (`render.yaml`, `scheduler.py`, `exports.py`, `frontend/`, `test_scheduler.py`)

## Deletion gate

Per PRD instruction 3, nothing above is deleted until you approve. The
destructive set is: `render.yaml`, `backend/app/scheduler.py`,
`backend/app/exports.py`, `backend/tests/test_scheduler.py`, and the whole
`frontend/` directory. Awaiting approval before removing those.
