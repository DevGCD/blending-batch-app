# Blending Batch App

> Web application to digitalize blending batch records for a distillery: formulas, additions, measurements, signatures, release and audit trail.

🇪🇸 [Leer en español](README.es.md)

## Problem

Blending batch records are kept on paper and spreadsheets: formulas are copied by hand, measurements are transcribed from instrument screens, and approvals are signed on printed forms. This is slow, error-prone and hard to trace.

This project replaces that with a single web application (mobile friendly) that calculates formulas, guides the operator through measurements, stores every record with a full audit trail, and produces the documents required for release.

## Scope and status

The full scope is described in [`docs/Master_Document.md`](docs/Master_Document.md) (requirements, process diagrams and acceptance criteria). Development is split in phases (see [`docs/Roadmap.md`](docs/Roadmap.md)).

**Current state: Phase 0 (foundations).**

| Area | Status |
|---|---|
| Project setup, configuration, test framework | Done |
| Data access: SQLAlchemy, Alembic migrations, request-scoped transactions, UTC timestamps | Done |
| Continuous integration with an ephemeral PostgreSQL | Done |
| Users and roles: domain model, use cases and PostgreSQL persistence | Done at the domain/persistence level; no HTTP API yet |
| Audit base, passwordless login, permissions API, frontend | Planned |
| Formula catalog, batch workflow, reports | Planned (phases 1–3) |

The only HTTP endpoint today is `GET /health`.

## Stack

- **Python 3.14**, **FastAPI**, **Uvicorn**
- **PostgreSQL 18**, **SQLAlchemy 2**, **Alembic** (migrations), **psycopg 3**
- **pytest**: 931 tests (771 without a database, 160 need PostgreSQL), **pytest-cov**
- **GitHub Actions** with an ephemeral PostgreSQL service per run
- **Docker Compose** for the development database

## Architecture

The code follows a modular, hexagonal style: domain rules do not depend on frameworks, and everything external (database, mail, file storage) sits behind a port with a swappable adapter.

```mermaid
flowchart LR
    Client[Browser / mobile] --> API[FastAPI]
    API --> App[Application layer<br/>use cases]
    App --> Domain[Domain<br/>entities and rules]
    App --> Ports[Ports]
    Ports --> PG[PostgreSQL adapter<br/>SQLAlchemy]
    Ports -.planned.-> Mail[Mail adapter]
    Ports -.planned.-> Storage[Storage adapter]
    PG --> DB[(PostgreSQL)]
    Alembic[Alembic migrations] --> DB
```

More diagrams (process, sequences, ER, deployment) are in [`docs/diagrams/`](docs/diagrams/).

## Run locally

Requirements: Python 3.14 and Git.

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
cp .env.example .env               # Windows: Copy-Item .env.example .env
uvicorn app.main:app --reload
```

Then open http://127.0.0.1:8000/health or the API docs at http://127.0.0.1:8000/docs.

Configuration is read from environment variables (and from `.env` outside production). See [`.env.example`](.env.example). `SECRET_KEY` and `DATABASE_URL` are required when `APP_ENV=production`.

## Run the tests

```bash
python -m pytest -m "not database"    # no database needed (771 tests)
```

The `database` tests create and drop temporary databases, so they need a PostgreSQL server and a role that can create databases (`TEST_DATABASE_URL`). A ready-made development instance is defined in [`deploy/dev-db/`](deploy/dev-db/):

```bash
cd deploy/dev-db
mkdir secrets                      # ignored by Git
# write a password into each of: secrets/admin_password, secrets/dev_password, secrets/test_password
docker compose up -d
```

It listens on `127.0.0.1:15432` only. Set `TEST_DATABASE_URL` to `postgresql+psycopg://appweb_test:<test_password>@127.0.0.1:15432/postgres` and run the full suite with `python -m pytest -rs`. Without a database those tests fail instead of being skipped.

A development database with **fictitious data only** is used during development; no production data is stored in this repository or used by the tests.

## Repository structure

```
app/            Application code (config, shared infrastructure, modules)
  modules/auth/   Users and roles: domain, application, ports, PostgreSQL adapter
  shared/         Database, transactions, clock, time zones
migrations/     Alembic migrations
tests/          Unit and integration tests
docs/           Requirements (Master Document), design, test plan, roadmap, diagrams
specs/          Specification and technical plan of each Phase 0 work item
deploy/dev-db/  Development PostgreSQL (Docker Compose)
scripts/        build_docs.py: builds docs/Master_Document.md from its sources
.github/        CI workflow
```

`docs/Master_Document.md` is generated: edit `docs/_src/master_en.md` and `docs/diagrams/*.mmd`, then run `python scripts/build_docs.py` (`--check` verifies it is up to date).

## Development process

The project is built spec-first with AI assistants working under explicit roles:

1. A **specification** is written for each work item, with acceptance criteria and open questions.
2. A **technical plan** and a **task list** follow (`tasks.md` is a local working document and is not versioned).
3. One assistant (Claude Code, the *builder*) implements code, tests and documentation within the authorized step. See [`CLAUDE.md`](CLAUDE.md).
4. A second assistant (the *auditor*) reviews each delivery and reports prioritized findings without modifying files. See [`AGENTS.md`](AGENTS.md).
5. The human maintainer resolves doubts, decides on corrections and approves every Pull Request.

The agreement is in [`docs/Proceso_Desarrollo.md`](docs/Proceso_Desarrollo.md); the reusable steps are in `.claude/skills/` and `.agents/skills/`. Specifications and design documents are written in Spanish.

## Impact / Roadmap

In development; no production metrics published yet.

Phases: 0 foundations (in progress) → 1 formula catalog and preview → 2 batch MVP → 3 consultation and reports → 4 improvements. See [`docs/Roadmap.md`](docs/Roadmap.md).

## License

[MIT](LICENSE)
