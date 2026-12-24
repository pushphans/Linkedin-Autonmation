"""API tests for the outreach trigger endpoint."""

import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("DB_PATH", str(tmp_path / "test.db"))
    return TestClient(app)


def test_outreach_run_returns_run_id(client):
    response = client.post("/api/outreach/run", json={})
    assert response.status_code == 200
    assert "run_id" in response.json()


def test_outreach_run_with_contact_id(client):
    response = client.post("/api/outreach/run", json={"contact_id": "c1"})
    assert response.status_code == 200
    assert "run_id" in response.json()
