# 05 — Agent workflow

One LangGraph run per cron tick. Workflows A and B run independently so a failure
in one does not stop the other. Every outgoing action passes the policy gate.

```
START → ingest_profile → [ workflow_a | workflow_b ] → match_and_draft → policy_gate → actions → records → END
```

## Ingest: resume profile + fixed answers

1. Parse the resume PDF into a **profile file**: skills, experience, projects,
   target titles, locations. You review it once.
2. Keep a **second file of fixed answers**: notice period, work authorization,
   expected pay and similar. These are the only values the system may state.

The LLM must never invent facts about the candidate (experience, salary, notice
period). Unknown Easy Apply questions → abandon and mark `needs_review`.

## Workflow A — LinkedIn (assist by default)

`LINKEDIN_MODE=assist` finds and prepares everything **without touching your
LinkedIn account**. You click apply.

1. Read LinkedIn job-alert emails from Gmail and extract title, company,
   location and link.
2. Drop duplicates (`source + external ID`), apply keyword filters, then score
   the rest 0–100 with a one-line reason.
3. For scores ≥ 70, add the job to the Sheet with prepared answers and a cover
   note.
4. For external-apply jobs, keep the link in the queue so you can apply directly.
5. Also for external-apply jobs, find one contact by company domain, then send an
   email through the Workflow B gate.
6. Draft a LinkedIn note for that person. **You send it**, because
   non-connections need an invite note or InMail.

> A job-alert email carries little detail, so scores from it are rough. Paste the
> full description into the Sheet to rescore.

### Optional auto mode (Phase 4) — opt-in, capped, off by default

Using this risks your LinkedIn account, even with caps.

- Run locally in a visible browser with your own saved profile. You log in by
  hand.
- Submit **Easy Apply only**, at most **5 a day**.
- Answer **only** from the fixed-answers file. On an unknown question, abandon
  and mark `needs_review`.
- On any CAPTCHA, verification or warning, **stop, switch the kill switch on and
  do not retry**. No stealth, no fingerprint spoofing, no CAPTCHA bypass.

## Workflow B — funded startup outreach

Apollo can do the discovery itself, so **no Wellfound scraper** is used.

1. **Discover** with Apollo Company Search: employees `11,50`, latest funding
   within 180 days, and job titles such as Flutter developer or AI engineer.
   Costs 1 credit per page of up to 100 companies.
2. **Or import** domains you pick while browsing Wellfound or the YC directory,
   through the Sheet's `Leads` tab → `POST /leads/import`.
3. **Dedupe** by domain and check the company careers page for a matching role.
4. **Find people** with People Search. At this size, try founder, CTO or
   engineering head before HR.
5. **Enrich** only the one chosen person. Request email, not phone, and keep
   verified addresses only. (Enrichment costs 1 credit/email; cap 3/day.)
6. **Draft** under 120 words: one real detail about the company, your most
   relevant project, resume link, and an easy way to decline.
7. **Approve** the first 20 emails by hand in the Sheet. Automatic sending can be
   switched on after that.
8. **Track** replies and bounces. Stop follow-ups on any reply and add opt-outs
   to a suppression list.

> Seed is a funding stage, not a headcount. Filter on funding date and on 11–50
> employees separately. If the Apollo API is blocked on your plan, export a CSV
> from the Apollo website and load it through `POST /leads/import`.

## Match and draft

- LLM builds the structured profile once, then scores each job 0–100 against it
  with a one-line reason. Threshold to act: **70**.
- Writes a cover note (LinkedIn) and an outreach draft (Workflow B), using only
  the fixed-answers file for personal facts.

## Policy gate

Every outgoing action passes here. The gate refuses the action when any of these
hold:

| Check | Rule |
|---|---|
| Kill switch | `POST /kill` set → refuse all sending/submission |
| Dry run | `DRY_RUN=true` (default) → log what would happen, send/submit nothing |
| Score | job score < 70 → skip |
| Duplicate | already applied / already contacted / suppressed → skip |
| Caps | auto Easy Apply ≤ 5/day; outreach emails ≤ 10/day; people/company ≤ 1/30d; follow-ups ≤ 1/contact; enrichment ≤ 3/day |
| Approval | outreach email not approved in Sheet (while approval on) → hold in review queue |

Caps hold **across all runs**, not per run (counted from PostgreSQL).
