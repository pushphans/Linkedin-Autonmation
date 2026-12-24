"""CSV export for applied jobs (local; later shift to Google Sheets)."""

import csv

COLUMNS = ["id", "job_id", "status", "applied_at", "run_id"]


def export_applied_jobs_csv(path, rows):
    """Write applied job/application rows to a CSV file."""
    with open(path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=COLUMNS)
        writer.writeheader()
        for row in rows:
            writer.writerow({key: row.get(key) for key in COLUMNS})
    return path
