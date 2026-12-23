"""Ingest node: load config and the active resume."""

from app import db


def ingest(state):
    conn = db.get_connection()
    config = db.get_config(conn)
    resume = db.get_active_resume(conn)
    if resume is None:
        return {"error": "No active resume. Upload a resume first."}
    return {"resume": resume, "config": config}
