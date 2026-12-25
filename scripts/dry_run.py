#!/usr/bin/env python3
"""Dry run — execute the pipeline with DRY_RUN=true and print what it would do.

Sends and submits nothing. Seeds a demo job + resume profile in a temp database,
runs the graph, and prints the policy-gate decisions so you can verify behaviour
before going live (PRD acceptance: "A dry run sends and submits nothing, and logs
what it would have done.").

Run: python scripts/dry_run.py
"""

import json
import os
import sys
import tempfile

# Force dry run + isolated temp storage before importing the app.
_tmp = tempfile.mkdtemp(prefix="jobapp-dryrun-")
os.environ["DB_PATH"] = os.path.join(_tmp, "app.db")
os.environ["DRY_RUN"] = "true"
os.environ["RESUME_PROFILE"] = os.path.join(_tmp, "profile.json")
os.environ["FIXED_ANSWERS"] = os.path.join(_tmp, "fixed_answers.json")
for var in ("GMAIL_ADDRESS", "GMAIL_APP_PASSWORD", "APOLLO_API_KEY",
            "GOOGLE_SHEET_ID", "GOOGLE_SERVICE_ACCOUNT_JSON", "LINKEDIN_STORAGE_STATE"):
    os.environ.pop(var, None)

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))

from app import db
from app.graph import graph


def main():
    db.init_db(os.environ["DB_PATH"])
    with open(os.environ["RESUME_PROFILE"], "w", encoding="utf-8") as f:
        json.dump(
            {
                "skills": ["python", "fastapi", "postgres"],
                "target_titles": ["Backend Engineer"],
                "locations": ["remote"],
                "contact": {"email": "jane@example.com"},
            },
            f,
        )

    conn = db.get_connection()
    company = db.upsert_company(conn, "acme.com", name="Acme", employees_max=40, funding_stage="Series A")
    db.upsert_contact(conn, "hr@acme.com", company_id=company["id"], name="HR Acme")
    db.upsert_job(
        conn, "linkedin_alert", "demo-1",
        title="Backend Engineer", location="Remote",
        description="Python FastAPI PostgreSQL",
        apply_type="external", company_id=company["id"],
    )
    db.create_run(conn, "dry-run-1")

    result = graph.invoke({"run_id": "dry-run-1", "trigger": "dry_run"})

    print("=== DRY RUN ===")
    print("Run status:", db.get_run(conn, "dry-run-1")["status"])
    print("\nWhat it would have done:")
    for line in result.get("logs", []):
        print("  -", line)
    print("\nRecorded errors (unconfigured integrations are reported, not worked around):")
    for err in db.get_run(conn, "dry-run-1")["errors"]:
        print("  -", err)

    applied = [a for a in db.list_applications(conn) if a["status"] == "applied"]
    sent = [o for o in db.list_outreach(conn) if o["status"] == "sent"]
    print(f"\nApplied: {len(applied)} (must be 0) | Emails sent: {len(sent)} (must be 0)")
    if applied or sent:
        print("DRY RUN VIOLATION: something was submitted/sent!")
        return 1
    print("OK: dry run sent and submitted nothing.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
