"""Tests for resume records (upload + activation)."""

import pytest

from app.resumes import create_resume_record, set_active_resume


def test_create_resume_record_requires_file_name():
    with pytest.raises(ValueError):
        create_resume_record(file_name="")


def test_create_resume_record_builds_record():
    record = create_resume_record(file_name="resume.pdf", content="Senior Python dev")
    assert record == {
        "file_name": "resume.pdf",
        "file_path": None,
        "content": "Senior Python dev",
        "is_active": False,
    }


def test_create_resume_record_allows_file_only():
    record = create_resume_record(file_name="resume.docx", file_path="resumes/r.docx")
    assert record["content"] is None
    assert record["file_path"] == "resumes/r.docx"


def test_set_active_resume_marks_only_target_active():
    records = [
        {"id": "r1", "is_active": False},
        {"id": "r2", "is_active": False},
    ]
    updated = set_active_resume(records, "r2")
    assert updated[0]["is_active"] is False
    assert updated[1]["is_active"] is True
