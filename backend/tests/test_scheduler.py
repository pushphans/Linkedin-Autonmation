"""Tests for the scheduler entrypoint (Render cron: `python -m app.scheduler`)."""

from datetime import datetime, timedelta

from app import db as db


class FakeGraph:
    def __init__(self):
        self.calls = []

    def invoke(self, state):
        self.calls.append(state)
        return {}


def test_run_once_invokes_graph_with_schedule_trigger(tmp_path, monkeypatch):
    import app.scheduler as scheduler

    monkeypatch.setenv("DB_PATH", str(tmp_path / "test.db"))
    fake = FakeGraph()
    monkeypatch.setattr(scheduler, "graph", fake)
    scheduler.run_once()
    assert fake.calls == [{"trigger": "schedule"}]
    conn = db.get_connection()
    assert db.get_setting(conn, "last_run_at") is not None


def test_run_once_sets_last_run_at(tmp_path, monkeypatch):
    import app.scheduler as scheduler

    monkeypatch.setenv("DB_PATH", str(tmp_path / "test.db"))
    fake = FakeGraph()
    monkeypatch.setattr(scheduler, "graph", fake)
    scheduler.run_once()
    conn = db.get_connection()
    last = db.get_setting(conn, "last_run_at")
    assert last is not None
    parsed = datetime.fromisoformat(last)
    assert abs((datetime.now() - parsed).total_seconds()) < 60


def test_run_once_skips_when_last_run_recent(tmp_path, monkeypatch):
    import app.scheduler as scheduler

    monkeypatch.setenv("DB_PATH", str(tmp_path / "test.db"))
    conn = db.get_connection()
    recent = (datetime.now() - timedelta(minutes=1)).isoformat()
    db.set_setting(conn, "last_run_at", recent)
    fake = FakeGraph()
    monkeypatch.setattr(scheduler, "graph", fake)
    scheduler.run_once()
    assert fake.calls == []
    assert db.get_setting(conn, "last_run_at") == recent


def test_run_once_runs_when_last_run_old(tmp_path, monkeypatch):
    import app.scheduler as scheduler

    monkeypatch.setenv("DB_PATH", str(tmp_path / "test.db"))
    conn = db.get_connection()
    old = (datetime.now() - timedelta(hours=2)).isoformat()
    db.set_setting(conn, "last_run_at", old)
    fake = FakeGraph()
    monkeypatch.setattr(scheduler, "graph", fake)
    scheduler.run_once()
    assert fake.calls == [{"trigger": "schedule"}]
