"""Tests for the policy gate — the PRD acceptance criteria live here."""

import pytest

from app import db
from app.config import get_default_config
from app.policy import PolicyGate


@pytest.fixture
def conn(tmp_path):
    return db.init_db(tmp_path / "app.db")


def gate(conn, **overrides):
    config = get_default_config()
    config.update(overrides)
    return PolicyGate(conn=conn, config=config)


def make_job(conn, score=80, apply_type="easy_apply", source="linkedin_alert", external_id="1"):
    return db.upsert_job(conn, source, external_id, title="Backend Engineer", score=score, apply_type=apply_type)


# ---------------------------------------------------------------- dry run

def test_dry_run_apply_is_allowed_but_marked_dry(conn):
    job = make_job(conn)
    d = gate(conn, DRY_RUN=True).evaluate_apply(job)
    assert d.allowed is True
    assert d.dry_run is True


def test_dry_run_outreach_is_allowed_but_marked_dry(conn):
    contact = db.upsert_contact(conn, "hr@acme.com", company_id=None)
    outreach = db.create_outreach(conn, contact["id"], "email", 1, approved=1)
    d = gate(conn, DRY_RUN=True).evaluate_outreach(contact, outreach)
    assert d.allowed is True
    assert d.dry_run is True


# ---------------------------------------------------------------- kill switch

def test_kill_switch_blocks_apply(conn):
    db.set_kill_switch(conn, True)
    job = make_job(conn)
    d = gate(conn, DRY_RUN=False).evaluate_apply(job)
    assert d.allowed is False
    assert "kill switch" in d.reason


def test_kill_switch_blocks_outreach(conn):
    db.set_kill_switch(conn, True)
    contact = db.upsert_contact(conn, "hr@acme.com")
    outreach = db.create_outreach(conn, contact["id"], "email", 1, approved=1)
    d = gate(conn, DRY_RUN=False).evaluate_outreach(contact, outreach)
    assert d.allowed is False


# ---------------------------------------------------------------- score threshold

def test_score_below_threshold_blocks(conn):
    job = make_job(conn, score=69)
    d = gate(conn, DRY_RUN=False).evaluate_apply(job)
    assert d.allowed is False
    assert "score" in d.reason


def test_score_at_threshold_allowed(conn):
    job = make_job(conn, score=70)
    d = gate(conn, DRY_RUN=False).evaluate_apply(job)
    assert d.allowed is True


# ---------------------------------------------------------------- duplicates

def test_already_applied_blocks(conn):
    job = make_job(conn)
    db.create_application(conn, job["id"], status="applied")
    d = gate(conn, DRY_RUN=False).evaluate_apply(job)
    assert d.allowed is False
    assert "already applied" in d.reason


def test_outreach_already_sent_blocks(conn):
    contact = db.upsert_contact(conn, "hr@acme.com")
    outreach = db.create_outreach(conn, contact["id"], "email", 1, approved=1, status="sent")
    d = gate(conn, DRY_RUN=False).evaluate_outreach(contact, outreach)
    assert d.allowed is False
    assert "already sent" in d.reason


# ---------------------------------------------------------------- caps across runs

def test_auto_apply_daily_cap_holds_across_runs(conn):
    # Fill the daily cap with applications for other jobs (applied today).
    for i in range(5):
        job = make_job(conn, external_id=f"fill-{i}")
        db.create_application(conn, job["id"], status="applied", applied_at=db._now())
    # A fresh job in auto mode must now be blocked by the cap.
    new_job = make_job(conn, external_id="fresh")
    d = gate(conn, DRY_RUN=False, LINKEDIN_MODE="auto").evaluate_apply(new_job)
    assert d.allowed is False
    assert "cap" in d.reason


def test_auto_apply_under_cap_allowed(conn):
    for i in range(4):
        job = make_job(conn, external_id=f"fill-{i}")
        db.create_application(conn, job["id"], status="applied", applied_at=db._now())
    new_job = make_job(conn, external_id="fresh")
    d = gate(conn, DRY_RUN=False, LINKEDIN_MODE="auto").evaluate_apply(new_job)
    assert d.allowed is True


def test_assist_mode_ignores_auto_apply_cap(conn):
    # Assist mode never submits, so the auto-apply cap does not block prepare-only.
    for i in range(5):
        job = make_job(conn, external_id=f"fill-{i}")
        db.create_application(conn, job["id"], status="applied", applied_at=db._now())
    new_job = make_job(conn, external_id="fresh")
    d = gate(conn, DRY_RUN=False, LINKEDIN_MODE="assist").evaluate_apply(new_job)
    assert d.allowed is True


# ---------------------------------------------------------------- approval

def test_unapproved_outreach_held_for_review(conn):
    contact = db.upsert_contact(conn, "hr@acme.com")
    outreach = db.create_outreach(conn, contact["id"], "email", 1, approved=0)
    d = gate(conn, DRY_RUN=False, OUTREACH_APPROVAL_REQUIRED=True).evaluate_outreach(contact, outreach)
    assert d.allowed is False
    assert d.hold_for_review is True


def test_approved_outreach_allowed(conn):
    contact = db.upsert_contact(conn, "hr@acme.com")
    outreach = db.create_outreach(conn, contact["id"], "email", 1, approved=1)
    d = gate(conn, DRY_RUN=False, OUTREACH_APPROVAL_REQUIRED=True).evaluate_outreach(contact, outreach)
    assert d.allowed is True


# ---------------------------------------------------------------- suppression

def test_suppressed_contact_blocks_outreach(conn):
    db.add_suppression(conn, email="hr@acme.com", reason="bounce")
    contact = db.upsert_contact(conn, "hr@acme.com")
    outreach = db.create_outreach(conn, contact["id"], "email", 1, approved=1)
    d = gate(conn, DRY_RUN=False).evaluate_outreach(contact, outreach)
    assert d.allowed is False
    assert "suppressed" in d.reason


# ---------------------------------------------------------------- outreach caps

def _sent_outreach(conn, contact, company_id=None, step=1):
    return db.create_outreach(
        conn, contact["id"], "email", step, approved=1, status="sent", sent_at=db._now()
    )


def test_outreach_daily_cap(conn):
    for i in range(10):
        c = db.upsert_contact(conn, f"p{i}@x.com")
        _sent_outreach(conn, c)
    new_contact = db.upsert_contact(conn, "fresh@x.com")
    draft = db.create_outreach(conn, new_contact["id"], "email", 1, approved=1)
    d = gate(conn, DRY_RUN=False, OUTREACH_EMAILS_PER_DAY=10).evaluate_outreach(new_contact, draft)
    assert d.allowed is False
    assert "daily outreach cap" in d.reason


def test_per_company_cap_blocks_new_person(conn):
    company = db.upsert_company(conn, "acme.com")
    first = db.upsert_contact(conn, "a@acme.com", company_id=company["id"])
    _sent_outreach(conn, first, company_id=company["id"])
    second = db.upsert_contact(conn, "b@acme.com", company_id=company["id"])
    draft = db.create_outreach(conn, second["id"], "email", 1, approved=1)
    d = gate(conn, DRY_RUN=False, PEOPLE_PER_COMPANY_30D=1).evaluate_outreach(second, draft, company_domain="acme.com")
    assert d.allowed is False
    assert "per-company" in d.reason


def test_followup_cap_blocks_second_followup(conn):
    contact = db.upsert_contact(conn, "hr@acme.com")
    # one follow-up already sent (step 2)
    _sent_outreach(conn, contact, step=2)
    draft = db.create_outreach(conn, contact["id"], "email", 3, approved=1)
    d = gate(conn, DRY_RUN=False, FOLLOWUPS_PER_CONTACT=1).evaluate_outreach(contact, draft)
    assert d.allowed is False
    assert "follow-up cap" in d.reason
