"""Scheduler entrypoint (Render cron: `python -m app.scheduler`).

Triggers the workflow with trigger="schedule". A concurrency guard skips
the new run if the last run started less than SKIP_IF_RECENT_MINUTES ago.
"""

from datetime import datetime, timedelta

from app import db as db
from app.graph import graph

SKIP_IF_RECENT_MINUTES = 60


def run_once():
    conn = db.get_connection()
    last = db.get_setting(conn, "last_run_at")
    if last is not None:
        try:
            last_dt = datetime.fromisoformat(last)
        except (TypeError, ValueError):
            last_dt = None
        if last_dt is not None and (datetime.now() - last_dt) < timedelta(
            minutes=SKIP_IF_RECENT_MINUTES
        ):
            return False
    graph.invoke({"trigger": "schedule"})
    db.set_setting(conn, "last_run_at", datetime.now().isoformat())
    return True


if __name__ == "__main__":
    run_once()
