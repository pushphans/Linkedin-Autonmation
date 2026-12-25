# 02 — Architecture

Every action passes a **policy gate** before it leaves the system.

```
Cron (every 2h) ──POST /runs──▶ FastAPI + LangGraph run (one at a time, advisory lock)
                                      │
                 ┌────────────────────┴────────────────────┐
                 ▼                                          ▼
        Workflow A: LinkedIn                     Workflow B: startups
        (job-alert emails → apply queue)         (Apollo or pasted domains)
                 │                                          │
                 └────────────────────┬─────────────────────┘
                                      ▼
                              Match and draft
                       (score against resume, write messages)
                                      │
                                      ▼
                              Policy gate
              (dry run, caps, duplicates, approval, kill switch)
                       │                      │
                       ▼                      ▼
                   Actions                 Records
              (Gmail send, review      (PostgreSQL, mirrored
               queue, LinkedIn assist)   to Google Sheet)
```

## Components

- **Cron:** every 2 hours, `POST /runs` with an API key (`trigger_run.sh`).
- **FastAPI + LangGraph:** one run at a time; state in PostgreSQL; a second
  `POST /runs` during a run returns `409` (PostgreSQL advisory lock).
- **Workflow A (LinkedIn):** parse job-alert emails from Gmail → extract
  title/company/location/link → dedupe → keyword filter → LLM score 0–100 →
  apply queue (assist) or Easy Apply (auto, opt-in).
- **Workflow B (startups):** Apollo Company Search (or pasted domains) → dedupe
  by domain → careers-page check → People Search → enrich one person → draft.
- **Match and draft:** LLM builds a structured resume profile, scores each job,
  writes cover notes / outreach drafts.
- **Policy gate:** dry run, caps, duplicates, approval, kill switch — every
  outgoing action passes here.
- **Actions:** Gmail send, review queue, LinkedIn assist/auto.
- **Records:** PostgreSQL is the source of truth; the Sheet is a mirror you can
  act on.

## Where it runs

Your own machine first. Cron runs only while that machine is on. No Render,
no Netlify in v1 (see [12-deployment-guide.md](12-deployment-guide.md)).

## Failure isolation

A failure in one source (Workflow A or B) does not stop the other workflow. Each
workflow runs in its own graph branch; errors are recorded per-run and the run
continues with the other source.
