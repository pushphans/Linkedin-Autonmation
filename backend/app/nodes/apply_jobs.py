"""Apply jobs node: Easy Apply jobs are applied via the tool."""

import uuid
from datetime import datetime

from app import tools
from app.applyflow import is_easy_apply


def apply_jobs(state):
    resume = state.get("resume")
    applications = []
    for job in state.get("selected_jobs", []):
        if not is_easy_apply(job):
            continue
        try:
            tools.apply_job_on_linkedin(job, resume)
        except tools.ToolUnavailableError:
            continue
        applications.append(
            {
                "id": str(uuid.uuid4()),
                "job_id": job.get("id"),
                "resume_id": resume.get("id") if resume else None,
                "run_id": state.get("run_id"),
                "status": "applied",
                "applied_at": datetime.now().isoformat(),
                "error_message": None,
                "raw_payload": job,
            }
        )
    return {"applications": applications}
