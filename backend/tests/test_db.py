"""Tests for the local SQLite database layer (Supabase ka fallback)."""

from app.db import (
    get_active_resume,
    get_setting,
    init_db,
    list_resumes,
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
