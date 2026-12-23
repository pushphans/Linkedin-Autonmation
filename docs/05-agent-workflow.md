# 05 — Agent Workflow (LangGraph)

The backend runs one LangGraph workflow. LangGraph owns sequencing; the LLM (a Deep Agents node) owns reasoning (matching, drafting).

## Graph shape

```
START -> ingest -> discover_jobs -> reason
                     |          |
                     |          v
                     |    apply_jobs  (processes selected_jobs; no-op if empty)
                     |    outreach    (processes contacts; no-op if empty)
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
| `ingest` | Load settings from Supabase; load the active resume. If no active resume → record error and stop (resume must be uploaded first). | Reads Supabase; may raise `MissingResumeError`. |
| `discover_jobs` | Call the `search_jobs` tool (Playwright LinkedIn search; optional SerpAPI). Dedupe by job URL. | Fills `state.jobs`. |
| `reason` | Deep Agents node. Given resume + jobs: score matches (threshold, top N per config), select jobs to apply, find recruiter contacts (from job data / Gmail search / LinkedIn search), draft outreach messages. | Writes `state.matches`, `state.selected_jobs`, `state.contacts`, `state.messages` (drafts). |
| `apply_jobs` | For each job in `selected_jobs`: call `apply_job_on_linkedin` tool (no-op if empty). Respect caps (max applies/day, already-applied dedupe). Set application status: `applied` / `skipped` / `failed` / `already_applied`. | Fills `state.applications`. |
| `outreach` | For each contact: resolve channel (email if email found via Gmail search; else `linkedin_dm` if profile found; else `pending`). Send via Gmail API (email) or LinkedIn automation (DM). | Fills `state.messages`. |
| `persist` | Upsert jobs, applications, contacts, messages to Supabase; write `activity_logs`. | DB writes. |

## Deep Agents node (`reason`)

The reasoning node is a Deep Agent created with `create_deep_agent` (from the `deepagents` package). It receives the resume + job list in the user message, and has access to tools (search jobs, read resume, search Gmail, search LinkedIn). Deterministic actions (apply, send) are still executed by tool code, not by the model.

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
