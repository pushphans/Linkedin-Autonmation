# 11 — Security & Privacy

## Environment variables (never hardcode)

| Var | Purpose |
|---|---|
| `SUPABASE_URL` | Supabase project URL |
| `SUPABASE_ANON_KEY` | Supabase anon key (frontend/backend API calls) |
| `SUPABASE_SERVICE_ROLE_KEY` | Server-only access (never expose to the frontend) |
| `OPENAI_API_KEY` / `GEMINI_API_KEY` / `ANTHROPIC_API_KEY` | LLM provider key (at least one) |
| `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET` | Gmail API / OAuth |
| `LINKEDIN_STORAGE_STATE` | Path to saved LinkedIn browser storage state |
| `PLAYWRIGHT_*` | Browser launch options if needed |

Create a `.env.example` and keep real secrets in the hosting provider's environment variables (Render/Netlify). Do not commit `.env`.

## Gmail / Google Cloud

- Create a Google Cloud project, enable the **Gmail API** and **Google OAuth consent** (external user type is fine for your own account).
- Download the OAuth `credentials.json` and set `GOOGLE_APPLICATION_CREDENTIALS` (or pass credentials programmatically).
- Required scopes: `https://www.googleapis.com/auth/gmail.send`, `https://www.googleapis.com/auth/gmail.readonly`, `https://www.googleapis.com/auth/userinfo.email`, `openid`.
- Sending happens as **you** (the authenticated user).

## Supabase

- Enable Row Level Security (RLS) on tables; use the service role key only in the backend (FastAPI). The frontend uses the anon key.
- Resume files and the LinkedIn storage state are stored in Supabase Storage buckets (see [04-data-model.md](04-data-model.md)).

## LinkedIn ToS & risk (important)

- Automating a logged-in LinkedIn account via browser automation may violate LinkedIn's Terms of Service and can lead to account suspension.
- Mitigations already planned:
  - Login once (storage state) instead of re-authenticating.
  - Human-like delays, fixed viewport, `playwright-stealth` (optional).
  - Rate-limit caps (max applies/day, daily keyword limits) and a `dry_run` setting.
  - All actions are recorded and idempotent; nothing is sent without the pipeline deciding it.
- Do not scrape private data beyond job listings/profiles needed for the features. If you need production-grade access, use official APIs where available.

## Network / CORS

- The Render API must allow the Netlify origin (CORS `allow_origins`).

## Data privacy

- Resumes contain personal data. Store them in Supabase (encrypted at rest by Supabase), restrict access via RLS, and define a retention policy (delete resumes older than N days if desired).
