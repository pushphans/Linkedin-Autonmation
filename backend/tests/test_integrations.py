"""Tests for external integrations — they report unconfigured, never work around."""

import pytest

from app.integrations import (
    ApolloClient,
    GmailClient,
    IntegrationUnavailableError,
    LinkedInClient,
    SheetsClient,
)


@pytest.fixture(autouse=True)
def no_creds(monkeypatch):
    for var in (
        "GMAIL_ADDRESS", "GMAIL_APP_PASSWORD", "GOOGLE_SHEET_ID",
        "GOOGLE_SERVICE_ACCOUNT_JSON", "APOLLO_API_KEY", "LINKEDIN_STORAGE_STATE",
    ):
        monkeypatch.delenv(var, raising=False)


def test_gmail_send_raises_when_unconfigured():
    with pytest.raises(IntegrationUnavailableError):
        GmailClient().send("a@b.com", "s", "b")


def test_gmail_search_raises_when_unconfigured():
    with pytest.raises(IntegrationUnavailableError):
        GmailClient().search_job_alerts()


def test_sheets_raises_when_unconfigured():
    with pytest.raises(IntegrationUnavailableError):
        SheetsClient().upsert_rows("Jobs", [])


def test_apollo_raises_when_unconfigured():
    with pytest.raises(IntegrationUnavailableError):
        ApolloClient().company_search()
    with pytest.raises(IntegrationUnavailableError):
        ApolloClient().people_search("acme.com")
    with pytest.raises(IntegrationUnavailableError):
        ApolloClient().enrich({"email": "a@b.com"})


def test_linkedin_assist_mode_does_not_touch_account():
    client = LinkedInClient(mode="assist")
    result = client.apply_easy({"id": "j1"}, {})
    assert result == {"applied": False, "mode": "assist", "queued": True}


def test_linkedin_auto_mode_requires_storage_state():
    client = LinkedInClient(mode="auto")
    with pytest.raises(IntegrationUnavailableError):
        client.apply_easy({"id": "j1"}, {})


def test_linkedin_draft_note_is_draft_only():
    client = LinkedInClient(mode="assist")
    result = client.draft_note({"linkedin_url": "https://linkedin.com/in/x"})
    assert result["drafted"] is True
