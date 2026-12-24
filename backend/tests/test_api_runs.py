"""API tests for the run status endpoint."""

import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("DB_PATH", str(tmp_path / "test.db"))
    return TestClient(app)


def test_run_status_unknown_returns_404(client):
    response = client.get("/api/runs/nope")
    assert response.status_code == 404
