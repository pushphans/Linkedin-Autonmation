# 01 — Vision, goals, scope and limits

## Goal

One endpoint, hit every 2 hours, finds relevant roles, prepares applications and
outreach, and logs every action. **Success means replies and interviews, not send
volume.**

## Scope

- **In scope (v1):** LinkedIn job-alert parsing → apply queue; startup outreach
  via Apollo or pasted domains; LLM resume scoring; policy gate; Gmail send;
  PostgreSQL records mirrored to a Google Sheet; cron every 2h.
- **Out of scope for v1:** a web UI, multiple users, phone numbers, and any site
  other than LinkedIn, Gmail, Google Sheets and Apollo.

## Feasibility verdicts

| Step | Verdict | How this PRD does it |
|---|---|---|
| Read resume, score jobs | Yes | LLM builds a structured profile and scores each job |
| Find LinkedIn jobs | Yes | Parse LinkedIn job-alert emails; no bot needed |
| Auto Easy Apply | Technically possible, against LinkedIn rules | Opt-in, capped, off by default |
| Auto-message HR on LinkedIn | Not recommended | Draft only; you send it |
| Scrape Wellfound | Against Wellfound terms | Apollo funding filters, or paste domains by hand |
| Find funded 11–50 person companies | Yes, if your Apollo plan allows | Apollo Company Search filters |
| Get every contact from Apollo | No | Pick one or two people; coverage is not complete |
| Cron every 2 hours, log to Sheet | Yes | One POST endpoint |

## Limits (proposed defaults, not platform-published safe limits)

| Setting | Default |
|---|---|
| `DRY_RUN` | `true` |
| `LINKEDIN_MODE` | `assist` |
| Minimum match score to act | 70 of 100 |
| Auto Easy Apply per day (`auto` mode only) | 5 |
| Automated LinkedIn messages | 0 |
| Outreach emails per day | 10 |
| People emailed per company in 30 days | 1 |
| Follow-ups per contact | 1, after 5 days, only without a reply |
| Apollo enrichment credits per day | 3 |

## Kill switch

`POST /kill` stops all sending and submitting at once. While the kill switch is
on, no outgoing action leaves the system, regardless of mode or caps.

## Two parts that must not run hands-off

- **LinkedIn actions** — bots/automation risk account restriction or shutdown.
  Assist mode (default) never touches the account; auto mode is opt-in and capped.
- **Wellfound data collection** — scraping is against Wellfound terms. Use Apollo
  funding filters or paste domains by hand.
