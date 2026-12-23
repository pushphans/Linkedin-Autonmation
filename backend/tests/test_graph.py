"""Tests for the LangGraph workflow (ingest -> persist)."""

from app import db as db
from app.graph import graph
from app.resumes import create_resume_record


def test_graph_without_active_resume_records_error(tmp_path, monkeypatch):
    monkeypatch.setenv("DB_PATH", str(tmp_path / "test.db"))
    result = graph.invoke({"trigger": "manual"})
    assert result.get("error") is not None


def test_graph_with_active_resume_loads_resume(tmp_path, monkeypatch):
    monkeypatch.setenv("DB_PATH", str(tmp_path / "test.db"))
    conn = db.get_connection()
    saved = db.save_resume(conn, create_resume_record(file_name="r.pdf"))
    db.set_active_resume(conn, saved["id"])
    result = graph.invoke({"trigger": "manual"})
    assert result["resume"] is not None
    assert result["config"]["max_applies_per_day"] == 5


def test_graph_run_with_active_resume_has_empty_pipeline_stages(tmp_path, monkeypatch):
    monkeypatch.setenv("DB_PATH", str(tmp_path / "test.db"))
    conn = db.get_connection()
    saved = db.save_resume(conn, create_resume_record(file_name="r.pdf"))
    db.set_active_resume(conn, saved["id"])
    result = graph.invoke({"trigger": "manual"})
    assert result["jobs"] == []
    assert result["selected_jobs"] == []
    assert result["applications"] == []
    assert result["contacts"] == []
    assert result["messages"] == []
