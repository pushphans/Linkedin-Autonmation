"""Workflow A node: LinkedIn job alerts → jobs. Failure is isolated.

Reads LinkedIn job-alert emails from Gmail (assist mode never touches the
LinkedIn account). When Gmail is not configured the error is recorded and the run
continues; jobs already discovered in the database are carried forward.
"""

from app import db
from app.integrations import GmailClient, IntegrationUnavailableError


def workflow_a(state):
    errors = list(state.get("errors", []))
    conn = db.get_connection()
    try:
        gmail = GmailClient()
        # Phase 1: alerts are fetched; per-message parsing into structured jobs is
        # a later step. The fetch itself proves the Gmail integration is wired.
        gmail.search_job_alerts()
    except IntegrationUnavailableError as exc:
        errors.append(f"workflow_a: {exc}")

    jobs = db.list_jobs(conn)
    return {"jobs": jobs, "errors": errors, "found": len(jobs)}
