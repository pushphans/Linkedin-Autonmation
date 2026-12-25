"""Match and draft — score each job 0-100 against the resume profile.

PRD: the LLM builds a structured profile and scores each job with a one-line
reason; threshold to act is 70. This module exposes:

- `score_job(job, profile, keywords)` — deterministic baseline scorer used in
  dry-run and tests (no API key required).
- `score_job_with_llm(job, profile, llm, keywords)` — LLM-backed scoring. The
  `llm` client is any callable `(prompt: str) -> str`; when it is None the
  deterministic scorer is used. The LLM must not invent candidate facts.
"""

from app.resume_parser import parse_resume  # re-exported for convenience

DEFAULT_THRESHOLD = 70


def _job_text(job):
    parts = [job.get("title"), job.get("location"), job.get("description") or "", job.get("company")]
    return " ".join(str(p) for p in parts if p).lower()


def score_job(job, profile, keywords=None):
    """Deterministic 0-100 score + one-line reason. Baseline for dry-run/tests."""
    text = _job_text(job)
    skills = [str(s).lower() for s in (profile.get("skills") or [])]
    titles = [str(t).lower() for t in (profile.get("target_titles") or [])]
    locations = [str(x).lower() for x in (profile.get("locations") or [])]

    score = 0
    reasons = []

    matched_titles = [t for t in titles if t and t in text]
    if matched_titles:
        score += 40
        reasons.append(f"title matches '{matched_titles[0]}'")

    matched_skills = [s for s in skills if s and s in text]
    if matched_skills:
        score += min(30, 10 * len(matched_skills))
        reasons.append(f"{len(matched_skills)} skill match(es)")

    job_loc = str(job.get("location") or "").lower()
    if job_loc and ("remote" in job_loc or any(loc in job_loc for loc in locations)):
        score += 20
        reasons.append("location match")

    for kw in keywords or []:
        if str(kw).lower() in text:
            score += 10
            reasons.append(f"keyword '{kw}'")
            break

    score = max(0, min(100, score))
    reason = "; ".join(reasons) if reasons else "no overlap with resume profile"
    return {"score": score, "reason": reason}


def score_job_with_llm(job, profile, llm=None, keywords=None):
    """Score via the LLM when a client is provided, else fall back to deterministic.

    The prompt asks for strict JSON {score, reason} and forbids inventing
    candidate facts. A malformed/failed LLM response falls back to the
    deterministic scorer so a run never crashes on scoring.
    """
    if llm is None:
        return score_job(job, profile, keywords)
    prompt = (
        "Score this job 0-100 against the candidate profile. Reply ONLY with JSON "
        '{"score": <int>, "reason": "<one line>"}. Do not invent candidate facts.\n'
        f"PROFILE: {profile}\nJOB: {job}\n"
    )
    try:
        import json

        raw = llm(prompt)
        data = json.loads(raw)
        score = int(data["score"])
        return {"score": max(0, min(100, score)), "reason": str(data.get("reason", ""))}
    except Exception:
        return score_job(job, profile, keywords)


def meets_threshold(result, threshold=DEFAULT_THRESHOLD):
    return result["score"] >= threshold
