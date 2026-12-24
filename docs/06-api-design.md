# 06 — API Design (REST)

Base URL: `https://<render-service>.onrender.com` (e.g. `https://linkedin-api.onrender.com`). All endpoints are JSON (except resume upload). Authentication uses the Supabase anon key:

```
apikey: <SUPABASE_ANON_KEY>
Authorization: Bearer <SUPABASE_ANON_KEY>
```

CORS allows the Netlify origin (env `ALLOWED_ORIGINS`, comma-separated; defaults to `*` for local dev).

## Endpoints

| Method | Path | Description |
|---|---|---|
| GET | `/api/health` | Health check. |
| POST | `/api/resumes` | Upload a resume (multipart `file`) or set resume text (`{"content": "...", "file_name": "..."}`). |
| GET | `/api/resumes` | List resumes. |
| POST | `/api/resumes/{id}/set-active` | Set the active resume. |
| POST | `/api/run` | Trigger a run. Body: `{"trigger": "manual"}` or `{"trigger": "schedule"}`. Returns `{"run_id": "..."}`. |
| GET | `/api/runs/{run_id}` | Run status / graph state for a run. |
| GET | `/api/jobs` | List discovered jobs (with match info when available). |
| GET | `/api/applications` | List application attempts (what was applied, and the result). |
| GET | `/api/outreach/contacts` | List recruiter contacts. |
| GET | `/api/outreach/messages` | List cold email / DM sends. |
| GET | `/api/activity` | List activity logs. |
| GET | `/api/config` | Get settings (max_applies_per_day, keywords, dry_run, ...). |
| POST | `/api/config` | Update settings. |
| POST | `/api/outreach/run` | Run outreach for a contact or all: body `{"contact_id": "..."}` or `{}`. |

## Examples

Upload a resume file:

```bash
curl -X POST "https://<render>/api/resumes" \
  -H "apikey: $SUPABASE_ANON_KEY" \
  -H "Authorization: Bearer $SUPABASE_ANON_KEY" \
  -F "file=@my-resume.pdf"
```

Trigger a manual run:

```bash
curl -X POST "https://<render>/api/run" \
  -H "apikey: $SUPABASE_ANON_KEY" \
  -H "Authorization: Bearer $SUPABASE_ANON_KEY" \
  -H "Content-Type: application/json" \
  -d '{"trigger": "manual"}'
```

Get a run status:

```bash
curl "https://<render>/api/runs/run-123" -H "apikey: $SUPABASE_ANON_KEY" -H "Authorization: Bearer $SUPABASE_ANON_KEY"
```

## Frontend consumption

The Netlify UI calls the API with `fetch` (base URL from env, e.g. `VITE_API_URL` or `REACT_APP_API_URL`). Pages read: `/api/health`, `/api/resumes`, `/api/jobs`, `/api/applications`, `/api/outreach/contacts`, `/api/outreach/messages`, `/api/activity`, `/api/config`. See [08-frontend-ui.md](08-frontend-ui.md).
