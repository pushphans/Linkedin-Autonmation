"""API tests for the read endpoints (jobs, applications, contacts, messages, activity)."""

import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("DB_PATH", str(tmp_path / "test.db"))
    return TestClient(app)


def test_get_jobs_empty(client):
    response = client.get("/api/jobs")
    assert response.status_code == 200
    assert response.json() == []


def test_get_applications_empty(client):
    response = client.get("/api/applications")
    assert response.status_code == 200
    assert response.json() == []


def test_get_outreach_contacts_empty(client):
    response = client.get("/api/outreach/contacts")
    assert response.status_code == 200
    assert response.json() == []


def test_get_outreach_messages_empty(client):
    response = client.get("/api/outreach/messages")
    assert response.status_code == 200
    assert response.json() == []


def test_get_activity_empty(client):
    response = client.get("/api/activity")
    assert response.status_code == 200
    assert response.json() == []
