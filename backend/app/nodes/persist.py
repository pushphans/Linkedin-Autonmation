"""Persist node: record run persistence in the activity log.

Also exports applied jobs to a CSV (local; later shift to Google Sheets)
when APPLY_EXPORT_CSV is set.
"""

import os

from app import db
from app.exports import export_applied_jobs_csv


def persist(state):
    conn = db.get_connection()
    run_id = state.get("run_id", "unknown")
    db.log_activity(conn, run_id, "info", "Run persisted")
    path = os.environ.get("APPLY_EXPORT_CSV")
    if path:
        applied = [a for a in state.get("applications", []) if a.get("status") == "applied"]
        if applied:
            export_applied_jobs_csv(path, applied)
    return {}
