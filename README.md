# Linkedin-Autonmation

Self-hosted LinkedIn auto-apply + cold email automation.

- **UI** hosted on Netlify (Vite + React; pages: Dashboard, Resume, Jobs, Applications, Cold Email/outreach, Activity Log, Settings).
- **Backend** (FastAPI + LangGraph + LangChain + Deep Agents, Playwright for LinkedIn automation) hosted on Render, scheduled via Render cron.
- **Database**: local SQLite file for now (default `backend/data/app.db`, via `backend/app/db.py`); Supabase SQL also documented in [docs/04-data-model.md](docs/04-data-model.md) for later.
- **Gmail API** for cold email (send + search); LinkedIn DMs via Playwright where a profile is found.

## Documentation

Full documentation lives in the [docs](docs/README.md) folder. Agent instructions: [AGENTS.md](AGENTS.md).

| # | Doc | Contents |
|---|-----|----------|
| 1 | [docs/01-vision.md](docs/01-vision.md) | Vision, goals, principles |
| 2 | [docs/02-architecture.md](docs/02-architecture.md) | Architecture & flows |
| 3 | [docs/03-tech-stack.md](docs/03-tech-stack.md) | Tech stack & versions |
| 4 | [docs/04-data-model.md](docs/04-data-model.md) | Supabase schema (SQL) |
| 5 | [docs/05-agent-workflow.md](docs/05-agent-workflow.md) | LangGraph workflow, nodes, tools, Deep Agents |
| 6 | [docs/06-api-design.md](docs/06-api-design.md) | REST API endpoints |
| 7 | [docs/07-scheduling.md](docs/07-scheduling.md) | Render cron, idempotency |
| 8 | [docs/08-frontend-ui.md](docs/08-frontend-ui.md) | Netlify UI pages |
| 9 | [docs/09-linkedin-automation.md](docs/09-linkedin-automation.md) | Playwright: login, job search, apply, DM |
| 10 | [docs/10-cold-email-and-outreach.md](docs/10-cold-email-and-outreach.md) | Recruiter discovery, email via Gmail / DM via LinkedIn |
| 11 | [docs/11-security-privacy.md](docs/11-security-privacy.md) | Secrets, OAuth scopes, LinkedIn ToS risk |
| 12 | [docs/12-deployment-guide.md](docs/12-deployment-guide.md) | Step-by-step deployment |
| 13 | [docs/13-roadmap.md](docs/13-roadmap.md) | Phases 0–4 |
