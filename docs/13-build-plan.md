# 13 — Build plan & acceptance criteria

Build one phase at a time. Each phase ends with passing tests and a dry run.

## Phase 0 — checks

Settle the unknowns before any large change.

1. Apollo key on **Company Search**, **People Search** and **one enrichment**.
2. A **test email to yourself**.
3. One **Sheet write**.
4. **LinkedIn job alerts arriving in Gmail.**

Report failures instead of working around them. (Free-plan Apollo access is
uncertain — the docs require a work-email account and one third-party test got a
403 on People Search. Test before building.)

## Phase 1 — core

- Audit ([AUDIT.md](../AUDIT.md)), schema (PostgreSQL + SQLite fallback),
  resume parser (profile file + fixed-answers file), matcher (LLM scoring 0–100),
  Sheet sync, `POST /runs` (202 + advisory lock), `GET /runs/{id}`,
  `POST /kill`, `GET /health`, `POST /leads/import`.
- Policy gate: dry run, caps, duplicates, approval, kill switch.

## Phase 2 — LinkedIn assist

- Job-alert email parsing (Gmail IMAP) and the apply queue.
- Assist mode: prepare everything, you click apply. No account contact.

## Phase 3 — outreach

- Workflow B with approval: Apollo discovery (or pasted domains), People Search,
  enrichment (email only), draft < 120 words, approve-first-20, track replies and
  bounces, suppression list, follow-up rules.

## Phase 4 — optional: LinkedIn auto mode

- Only if you accept the account risk. Opt-in, capped (5 Easy Apply/day),
  Easy Apply only, answer only from fixed-answers file, unknown → `needs_review`,
  CAPTCHA/verification/warning → stop + kill switch + no retry. Local visible
  browser, hand login.

## Version 1 acceptance criteria

- [ ] A dry run sends and submits nothing, and logs what it would have done.
- [ ] Running twice on the same input creates no duplicate rows or emails.
- [ ] Daily caps hold across all runs, not per run.
- [ ] The kill switch stops the next outgoing action.
- [ ] A failure in one source does not stop the other workflow.
- [ ] Unapproved emails are never sent while approval is on.
