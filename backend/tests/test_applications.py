"""Tests for application idempotency.

Contract (docs/07-scheduling.md): a job is skipped if an applications row
exists for the same job (status `applied` or `already_applied`) with the
same active resume.
"""

from app.applications import should_skip_application


def test_should_skip_when_job_already_applied_for_same_resume():
    existing = [{"job_id": "j1", "resume_id": "r1", "status": "applied"}]
    assert should_skip_application(existing, job_id="j1", resume_id="r1") is True


def test_should_skip_when_status_already_applied():
    existing = [{"job_id": "j1", "resume_id": "r1", "status": "already_applied"}]
    assert should_skip_application(existing, job_id="j1", resume_id="r1") is True


def test_should_not_skip_when_status_failed():
    existing = [{"job_id": "j1", "resume_id": "r1", "status": "failed"}]
    assert should_skip_application(existing, job_id="j1", resume_id="r1") is False


def test_should_not_skip_for_different_resume():
    existing = [{"job_id": "j1", "resume_id": "r0", "status": "applied"}]
    assert should_skip_application(existing, job_id="j1", resume_id="r1") is False


def test_should_not_skip_for_different_job():
    existing = [{"job_id": "j0", "resume_id": "r1", "status": "applied"}]
    assert should_skip_application(existing, job_id="j1", resume_id="r1") is False


def test_should_not_skip_when_no_existing():
    assert should_skip_application([], job_id="j1", resume_id="r1") is False
