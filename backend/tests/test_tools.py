"""Tests for tool stubs (external tools not configured yet)."""

import pytest

from app.tools import (
    ToolUnavailableError,
    apply_job_on_linkedin,
    find_linkedin_profiles,
    search_gmail,
    search_jobs,
    send_email_via_gmail,
    send_linkedin_dm,
)


def test_search_jobs_unavailable():
    with pytest.raises(ToolUnavailableError):
        search_jobs("python developer")


def test_apply_job_on_linkedin_unavailable():
    with pytest.raises(ToolUnavailableError):
        apply_job_on_linkedin({"url": "https://www.linkedin.com/jobs/1"}, {})


def test_send_email_via_gmail_unavailable():
    with pytest.raises(ToolUnavailableError):
        send_email_via_gmail("a@b.com", "Hi", "Hello")


def test_search_gmail_unavailable():
    with pytest.raises(ToolUnavailableError):
        search_gmail("from:acme.com")


def test_find_linkedin_profiles_unavailable():
    with pytest.raises(ToolUnavailableError):
        find_linkedin_profiles("Acme")


def test_send_linkedin_dm_unavailable():
    with pytest.raises(ToolUnavailableError):
        send_linkedin_dm("https://www.linkedin.com/in/x", "Hello")
