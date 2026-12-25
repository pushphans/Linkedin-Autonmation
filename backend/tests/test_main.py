"""Tests for the PRD API: /health, /runs (202/409), /runs/{id}, /leads/import, /kill."""

import pytest
from fastapi.testclient import TestClient

from app import db
from app.main import app

API_KEY = "test-key"


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("DB_PATH", str(tmp_path / "app.db"))
    monkeypatch.setenv("RUNS_API_KEY", API_KEY)
    monkeypatch.setenv("DRY_RUN", "true")
    monkeypatch.setenv("RESUME_PROFILE", str(tmp_path / "missing-profile.json"))
    for var in ("GMAIL_ADDRESS", "GMAIL_APP_PASSWORD", "APOLLO_API_KEY",
                "GOOGLE_SHEET_ID", "GOOGLE_SERVICE_ACCOUNT_JSON", "LINKEDIN_STORAGE_STATE"):
        monkeypatch.delenv(var, raising=False)
    db.init_db(tmp_path / "app.db")
    return TestClient(app)


def auth():
    return {"X-API-Key": API_KEY}


def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_runs_requires_api_key(client):
    response = client.post("/runs")
    assert response.status_code == 401


def test_runs_rejects_bad_key(client):
    response = client.post("/runs", headers={"X-API-Key": "wrong"})
    assert response.status_code == 401


def test_run_returns_202_and_completes(client):
    response = client.post("/runs", headers=auth())
    assert response.status_code == 202
    run_id = response.json()["run_id"]
    assert run_id
    # background run finished (TestClient runs background tasks before returning)
    status = client.get(f"/runs/{run_id}", headers=auth())
    assert status.status_code == 200
    assert status.json()["status"] == "completed"


def test_second_run_during_active_returns_409(client):
    conn = db.get_connection()
    db.create_run(conn, "active-run")  # status running
    response = client.post("/runs", headers=auth())
    assert response.status_code == 409


def test_run_status_unknown_returns_404(client):
    response = client.get("/runs/nope", headers=auth())
    assert response.status_code == 404


def test_kill_switch(client):
    response = client.post("/kill", headers=auth())
    assert response.status_code == 200
    assert response.json() == {"kill": True}
    conn = db.get_connection()
    assert db.get_kill_switch(conn) is True


def test_leads_import(client):
    response = client.post(
        "/leads/import",
        headers=auth(),
        content="domain,name\nacme.com,Acme\nbeta.com,Beta\n",
    )
    assert response.status_code == 200
    assert response.json() == {"companies": 2, "contacts": 0}
    conn = db.get_connection()
    assert db.get_company_by_domain(conn, "acme.com") is not None


def test_leads_import_requires_key(client):
    response = client.post("/leads/import", content="domain\nacme.com\n")
    assert response.status_code == 401
