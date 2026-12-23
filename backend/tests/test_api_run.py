"""API tests for the run trigger endpoint."""

import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("DB_PATH", str(tmp_path / "test.db"))
    return TestClient(app)


def test_run_returns_run_id(client):
    response = client.post("/api/run", json={"trigger": "manual"})
    assert response.status_code == 200
    data = response.json()
    assert "run_id" in data
    assert data["run_id"]
