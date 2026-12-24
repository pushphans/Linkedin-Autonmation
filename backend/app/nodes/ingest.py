"""Ingest node: load config and the active (verifiable) resume."""

from app import db
from app.applyflow import verify_resume


def ingest(state):
    conn = db.get_connection()
    config = db.get_config(conn)
    resume = db.get_active_resume(conn)
    if resume is None:
        return {"error": "No active resume. Upload a resume first."}
    if not verify_resume(resume):
        return {"error": "Active resume has no content or file."}
    return {"resume": resume, "config": config}
