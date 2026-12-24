"""API tests for the run trigger endpoint."""

import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("DB_PATH", str(tmp_path / "test.db"))
    return TestClient(app)


JOBS = [
    {"id": "j1", "title": "Python Developer", "company": "Acme", "url": "u1", "easy_apply": True},
    {"id": "j2", "title": "Senior DevOps Engineer", "company": "Beta", "url": "u2"},
]


@pytest.fixture
def seeded(tmp_path, monkeypatch):
    """Active resume + keywords + mocked tools."""
    from app import db as db
    from app.resumes import create_resume_record

    monkeypatch.setenv("DB_PATH", str(tmp_path / "test.db"))
    conn = db.get_connection()
    saved = db.save_resume(
        conn, create_resume_record(file_name="r.pdf", content="Python developer")
    )
    db.set_active_resume(conn, saved["id"])
    db.set_config(conn, "keywords", ["python"])

    monkeypatch.setattr("app.nodes.discover_jobs.search_jobs", lambda query, location="": JOBS)
    monkeypatch.setattr(
        "app.tools.apply_job_on_linkedin", lambda job, resume: {"ok": True}
    )
    monkeypatch.setattr(
        "app.tools.send_email_via_gmail", lambda to, subject, body: {"ok": True}
    )
    monkeypatch.setattr(
        "app.nodes.outreach.find_hr_contact",
        lambda company, contacts: {
            "id": "c1",
            "name": "HR",
            "email": "hr@beta.com",
            "company": company,
        }
        if company == "Beta"
        else None,
    )
    return TestClient(app)


def test_run_returns_run_id(client):
    response = client.post("/api/run", json={"trigger": "manual"})
    assert response.status_code == 200
    data = response.json()
    assert "run_id" in data
    assert data["run_id"]


def test_run_executes_workflow(seeded):
    response = seeded.post("/api/run", json={"trigger": "manual"})
    assert response.status_code == 200
    run_id = response.json()["run_id"]

    jobs = seeded.get("/api/jobs").json()
    assert len(jobs) == 2
    applications = seeded.get("/api/applications").json()
    assert len(applications) == 1
    assert applications[0]["status"] == "applied"

    status = seeded.get(f"/api/runs/{run_id}")
    assert status.status_code == 200
    assert status.json()["status"] == "completed"
    assert status.json()["jobs"] == 2
