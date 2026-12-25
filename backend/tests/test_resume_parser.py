"""Tests for resume parsing into a profile file + fixed answers."""

from app.resume_parser import (
    build_profile,
    load_fixed_answers,
    load_profile,
    parse_resume,
    save_profile,
)

SAMPLE = """
Jane Doe
jane.doe@example.com
Senior Python Developer with 6+ years of experience.
Skills: Python, FastAPI, PostgreSQL, Docker, AWS, React
Target role: Backend Engineer, Platform Engineer
Remote (India)
"""


def test_parse_resume_extracts_skills_email_years_locations():
    profile = parse_resume(SAMPLE)
    assert "python" in profile["skills"]
    assert "fastapi" in profile["skills"]
    assert "postgresql" in profile["skills"]
    assert profile["contact"]["email"] == "jane.doe@example.com"
    assert profile["experience_years"] == 6
    assert "remote" in profile["locations"]


def test_parse_resume_extracts_target_titles():
    profile = parse_resume(SAMPLE)
    assert "Backend Engineer" in profile["target_titles"]
    assert "Platform Engineer" in profile["target_titles"]


def test_parse_resume_handles_empty_text():
    profile = parse_resume("")
    assert profile["skills"] == []
    assert profile["experience_years"] is None


def test_load_fixed_answers_missing_file_returns_empty(tmp_path):
    assert load_fixed_answers(tmp_path / "nope.json") == {}


def test_load_fixed_answers_reads_json(tmp_path):
    path = tmp_path / "fixed.json"
    path.write_text('{"notice_period": "30 days", "work_authorization": "Citizen"}', encoding="utf-8")
    answers = load_fixed_answers(path)
    assert answers["notice_period"] == "30 days"
    assert answers["work_authorization"] == "Citizen"


def test_save_and_load_profile_roundtrip(tmp_path):
    path = tmp_path / "profile.json"
    profile = parse_resume(SAMPLE)
    save_profile(profile, path)
    loaded = load_profile(path)
    assert loaded["contact"]["email"] == "jane.doe@example.com"


def test_build_profile_includes_fixed_answers(tmp_path):
    fixed = tmp_path / "fixed.json"
    fixed.write_text('{"notice_period": "immediate"}', encoding="utf-8")
    profile_path = tmp_path / "profile.json"
    profile = build_profile(SAMPLE, fixed_answers_path=fixed, profile_path=profile_path)
    assert profile["fixed_answers"]["notice_period"] == "immediate"
    assert load_profile(profile_path) is not None


def test_load_profile_missing_returns_none(tmp_path):
    assert load_profile(tmp_path / "missing.json") is None
