"""Policy gate node: evaluate every prepared action before it leaves the system."""

from app import db
from app.policy import PolicyGate


def policy_gate(state):
    conn = db.get_connection()
    gate = PolicyGate(conn=conn, config=state.get("config") or {})
    evaluated = []
    for action in state.get("actions", []):
        if action["type"] == "apply":
            job = db.get_job(conn, action["job_id"])
            decision = gate.evaluate_apply(job)
        elif action["type"] == "outreach":
            outreach = db.get_outreach(conn, action["outreach_id"])
            contact = db.get_contact(conn, outreach["contact_id"])
            company = db.get_company(conn, contact.get("company_id")) if contact else None
            domain = company.get("domain") if company else None
            decision = gate.evaluate_outreach(contact, outreach, company_domain=domain)
        else:
            decision = None
        evaluated.append({**action, "decision": decision})
    return {"actions": evaluated}
