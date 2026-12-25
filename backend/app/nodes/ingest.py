"""Ingest node: load the resume profile + fixed-answers file and config."""

import os

from app.config import get_default_config
from app.resume_parser import load_fixed_answers, load_profile

PROFILE_PATH = "backend/data/profile.json"
FIXED_ANSWERS_PATH = "backend/data/fixed_answers.json"


def ingest(state):
    config = get_default_config()
    profile = load_profile(os.environ.get("RESUME_PROFILE", PROFILE_PATH))
    fixed = load_fixed_answers(os.environ.get("FIXED_ANSWERS", FIXED_ANSWERS_PATH))
    errors = []
    if profile is None:
        errors.append("no resume profile found; parse the resume first")
        profile = {}
    return {"config": config, "profile": profile, "fixed_answers": fixed, "errors": errors}
