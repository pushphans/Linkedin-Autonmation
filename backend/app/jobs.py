"""Job helpers."""


def dedupe_jobs(jobs):
    """Deduplicate jobs by URL (first occurrence wins, order preserved).

    Jobs without a URL cannot be deduplicated and are all kept.
    """
    seen = set()
    result = []
    for job in jobs:
        url = job.get("url")
        if url is None:
            result.append(job)
            continue
        if url in seen:
            continue
        seen.add(url)
        result.append(job)
    return result
