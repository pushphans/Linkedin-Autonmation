"""Match and draft node: score jobs against the profile, prepare applications and
outreach drafts for jobs above the threshold."""

from app import db
from app.matcher import score_job


def _contact_for_company(conn, job):
    if not job.get("company_id"):
        return None
    for contact in db.list_contacts(conn):
        if contact.get("company_id") == job["company_id"]:
            return contact
    return None


def _draft_body(job, profile):
    name = (profile.get("contact") or {}).get("email", "")
    return (
        f"I came across the {job.get('title')} role. "
        f"I've attached my resume and would welcome a conversation. "
        f"If this isn't relevant, no worries at all — a quick no is fine."
    )


def match_and_draft(state):
    conn = db.get_connection()
    profile = state.get("profile") or {}
    config = state.get("config") or {}
    keywords = config.get("KEYWORDS")
    min_score = config.get("MIN_SCORE", 70)
    jobs = state.get("jobs") or db.list_jobs(conn)

    actions = []
    applications = []
    outreach = []
    for job in jobs:
        result = score_job(job, profile, keywords)
        db.upsert_job(
            conn, job["source"], job["external_id"],
            score=result["score"], reason=result["reason"],
        )
        scored_job = dict(job, score=result["score"], reason=result["reason"])
        if result["score"] < min_score:
            continue

        # Prepare an application (assist mode: the user clicks apply).
        application = db.create_application(conn, job["id"], status="prepared")
        applications.append(application)
        actions.append({"type": "apply", "job_id": job["id"], "target": job.get("title")})

        # External-apply jobs also get an outreach draft to a company contact.
        if job.get("apply_type") == "external":
            contact = _contact_for_company(conn, job)
            if contact:
                message = db.create_outreach(
                    conn,
                    contact["id"],
                    "email",
                    1,
                    subject=f"Opportunity: {job.get('title')}",
                    body=_draft_body(job, profile),
                )
                outreach.append(message)
                actions.append(
                    {
                        "type": "outreach",
                        "outreach_id": message["id"],
                        "contact_id": contact["id"],
                        "target": contact.get("email"),
                    }
                )
    return {"applications": applications, "outreach": outreach, "actions": actions}
