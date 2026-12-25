"""Pipeline configuration — PRD defaults (docs/01-vision.md, docs/05-agent-workflow.md).

Values are proposed defaults, not platform-published safe limits. Environment
variables override the defaults so the same code runs in dry-run and live modes.
"""

import os


def _bool(name, default):
    return os.environ.get(name, str(default)).strip().lower() in ("1", "true", "yes", "on")


def _int(name, default):
    try:
        return int(os.environ.get(name, default))
    except (TypeError, ValueError):
        return default


def get_default_config():
    """Return the effective configuration (env overrides + PRD defaults)."""
    return {
        # Policy defaults
        "DRY_RUN": _bool("DRY_RUN", True),
        "LINKEDIN_MODE": os.environ.get("LINKEDIN_MODE", "assist"),  # assist | auto
        "MIN_SCORE": _int("MIN_SCORE", 70),
        # Caps (hold across all runs, counted from the database)
        "AUTO_EASY_APPLY_PER_DAY": _int("AUTO_EASY_APPLY_PER_DAY", 5),
        "OUTREACH_EMAILS_PER_DAY": _int("OUTREACH_EMAILS_PER_DAY", 10),
        "PEOPLE_PER_COMPANY_30D": _int("PEOPLE_PER_COMPANY_30D", 1),
        "FOLLOWUPS_PER_CONTACT": _int("FOLLOWUPS_PER_CONTACT", 1),
        "FOLLOWUP_AFTER_DAYS": _int("FOLLOWUP_AFTER_DAYS", 5),
        "APOLLO_ENRICHMENT_PER_DAY": _int("APOLLO_ENRICHMENT_PER_DAY", 3),
        # Discovery filters
        "KEYWORDS": [k.strip() for k in os.environ.get("KEYWORDS", "").split(",") if k.strip()],
        # Workflow B filters
        "EMPLOYEES_MIN": _int("EMPLOYEES_MIN", 11),
        "EMPLOYEES_MAX": _int("EMPLOYEES_MAX", 50),
        "FUNDING_WITHIN_DAYS": _int("FUNDING_WITHIN_DAYS", 180),
        "OUTREACH_DRAFT_MAX_WORDS": _int("OUTREACH_DRAFT_MAX_WORDS", 120),
        "OUTREACH_APPROVAL_REQUIRED": _bool("OUTREACH_APPROVAL_REQUIRED", True),
    }
