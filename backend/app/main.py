"""FastAPI application entrypoint."""

import json
import os
import uuid
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, ValidationError

from app import db as db
from app.graph import graph
from app.resumes import create_resume_record

app = FastAPI()

# CORS: allow the Netlify origin; defaults to "*" for local dev.
_default_origins = os.environ.get("ALLOWED_ORIGINS", "*")
_origins = [o.strip() for o in _default_origins.split(",") if o.strip()] or ["*"]
app.add_middleware(
    CORSMiddleware,
    allow_origins=_origins,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ResumeCreate(BaseModel):
    file_name: str
    content: str | None = None
    file_path: str | None = None


class RunRequest(BaseModel):
    trigger: str = "manual"


class OutreachRunRequest(BaseModel):
    contact_id: str | None = None


@app.get("/api/health")
def health():
    return {"status": "ok"}


@app.get("/api/resumes")
def list_resumes():
    conn = db.get_connection()
    return db.list_resumes(conn)


@app.post("/api/resumes")
async def create_resume(request: Request):
    conn = db.get_connection()
    content_type = request.headers.get("content-type", "")
    if content_type.startswith("multipart/form-data"):
        form = await request.form()
        file = form.get("file")
        if file is None:
            raise HTTPException(status_code=400, detail="file is required")
        file_name = getattr(file, "filename", None) or "resume"
        data = await file.read()
        db_path = os.environ.get("DB_PATH", "backend/data/app.db")
        resumes_dir = Path(db_path).parent / "resumes"
        resumes_dir.mkdir(parents=True, exist_ok=True)
        path = resumes_dir / f"{uuid.uuid4()}-{file_name}"
        path.write_bytes(data)
        record = create_resume_record(file_name=file_name, file_path=str(path))
    elif content_type.startswith("application/json"):
        try:
            payload = ResumeCreate(**(await request.json()))
        except ValidationError as exc:
            raise HTTPException(status_code=422, detail=str(exc))
        record = create_resume_record(
            file_name=payload.file_name,
            content=payload.content,
            file_path=payload.file_path,
        )
    else:
        raise HTTPException(
            status_code=400, detail="Expected multipart/form-data or application/json"
        )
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
    graph.invoke({"run_id": run_id, "trigger": request.trigger})
    return {"run_id": run_id}


@app.get("/api/runs/{run_id}")
def get_run(run_id: str):
    conn = db.get_connection()
    raw = db.get_setting(conn, f"run:{run_id}")
    if raw is None:
        raise HTTPException(status_code=404, detail="Run not found")
    return json.loads(raw)


@app.post("/api/outreach/run")
def trigger_outreach(payload: OutreachRunRequest):
    run_id = str(uuid.uuid4())
    conn = db.get_connection()
    db.log_activity(conn, run_id, "info", "Outreach run triggered")
    graph.invoke({"run_id": run_id, "trigger": "manual"})
    return {"run_id": run_id}
