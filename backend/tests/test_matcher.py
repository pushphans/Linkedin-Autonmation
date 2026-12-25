"""Tests for job scoring against the resume profile."""

from app.matcher import meets_threshold, score_job, score_job_with_llm

PROFILE = {
    "skills": ["python", "fastapi", "postgres"],
    "target_titles": ["Backend Engineer"],
    "locations": ["remote"],
}


def test_high_match_scores_above_threshold():
    job = {"title": "Backend Engineer", "location": "Remote", "description": "Python, FastAPI, PostgreSQL"}
    result = score_job(job, PROFILE)
    assert result["score"] >= 70
    assert meets_threshold(result)
    assert result["reason"]


def test_no_match_scores_low():
    job = {"title": "Registered Nurse", "location": "Berlin", "description": "patient care"}
    result = score_job(job, PROFILE)
    assert result["score"] < 70
    assert not meets_threshold(result)


def test_score_is_clamped_0_100():
    job = {"title": "Backend Engineer Python FastAPI Postgres", "location": "Remote", "description": "x"}
    result = score_job(job, PROFILE, keywords=["backend"])
    assert 0 <= result["score"] <= 100


def test_empty_profile_and_job_is_safe():
    result = score_job({}, {})
    assert 0 <= result["score"] <= 100
    assert isinstance(result["reason"], str)


def test_llm_scorer_used_when_client_provided():
    job = {"title": "Backend Engineer"}
    result = score_job_with_llm(job, PROFILE, llm=lambda prompt: '{"score": 88, "reason": "strong match"}')
    assert result == {"score": 88, "reason": "strong match"}


def test_llm_falls_back_on_bad_response():
    job = {"title": "Backend Engineer", "description": "Python"}
    result = score_job_with_llm(job, PROFILE, llm=lambda prompt: "not json")
    # falls back to deterministic scorer, still a valid result
    assert 0 <= result["score"] <= 100
    assert result["reason"]


def test_llm_none_uses_deterministic():
    job = {"title": "Backend Engineer", "description": "Python"}
    assert score_job_with_llm(job, PROFILE, llm=None) == score_job(job, PROFILE)
