# 08 — Frontend UI (Netlify)

The frontend is a Vite + React static site (in `frontend/`). It has no server-side code; all data comes from the Render backend API (see [06-api-design.md](06-api-design.md)). Configure the API base URL in the Netlify environment variables (e.g. `VITE_API_URL`).

Base URL example: `https://linkedin-api.onrender.com`.

## Pages

| Page | Purpose | Data from API |
|---|---|---|
| **Dashboard** | Overview: active resume, counts (jobs found, applications, contacts, messages sent), quick actions ("Run now", "Upload resume"). | `/api/health`, `/api/resumes`, `/api/jobs`, `/api/applications`, `/api/outreach/messages` |
| **Resume** | Upload a resume (file input or paste text), list resumes, set the active one. | `/api/resumes`, `POST /api/resumes` |
| **Jobs** | Table of discovered jobs: title, company, location, match score/reason, status (selected or not). | `/api/jobs` |
| **Applications** | Table of apply attempts: job, status badge (`applied`, `skipped`, `failed`, `already_applied`), date, error message. | `/api/applications` |
| **Cold Email (Outreach)** | Recruiter contacts (name, email, LinkedIn URL, source) and cold email / DM sends (channel, subject, status). | `/api/outreach/contacts`, `/api/outreach/messages` |
| **Activity Log** | Timeline of runs and actions. | `/api/activity` |
| **Settings** | Max applies per day, keywords, dry_run toggle. | `/api/config` |

## Behavior

- All data is fetched on mount via the API client (`frontend/src/api.ts`, base URL from `VITE_API_URL`) and rendered as a simple table/cards. Quick actions call the API (`"Run now"` → `POST /api/run` with `{"trigger": "manual"}`).
- Status badges: `applied` = green, `skipped`/`already_applied` = gray, `failed` = red, `pending` = amber.
- Actions available:
  - "Run now" (Dashboard) → `POST /api/run` with `{"trigger": "manual"}`.
  - Upload resume (Resume page) → `POST /api/resumes` (file or JSON).
  - Set active resume → `POST /api/resumes/{id}/set-active`.
- The schedule itself is handled by Render cron (see [07-scheduling.md](07-scheduling.md)); the UI never schedules anything.

## Netlify deploy

1. Push the frontend folder to the repo.
2. In Netlify: "New site from Git" → select repo → build command (`npm run build` in `frontend/`) → publish directory (`frontend/dist`).
3. Add env var `VITE_API_URL` with the Render service URL. Frontend tests: `cd frontend && npm test`.
