"""External integrations — Gmail, Google Sheets, Apollo, LinkedIn.

Per the PRD these are real services; until credentials are configured (Phase 0)
each call raises `IntegrationUnavailableError` so the failure is reported rather
than worked around. The graph catches these per-source so a failure in one
workflow does not stop the other.

- Gmail: SMTP/IMAP with an app password (read job alerts, send outreach).
- Sheets: Google Sheets API with a service account (mirror).
- Apollo: Company Search / People Search / Enrichment (email only).
- LinkedIn: assist mode never touches the account; auto mode (Phase 4) would use
  Playwright in a local visible browser. No CAPTCHA bypass / stealth ever.
"""

import os

import smtplib
import ssl
from email.message import EmailMessage


class IntegrationUnavailableError(RuntimeError):
    """Raised when an external integration is not configured."""


def _gmail_creds():
    return os.environ.get("GMAIL_ADDRESS"), os.environ.get("GMAIL_APP_PASSWORD")


class GmailClient:
    def __init__(self, address=None, app_password=None):
        self.address = address
        self.app_password = app_password

    def _creds(self):
        addr = self.address or os.environ.get("GMAIL_ADDRESS")
        pw = self.app_password or os.environ.get("GMAIL_APP_PASSWORD")
        if not addr or not pw:
            raise IntegrationUnavailableError("Gmail not configured (GMAIL_ADDRESS / GMAIL_APP_PASSWORD)")
        return addr, pw

    def send(self, to, subject, body):
        addr, pw = self._creds()
        msg = EmailMessage()
        msg["From"] = addr
        msg["To"] = to
        msg["Subject"] = subject
        msg.set_content(body)
        context = ssl.create_default_context()
        with smtplib.SMTP_SSL("smtp.gmail.com", 465, context=context, timeout=20) as s:
            s.login(addr, pw)
            s.send_message(msg)
        return {"sent": True, "to": to}

    def search_job_alerts(self, query="from:jobalerts@linkedin.com", limit=50):
        """Read LinkedIn job-alert emails from the inbox (IMAP)."""
        addr, pw = self._creds()
        from imaplib import IMAP4_SSL

        with IMAP4_SSL("imap.gmail.com") as imap:
            imap.login(addr, pw)
            imap.select("INBOX")
            status, data = imap.search(None, query)
            if status != "OK":
                raise IntegrationUnavailableError("IMAP search failed")
            ids = data[0].split()[:limit]
            # Parsing of each message into {title, company, location, link} is done
            # by the LinkedIn workflow node; this returns the raw message ids.
            return [{"id": i.decode()} for i in ids]


class SheetsClient:
    def __init__(self, sheet_id=None, service_account_json=None):
        self.sheet_id = sheet_id or os.environ.get("GOOGLE_SHEET_ID")
        self.service_account_json = service_account_json or os.environ.get("GOOGLE_SERVICE_ACCOUNT_JSON")

    def upsert_rows(self, tab, rows):
        if not self.sheet_id or not self.service_account_json:
            raise IntegrationUnavailableError(
                "Google Sheets not configured (GOOGLE_SHEET_ID / GOOGLE_SERVICE_ACCOUNT_JSON)"
            )
        # Real Sheets API write goes here (service account JWT). Not exercised
        # until credentials exist (Phase 0 sheet write check).
        raise IntegrationUnavailableError("Google Sheets write not implemented until Phase 0 sheet check passes")


class ApolloClient:
    def __init__(self, api_key=None):
        self.api_key = api_key or os.environ.get("APOLLO_API_KEY")

    def _require(self):
        if not self.api_key:
            raise IntegrationUnavailableError("Apollo not configured (APOLLO_API_KEY)")

    def company_search(self, employees_min=11, employees_max=50, funding_within_days=180, titles=None):
        self._require()
        raise IntegrationUnavailableError("Apollo Company Search not implemented until Phase 0 Apollo check passes")

    def people_search(self, company_domain, roles=None):
        self._require()
        raise IntegrationUnavailableError("Apollo People Search not implemented until Phase 0 Apollo check passes")

    def enrich(self, contact):
        self._require()
        raise IntegrationUnavailableError("Apollo Enrichment not implemented until Phase 0 Apollo check passes")


class LinkedInClient:
    """assist mode never touches the account; auto mode is opt-in (Phase 4)."""

    def __init__(self, mode="assist", storage_state=None):
        self.mode = mode
        self.storage_state = storage_state or os.environ.get("LINKEDIN_STORAGE_STATE")

    def apply_easy(self, job, fixed_answers):
        if self.mode != "auto":
            # assist: never touches LinkedIn; the queue is prepared for the user.
            return {"applied": False, "mode": "assist", "queued": True}
        if not self.storage_state:
            raise IntegrationUnavailableError("LinkedIn auto mode requires LINKEDIN_STORAGE_STATE (hand login)")
        raise IntegrationUnavailableError("LinkedIn auto mode (Playwright) not implemented until Phase 4")

    def draft_note(self, contact):
        # Draft only — the user sends it. Never automated.
        return {"drafted": True, "contact": contact.get("linkedin_url")}
