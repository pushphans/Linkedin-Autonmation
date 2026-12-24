# AGENTS.md

Guidance for agents working in this repo. Full docs: [docs/README.md](docs/README.md).

## Commands

- All tests: `python -m pytest` (from repo root; Python 3.14 + pytest 9.2.0 available).
- Single file: `python -m pytest backend/tests/test_jobs.py`
- Single test: `python -m pytest backend/tests/test_jobs.py::test_dedupe_jobs_removes_later_duplicate_urls`
- Frontend tests: `cd frontend && npm test`
- Backend run: `PYTHONPATH=backend uvicorn app.main:app --port 8000`
- Scheduler entry: `PYTHONPATH=backend python -m app.scheduler`

## Layout

- `backend/app/` — production Python modules (pure logic + SQLite layer: `jobs`, `applications`, `config`, `resumes`, `db`, `graph`, `nodes`, `tools`, `scheduler`, `applyflow`, `exports`).
- `backend/tests/` — pytest tests, one file per module.
- `render.yaml` — Render blueprint (backend web + cron services).
- `frontend/` — Vite + React app (API client in `frontend/src/api.ts`, pages in `frontend/src/pages/`).
- `pytest.ini` — `pythonpath = backend`, `testpaths = backend/tests`.
- `docs/` — the spec. Update docs when behavior changes.
- `.agents/skills/` — superpowers skills installed via the skills CLI.

## TDD (Iron Law)

- No production code without a failing test first. Red → Green → Refactor.
- Scaffolding exception: config files (`pytest.ini`, `__init__.py`) and empty stubs used to observe RED are allowed.
- Run the full suite (`python -m pytest`) before claiming done.

## Conventions

- Production imports use `from app.<module> import ...`.
- DB for local dev: SQLite file via `backend/app/db.py` (`init_db(path)`, default `backend/data/app.db`). Supabase SQL is also documented in `docs/04-data-model.md` for later.
