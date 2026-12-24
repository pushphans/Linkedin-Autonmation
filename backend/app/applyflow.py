"""Apply flow helpers: resume verification, Easy Apply detection,
resume<->job matching, HR contact lookup, cold email drafting."""


def verify_resume(resume):
    """A resume is verifiable if it has content or a file path."""
    if not isinstance(resume, dict):
        return False
    return bool(resume.get("content") or resume.get("file_path"))


def is_easy_apply(job):
    """True if the job is an Easy Apply (flag or label)."""
    if not isinstance(job, dict):
        return False
    if job.get("easy_apply"):
        return True
    return "Easy Apply" in str(job.get("title") or "")


def _text(value):
    if value is None:
        return ""
    return str(value).lower()


def job_matches_resume(job, resume, keywords):
    """A job matches if any keyword appears in the job text or the resume text."""
    job_text = " ".join(
        _text(job.get(k)) for k in ("title", "company", "description", "requirements", "location")
    )
    resume_text = " ".join(_text(resume.get(k)) for k in ("content", "file_name"))
    for kw in keywords or []:
        kw = _text(kw)
        if not kw:
            continue
        if kw in job_text or kw in resume_text:
            return True
    return False


def select_jobs_for_resume(jobs, resume, keywords):
    """Return only the jobs that match the resume."""
    return [job for job in jobs or [] if job_matches_resume(job, resume, keywords)]


def find_hr_contact(company, contacts):
    """Find the first contact belonging to the company."""
    if not company:
        return None
    for contact in contacts or []:
        if contact.get("company") == company:
            return contact
    return None


def draft_cold_email(job, resume, contact):
    """Draft a cold email to the HR contact, with the resume attached."""
    to = contact.get("email") if contact else None
    subject = f"Opportunity: {job.get('title')}"
    body = (
        f"Hi {contact.get('name') if contact else 'there'},\n\n"
        f"I came across the {job.get('title')} role at {job.get('company')}.\n"
        f"I've attached my resume for more details.\n\nBest regards,\n"
        f"{resume.get('file_name') if resume else 'resume'}"
    )
    attachments = [resume.get("file_name")] if resume and resume.get("file_name") else []
    return {"to": to, "subject": subject, "body": body, "attachments": attachments}
