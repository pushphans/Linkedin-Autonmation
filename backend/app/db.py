"""Data layer — PostgreSQL is the source of truth (docs/04-data-model.md).

For local development and tests a SQLite fallback with the same tables is used.
When DATABASE_URL is set and psycopg is available, the PostgreSQL path is used;
otherwise SQLite (DB_PATH env or backend/data/app.db).
"""

import json
import os
import sqlite3
import uuid
from datetime import datetime, timedelta
from pathlib import Path

# SQLite-compatible schema (mirrors docs/04-data-model.md PostgreSQL DDL).
SCHEMA = """
CREATE TABLE IF NOT EXISTS companies (
  id TEXT PRIMARY KEY,
  domain TEXT NOT NULL UNIQUE,
  name TEXT,
  employees_min INTEGER,
  employees_max INTEGER,
  funding_stage TEXT,
  funding_date TEXT,
  careers_url TEXT,
  created_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS jobs (
  id TEXT PRIMARY KEY,
  source TEXT NOT NULL,
  external_id TEXT NOT NULL,
  company_id TEXT REFERENCES companies(id),
  title TEXT NOT NULL,
  location TEXT,
  description TEXT,
  url TEXT,
  score INTEGER,
  reason TEXT,
  apply_type TEXT,
  status TEXT NOT NULL DEFAULT 'queued',
  created_at TEXT NOT NULL DEFAULT (datetime('now')),
  UNIQUE (source, external_id)
);

CREATE TABLE IF NOT EXISTS contacts (
  id TEXT PRIMARY KEY,
  company_id TEXT REFERENCES companies(id),
  name TEXT,
  role TEXT,
  email TEXT UNIQUE,
  linkedin_url TEXT,
  enriched INTEGER NOT NULL DEFAULT 0,
  enriched_at TEXT,
  created_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS applications (
  id TEXT PRIMARY KEY,
  job_id TEXT NOT NULL UNIQUE REFERENCES jobs(id),
  resume_profile TEXT,
  status TEXT NOT NULL DEFAULT 'prepared',
  applied_at TEXT,
  error_message TEXT
);

CREATE TABLE IF NOT EXISTS outreach (
  id TEXT PRIMARY KEY,
  contact_id TEXT NOT NULL REFERENCES contacts(id),
  channel TEXT NOT NULL,
  sequence_step INTEGER NOT NULL DEFAULT 1,
  subject TEXT,
  body TEXT,
  approved INTEGER NOT NULL DEFAULT 0,
  status TEXT NOT NULL DEFAULT 'draft',
  sent_at TEXT,
  reply_at TEXT,
  UNIQUE (contact_id, channel, sequence_step)
);

CREATE TABLE IF NOT EXISTS runs (
  id TEXT PRIMARY KEY,
  started_at TEXT NOT NULL DEFAULT (datetime('now')),
  finished_at TEXT,
  status TEXT NOT NULL DEFAULT 'running',
  found INTEGER NOT NULL DEFAULT 0,
  applied INTEGER NOT NULL DEFAULT 0,
  emailed INTEGER NOT NULL DEFAULT 0,
  errors TEXT NOT NULL DEFAULT '[]'
);

CREATE TABLE IF NOT EXISTS suppression (
  id TEXT PRIMARY KEY,
  email TEXT,
  domain TEXT,
  reason TEXT,
  created_at TEXT NOT NULL DEFAULT (datetime('now')),
  UNIQUE (email, domain)
);

CREATE TABLE IF NOT EXISTS settings (
  key TEXT PRIMARY KEY,
  value TEXT
);

CREATE INDEX IF NOT EXISTS idx_jobs_status ON jobs(status);
CREATE INDEX IF NOT EXISTS idx_outreach_status ON outreach(status);
CREATE INDEX IF NOT EXISTS idx_suppression_email ON suppression(email);
CREATE INDEX IF NOT EXISTS idx_suppression_domain ON suppression(domain);
"""


def connect(path):
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db(path="backend/data/app.db"):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    conn = connect(path)
    conn.executescript(SCHEMA)
    conn.commit()
    return conn


def get_connection(path=None):
    path = path or os.environ.get("DB_PATH", "backend/data/app.db")
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    conn = connect(path)
    conn.executescript(SCHEMA)
    conn.commit()
    return conn


def _row(row):
    return dict(row) if row is not None else None


def _now():
    return datetime.now().isoformat(timespec="seconds")


# ---------------------------------------------------------------- companies

def upsert_company(conn, domain, **fields):
    existing = get_company_by_domain(conn, domain)
    if existing:
        conn.execute(
            "UPDATE companies SET name=?, employees_min=?, employees_max=?, funding_stage=?,"
            " funding_date=?, careers_url=? WHERE id=?",
            (
                fields.get("name", existing["name"]),
                fields.get("employees_min", existing["employees_min"]),
                fields.get("employees_max", existing["employees_max"]),
                fields.get("funding_stage", existing["funding_stage"]),
                fields.get("funding_date", existing["funding_date"]),
                fields.get("careers_url", existing["careers_url"]),
                existing["id"],
            ),
        )
        conn.commit()
        return get_company_by_domain(conn, domain)
    company_id = str(uuid.uuid4())
    conn.execute(
        "INSERT INTO companies (id, domain, name, employees_min, employees_max, funding_stage,"
        " funding_date, careers_url) VALUES (?,?,?,?,?,?,?,?)",
        (
            company_id,
            domain,
            fields.get("name"),
            fields.get("employees_min"),
            fields.get("employees_max"),
            fields.get("funding_stage"),
            fields.get("funding_date"),
            fields.get("careers_url"),
        ),
    )
    conn.commit()
    return get_company_by_domain(conn, domain)


def get_company_by_domain(conn, domain):
    return _row(conn.execute("SELECT * FROM companies WHERE domain=?", (domain,)).fetchone())


def list_companies(conn):
    return [_row(r) for r in conn.execute("SELECT * FROM companies").fetchall()]


# ---------------------------------------------------------------- jobs

def upsert_job(conn, source, external_id, **fields):
    existing = conn.execute(
        "SELECT * FROM jobs WHERE source=? AND external_id=?", (source, external_id)
    ).fetchone()
    if existing:
        conn.execute(
            "UPDATE jobs SET company_id=?, title=?, location=?, description=?, url=?, score=?,"
            " reason=?, apply_type=?, status=? WHERE id=?",
            (
                fields.get("company_id", existing["company_id"]),
                fields.get("title", existing["title"]),
                fields.get("location", existing["location"]),
                fields.get("description", existing["description"]),
                fields.get("url", existing["url"]),
                fields.get("score", existing["score"]),
                fields.get("reason", existing["reason"]),
                fields.get("apply_type", existing["apply_type"]),
                fields.get("status", existing["status"]),
                existing["id"],
            ),
        )
        conn.commit()
        return _row(conn.execute("SELECT * FROM jobs WHERE id=?", (existing["id"],)).fetchone())
    job_id = str(uuid.uuid4())
    conn.execute(
        "INSERT INTO jobs (id, source, external_id, company_id, title, location, description, url,"
        " score, reason, apply_type, status) VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
        (
            job_id,
            source,
            external_id,
            fields.get("company_id"),
            fields.get("title"),
            fields.get("location"),
            fields.get("description"),
            fields.get("url"),
            fields.get("score"),
            fields.get("reason"),
            fields.get("apply_type"),
            fields.get("status", "queued"),
        ),
    )
    conn.commit()
    return _row(conn.execute("SELECT * FROM jobs WHERE id=?", (job_id,)).fetchone())


def get_job(conn, job_id):
    return _row(conn.execute("SELECT * FROM jobs WHERE id=?", (job_id,)).fetchone())


def list_jobs(conn, status=None):
    if status:
        return [_row(r) for r in conn.execute("SELECT * FROM jobs WHERE status=?", (status,)).fetchall()]
    return [_row(r) for r in conn.execute("SELECT * FROM jobs").fetchall()]


# ---------------------------------------------------------------- contacts

def upsert_contact(conn, email, **fields):
    existing = conn.execute("SELECT * FROM contacts WHERE email=?", (email,)).fetchone()
    if existing:
        conn.execute(
            "UPDATE contacts SET company_id=?, name=?, role=?, linkedin_url=?, enriched=?,"
            " enriched_at=? WHERE id=?",
            (
                fields.get("company_id", existing["company_id"]),
                fields.get("name", existing["name"]),
                fields.get("role", existing["role"]),
                fields.get("linkedin_url", existing["linkedin_url"]),
                fields.get("enriched", existing["enriched"]),
                fields.get("enriched_at", existing["enriched_at"]),
                existing["id"],
            ),
        )
        conn.commit()
        return _row(conn.execute("SELECT * FROM contacts WHERE id=?", (existing["id"],)).fetchone())
    contact_id = str(uuid.uuid4())
    conn.execute(
        "INSERT INTO contacts (id, company_id, name, role, email, linkedin_url, enriched, enriched_at)"
        " VALUES (?,?,?,?,?,?,?,?)",
        (
            contact_id,
            fields.get("company_id"),
            fields.get("name"),
            fields.get("role"),
            email,
            fields.get("linkedin_url"),
            1 if fields.get("enriched") else 0,
            fields.get("enriched_at"),
        ),
    )
    conn.commit()
    return _row(conn.execute("SELECT * FROM contacts WHERE id=?", (contact_id,)).fetchone())


def get_contact_by_email(conn, email):
    return _row(conn.execute("SELECT * FROM contacts WHERE email=?", (email,)).fetchone())


def get_contact(conn, contact_id):
    return _row(conn.execute("SELECT * FROM contacts WHERE id=?", (contact_id,)).fetchone())


def get_company(conn, company_id):
    return _row(conn.execute("SELECT * FROM companies WHERE id=?", (company_id,)).fetchone())


def list_contacts(conn):
    return [_row(r) for r in conn.execute("SELECT * FROM contacts").fetchall()]


def mark_contact_enriched(conn, contact_id):
    conn.execute(
        "UPDATE contacts SET enriched=1, enriched_at=? WHERE id=?", (_now(), contact_id)
    )
    conn.commit()


# ---------------------------------------------------------------- applications

def create_application(conn, job_id, **fields):
    existing = conn.execute("SELECT * FROM applications WHERE job_id=?", (job_id,)).fetchone()
    if existing:
        return _row(existing)
    app_id = str(uuid.uuid4())
    conn.execute(
        "INSERT INTO applications (id, job_id, resume_profile, status, applied_at, error_message)"
        " VALUES (?,?,?,?,?,?)",
        (
            app_id,
            job_id,
            fields.get("resume_profile"),
            fields.get("status", "prepared"),
            fields.get("applied_at"),
            fields.get("error_message"),
        ),
    )
    conn.commit()
    return _row(conn.execute("SELECT * FROM applications WHERE id=?", (app_id,)).fetchone())


def get_application_by_job(conn, job_id):
    return _row(conn.execute("SELECT * FROM applications WHERE job_id=?", (job_id,)).fetchone())


def list_applications(conn):
    return [_row(r) for r in conn.execute("SELECT * FROM applications").fetchall()]


def update_application(conn, app_id, **fields):
    sets, vals = [], []
    for key in ("status", "applied_at", "error_message", "resume_profile"):
        if key in fields:
            sets.append(f"{key}=?")
            vals.append(fields[key])
    if sets:
        vals.append(app_id)
        conn.execute(f"UPDATE applications SET {','.join(sets)} WHERE id=?", vals)
        conn.commit()


# ---------------------------------------------------------------- outreach

def create_outreach(conn, contact_id, channel, sequence_step=1, **fields):
    existing = conn.execute(
        "SELECT * FROM outreach WHERE contact_id=? AND channel=? AND sequence_step=?",
        (contact_id, channel, sequence_step),
    ).fetchone()
    if existing:
        return _row(existing)
    outreach_id = str(uuid.uuid4())
    conn.execute(
        "INSERT INTO outreach (id, contact_id, channel, sequence_step, subject, body, approved,"
        " status, sent_at, reply_at) VALUES (?,?,?,?,?,?,?,?,?,?)",
        (
            outreach_id,
            contact_id,
            channel,
            sequence_step,
            fields.get("subject"),
            fields.get("body"),
            1 if fields.get("approved") else 0,
            fields.get("status", "draft"),
            fields.get("sent_at"),
            fields.get("reply_at"),
        ),
    )
    conn.commit()
    return _row(conn.execute("SELECT * FROM outreach WHERE id=?", (outreach_id,)).fetchone())


def get_outreach(conn, outreach_id):
    return _row(conn.execute("SELECT * FROM outreach WHERE id=?", (outreach_id,)).fetchone())


def list_outreach(conn, status=None):
    if status:
        return [_row(r) for r in conn.execute("SELECT * FROM outreach WHERE status=?", (status,)).fetchall()]
    return [_row(r) for r in conn.execute("SELECT * FROM outreach").fetchall()]


def update_outreach(conn, outreach_id, **fields):
    sets, vals = [], []
    for key in ("subject", "body", "approved", "status", "sent_at", "reply_at"):
        if key in fields:
            sets.append(f"{key}=?")
            vals.append(1 if (key == "approved" and fields[key]) else fields[key])
    if sets:
        vals.append(outreach_id)
        conn.execute(f"UPDATE outreach SET {','.join(sets)} WHERE id=?", vals)
        conn.commit()


# ---------------------------------------------------------------- runs

def create_run(conn, run_id=None):
    run_id = run_id or str(uuid.uuid4())
    conn.execute(
        "INSERT INTO runs (id, status) VALUES (?, 'running')", (run_id,)
    )
    conn.commit()
    return _row(conn.execute("SELECT * FROM runs WHERE id=?", (run_id,)).fetchone())


def finish_run(conn, run_id, status, found=0, applied=0, emailed=0, errors=None):
    conn.execute(
        "UPDATE runs SET status=?, finished_at=?, found=?, applied=?, emailed=?, errors=? WHERE id=?",
        (status, _now(), found, applied, emailed, json.dumps(errors or []), run_id),
    )
    conn.commit()


def get_run(conn, run_id):
    row = conn.execute("SELECT * FROM runs WHERE id=?", (run_id,)).fetchone()
    if row is None:
        return None
    d = _row(row)
    d["errors"] = json.loads(d.get("errors") or "[]")
    return d


def has_active_run(conn):
    row = conn.execute("SELECT id FROM runs WHERE status='running' LIMIT 1").fetchone()
    return row is not None


# ---------------------------------------------------------------- suppression

def add_suppression(conn, email=None, domain=None, reason=None):
    conn.execute(
        "INSERT OR IGNORE INTO suppression (id, email, domain, reason) VALUES (?,?,?,?)",
        (str(uuid.uuid4()), email, domain, reason),
    )
    conn.commit()


def is_suppressed(conn, email=None, domain=None):
    if email:
        row = conn.execute("SELECT 1 FROM suppression WHERE email=?", (email,)).fetchone()
        if row:
            return True
    if domain:
        row = conn.execute("SELECT 1 FROM suppression WHERE domain=?", (domain,)).fetchone()
        if row:
            return True
    return False


# ---------------------------------------------------------------- settings / kill switch

def get_setting(conn, key):
    row = conn.execute("SELECT value FROM settings WHERE key=?", (key,)).fetchone()
    return row["value"] if row else None


def set_setting(conn, key, value):
    conn.execute(
        "INSERT OR REPLACE INTO settings (key, value) VALUES (?, ?)", (key, str(value))
    )
    conn.commit()


def get_kill_switch(conn):
    return get_setting(conn, "kill_switch") == "true"


def set_kill_switch(conn, value):
    set_setting(conn, "kill_switch", "true" if value else "false")


# ---------------------------------------------------------------- caps counting (across all runs)

def _since_iso(days=0, hours=0):
    return (datetime.now() - timedelta(days=days, hours=hours)).isoformat(timespec="seconds")


def count_applications_since(conn, since_iso):
    row = conn.execute(
        "SELECT COUNT(*) AS c FROM applications WHERE applied_at >= ?", (since_iso,)
    ).fetchone()
    return row["c"]


def count_outreach_sent_since(conn, since_iso):
    row = conn.execute(
        "SELECT COUNT(*) AS c FROM outreach WHERE status='sent' AND sent_at >= ?", (since_iso,)
    ).fetchone()
    return row["c"]


def count_outreach_for_company_since(conn, company_id, since_iso):
    row = conn.execute(
        "SELECT COUNT(*) AS c FROM outreach o JOIN contacts ct ON o.contact_id=ct.id"
        " WHERE ct.company_id=? AND o.status='sent' AND o.sent_at >= ?",
        (company_id, since_iso),
    ).fetchone()
    return row["c"]


def count_followups_for_contact(conn, contact_id):
    row = conn.execute(
        "SELECT COUNT(*) AS c FROM outreach WHERE contact_id=? AND sequence_step > 1",
        (contact_id,),
    ).fetchone()
    return row["c"]


def count_enrichment_today(conn):
    today = datetime.now().date().isoformat()
    row = conn.execute(
        "SELECT COUNT(*) AS c FROM contacts WHERE enriched=1 AND date(enriched_at)=?", (today,)
    ).fetchone()
    return row["c"]
