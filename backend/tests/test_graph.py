"""Tests for the LangGraph run: dry run, failure isolation, profile ingest."""

import json

import pytest

from app import db
from app.graph import graph


@pytest.fixture
def conn(tmp_path, monkeypatch):
    monkeypatch.setenv("DB_PATH", str(tmp_path / "app.db"))
    monkeypatch.setenv("DRY_RUN", "true")
    # ensure no external creds leak in
    for var in ("GMAIL_ADDRESS", "GMAIL_APP_PASSWORD", "APOLLO_API_KEY",
                "GOOGLE_SHEET_ID", "GOOGLE_SERVICE_ACCOUNT_JSON", "LINKEDIN_STORAGE_STATE"):
        monkeypatch.delenv(var, raising=False)
    return db.init_db(tmp_path / "app.db")


def _seed_matching_job(conn, apply_type="external"):
    company = db.upsert_company(conn, "acme.com", name="Acme")
    db.upsert_contact(conn, "hr@acme.com", company_id=company["id"], name="HR")
    return db.upsert_job(
        conn,
        "linkedin_alert",
        "job-1",
        title="Backend Engineer",
        location="Remote",
        description="Python FastAPI PostgreSQL",
        apply_type=apply_type,
        company_id=company["id"],
    )


def _write_profile(tmp_path):
    profile = {
        "skills": ["python", "fastapi", "postgres"],
        "target_titles": ["Backend Engineer"],
        "locations": ["remote"],
        "contact": {"email": "jane@example.com"},
    }
    path = tmp_path / "profile.json"
    path.write_text(json.dumps(profile), encoding="utf-8")
    return path


def test_dry_run_completes_and_submits_nothing(conn, tmp_path, monkeypatch):
    monkeypatch.setenv("RESUME_PROFILE", str(_write_profile(tmp_path)))
    _seed_matching_job(conn)
    db.create_run(conn, "run-1")

    result = graph.invoke({"run_id": "run-1", "trigger": "manual"})

    run = db.get_run(conn, "run-1")
    assert run["status"] == "completed"
    # nothing applied or sent in dry run
    assert all(a["status"] != "applied" for a in db.list_applications(conn))
    assert all(o["status"] != "sent" for o in db.list_outreach(conn))
    # the apply action was logged as a dry run
    assert any("dry run: would apply" in line for line in result["logs"])


def test_failure_in_one_source_does_not_stop_the_other(conn, tmp_path, monkeypatch):
    monkeypatch.setenv("RESUME_PROFILE", str(_write_profile(tmp_path)))
    _seed_matching_job(conn)
    db.create_run(conn, "run-2")

    graph.invoke({"run_id": "run-2", "trigger": "manual"})

    run = db.get_run(conn, "run-2")
    # both workflows report their unconfigured integration, yet the run completes
    assert run["status"] == "completed"
    error_text = " ".join(run["errors"])
    assert "workflow_a" in error_text
    assert "workflow_b" in error_text


def test_missing_profile_is_recorded(conn, monkeypatch):
    monkeypatch.setenv("RESUME_PROFILE", "backend/data/does-not-exist.json")
    _seed_matching_job(conn)
    db.create_run(conn, "run-3")
    graph.invoke({"run_id": "run-3", "trigger": "manual"})
    run = db.get_run(conn, "run-3")
    assert any("no resume profile" in e for e in run["errors"])


def test_unapproved_outreach_is_held(conn, tmp_path, monkeypatch):
    monkeypatch.setenv("RESUME_PROFILE", str(_write_profile(tmp_path)))
    _seed_matching_job(conn, apply_type="external")
    db.create_run(conn, "run-4")
    result = graph.invoke({"run_id": "run-4", "trigger": "manual"})
    # outreach draft exists but is held for approval, never sent
    outreach = db.list_outreach(conn)
    assert outreach and all(o["status"] != "sent" for o in outreach)
    assert any("awaiting approval" in line for line in result["logs"])
