"""Tests for default configuration (ingest node settings)."""

from app.config import get_default_config


def test_get_default_config_values():
    assert get_default_config() == {
        "max_applies_per_day": 5,
        "dry_run": False,
        "keywords": [],
    }
