"""Workflow B node: funded-startup discovery. Failure is isolated.

Discovers companies via Apollo Company Search, or falls back to pasted leads
already in the database (from POST /leads/import / the Sheet's Leads tab).
"""

from app import db
from app.integrations import ApolloClient, IntegrationUnavailableError


def workflow_b(state):
    errors = list(state.get("errors", []))
    conn = db.get_connection()
    config = state.get("config") or {}
    companies = []
    try:
        apollo = ApolloClient()
        companies = apollo.company_search(
            employees_min=config.get("EMPLOYEES_MIN", 11),
            employees_max=config.get("EMPLOYEES_MAX", 50),
            funding_within_days=config.get("FUNDING_WITHIN_DAYS", 180),
        )
    except IntegrationUnavailableError as exc:
        errors.append(f"workflow_b: {exc}")

    if not companies:
        companies = db.list_companies(conn)
    return {"companies": companies, "errors": errors}
