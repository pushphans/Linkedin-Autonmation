"""API tests for resume endpoints."""

import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("DB_PATH", str(tmp_path / "test.db"))
    return TestClient(app)


def test_list_resumes_empty(client):
    response = client.get("/api/resumes")
    assert response.status_code == 200
    assert response.json() == []


def test_create_resume(client):
    response = client.post(
        "/api/resumes", json={"file_name": "resume.pdf", "content": "Senior Python dev"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["file_name"] == "resume.pdf"
    assert data["content"] == "Senior Python dev"
    assert data["is_active"] is False
    assert data["id"]


def test_create_resume_requires_file_name(client):
    response = client.post("/api/resumes", json={"content": "x"})
    assert response.status_code == 422


def test_set_active_resume(client):
    created = client.post("/api/resumes", json={"file_name": "a.pdf"}).json()
    set_active = client.post(f"/api/resumes/{created['id']}/set-active")
    assert set_active.status_code == 200
    listed = client.get("/api/resumes").json()
    assert len(listed) == 1
    assert listed[0]["is_active"] is True
