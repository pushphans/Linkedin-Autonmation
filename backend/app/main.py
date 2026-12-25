"""FastAPI entrypoint — PRD API (docs/06-api-design.md).

POST /runs starts a background run (202; 409 if one is active via the advisory
lock). GET /runs/{id} reports status. POST /leads/import loads a CSV. POST /kill
is the kill switch. GET /health is liveness.
"""

import os
import uuid

from fastapi import BackgroundTasks, FastAPI, HTTPException, Request

from app import db
from app.graph import graph
from app.leads import import_leads

app = FastAPI(title="Job Application Automation")


def _require_api_key(request: Request):
    expected = os.environ.get("RUNS_API_KEY")
    if not expected:
        # No key configured: allow (local dev). Documented in docs/11.
        return
    if request.headers.get("X-API-Key") != expected:
        raise HTTPException(status_code=401, detail="invalid API key")


def _run_pipeline(run_id: str):
    conn = db.get_connection()
    try:
        graph.invoke({"run_id": run_id, "trigger": "manual"})
    except Exception as exc:  # record failure, do not crash the worker
        db.finish_run(conn, run_id, "failed", errors=[str(exc)])


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/runs", status_code=202)
def start_run(request: Request, background: BackgroundTasks):
    _require_api_key(request)
    conn = db.get_connection()
    if db.has_active_run(conn):
        raise HTTPException(status_code=409, detail="a run is already active")
    run_id = str(uuid.uuid4())
    db.create_run(conn, run_id)
    background.add_task(_run_pipeline, run_id)
    return {"run_id": run_id}


@app.get("/runs/{run_id}")
def get_run(run_id: str, request: Request):
    _require_api_key(request)
    conn = db.get_connection()
    run = db.get_run(conn, run_id)
    if run is None:
        raise HTTPException(status_code=404, detail="run not found")
    return run


@app.post("/leads/import")
async def leads_import(request: Request):
    _require_api_key(request)
    content_type = request.headers.get("content-type", "")
    if content_type.startswith("multipart/form-data"):
        form = await request.form()
        upload = form.get("file")
        if upload is None:
            raise HTTPException(status_code=400, detail="file is required")
        csv_text = (await upload.read()).decode("utf-8")
    else:
        csv_text = (await request.body()).decode("utf-8")
    conn = db.get_connection()
    return import_leads(conn, csv_text)


@app.post("/kill")
def kill(request: Request):
    _require_api_key(request)
    conn = db.get_connection()
    db.set_kill_switch(conn, True)
    return {"kill": True}
