# 11 — Security & privacy

## Never do

- **Scrape Wellfound** — against Wellfound terms (automated harvesting/scraping).
- **Bypass CAPTCHAs or verification**, and never add stealth or fingerprint
  spoofing. On any CAPTCHA/verification/warning: stop, kill switch on, do not
  retry.
- **Invent facts about the candidate** — experience, salary, notice period. Use
  only the fixed-answers file; unknown → `needs_review`.
- **Send or submit anything while `DRY_RUN=true`** (the default). Log what would
  have happened instead.
- **Commit secrets, session files or the resume to git.**

## Secrets

All credentials live in environment variables / `.env` (gitignored):

| Variable | Purpose |
|---|---|
| `RUNS_API_KEY` | Auth for `POST /runs`, `/leads/import`, `/kill`, `GET /runs/{id}` |
| `DATABASE_URL` | PostgreSQL (or SQLite fallback path for local dev) |
| `GMAIL_ADDRESS`, `GMAIL_APP_PASSWORD` | Read job alerts; send outreach |
| `GOOGLE_SHEET_ID`, `GOOGLE_SERVICE_ACCOUNT_JSON` | Sheet mirror |
| `APOLLO_API_KEY` | Company/People/Enrichment |
| `LLM_API_KEY` | Resume profile, scoring, drafting |
| `LINKEDIN_STORAGE_STATE` | Auto mode only (your own saved profile) |

`.gitignore` must cover `.env`, `storage/`, `*.session`, the resume PDF, the
profile file, and the fixed-answers file.

## Account risk

- **LinkedIn** does not permit bots/automation extensions; accounts risk
  restriction or shutdown. Assist mode (default) never touches the account; auto
  mode is opt-in, capped, and local.
- **Do not sign up with your employer's email.** Use an address you control,
  since this is your personal job hunt.

## Gmail OAuth caveat

An app in **Testing** status gets refresh tokens that **expire after 7 days**,
which would silently break the cron. Use an app password (SMTP/IMAP) or publish
the OAuth app to production.

## Data minimization

- Keep only verified emails; request email, not phone.
- Suppression list for opt-outs/bounces; honour it permanently.
- Resume/profile/fixed-answers files stay local and out of git.
