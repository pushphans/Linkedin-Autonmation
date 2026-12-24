# 05 — Agent Workflow (LangGraph)

The backend runs one LangGraph workflow. LangGraph owns sequencing; the LLM (a Deep Agents node) owns reasoning (matching, drafting).

## Graph shape

```
START -> ingest -> discover_jobs -> reason
                     |          |
                     |          v
                     |    apply_jobs  (Easy Apply jobs via apply tool)
                     |    outreach    (non-Easy-Apply jobs: cold email to HR)
                     v
                  persist -> END
```

Edges (unconditional; `apply_jobs` and `outreach` are no-ops when their input list is empty):

```python
builder.add_edge(START, "ingest")
builder.add_edge("ingest", "discover_jobs")
builder.add_edge("discover_jobs", "reason")
builder.add_edge("reason", "apply_jobs")
builder.add_edge("reason", "outreach")
builder.add_edge("apply_jobs", "persist")
builder.add_edge("outreach", "persist")
builder.add_edge("persist", END)
```

## State schema (PipelineState)

```python
from typing import TypedDict, Optional, List

class PipelineState(TypedDict, total=False):
    # run metadata
    run_id: str
    trigger: str            # "schedule" | "manual"
    config: dict            # settings from Supabase (max_applies_per_day, keywords, dry_run)
    # resume
    resume: Optional[dict]
    # discovery + matching
    jobs: List[dict]
    matches: List[dict]
    selected_jobs: List[dict]
    # outreach
    contacts: List[dict]
    messages: List[dict]    # drafted/sent outreach messages
    # results
    applications: List[dict]
    error: Optional[str]
```

## Nodes

| Node | Responsibility | Side effects |
|---|---|---|
| `ingest` | Load settings from Supabase; load the active resume (must be verifiable: contain content or a file). If no active resume → record error and stop (resume must be uploaded first). | Reads Supabase; may raise `MissingResumeError`. |
| `discover_jobs` | Call the `search_jobs` tool (Playwright LinkedIn search; optional SerpAPI). Dedupe by job URL. | Fills `state.jobs`. |
| `reason` | Match jobs to the resume (keyword overlap between job text and resume content); select matching jobs. | Writes `state.matches`, `state.selected_jobs`. |
| `apply_jobs` | For each selected job that is an Easy Apply: call the `apply_job_on_linkedin` tool; each successful call records an application with status `applied`. | Fills `state.applications`. |
| `outreach` | For each selected job that is not an Easy Apply: find the company HR contact (from outreach contacts) and draft a cold email with the resume attached; send via `send_email_via_gmail` if available (status `sent`), otherwise `draft`. | Fills `state.messages`, `state.contacts`. |
| `persist` | Upsert jobs, applications, contacts, messages to the DB; write `activity_logs`; store the run summary (run status); export applied jobs to CSV when `APPLY_EXPORT_CSV` is set. | DB writes; CSV export. |

## Deep Agents node (`reason`)

The reasoning node is currently implemented deterministically (job-to-resume matching via `app.applyflow.select_jobs_for_resume`); a Deep Agents node may later take over reasoning (matching, drafting). It receives the resume + job list in the user message, and has access to tools (search jobs, read resume, search Gmail, search LinkedIn). Deterministic actions (apply, send) are still executed by tool code, not by the model.

```python
from deepagents import create_deep_agent

def search_jobs(query: str) -> list:
    """Find jobs matching the query."""
    ...

def get_resume() -> dict:
    """Return the active resume."""
    ...

agent = create_deep_agent(
    model="openai:gpt-5",          # or "google_genai:gemini-4", "anthropic:claude-sonnet-4-6"
    tools=[search_jobs, get_resume],
    system_prompt="You match jobs to the resume, select the best ones, find recruiter contacts, and draft outreach messages.",
)

result = agent.invoke({
    "messages": [{"role": "user", "content": "Match these jobs to this resume..."}]
})
```

The node converts the agent's final answer into graph state (`matches`, `selected_jobs`, `contacts`, `messages`). The model can also be an initialized LangChain chat model instance.

## Tools (deterministic tool registry)

| Tool | Description | Implementation |
|---|---|---|
| `search_jobs` | Find jobs by keywords | Playwright LinkedIn search; optional SerpAPI/Tavily |
| `apply_job_on_linkedin` | Apply to a job with the resume | Playwright (see [09-linkedin-automation.md](09-linkedin-automation.md)) |
| `send_email_via_gmail` | Send cold email from your Gmail | Gmail API (see [10-cold-email-and-outreach.md](10-cold-email-and-outreach.md)) |
| `send_linkedin_dm` | Send a DM on LinkedIn | Playwright |
| `search_gmail` | Find recruiter emails in your mailbox | Gmail API |
| `find_linkedin_profiles` | Find recruiters on LinkedIn | Playwright / search tool |
| `save_*` | Persist records (jobs, applications, contacts, messages, logs) | Supabase |

## Invocation and checkpointing

```python
from langgraph.checkpoint.memory import MemorySaver

graph = builder.compile(checkpointer=MemorySaver())

result = graph.invoke(
    {"trigger": "schedule", "run_id": "run-123"},
    config={"configurable": {"thread_id": "run-123"}},
)
```

For production, use a Postgres checkpointer (e.g. `langgraph-checkpoint-postgres`) or a Supabase-backed store so runs survive restarts. Idempotency comes from `thread_id = run_id`, dedupe keys (job URL + resume hash; contact + channel + message hash), and `already_applied` status.

See [04-data-model.md](04-data-model.md) for the persistence layer.
