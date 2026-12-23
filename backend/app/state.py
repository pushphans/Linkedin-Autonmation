from typing import Any, List, Optional, TypedDict


class PipelineState(TypedDict, total=False):
    run_id: str
    trigger: str
    config: dict
    resume: Optional[dict]
    jobs: List[dict]
    matches: List[dict]
    selected_jobs: List[dict]
    contacts: List[dict]
    messages: List[dict]
    applications: List[dict]
    error: Optional[str]
