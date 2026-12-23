"""LangGraph workflow assembly (ingest -> discover_jobs -> reason -> apply_jobs/outreach -> persist)."""

from langgraph.graph import StateGraph, START, END

from app.nodes.apply_jobs import apply_jobs
from app.nodes.discover_jobs import discover_jobs
from app.nodes.ingest import ingest
from app.nodes.outreach import outreach
from app.nodes.persist import persist
from app.nodes.reason import reason
from app.state import PipelineState


def route_ingest(state):
    if state.get("error"):
        return "end"
    return "discover_jobs"


builder = StateGraph(PipelineState)
builder.add_node("ingest", ingest)
builder.add_node("discover_jobs", discover_jobs)
builder.add_node("reason", reason)
builder.add_node("apply_jobs", apply_jobs)
builder.add_node("outreach", outreach)
builder.add_node("persist", persist)
builder.add_edge(START, "ingest")
builder.add_conditional_edges("ingest", route_ingest, {"end": END, "discover_jobs": "discover_jobs"})
builder.add_edge("discover_jobs", "reason")
builder.add_edge("reason", "apply_jobs")
builder.add_edge("reason", "outreach")
builder.add_edge("apply_jobs", "persist")
builder.add_edge("outreach", "persist")
builder.add_edge("persist", END)
graph = builder.compile()
