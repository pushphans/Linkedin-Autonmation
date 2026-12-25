# 06 — API design

FastAPI exposes one endpoint for cron plus status, import, kill and health.
`POST /runs` returns `202` with a run ID at once and works in the background. A
second call during a run returns `409`, using a PostgreSQL advisory lock.

## Endpoints

| Method | Path | Auth | Purpose |
|---|---|---|---|
| `POST` | `/runs` | API key | Start a run. Returns `202 {"run_id": "..."}`. `409` if a run is already active. |
| `GET` | `/runs/{id}` | API key | Status, counts, errors for a run. |
| `POST` | `/leads/import` | API key | Load a CSV of companies or contacts (Apollo export or pasted domains). |
| `POST` | `/kill` | API key | Stop all outgoing actions at once. |
| `GET` | `/health` | none | Liveness check. |

## `POST /runs`

- Header: `X-API-Key: <RUNS_API_KEY>`.
- Returns `202` immediately with `{"run_id": "<uuid>"}`; the run executes in the
  background.
- If a run is already active (advisory lock held), returns `409`.
- Honours `DRY_RUN` (default `true`) and the kill switch: a killed system still
  creates a run record but performs no outgoing actions.

## `GET /runs/{id}`

Returns `{"run_id", "status", "found", "applied", "emailed", "errors", "started_at", "finished_at"}`.
`status` ∈ `running | completed | failed | killed`.

## `POST /leads/import`

- Multipart CSV upload (or JSON list) of companies/contacts.
- Dedupes by domain (companies) and email (contacts); inserts into
  `companies`/`contacts` and flags the `Leads` Sheet tab.
- Used when the Apollo API is blocked: export a CSV from the Apollo website and
  load it here.

## `POST /kill`

- Sets the kill switch. While on, the policy gate refuses every outgoing action.
- Returns `{"kill": true}`. Idempotent.

## `GET /health`

- Returns `{"status": "ok"}`. No auth. Used by cron/uptime checks.

## Examples

```bash
# start a run
curl -X POST http://localhost:8000/runs -H "X-API-Key: $RUNS_API_KEY"

# status
curl http://localhost:8000/runs/<run_id> -H "X-API-Key: $RUNS_API_KEY"

# import leads
curl -X POST http://localhost:8000/leads/import \
  -H "X-API-Key: $RUNS_API_KEY" -F "file=@leads.csv"

# kill switch
curl -X POST http://localhost:8000/kill -H "X-API-Key: $RUNS_API_KEY"

# health
curl http://localhost:8000/health
```
