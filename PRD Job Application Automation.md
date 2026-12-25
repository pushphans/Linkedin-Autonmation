# PRD: Job Application Automation

Dec 25, 2026 · @Pushp

## Instructions for the coding agent

Turn the existing project into the job-search pipeline described here. You may rewrite or delete code that conflicts with this PRD.

1. Read the whole codebase first. Write `AUDIT.md` marking each module keep, refactor, rewrite or delete, with one line of reason.
2. Commit the current state, then work on a new branch.
3. Show the audit and wait for approval before deleting anything. After approval, proceed without asking for each change.
4. Run the Phase 0 checks before building on any external service. Report failures instead of working around them.
5. Build one phase at a time. Each phase ends with passing tests and a dry run.

Never do these:

- Scrape Wellfound.
- Bypass CAPTCHAs or verification, or add stealth or fingerprint spoofing.
- Invent facts about the candidate, such as experience, salary or notice period.
- Send or submit anything while `DRY_RUN=true`.
- Commit secrets, session files or the resume to git.

## Feasibility

Both workflows can be built, but two parts should not run hands-off: LinkedIn actions and Wellfound data collection.

| Step | Verdict | How this PRD does it |
| --- | --- | --- |
| Read resume, score jobs | Yes | LLM builds a structured profile and scores each job |
| Find LinkedIn jobs | Yes | Parse LinkedIn job-alert emails; no bot needed |
| Auto Easy Apply | Technically possible, against LinkedIn rules | Opt-in, capped, off by default |
| Auto-message HR on LinkedIn | Not recommended | Draft only; you send it |
| Scrape Wellfound | Against Wellfound terms | Apollo funding filters, or paste domains by hand |
| Find funded 11–50 person companies | Yes, if your Apollo plan allows | Apollo Company Search filters |
| Get every contact from Apollo | No | Pick one or two people; coverage is not complete |
| Cron every 2 hours, log to Sheet | Yes | One POST endpoint |

- **LinkedIn** [does not permit bots or automation extensions](https://www.linkedin.com/help/linkedin/answer/a1341387). Accounts risk restriction or shutdown.
- **Wellfound** [terms](https://wellfound.com/terms) bar copying content through automated harvesting or scraping.
- **Apollo** [People Search](https://docs.apollo.io/reference/people-api-search) returns no emails. [Enrichment](https://docs.apollo.io/docs/api-pricing) costs 1 credit per email, and mobile numbers cost 8 more.
- **Apollo free plan** access is uncertain. The docs require a work-email account, and [one third-party test](https://www.onegtmlab.dev/tool-directory/sourcing/apollo-io) got a 403 on People Search. Test before building.
- **Do not sign up with your employer’s email.** Use an address you control, since this is your personal job hunt.
- **Seed is a funding stage, not a headcount.** Filter on funding date and on 11–50 employees separately.

## Goals, scope and limits

One endpoint, hit every 2 hours, finds relevant roles, prepares applications and outreach, and logs every action. Success means replies and interviews, not send volume.

Out of scope for version 1: a web UI, multiple users, phone numbers, and any site other than those named here.

These limits are proposed defaults, not safe limits published by any platform.

| Setting | Default |
| --- | --- |
| `DRY_RUN` | `true` |
| `LINKEDIN_MODE` | `assist` |
| Minimum match score to act | 70 of 100 |
| Auto Easy Apply per day (`auto` mode only) | 5 |
| Automated LinkedIn messages | 0 |
| Outreach emails per day | 10 |
| People emailed per company in 30 days | 1 |
| Follow-ups per contact | 1, after 5 days, only without a reply |
| Apollo enrichment credits per day | 3 |

A kill switch (`POST /kill`) stops all sending and submitting at once.

## Architecture and stack

*Diagram: Every action passes a policy gate before it leaves the system (architecture · cron to Sheet)*

+ Cron, every 2 hours · POST /runs with API key
+ FastAPI + LangGraph run · one run at a time, state in PostgreSQL
+ Workflow A: LinkedIn · job alerts, then apply queue
+ Workflow B: startups · Apollo or pasted domains
+ Match and draft · score against resume, write messages
+ Policy gate (highlighted) · dry run, caps, duplicates, approval
+ Actions · Gmail send, review queue
+ Records · PostgreSQL, mirrored to Sheet
+ Cron, every 2 hours → FastAPI + LangGraph run
+ FastAPI + LangGraph run → Workflow A: LinkedIn
+ FastAPI + LangGraph run → Workflow B: startups
+ Workflow A: LinkedIn → Match and draft
+ Workflow B: startups → Match and draft
+ Match and draft → Policy gate
+ Policy gate → Actions
+ Policy gate → Records

- **Backend:** Python, FastAPI, LangGraph, PostgreSQL.
- **Email:** Gmail SMTP/IMAP with an app password, or the Gmail API.
- **Sheet:** Google Sheets API with a service account.
- **Browser:** Playwright, only for `auto` mode.
- **Where it runs:** your own machine first. Cron runs only while that machine is on.

## Workflow A: LinkedIn

The default `assist` mode finds and prepares everything without touching your LinkedIn account. You click apply.

1. Parse the resume PDF into a profile file: skills, experience, projects, target titles, locations. You review it once.
2. Keep a second file of fixed answers: notice period, work authorization, expected pay and similar.
3. Read LinkedIn job-alert emails from Gmail and extract title, company, location and link.
4. Drop duplicates, apply keyword filters, then score the rest from 0 to 100 with a one-line reason.
5. For scores of 70 or more, add the job to the Sheet with prepared answers and a cover note.
6. For external-apply jobs, keep the link in the queue so you can apply directly.
7. Also for external-apply jobs, find one contact by company domain, then send an email through the Workflow B gate.
8. Draft a LinkedIn note for that person. You send it, because non-connections need an invite note or InMail.

A job-alert email carries little detail, so scores from it are rough. Paste the full description into the Sheet to rescore.

### Optional auto mode (Phase 4)

Using this risks your LinkedIn account, even with caps.

- Run locally in a visible browser with your own saved profile. You log in by hand.
- Submit Easy Apply only, at most 5 a day.
- Answer only from the fixed-answers file. On an unknown question, abandon and mark `needs_review`.
- On any CAPTCHA, verification or warning, stop, switch the kill switch on and do not retry.

## Workflow B: funded startup outreach

Apollo can do the discovery itself, so no Wellfound scraper is needed.

1. **Discover** with [Company Search](https://docs.apollo.io/reference/organization-search): employees `11,50`, latest funding within 180 days, and job titles such as Flutter developer or AI engineer. It costs 1 credit per page of up to 100 companies.
2. **Or import** domains you pick while browsing Wellfound or the YC directory, through the Sheet’s `Leads` tab.
3. **Dedupe** by domain and check the company careers page for a matching role.
4. **Find people** with People Search. At this size, try founder, CTO or engineering head before HR.
5. **Enrich** only the one chosen person. Request email, not phone, and keep verified addresses only.
6. **Draft** under 120 words: one real detail about the company, your most relevant project, resume link, and an easy way to decline.
7. **Approve** the first 20 emails by hand in the Sheet. Automatic sending can be switched on after that.
8. **Track** replies and bounces. Stop follow-ups on any reply and add opt-outs to a suppression list.

If the Apollo API is blocked on your plan, export a CSV from the Apollo website and load it through `POST /leads/import`.

## API, cron, data and Sheet

`POST /runs` returns `202` with a run ID at once and works in the background. A second call during a run returns `409`, using a PostgreSQL advisory lock.

| Endpoint | Purpose |
| --- | --- |
| `POST /runs` | Start a run (API key required) |
| `GET /runs/{id}` | Status, counts, errors |
| `POST /leads/import` | Load a CSV of companies or contacts |
| `POST /kill` | Stop all outgoing actions |
| `GET /health` | Liveness check |

Crontab entry, where the script holds the API call:

```
0 */2 * * * /path/to/trigger_run.sh
```

| Table | Unique key |
| --- | --- |
| `companies` | domain |
| `jobs` | source + external ID |
| `contacts` | email |
| `applications` | job |
| `outreach` | contact + channel + sequence step |
| `runs` | run ID |
| `suppression` | email or domain |

PostgreSQL is the source of truth; the Sheet is a mirror you can act on.

| Sheet tab | Columns |
| --- | --- |
| Jobs | date, company, title, link, score, reason, status, notes |
| Outreach | company, person, role, email, subject, body, approve, sent at, reply |
| Leads | domain, source, added by |
| Runs | run ID, start, found, applied, emailed, errors |

If you use Gmail OAuth, note that an app in Testing status gets [refresh tokens that expire after 7 days](https://developers.google.com/google-ads/api/docs/get-started/common-errors). That would silently break the cron.

## Build plan and acceptance criteria

Phase 0 settles the unknowns before any large change.

1. **Phase 0, checks:** Apollo key on Company Search, People Search and one enrichment; a test email to yourself; one Sheet write; LinkedIn job alerts arriving in Gmail.
2. **Phase 1, core:** audit, schema, resume parser, matcher, Sheet sync, `/runs`.
3. **Phase 2, LinkedIn assist:** alert parsing and the apply queue.
4. **Phase 3, outreach:** Workflow B with approval.
5. **Phase 4, optional:** LinkedIn auto mode, only if you accept the account risk.

Version 1 is done when:

- [ ] A dry run sends and submits nothing, and logs what it would have done.
- [ ] Running twice on the same input creates no duplicate rows or emails.
- [ ] Daily caps hold across all runs, not per run.
- [ ] The kill switch stops the next outgoing action.
- [ ] A failure in one source does not stop the other workflow.
- [ ] Unapproved emails are never sent while approval is on.
