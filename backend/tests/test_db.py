"""Tests for the local SQLite database layer (Supabase ka fallback)."""

from app.db import (
    get_active_resume,
    get_setting,
    init_db,
    list_jobs,
    list_resumes,
    save_application,
    save_contact,
    save_job,
    save_message,
    save_resume,
    set_active_resume,
    set_setting,
)
from app.resumes import create_resume_record

TABLES = {
    "resumes",
    "jobs",
    "applications",
    "outreach_contacts",
    "outreach_messages",
    "activity_logs",
    "settings",
}


def test_init_db_creates_all_tables(tmp_path):
    conn = init_db(tmp_path / "app.db")
    names = {row[0] for row in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")}
    assert names == TABLES


def test_save_resume_persists_record(tmp_path):
    conn = init_db(tmp_path / "app.db")
    record = create_resume_record(file_name="resume.pdf", content="Senior Python dev")
    saved = save_resume(conn, record)
    assert saved["id"]
    listed = list_resumes(conn)
    assert len(listed) == 1
    assert listed[0]["file_name"] == "resume.pdf"
    assert listed[0]["content"] == "Senior Python dev"


def test_set_active_resume_marks_only_target_active(tmp_path):
    conn = init_db(tmp_path / "app.db")
    saved1 = save_resume(conn, create_resume_record(file_name="a.pdf"))
    saved2 = save_resume(conn, create_resume_record(file_name="b.pdf"))
    set_active_resume(conn, saved1["id"])
    listed = list_resumes(conn)
    by_id = {row["id"]: row["is_active"] for row in listed}
    assert by_id[saved1["id"]] is True
    assert by_id[saved2["id"]] is False


def test_get_active_resume_returns_active_record(tmp_path):
    conn = init_db(tmp_path / "app.db")
    saved1 = save_resume(conn, create_resume_record(file_name="a.pdf"))
    set_active_resume(conn, saved1["id"])
    active = get_active_resume(conn)
    assert active is not None
    assert active["id"] == saved1["id"]
    assert active["is_active"] is True


def test_set_get_setting_roundtrip(tmp_path):
    conn = init_db(tmp_path / "app.db")
    assert get_setting(conn, "last_run_at") is None
    set_setting(conn, "last_run_at", "2026-01-01T00:00:00")
    assert get_setting(conn, "last_run_at") == "2026-01-01T00:00:00"


def test_save_job_roundtrip(tmp_path):
    conn = init_db(tmp_path / "app.db")
    save_job(
        conn,
        {
            "id": "j1",
            "title": "Backend Dev",
            "company": "Acme",
            "url": "u1",
            "source": "linkedin",
            "location": "Remote",
            "score": 0.9,
            "match_reason": "python",
            "discovered_at": None,
        },
    )
    jobs = list_jobs(conn)
    assert len(jobs) == 1
    assert jobs[0]["title"] == "Backend Dev"
    assert jobs[0]["url"] == "u1"


def test_save_job_upserts_by_id(tmp_path):
    conn = init_db(tmp_path / "app.db")
    save_job(conn, {"id": "j1", "title": "Dev", "url": "u1"})
    save_job(conn, {"id": "j1", "title": "Dev v2", "url": "u1"})
    jobs = list_jobs(conn)
    assert len(jobs) == 1
    assert jobs[0]["title"] == "Dev v2"


def test_save_application_roundtrip(tmp_path):
    conn = init_db(tmp_path / "app.db")
    save_application(
        conn,
        {
            "id": "a1",
            "job_id": "j1",
            "resume_id": "r1",
            "run_id": "run-1",
            "status": "applied",
            "applied_at": None,
            "error_message": None,
            "raw_payload": None,
        },
    )
    from app.db import list_applications

    apps = list_applications(conn)
    assert len(apps) == 1
    assert apps[0]["status"] == "applied"


def test_save_contact_roundtrip(tmp_path):
    conn = init_db(tmp_path / "app.db")
    save_contact(
        conn,
        {
            "id": "c1",
            "name": "Bob",
            "email": "b@acme.com",
            "linkedin_url": "https://li/bob",
            "company": "Acme",
            "source": "gmail",
            "found_at": None,
        },
    )
    from app.db import list_contacts

    contacts = list_contacts(conn)
    assert len(contacts) == 1
    assert contacts[0]["email"] == "b@acme.com"


def test_save_message_roundtrip(tmp_path):
    conn = init_db(tmp_path / "app.db")
    save_message(
        conn,
        {
            "id": "m1",
            "contact_id": "c1",
            "channel": "email",
            "subject": "Hi",
            "body": "Hello",
            "status": "sent",
            "sent_at": None,
            "run_id": "run-1",
            "error_message": None,
            "to": "b@acme.com",
            "attachments": ["r.pdf"],
        },
    )
    from app.db import list_messages

    messages = list_messages(conn)
    assert len(messages) == 1
    assert messages[0]["subject"] == "Hi"
    assert messages[0]["channel"] == "email"
