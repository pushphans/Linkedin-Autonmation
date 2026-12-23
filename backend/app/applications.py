"""Application helpers."""


def should_skip_application(applications, job_id, resume_id):
    """Return True if an application for `job_id` already exists for the
    same `resume_id` with status `applied` or `already_applied`.
    """
    for app in applications:
        if (
            app.get("job_id") == job_id
            and app.get("resume_id") == resume_id
            and app.get("status") in ("applied", "already_applied")
        ):
            return True
    return False
