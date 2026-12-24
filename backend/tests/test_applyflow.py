"""Tests for the apply flow: resume verification, Easy Apply classification,
resume<->job matching, HR contact lookup, cold email draft, CSV export."""

import csv

from app.applyflow import (
    draft_cold_email,
    find_hr_contact,
    is_easy_apply,
    job_matches_resume,
    select_jobs_for_resume,
    verify_resume,
)
from app.exports import export_applied_jobs_csv


RESUME = {
    "id": "r1",
    "file_name": "john.pdf",
    "file_path": None,
    "content": "Python developer with FastAPI experience",
    "is_active": True,
}

JOBS = [
    {"id": "j1", "title": "Python Developer", "company": "Acme", "url": "u1", "easy_apply": True},
    {"id": "j2", "title": "Senior DevOps Engineer", "company": "Beta", "url": "u2"},
]


def test_verify_resume_ok():
    assert verify_resume(RESUME) is True


def test_verify_resume_requires_content_or_file():
    assert verify_resume({"file_name": "a.pdf", "content": None, "file_path": None}) is False
    assert verify_resume(None) is False


def test_is_easy_apply_true_when_flag_set():
    assert is_easy_apply({"id": "j1", "title": "X", "easy_apply": True}) is True


def test_is_easy_apply_true_when_label_mentions_easy_apply():
    assert is_easy_apply({"id": "j2", "title": "Easy Apply: Data Engineer"}) is True


def test_is_easy_apply_false_for_normal_job():
    assert is_easy_apply({"id": "j3", "title": "Senior DevOps"}) is False


def test_job_matches_resume_on_keyword_in_job():
    assert job_matches_resume(JOBS[0], RESUME, ["python"]) is True


def test_job_does_not_match_without_keyword_overlap():
    assert job_matches_resume(JOBS[1], RESUME, ["kubernetes"]) is False


def test_job_matches_resume_on_keyword_in_resume_content():
    assert job_matches_resume(JOBS[1], RESUME, ["fastapi"]) is True


def test_select_jobs_for_resume_filters_by_match():
    selected = select_jobs_for_resume(JOBS, RESUME, ["devops"])
    assert [j["id"] for j in selected] == ["j2"]


CONTACTS = [
    {"id": "c1", "name": "HR Acme", "email": "hr@acme.com", "company": "Acme"},
    {"id": "c2", "name": "HR Beta", "email": "hr@beta.com", "company": "Beta"},
]


def test_find_hr_contact_matches_company():
    contact = find_hr_contact("Beta", CONTACTS)
    assert contact is not None
    assert contact["email"] == "hr@beta.com"


def test_find_hr_contact_returns_none_when_missing():
    assert find_hr_contact("Gamma", CONTACTS) is None


def test_draft_cold_email_to_hr_with_resume_attachment():
    job = JOBS[1]
    resume = RESUME
    contact = find_hr_contact(job["company"], CONTACTS)
    email = draft_cold_email(job, resume, contact)
    assert email["to"] == "hr@beta.com"
    assert job["title"] in email["subject"]
    assert job["company"] in email["body"]
    assert "john.pdf" in email["attachments"]


def test_export_applied_jobs_csv(tmp_path):
    rows = [
        {"id": "a1", "job_id": "j1", "status": "applied", "applied_at": "2026-01-01", "run_id": "run-1"},
    ]
    path = export_applied_jobs_csv(tmp_path / "applied.csv", rows)
    with open(path, newline="") as f:
        reader = csv.DictReader(f)
        assert reader.fieldnames == ["id", "job_id", "status", "applied_at", "run_id"]
        rows_out = list(reader)
    assert rows_out[0]["id"] == "a1"
    assert rows_out[0]["status"] == "applied"
