"""Pipeline state for the LangGraph run (docs/02-architecture.md, docs/05)."""

from typing import List, Optional, TypedDict


class PipelineState(TypedDict, total=False):
    run_id: str
    trigger: str
    config: dict
    profile: Optional[dict]
    fixed_answers: dict
    jobs: List[dict]
    companies: List[dict]
    contacts: List[dict]
    actions: List[dict]
    applications: List[dict]
    outreach: List[dict]
    errors: List[str]
    logs: List[str]
    found: int
    applied: int
    emailed: int
    error: Optional[str]
