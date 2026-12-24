"""Reason node: match jobs to the resume."""

from app.applyflow import select_jobs_for_resume


def reason(state):
    resume = state.get("resume")
    if resume is None:
        return {"matches": [], "selected_jobs": [], "contacts": [], "messages": []}
    config = state.get("config") or {}
    keywords = config.get("keywords") or []
    jobs = state.get("jobs") or []
    selected = select_jobs_for_resume(jobs, resume, keywords)
    return {"matches": selected, "selected_jobs": selected}
