"""Actions node: carry out (or, in dry run, log) the allowed actions.

Nothing is sent or submitted while DRY_RUN=true. Integration failures are caught
per-action so one failure does not stop the run.
"""

from app import db
from app.integrations import GmailClient, IntegrationUnavailableError, LinkedInClient


def _application_id_for_job(conn, job_id):
    application = db.get_application_by_job(conn, job_id)
    return application["id"] if application else None


def actions(state):
    conn = db.get_connection()
    config = state.get("config") or {}
    profile = state.get("profile") or {}
    linkedin = LinkedInClient(mode=config.get("LINKEDIN_MODE", "assist"))
    gmail = GmailClient()

    applied = 0
    emailed = 0
    logs = []
    for action in state.get("actions", []):
        decision = action.get("decision")
        if decision is None:
            continue
        if not decision.allowed:
            logs.append(f"blocked {action['type']} {action.get('target')}: {decision.reason}")
            continue
        if decision.dry_run:
            logs.append(f"dry run: would {action['type']} {action.get('target')}")
            continue
        try:
            if action["type"] == "apply":
                job = db.get_job(conn, action["job_id"])
                linkedin.apply_easy(job, profile.get("fixed_answers", {}))
                app_id = _application_id_for_job(conn, action["job_id"])
                if app_id:
                    db.update_application(conn, app_id, status="applied", applied_at=db._now())
                applied += 1
                logs.append(f"applied {action.get('target')}")
            elif action["type"] == "outreach":
                outreach = db.get_outreach(conn, action["outreach_id"])
                contact = db.get_contact(conn, outreach["contact_id"])
                gmail.send(contact["email"], outreach["subject"], outreach["body"])
                db.update_outreach(conn, action["outreach_id"], status="sent", sent_at=db._now())
                emailed += 1
                logs.append(f"sent outreach to {action.get('target')}")
        except IntegrationUnavailableError as exc:
            logs.append(f"error {action['type']} {action.get('target')}: {exc}")
    return {"applied": applied, "emailed": emailed, "logs": logs}
