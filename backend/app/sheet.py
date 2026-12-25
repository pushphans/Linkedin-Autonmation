"""Google Sheet mirror — the Sheet is a mirror you act on (docs/08-sheet-mirror.md).

PostgreSQL is the source of truth; the Sheet reflects it and is where you approve
outreach, rescore jobs, and add lead domains. `DryRunSheetSync` records what would
be written (used in dry-run / tests); `GoogleSheetSync` writes via the Sheets API
(raises until Phase 0 sheet check passes).
"""


class SheetSync:
    def sync_jobs(self, jobs):
        raise NotImplementedError

    def sync_outreach(self, outreach_rows):
        raise NotImplementedError

    def sync_leads(self, companies):
        raise NotImplementedError

    def sync_runs(self, run):
        raise NotImplementedError


class DryRunSheetSync(SheetSync):
    """Records the rows that would be written to each tab (no external call)."""

    def __init__(self):
        self.written = []  # list of (tab, rows)

    def _write(self, tab, rows):
        self.written.append((tab, list(rows)))

    def sync_jobs(self, jobs):
        self._write("Jobs", jobs)

    def sync_outreach(self, outreach_rows):
        self._write("Outreach", outreach_rows)

    def sync_leads(self, companies):
        self._write("Leads", companies)

    def sync_runs(self, run):
        self._write("Runs", [run])


class GoogleSheetSync(SheetSync):
    def __init__(self, client):
        self.client = client

    def sync_jobs(self, jobs):
        self.client.upsert_rows("Jobs", jobs)

    def sync_outreach(self, outreach_rows):
        self.client.upsert_rows("Outreach", outreach_rows)

    def sync_leads(self, companies):
        self.client.upsert_rows("Leads", companies)

    def sync_runs(self, run):
        self.client.upsert_rows("Runs", [run])
