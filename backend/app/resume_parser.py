"""Resume parsing into a structured profile file + fixed-answers file.

PRD Workflow A step 1-2: parse the resume into a profile (skills, experience,
projects, target titles, locations) that you review once, and keep a second file
of fixed answers (notice period, work authorization, expected pay). The LLM must
never invent facts about the candidate — only these files are authoritative.

This module provides a deterministic parser (used in dry-run / tests) and an
optional LLM-backed parser. The profile is stored as JSON on disk.
"""

import json
import re
from pathlib import Path

# Curated keyword lists for the deterministic parser. The LLM path produces a
# richer profile; these give a usable baseline without an API key.
SKILL_KEYWORDS = [
    "python", "java", "javascript", "typescript", "go", "rust", "c++", "sql",
    "react", "node", "django", "fastapi", "flask", "spring", "docker", "kubernetes",
    "aws", "gcp", "azure", "terraform", "postgres", "postgresql", "mysql", "mongodb",
    "redis", "kafka", "graphql", "rest", "git", "ci/cd", "machine learning",
    "data analysis", "flutter", "dart", "swift", "kotlin",
]

LOCATION_HINTS = [
    "remote", "bengaluru", "bangalore", "hyderabad", "pune", "chennai", "delhi",
    "mumbai", "noida", "gurgaon", "san francisco", "new york", "london", "berlin",
    "amsterdam", "singapore", "dubai", "toronto", "india", "usa", "united states",
]

_EMAIL_RE = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
_YEARS_RE = re.compile(r"(\d{1,2})\+?\s*(?:years|yrs)", re.IGNORECASE)


def parse_resume(text):
    """Deterministically extract a structured profile from resume text."""
    text = text or ""
    lower = text.lower()
    profile = {
        "skills": sorted({s for s in SKILL_KEYWORDS if s in lower}),
        "experience_years": None,
        "locations": sorted({c for c in LOCATION_HINTS if c in lower}),
        "target_titles": [],
        "projects": [],
        "contact": {},
        "raw_excerpt": text.strip()[:500],
    }
    email = _EMAIL_RE.search(text)
    if email:
        profile["contact"]["email"] = email.group(0)
    years = _YEARS_RE.search(text)
    if years:
        profile["experience_years"] = int(years.group(1))
    # Target titles: a "Target role(s)/Seeking/Objective" line, if present.
    for line in text.splitlines():
        if re.match(r"\s*(target role|seeking|objective|looking for)\s*[:\-]", line, re.IGNORECASE):
            value = re.split(r"[:\-]", line, maxsplit=1)[1].strip()
            if value:
                profile["target_titles"] = [t.strip() for t in re.split(r"[,/]", value) if t.strip()]
            break
    return profile


def load_fixed_answers(path):
    """Load the fixed-answers file (notice period, work authorization, expected pay).

    These are the only personal facts the system may state. Missing file → empty
    dict; the system then marks anything requiring these as `needs_review`.
    """
    p = Path(path)
    if not p.exists():
        return {}
    return json.loads(p.read_text(encoding="utf-8"))


def save_profile(profile, path):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(json.dumps(profile, indent=2), encoding="utf-8")
    return path


def load_profile(path):
    p = Path(path)
    if not p.exists():
        return None
    return json.loads(p.read_text(encoding="utf-8"))


def build_profile(resume_text, fixed_answers_path=None, profile_path=None):
    """Parse the resume and (optionally) persist the profile file."""
    profile = parse_resume(resume_text)
    if fixed_answers_path:
        profile["fixed_answers"] = load_fixed_answers(fixed_answers_path)
    if profile_path:
        save_profile(profile, profile_path)
    return profile
