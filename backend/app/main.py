"""FastAPI application entrypoint."""

import uuid

from fastapi import FastAPI
from pydantic import BaseModel

from app import db as db
from app.resumes import create_resume_record

app = FastAPI()


class ResumeCreate(BaseModel):
    file_name: str
    content: str | None = None
    file_path: str | None = None


class RunRequest(BaseModel):
    trigger: str = "manual"


@app.get("/api/health")
def health():
    return {"status": "ok"}


@app.get("/api/resumes")
def list_resumes():
    conn = db.get_connection()
    return db.list_resumes(conn)


@app.post("/api/resumes")
def create_resume(payload: ResumeCreate):
    record = create_resume_record(
        file_name=payload.file_name,
        content=payload.content,
        file_path=payload.file_path,
    )
    conn = db.get_connection()
    return db.save_resume(conn, record)


@app.post("/api/resumes/{resume_id}/set-active")
def set_active_resume(resume_id: str):
    conn = db.get_connection()
    db.set_active_resume(conn, resume_id)
    return {"ok": True}


@app.get("/api/config")
def get_config():
    conn = db.get_connection()
    return db.get_config(conn)


@app.post("/api/config")
def update_config(config: dict):
    conn = db.get_connection()
    for key, value in config.items():
        db.set_config(conn, key, value)
    return db.get_config(conn)


@app.get("/api/jobs")
def list_jobs():
    conn = db.get_connection()
    return db.list_jobs(conn)


@app.get("/api/applications")
def list_applications():
    conn = db.get_connection()
    return db.list_applications(conn)


@app.get("/api/outreach/contacts")
def list_contacts():
    conn = db.get_connection()
    return db.list_contacts(conn)


@app.get("/api/outreach/messages")
def list_messages():
    conn = db.get_connection()
    return db.list_messages(conn)


@app.get("/api/activity")
def list_activity():
    conn = db.get_connection()
    return db.list_activity(conn)


@app.post("/api/run")
def trigger_run(request: RunRequest):
    run_id = str(uuid.uuid4())
    conn = db.get_connection()
    db.log_activity(conn, run_id, "info", f"Run triggered ({request.trigger})")
    return {"run_id": run_id}
