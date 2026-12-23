# 01 — Vision, Goals & Principles

## Vision

A self-hosted automation ("LinkedIn Autonmation") with three behaviors. All of it is driven from the **Netlify UI** (frontend) and runs on a schedule (Render cron). The backend uses **LangChain / LangGraph / Deep Agents** for reasoning and orchestration, **Playwright** for browser automation on LinkedIn, **Supabase** for persistence, and the **Gmail API** for cold email.

1. **Resume + job apply**
   - You upload your resume from the UI (Netlify frontend).
   - The system searches jobs (LinkedIn), matches them against your resume using an LLM, and applies to LinkedIn via browser automation.
   - Every action is recorded: which jobs were found, matched, and what happened on apply (applied / skipped / failed / already applied).

2. **Cold email + outreach**
   - The system discovers recruiters (from job results, your Gmail, and LinkedIn search).
   - Where a recruiter email or LinkedIn profile is found, it sends a cold email from your Gmail, or a LinkedIn DM — whichever channel is available.
   - Every send is recorded.

3. **Automatic scheduling**
   - A scheduled run (Render cron) executes the pipeline daily (or on a configurable schedule).
   - You can also trigger a run manually from the UI/API.

## Goals

| # | Goal |
|---|------|
| G1 | Resume upload via UI; resume is saved (Supabase) and reusable. |
| G2 | Record everything: found jobs, matches, applies, outreach — saved in Supabase. |
| G3 | Job search + apply on LinkedIn. |
| G4 | Cold email feature: find recruiter profiles/emails, then DM or email via Gmail. |
| G5 | Scheduled execution + manual trigger. |
| G6 | UI hosted on Netlify (static frontend, backend on Render). |

## Non-goals

- No LinkedIn account creation or credential sharing outside the user's own account.
- No auto-acceptance of connection requests or other actions not listed above.
- No marketplace/API-key-based job sources beyond what is documented (LinkedIn via Playwright; optional SerpAPI/Tavily).

## Principles

1. **Idempotent** — a scheduled run must not duplicate applies. Jobs already applied (same job + same resume) are skipped and recorded as `already_applied`.
2. **Record everything** — every job, match, application, contact, and message is persisted (Supabase) with timestamps and status. The UI reads only from the API/Supabase.
3. **Deterministic control, LLM for reasoning** — LangGraph orchestrates the flow (ingest → search → reason → apply/outreach → persist). The LLM (Deep Agents node) decides matches and drafts outreach messages; tool calls (search, apply, send) are executed by deterministic tool code, not by prompt instructions.
4. **Safety limits** — configurable caps: max applies per day, daily keyword/queries, dry-run mode, and a manual "run now" to trigger on demand.
5. **Compliance first** — the system automates a logged-in LinkedIn account via browser automation; respect LinkedIn's Terms of Service and rate limits. See [11-security-privacy.md](11-security-privacy.md).
