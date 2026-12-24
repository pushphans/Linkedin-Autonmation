"""Outreach node: non-Easy-Apply jobs get a cold email to the HR contact."""

import uuid
from datetime import datetime

from app import db
from app import tools
from app.applyflow import draft_cold_email, find_hr_contact, is_easy_apply


def outreach(state):
    resume = state.get("resume")
    messages = []
    contacts = []
    if resume is not None:
        conn = db.get_connection()
        contacts = db.list_contacts(conn)
        for job in state.get("selected_jobs", []):
            if is_easy_apply(job):
                continue
            contact = find_hr_contact(job.get("company"), contacts)
            if contact is None:
                continue
            email = draft_cold_email(job, resume, contact)
            status = "draft"
            try:
                tools.send_email_via_gmail(email["to"], email["subject"], email["body"])
                status = "sent"
            except tools.ToolUnavailableError:
                pass
            messages.append(
                {
                    "id": str(uuid.uuid4()),
                    "contact_id": contact.get("id"),
                    "channel": "email",
                    "subject": email["subject"],
                    "body": email["body"],
                    "to": email["to"],
                    "status": status,
                    "sent_at": datetime.now().isoformat() if status == "sent" else None,
                    "run_id": state.get("run_id"),
                    "error_message": None,
                    "attachments": email["attachments"],
                }
            )
    return {"messages": messages, "contacts": contacts}
