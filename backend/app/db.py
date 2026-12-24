"""Local SQLite database (Supabase ka fallback).

Schema is the SQLite-compatible version of docs/04-data-model.md.
"""

import json
import os
import sqlite3
import uuid
from pathlib import Path

from app.config import get_default_config

SCHEMA = """
CREATE TABLE IF NOT EXISTS resumes (
  id TEXT PRIMARY KEY,
  file_name TEXT NOT NULL,
  file_path TEXT,
  content TEXT,
  is_active INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS jobs (
  id TEXT PRIMARY KEY,
  title TEXT NOT NULL,
  company TEXT,
  url TEXT UNIQUE,
  source TEXT,
  location TEXT,
  score REAL,
  match_reason TEXT,
  discovered_at TEXT
);

CREATE TABLE IF NOT EXISTS applications (
  id TEXT PRIMARY KEY,
  job_id TEXT,
  resume_id TEXT,
  run_id TEXT,
  status TEXT NOT NULL DEFAULT 'pending',
  applied_at TEXT,
  error_message TEXT,
  raw_payload TEXT
);

CREATE TABLE IF NOT EXISTS outreach_contacts (
  id TEXT PRIMARY KEY,
  name TEXT,
  email TEXT,
  linkedin_url TEXT,
  company TEXT,
  source TEXT,
  found_at TEXT
);

CREATE TABLE IF NOT EXISTS outreach_messages (
  id TEXT PRIMARY KEY,
  contact_id TEXT,
  channel TEXT NOT NULL,
  subject TEXT,
  body TEXT,
  status TEXT NOT NULL DEFAULT 'sent',
  sent_at TEXT,
  run_id TEXT,
  error_message TEXT
);

CREATE TABLE IF NOT EXISTS activity_logs (
  id INTEGER PRIMARY KEY,
  run_id TEXT,
  level TEXT NOT NULL,
  message TEXT NOT NULL,
  created_at TEXT
);

CREATE TABLE IF NOT EXISTS settings (
  key TEXT PRIMARY KEY,
  value TEXT
);
"""


def connect(path):
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(path="backend/data/app.db"):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    conn = connect(path)
    conn.executescript(SCHEMA)
    conn.commit()
    return conn


def get_connection(path=None):
    """Return a connection to the default DB (DB_PATH env or backend/data/app.db), initializing schema."""
    path = path or os.environ.get("DB_PATH", "backend/data/app.db")
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    conn = connect(path)
    conn.executescript(SCHEMA)
    conn.commit()
    return conn


def save_resume(conn, record):
    record = dict(record)
    if not record.get("id"):
        record["id"] = str(uuid.uuid4())
    conn.execute(
        "INSERT OR REPLACE INTO resumes (id, file_name, file_path, content, is_active) "
        "VALUES (?, ?, ?, ?, ?)",
        (
            record["id"],
            record["file_name"],
            record.get("file_path"),
            record.get("content"),
            1 if record.get("is_active") else 0,
        ),
    )
    conn.commit()
    return record


def list_resumes(conn):
    rows = conn.execute("SELECT * FROM resumes").fetchall()
    return [_row_to_record(row) for row in rows]


def set_active_resume(conn, resume_id):
    conn.execute(
        "UPDATE resumes SET is_active = CASE WHEN id = ? THEN 1 ELSE 0 END",
        (resume_id,),
    )
    conn.commit()


def get_active_resume(conn):
    row = conn.execute("SELECT * FROM resumes WHERE is_active = 1").fetchone()
    if row is None:
        return None
    return _row_to_record(row)


def _row_to_record(row):
    record = dict(row)
    record["is_active"] = bool(record.get("is_active"))
    return record


def get_config(conn):
    stored = {row["key"]: json.loads(row["value"]) for row in conn.execute("SELECT key, value FROM settings")}
    merged = get_default_config()
    merged.update(stored)
    return merged


def set_config(conn, key, value):
    conn.execute(
        "INSERT OR REPLACE INTO settings (key, value) VALUES (?, ?)",
        (key, json.dumps(value)),
    )
    conn.commit()


def set_setting(conn, key, value):
    conn.execute(
        "INSERT OR REPLACE INTO settings (key, value) VALUES (?, ?)",
        (key, value),
    )
    conn.commit()


def get_setting(conn, key):
    row = conn.execute("SELECT value FROM settings WHERE key = ?", (key,)).fetchone()
    return row["value"] if row is not None else None


def log_activity(conn, run_id, level, message):
    conn.execute(
        "INSERT INTO activity_logs (run_id, level, message, created_at) "
        "VALUES (?, ?, ?, datetime('now'))",
        (run_id, level, message),
    )
    conn.commit()


def list_jobs(conn):
    return [dict(row) for row in conn.execute("SELECT * FROM jobs").fetchall()]


def list_applications(conn):
    return [dict(row) for row in conn.execute("SELECT * FROM applications").fetchall()]


def list_contacts(conn):
    return [dict(row) for row in conn.execute("SELECT * FROM outreach_contacts").fetchall()]


def list_messages(conn):
    return [dict(row) for row in conn.execute("SELECT * FROM outreach_messages").fetchall()]


def list_activity(conn):
    return [dict(row) for row in conn.execute("SELECT * FROM activity_logs").fetchall()]


def save_job(conn, job):
    conn.execute(
        "INSERT OR REPLACE INTO jobs (id, title, company, url, source, location, score, match_reason, discovered_at) "
        "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
        (
            job.get("id"),
            job.get("title"),
            job.get("company"),
            job.get("url"),
            job.get("source"),
            job.get("location"),
            job.get("score"),
            job.get("match_reason"),
            job.get("discovered_at"),
        ),
    )
    conn.commit()


def save_application(conn, application):
    conn.execute(
        "INSERT OR REPLACE INTO applications (id, job_id, resume_id, run_id, status, applied_at, error_message, raw_payload) "
        "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
        (
            application.get("id"),
            application.get("job_id"),
            application.get("resume_id"),
            application.get("run_id"),
            application.get("status"),
            application.get("applied_at"),
            application.get("error_message"),
            json.dumps(application.get("raw_payload")) if application.get("raw_payload") is not None else None,
        ),
    )
    conn.commit()


def save_contact(conn, contact):
    conn.execute(
        "INSERT OR REPLACE INTO outreach_contacts (id, name, email, linkedin_url, company, source, found_at) "
        "VALUES (?, ?, ?, ?, ?, ?, ?)",
        (
            contact.get("id"),
            contact.get("name"),
            contact.get("email"),
            contact.get("linkedin_url"),
            contact.get("company"),
            contact.get("source"),
            contact.get("found_at"),
        ),
    )
    conn.commit()


def save_message(conn, message):
    conn.execute(
        "INSERT OR REPLACE INTO outreach_messages (id, contact_id, channel, subject, body, status, sent_at, run_id, error_message) "
        "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
        (
            message.get("id"),
            message.get("contact_id"),
            message.get("channel"),
            message.get("subject"),
            message.get("body"),
            message.get("status"),
            message.get("sent_at"),
            message.get("run_id"),
            message.get("error_message"),
        ),
    )
    conn.commit()
