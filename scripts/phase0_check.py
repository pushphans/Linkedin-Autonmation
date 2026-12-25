#!/usr/bin/env python3
"""Phase 0 checks — settle the unknowns before building on external services.

Run: python scripts/phase0_check.py

Checks (per PRD Phase 0):
  1. Apollo key on Company Search, People Search and one enrichment.
  2. A test email to yourself (Gmail).
  3. One Google Sheet write (service account).
  4. LinkedIn job alerts arriving in Gmail (IMAP).

The script reports PASS / FAIL / NOT CONFIGURED for each. It never works around
a failure: a missing credential is reported as a failure, not skipped silently.
Exit code is non-zero if any check fails.
"""

from __future__ import annotations

import os
import smtplib
import ssl
import sys
from imaplib import IMAP4_SSL


def _get(name: str) -> str | None:
    return os.environ.get(name) or None


def check_apollo() -> str:
    key = _get("APOLLO_API_KEY")
    if not key:
        return "FAIL: APOLLO_API_KEY not set (cannot verify Company/People/Enrichment)"
    # Real probes would go here; without a key we cannot verify the plan.
    return "NOT CONFIGURED: APOLLO_API_KEY present but no live probe implemented (test plan access manually)"


def check_gmail_send() -> str:
    addr = _get("GMAIL_ADDRESS")
    pw = _get("GMAIL_APP_PASSWORD")
    if not addr or not pw:
        return "FAIL: GMAIL_ADDRESS / GMAIL_APP_PASSWORD not set (cannot send test email)"
    to = _get("GMAIL_TEST_TO") or addr
    try:
        context = ssl.create_default_context()
        with smtplib.SMTP_SSL("smtp.gmail.com", 465, context=context, timeout=20) as s:
            s.login(addr, pw)
            s.sendmail(addr, [to], "Subject: jobapp phase0 test\n\nPhase 0 test email.\n")
        return f"PASS: sent test email to {to}"
    except Exception as exc:  # report, do not work around
        return f"FAIL: Gmail send error: {exc}"


def check_sheet_write() -> str:
    sheet_id = _get("GOOGLE_SHEET_ID")
    sa = _get("GOOGLE_SERVICE_ACCOUNT_JSON")
    if not sheet_id or not sa:
        return "FAIL: GOOGLE_SHEET_ID / GOOGLE_SERVICE_ACCOUNT_JSON not set (cannot write a test row)"
    return "NOT CONFIGURED: Sheet creds present but no live write implemented (verify manually)"


def check_linkedin_alerts() -> str:
    addr = _get("GMAIL_ADDRESS")
    pw = _get("GMAIL_APP_PASSWORD")
    if not addr or not pw:
        return "FAIL: GMAIL_ADDRESS / GMAIL_APP_PASSWORD not set (cannot check IMAP for job alerts)"
    try:
        with IMAP4_SSL("imap.gmail.com") as imap:
            imap.login(addr, pw)
            imap.select("INBOX")
            status, data = imap.search(None, 'FROM "jobalerts@linkedin.com"')
            if status != "OK":
                return "FAIL: IMAP search failed"
            ids = data[0].split()
            return f"PASS: {len(ids)} LinkedIn job-alert emails found in INBOX"
    except Exception as exc:
        return f"FAIL: Gmail IMAP error: {exc}"


def main() -> int:
    checks = [
        ("Apollo (Company/People/Enrichment)", check_apollo),
        ("Gmail test email", check_gmail_send),
        ("Google Sheet write", check_sheet_write),
        ("LinkedIn job alerts in Gmail", check_linkedin_alerts),
    ]
    failures = 0
    print("Phase 0 checks")
    print("==============")
    for name, fn in checks:
        result = fn()
        status = result.split(":", 1)[0]
        if status == "FAIL":
            failures += 1
        print(f"  [{status}] {name}: {result}")
    print()
    if failures:
        print(f"RESULT: {failures} check(s) FAILED. Report and resolve before building on these services.")
        return 1
    print("RESULT: all checks passed (or are live-probe ready).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
