"""Records node: mirror to the Sheet and finish the run.

PostgreSQL is the source of truth (rows are written by the match/actions nodes);
this mirrors to the Sheet (dry-run sync when Google Sheets is not configured) and
marks the run completed with its counts and errors.
"""

import os

from app import db
from app.integrations import SheetsClient
from app.sheet import DryRunSheetSync, GoogleSheetSync


def _sheet_sync():
    # Use the real Sheets API only when configured; otherwise record a dry run.
    if os.environ.get("GOOGLE_SHEET_ID") and os.environ.get("GOOGLE_SERVICE_ACCOUNT_JSON"):
        return GoogleSheetSync(SheetsClient())
    return DryRunSheetSync()


def records(state):
    conn = db.get_connection()
    run_id = state.get("run_id")
    sheet = _sheet_sync()
    sheet.sync_jobs(db.list_jobs(conn))
    sheet.sync_outreach(db.list_outreach(conn))
    sheet.sync_leads(db.list_companies(conn))

    errors = list(state.get("errors", []))
    logs = list(state.get("logs", []))
    if state.get("error"):
        errors.append(state["error"])

    db.finish_run(
        conn,
        run_id,
        "completed",
        found=state.get("found", 0),
        applied=state.get("applied", 0),
        emailed=state.get("emailed", 0),
        errors=errors,
    )
    run = db.get_run(conn, run_id)
    sheet.sync_runs(run)
    return {"logs": logs}
