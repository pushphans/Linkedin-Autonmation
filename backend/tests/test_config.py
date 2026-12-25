"""Tests for PRD configuration defaults and env overrides."""

from app.config import get_default_config


def test_defaults_match_prd():
    cfg = get_default_config()
    assert cfg["DRY_RUN"] is True
    assert cfg["LINKEDIN_MODE"] == "assist"
    assert cfg["MIN_SCORE"] == 70
    assert cfg["AUTO_EASY_APPLY_PER_DAY"] == 5
    assert cfg["OUTREACH_EMAILS_PER_DAY"] == 10
    assert cfg["PEOPLE_PER_COMPANY_30D"] == 1
    assert cfg["FOLLOWUPS_PER_CONTACT"] == 1
    assert cfg["FOLLOWUP_AFTER_DAYS"] == 5
    assert cfg["APOLLO_ENRICHMENT_PER_DAY"] == 3


def test_env_overrides(monkeypatch):
    monkeypatch.setenv("DRY_RUN", "false")
    monkeypatch.setenv("LINKEDIN_MODE", "auto")
    monkeypatch.setenv("MIN_SCORE", "80")
    monkeypatch.setenv("KEYWORDS", "python, flutter")
    cfg = get_default_config()
    assert cfg["DRY_RUN"] is False
    assert cfg["LINKEDIN_MODE"] == "auto"
    assert cfg["MIN_SCORE"] == 80
    assert cfg["KEYWORDS"] == ["python", "flutter"]


def test_invalid_int_falls_back(monkeypatch):
    monkeypatch.setenv("MIN_SCORE", "not-a-number")
    assert get_default_config()["MIN_SCORE"] == 70
