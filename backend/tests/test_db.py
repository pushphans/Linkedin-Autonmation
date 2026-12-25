"""Tests for the new data layer (PRD schema: companies/jobs/contacts/applications/outreach/runs/suppression)."""

import pytest

from app import db


@pytest.fixture
def conn(tmp_path):
    return db.init_db(tmp_path / "app.db")


def test_schema_creates_all_tables(conn):
    names = {r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")}
    assert {
        "companies", "jobs", "contacts", "applications", "outreach", "runs", "suppression", "settings",
    } <= names


def test_upsert_company_dedupes_by_domain(conn):
    c1 = db.upsert_company(conn, "acme.com", name="Acme")
    c2 = db.upsert_company(conn, "acme.com", name="Acme Inc")
    assert c1["id"] == c2["id"]
    assert c2["name"] == "Acme Inc"
    assert len(db.list_companies(conn)) == 1


def test_upsert_job_dedupes_by_source_external_id(conn):
    j1 = db.upsert_job(conn, "linkedin_alert", "123", title="Dev")
    j2 = db.upsert_job(conn, "linkedin_alert", "123", title="Dev v2")
    assert j1["id"] == j2["id"]
    assert j2["title"] == "Dev v2"
    # same external_id but different source is a different job
    db.upsert_job(conn, "apollo", "123", title="Dev")
    assert len(db.list_jobs(conn)) == 2


def test_application_unique_per_job(conn):
    job = db.upsert_job(conn, "linkedin_alert", "1", title="Dev")
    a1 = db.create_application(conn, job["id"], status="prepared")
    a2 = db.create_application(conn, job["id"], status="prepared")
    assert a1["id"] == a2["id"]
    assert len(db.list_applications(conn)) == 1


def test_outreach_unique_per_contact_channel_step(conn):
    contact = db.upsert_contact(conn, "hr@acme.com", name="HR")
    o1 = db.create_outreach(conn, contact["id"], "email", 1, subject="Hi")
    o2 = db.create_outreach(conn, contact["id"], "email", 1, subject="Hi")
    assert o1["id"] == o2["id"]
    # a follow-up (step 2) is a distinct row
    o3 = db.create_outreach(conn, contact["id"], "email", 2, subject="Following up")
    assert o3["id"] != o1["id"]


def test_run_lifecycle_and_active_lock(conn):
    run = db.create_run(conn, "run-1")
    assert run["status"] == "running"
    assert db.has_active_run(conn) is True
    db.finish_run(conn, "run-1", "completed", found=3, applied=1, emailed=2, errors=[])
    assert db.has_active_run(conn) is False
    got = db.get_run(conn, "run-1")
    assert got["status"] == "completed"
    assert got["found"] == 3
    assert got["errors"] == []


def test_suppression_by_email_and_domain(conn):
    db.add_suppression(conn, email="bad@acme.com", reason="bounce")
    db.add_suppression(conn, domain="spam.com", reason="optout")
    assert db.is_suppressed(conn, email="bad@acme.com") is True
    assert db.is_suppressed(conn, domain="spam.com") is True
    assert db.is_suppressed(conn, email="ok@good.com", domain="good.com") is False


def test_kill_switch_roundtrip(conn):
    assert db.get_kill_switch(conn) is False
    db.set_kill_switch(conn, True)
    assert db.get_kill_switch(conn) is True
    db.set_kill_switch(conn, False)
    assert db.get_kill_switch(conn) is False


def test_caps_counting(conn):
    job = db.upsert_job(conn, "linkedin_alert", "1", title="Dev")
    db.create_application(conn, job["id"], status="applied", applied_at=db._now())
    assert db.count_applications_since(conn, "2000-01-01T00:00:00") == 1

    contact = db.upsert_contact(conn, "hr@acme.com")
    db.create_outreach(conn, contact["id"], "email", 1, status="sent", sent_at=db._now())
    assert db.count_outreach_sent_since(conn, "2000-01-01T00:00:00") == 1

    db.create_outreach(conn, contact["id"], "email", 2, status="sent", sent_at=db._now())
    assert db.count_followups_for_contact(conn, contact["id"]) == 1


def test_enrichment_today_counter(conn):
    contact = db.upsert_contact(conn, "hr@acme.com")
    assert db.count_enrichment_today(conn) == 0
    db.mark_contact_enriched(conn, contact["id"])
    assert db.count_enrichment_today(conn) == 1
