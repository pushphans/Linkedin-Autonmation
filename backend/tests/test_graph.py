"""Tests for the LangGraph workflow
(ingest -> discover_jobs -> reason -> apply_jobs/outreach -> persist)."""

from app import db as db
from app.graph import graph
from app.resumes import create_resume_record


JOBS = [
    {"id": "j1", "title": "Python Developer", "company": "Acme", "url": "u1", "easy_apply": True},
    {"id": "j2", "title": "Senior DevOps Engineer", "company": "Beta", "url": "u2"},
]


def test_graph_without_active_resume_records_error(tmp_path, monkeypatch):
    monkeypatch.setenv("DB_PATH", str(tmp_path / "test.db"))
    result = graph.invoke({"trigger": "manual"})
    assert result.get("error") is not None


def test_graph_with_unverifiable_resume_records_error(tmp_path, monkeypatch):
    monkeypatch.setenv("DB_PATH", str(tmp_path / "test.db"))
    conn = db.get_connection()
    saved = db.save_resume(conn, create_resume_record(file_name="r.pdf"))
    db.set_active_resume(conn, saved["id"])
    result = graph.invoke({"trigger": "manual"})
    assert result.get("error") is not None


def test_graph_with_active_resume_loads_resume(tmp_path, monkeypatch):
    monkeypatch.setenv("DB_PATH", str(tmp_path / "test.db"))
    conn = db.get_connection()
    saved = db.save_resume(conn, create_resume_record(file_name="r.pdf", content="Python dev"))
    db.set_active_resume(conn, saved["id"])
    result = graph.invoke({"trigger": "manual"})
    assert result["resume"] is not None
    assert result["config"]["max_applies_per_day"] == 5


def test_graph_run_with_active_resume_has_empty_pipeline_stages(tmp_path, monkeypatch):
    monkeypatch.setenv("DB_PATH", str(tmp_path / "test.db"))
    conn = db.get_connection()
    saved = db.save_resume(conn, create_resume_record(file_name="r.pdf", content="Python dev"))
    db.set_active_resume(conn, saved["id"])
    result = graph.invoke({"trigger": "manual"})
    assert result["jobs"] == []
    assert result["selected_jobs"] == []
    assert result["applications"] == []
    assert result["contacts"] == []
    assert result["messages"] == []


def test_graph_full_flow_applies_easy_apply_and_emails_others(tmp_path, monkeypatch):
    monkeypatch.setenv("DB_PATH", str(tmp_path / "test.db"))
    csv_path = tmp_path / "applied.csv"
    monkeypatch.setenv("APPLY_EXPORT_CSV", str(csv_path))
    conn = db.get_connection()
    saved = db.save_resume(conn, create_resume_record(file_name="r.pdf", content="Python developer"))
    db.set_active_resume(conn, saved["id"])
    db.set_config(conn, "keywords", ["python"])

    def fake_search_jobs(query, location=""):
        return JOBS

    monkeypatch.setattr("app.nodes.discover_jobs.search_jobs", fake_search_jobs)

    applied = []

    def fake_apply(job, resume):
        applied.append(job)
        return {"ok": True}

    monkeypatch.setattr("app.tools.apply_job_on_linkedin", fake_apply)

    sent = []

    def fake_send(to, subject, body):
        sent.append((to, subject, body))
        return {"ok": True}

    monkeypatch.setattr("app.tools.send_email_via_gmail", fake_send)

    def fake_find_hr_contact(company, contacts):
        if company == "Beta":
            return {"id": "c1", "name": "HR Beta", "email": "hr@beta.com", "company": "Beta"}
        return None

    monkeypatch.setattr("app.nodes.outreach.find_hr_contact", fake_find_hr_contact)

    result = graph.invoke({"trigger": "manual", "run_id": "run-1"})

    # Both jobs match the resume (keyword "python" is in the resume content).
    assert [j["id"] for j in result["selected_jobs"]] == ["j1", "j2"]
    # Easy Apply job is applied.
    assert len(result["applications"]) == 1
    app = result["applications"][0]
    assert app["job_id"] == "j1"
    assert app["status"] == "applied"
    assert [j["id"] for j in applied] == ["j1"]
    # Non-Easy-Apply job gets a cold email to the HR contact.
    assert len(result["messages"]) == 1
    msg = result["messages"][0]
    assert msg["channel"] == "email"
    assert msg["to"] == "hr@beta.com"
    assert msg["status"] == "sent"
    assert sent and sent[0][0] == "hr@beta.com"
    # Results are persisted to the DB.
    assert len(db.list_jobs(conn)) == 2
    assert len(db.list_applications(conn)) == 1
    assert len(db.list_messages(conn)) == 1
    # Applied jobs are exported to the CSV.
    assert csv_path.exists()
    import csv as csv_mod

    with open(csv_path, newline="") as f:
        rows = list(csv_mod.DictReader(f))
    assert len(rows) == 1
    assert rows[0]["job_id"] == "j1"
    assert rows[0]["status"] == "applied"
