# 07 — Scheduling

Cron hits `POST /runs` every 2 hours. The script holds the API call.

## Crontab entry

```
0 */2 * * * /path/to/trigger_run.sh
```

## trigger_run.sh

```bash
#!/usr/bin/env bash
set -euo pipefail
curl -fsS -X POST "${APP_URL:-http://localhost:8000}/runs" \
  -H "X-API-Key: ${RUNS_API_KEY}"
```

## Single-run guarantee

- `POST /runs` takes a **PostgreSQL advisory lock** (`pg_try_advisory_lock`).
- If the lock is already held (a run is active), the request returns `409` and no
  second run starts.
- The lock is released when the run finishes, so the next 2-hour tick proceeds.

## Run while the machine is on

Cron runs only while your machine is on. Missed ticks are simply skipped; the
pipeline is idempotent (dedupe by `source + external ID`, `contact + channel +
sequence step`), so extra or missed runs are safe.

## Idempotency

- `jobs` unique on `source + external ID` → re-running does not duplicate jobs.
- `outreach` unique on `contact + channel + sequence step` → no duplicate sends.
- `applications` unique on `job` → no duplicate apply rows.
- Suppression list → opted-out/bounced contacts are never re-contacted.
