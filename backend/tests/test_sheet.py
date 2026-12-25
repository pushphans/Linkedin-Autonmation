"""Tests for the Sheet mirror (dry-run sync records what would be written)."""

from app.sheet import DryRunSheetSync


def test_dry_run_sync_records_jobs_outreach_leads_runs():
    sync = DryRunSheetSync()
    sync.sync_jobs([{"title": "Dev"}])
    sync.sync_outreach([{"subject": "Hi"}])
    sync.sync_leads([{"domain": "acme.com"}])
    sync.sync_runs({"id": "run-1"})
    tabs = [tab for tab, _ in sync.written]
    assert tabs == ["Jobs", "Outreach", "Leads", "Runs"]
    assert sync.written[0][1] == [{"title": "Dev"}]


def test_dry_run_sync_starts_empty():
    assert DryRunSheetSync().written == []
