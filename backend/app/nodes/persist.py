"""Persist node: record run persistence in the activity log."""


def persist(state):
    from app import db

    conn = db.get_connection()
    run_id = state.get("run_id", "unknown")
    db.log_activity(conn, run_id, "info", "Run persisted")
    return {}
