"""API tests for config endpoints."""

import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("DB_PATH", str(tmp_path / "test.db"))
    return TestClient(app)


def test_get_config_returns_defaults(client):
    response = client.get("/api/config")
    assert response.status_code == 200
    assert response.json() == {"max_applies_per_day": 5, "dry_run": False, "keywords": []}


def test_update_config(client):
    response = client.post("/api/config", json={"max_applies_per_day": 2})
    assert response.status_code == 200
    assert response.json()["max_applies_per_day"] == 2
    fetched = client.get("/api/config").json()
    assert fetched["max_applies_per_day"] == 2
    assert fetched["dry_run"] is False
