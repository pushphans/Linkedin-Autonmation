"""Persist node: record run persistence in the activity log.

Writes jobs, applications, contacts and messages to the DB, and exports
applied jobs to a CSV (local; later shift to Google Sheets) when
APPLY_EXPORT_CSV is set.
"""

import json
import os

from app import db
from app.exports import export_applied_jobs_csv


def persist(state):
    conn = db.get_connection()
    run_id = state.get("run_id", "unknown")
    summary = {
        "run_id": run_id,
        "status": "completed",
        "jobs": len(state.get("jobs", [])),
        "applications": len(state.get("applications", [])),
        "messages": len(state.get("messages", [])),
    }
    db.set_setting(conn, f"run:{run_id}", json.dumps(summary))
    for job in state.get("jobs", []):
        db.save_job(conn, job)
    for application in state.get("applications", []):
        db.save_application(conn, application)
    for contact in state.get("contacts", []):
        db.save_contact(conn, contact)
    for message in state.get("messages", []):
        db.save_message(conn, message)
    db.log_activity(conn, run_id, "info", "Run persisted")
    path = os.environ.get("APPLY_EXPORT_CSV")
    if path:
        applied = [a for a in state.get("applications", []) if a.get("status") == "applied"]
        if applied:
            export_applied_jobs_csv(path, applied)
    return {}
