"""Policy gate — every outgoing action passes here before it leaves the system.

Implements the PRD limits (docs/01-vision.md, docs/05-agent-workflow.md):
dry run, kill switch, score threshold, duplicates, daily/per-company caps,
follow-up rules, approval, and the suppression list. Caps hold across all runs
(counted from the database), not per run.
"""

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Optional

from app import db


def _today_start():
    return datetime.now().replace(hour=0, minute=0, second=0, microsecond=0).isoformat(timespec="seconds")


def _days_ago(n):
    return (datetime.now() - timedelta(days=n)).isoformat(timespec="seconds")


@dataclass
class Decision:
    allowed: bool
    reason: str
    dry_run: bool = False
    hold_for_review: bool = False


@dataclass
class PolicyGate:
    conn: object
    config: dict
    # counts captured for reporting
    _suppressed: list = field(default_factory=list)

    # ------------------------------------------------------------- apply (LinkedIn)

    def evaluate_apply(self, job):
        """Decide whether a job may be applied to (Easy Apply, auto mode)."""
        if db.get_kill_switch(self.conn):
            return Decision(False, "kill switch is on")

        score = job.get("score") or 0
        min_score = self.config.get("MIN_SCORE", 70)
        if score < min_score:
            return Decision(False, f"score {score} < {min_score}")

        # Duplicate: already applied (or already applied in a previous run).
        existing = db.get_application_by_job(self.conn, job["id"])
        if existing and existing.get("status") in ("applied", "already_applied"):
            return Decision(False, "already applied")

        # Auto Easy Apply cap (only relevant in auto mode; assist never submits).
        mode = self.config.get("LINKEDIN_MODE", "assist")
        if mode == "auto" and job.get("apply_type") == "easy_apply":
            cap = self.config.get("AUTO_EASY_APPLY_PER_DAY", 5)
            applied_today = db.count_applications_since(self.conn, _today_start())
            if applied_today >= cap:
                return Decision(False, f"daily auto-apply cap reached ({cap})")

        if self.config.get("DRY_RUN", True):
            return Decision(True, "dry run: would prepare application", dry_run=True)
        return Decision(True, "ok")

    # ------------------------------------------------------------- outreach (email)

    def evaluate_outreach(self, contact, outreach, company_domain=None):
        """Decide whether an outreach message may be sent."""
        if db.get_kill_switch(self.conn):
            return Decision(False, "kill switch is on")

        # Suppression list (opt-outs / bounces) — never contact again.
        domain = company_domain or _domain_from_email(contact.get("email"))
        if db.is_suppressed(self.conn, email=contact.get("email"), domain=domain):
            return Decision(False, "suppressed")

        # Duplicate send: this outreach row was already sent.
        if outreach.get("status") == "sent":
            return Decision(False, "already sent")

        # Approval gate: unapproved emails are never sent while approval is on.
        if self.config.get("OUTREACH_APPROVAL_REQUIRED", True) and not outreach.get("approved"):
            return Decision(False, "awaiting approval", hold_for_review=True)

        is_followup = (outreach.get("sequence_step") or 1) > 1

        # Follow-up cap: at most N follow-ups per contact.
        followup_cap = self.config.get("FOLLOWUPS_PER_CONTACT", 1)
        if is_followup:
            followups = db.count_followups_for_contact(self.conn, contact["id"])
            if followups >= followup_cap:
                return Decision(False, f"follow-up cap reached ({followup_cap})")

        # Daily outreach email cap.
        daily_cap = self.config.get("OUTREACH_EMAILS_PER_DAY", 10)
        sent_today = db.count_outreach_sent_since(self.conn, _today_start())
        if sent_today >= daily_cap:
            return Decision(False, f"daily outreach cap reached ({daily_cap})")

        # Per-company 30-day cap: one person per company (new contacts only).
        per_company_cap = self.config.get("PEOPLE_PER_COMPANY_30D", 1)
        company_id = contact.get("company_id")
        if company_id and not is_followup:
            emailed = db.count_outreach_for_company_since(self.conn, company_id, _days_ago(30))
            if emailed >= per_company_cap:
                return Decision(False, f"per-company 30d cap reached ({per_company_cap})")

        if self.config.get("DRY_RUN", True):
            return Decision(True, "dry run: would send outreach", dry_run=True)
        return Decision(True, "ok")


def _domain_from_email(email):
    if not email or "@" not in email:
        return None
    return email.split("@", 1)[1].lower()
