"""Tests for job deduplication.

Contract (docs/04-data-model.md, discover_jobs node): jobs are deduplicated
by URL; the first occurrence wins and order is preserved. Jobs without a
URL cannot be deduplicated and are all kept.
"""

from app.jobs import dedupe_jobs


def test_dedupe_jobs_removes_later_duplicate_urls():
    jobs = [
        {"url": "https://www.linkedin.com/jobs/1", "title": "Backend dev"},
        {"url": "https://www.linkedin.com/jobs/2", "title": "QA engineer"},
        {"url": "https://www.linkedin.com/jobs/1", "title": "Backend dev (duplicate)"},
    ]
    assert dedupe_jobs(jobs) == [
        {"url": "https://www.linkedin.com/jobs/1", "title": "Backend dev"},
        {"url": "https://www.linkedin.com/jobs/2", "title": "QA engineer"},
    ]


def test_dedupe_jobs_keeps_jobs_without_url():
    jobs = [{"title": "No URL A"}, {"title": "No URL B"}]
    assert dedupe_jobs(jobs) == [{"title": "No URL A"}, {"title": "No URL B"}]


def test_dedupe_jobs_empty_input():
    assert dedupe_jobs([]) == []
