"""Default configuration for the pipeline."""


def get_default_config():
    return {
        "max_applies_per_day": 5,
        "dry_run": False,
        "keywords": [],
    }
