"""LangGraph workflow assembly (docs/02-architecture.md, docs/05).

START → ingest → workflow_a → workflow_b → match_and_draft → policy_gate → actions → records → END

Workflows A and B run independently and each catches its own integration errors,
so a failure in one source does not stop the other.
"""

from langgraph.graph import END, START, StateGraph

from app.nodes.actions import actions
from app.nodes.ingest import ingest
from app.nodes.match_and_draft import match_and_draft
from app.nodes.policy_gate import policy_gate
from app.nodes.records import records
from app.nodes.workflow_a import workflow_a
from app.nodes.workflow_b import workflow_b
from app.state import PipelineState

builder = StateGraph(PipelineState)
builder.add_node("ingest", ingest)
builder.add_node("workflow_a", workflow_a)
builder.add_node("workflow_b", workflow_b)
builder.add_node("match_and_draft", match_and_draft)
builder.add_node("policy_gate", policy_gate)
builder.add_node("actions", actions)
builder.add_node("records", records)

builder.add_edge(START, "ingest")
builder.add_edge("ingest", "workflow_a")
builder.add_edge("workflow_a", "workflow_b")
builder.add_edge("workflow_b", "match_and_draft")
builder.add_edge("match_and_draft", "policy_gate")
builder.add_edge("policy_gate", "actions")
builder.add_edge("actions", "records")
builder.add_edge("records", END)

graph = builder.compile()
