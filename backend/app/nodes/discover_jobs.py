"""Discover jobs node: search jobs (tool) and dedupe by URL."""

from app import db
from app.jobs import dedupe_jobs
from app.tools import ToolUnavailableError, search_jobs


def discover_jobs(state):
    conn = db.get_connection()
    config = db.get_config(conn)
    keywords = config.get("keywords") or []
    query = " ".join(keywords) if keywords else ""
    try:
        jobs = search_jobs(query=query, location="")
    except ToolUnavailableError:
        jobs = []
    return {"jobs": dedupe_jobs(jobs)}
