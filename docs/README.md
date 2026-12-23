# Documentation — LinkedIn Auto-Apply AI Automation

This folder contains the complete documentation for the project. Read the repo-root [README.md](../README.md) for a project overview.

## Table of contents

| # | File | Contents |
|---|------|----------|
| 1 | [01-vision.md](01-vision.md) | Vision, goals, non-goals, principles |
| 2 | [02-architecture.md](02-architecture.md) | High-level architecture, components, request flow |
| 3 | [03-tech-stack.md](03-tech-stack.md) | Tech stack with versions |
| 4 | [04-data-model.md](04-data-model.md) | Supabase schema (SQL) |
| 5 | [05-agent-workflow.md](05-agent-workflow.md) | LangGraph workflow: nodes, edges, tools, Deep Agents usage |
| 6 | [06-api-design.md](06-api-design.md) | REST API endpoints |
| 7 | [07-scheduling.md](07-scheduling.md) | Render cron config, idempotency, manual trigger |
| 8 | [08-frontend-ui.md](08-frontend-ui.md) | Netlify UI pages and behavior |
| 9 | [09-linkedin-automation.md](09-linkedin-automation.md) | Playwright setup, job search, apply, DM |
| 10 | [10-cold-email-and-outreach.md](10-cold-email-and-outreach.md) | Recruiter discovery, email via Gmail / DM via LinkedIn |
| 11 | [11-security-privacy.md](11-security-privacy.md) | Env/secrets, OAuth scopes, LinkedIn ToS risk |
| 12 | [12-deployment-guide.md](12-deployment-guide.md) | Step-by-step deployment (Supabase, Render, Netlify, Gmail, LLM) |
| 13 | [13-roadmap.md](13-roadmap.md) | Phases 0–4 |

## How to read

- Each numbered file is self-contained; cross-links point to related files.
- Code samples describe the planned implementation. The proposed backend layout is in [12-deployment-guide.md](12-deployment-guide.md).
- The product behavior (what gets applied, what gets emailed) is specified in [01-vision.md](01-vision.md) and [10-cold-email-and-outreach.md](10-cold-email-and-outreach.md).
