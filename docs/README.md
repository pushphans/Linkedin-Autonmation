# Documentation — Job Application Automation

This documentation implements the [PRD](../PRD%20Job%20Application%20Automation.md):
one endpoint hit every 2 hours finds relevant roles, prepares applications and
outreach, and logs every action. Success means replies and interviews, not send
volume.

Read in this order:

| # | Doc | Contents |
|---|-----|----------|
| 1 | [01-vision.md](01-vision.md) | Goals, scope, limits, kill switch |
| 2 | [02-architecture.md](02-architecture.md) | Cron → `/runs` → FastAPI + LangGraph → Workflows A/B → policy gate → actions + records |
| 3 | [03-tech-stack.md](03-tech-stack.md) | Python, FastAPI, LangGraph, PostgreSQL, Gmail, Google Sheets, Playwright (auto only) |
| 4 | [04-data-model.md](04-data-model.md) | PostgreSQL tables + unique keys; Sheet mirror |
| 5 | [05-agent-workflow.md](05-agent-workflow.md) | Workflow A (LinkedIn), Workflow B (startups), match + draft, policy gate |
| 6 | [06-api-design.md](06-api-design.md) | `POST /runs`, `GET /runs/{id}`, `POST /leads/import`, `POST /kill`, `GET /health` |
| 7 | [07-scheduling.md](07-scheduling.md) | Crontab every 2h, `trigger_run.sh`, advisory lock |
| 8 | [08-sheet-mirror.md](08-sheet-mirror.md) | Google Sheet tabs (Jobs/Outreach/Leads/Runs); no web UI in v1 |
| 9 | [09-linkedin-workflow.md](09-linkedin-workflow.md) | Job-alert email parsing, apply queue, optional auto mode |
| 10 | [10-outreach-workflow.md](10-outreach-workflow.md) | Apollo discovery, approval, follow-ups, suppression |
| 11 | [11-security-privacy.md](11-security-privacy.md) | Never-do list, secrets, no CAPTCHA bypass, no invented facts |
| 12 | [12-deployment-guide.md](12-deployment-guide.md) | Own-machine deploy, env vars, cron |
| 13 | [13-build-plan.md](13-build-plan.md) | Phase 0–4 + acceptance criteria |

## Status

- [AUDIT.md](../AUDIT.md) marks every module keep/refactor/rewrite/delete.
- Destructive changes (deleting `render.yaml`, `scheduler.py`, `exports.py`,
  `frontend/`) await approval per the PRD's instruction 3.
