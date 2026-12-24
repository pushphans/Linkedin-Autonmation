"""API tests for multipart resume upload."""

import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("DB_PATH", str(tmp_path / "test.db"))
    return TestClient(app)


def test_create_resume_multipart(client):
    response = client.post(
        "/api/resumes", files={"file": ("r.pdf", b"%PDF-1.4 data", "application/pdf")}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["file_name"] == "r.pdf"
    assert data["file_path"]
    assert data["is_active"] is False


def test_create_resume_multipart_without_file(client):
    response = client.post("/api/resumes", data={"file_name": "r.pdf"})
    assert response.status_code == 400
