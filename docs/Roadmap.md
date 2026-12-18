# Roadmap

Summary of the phased plan. Requirements are in `docs/Master_Document.md`; the detailed design of
Phase 0 is in `docs/Diseno_Funcional_Tecnico.md` (Spanish). Estimates assume part-time development.

## Phases

| Phase | Scope | Status |
|---|---|---|
| **0 — Foundations** | Project setup, data access and migrations, CI, users and roles, audit base, passwordless login, deployment environment, backups, storage and mail adapters | In progress |
| **1 — Formula catalog and preview** | Formula model and versioning, bulk Excel import with report, loss categories, specs, calculation engine, preview on mobile | Planned |
| **2 — Batch MVP** | Batch creation and numbering, additions, guided measurements with photos, signature, PDF records, tasting form, release workflow, controlled reopen, basic search | Planned |
| **3 — Consultation and reports** | Reports by period and product, losses and consumption, CSV/PDF export, assisted reading of instrument photos | Planned |
| **4 — Improvements** | Storage migration, mail provider options, specs and alerts for all products, barrel-level registry, warehouse integration, digital tasting form | Backlog |

## Phase 0 work items

| Item | Work | Status |
|---|---|---|
| F0-01 | Project base, configuration and test framework | Done |
| F0-02 | Continuous integration (GitHub Actions, ephemeral PostgreSQL) | Done |
| F0-03 | Data access and migrations (SQLAlchemy, Alembic, request-scoped transactions, UTC timestamps) | Done |
| F0-04 | Users and roles: domain model, use cases and PostgreSQL persistence (no HTTP endpoints yet) | Done |
| F0-05 | Audit base and initial administrator creation | Planned |
| F0-06 | Mail port and console adapter | Planned |
| F0-07 | Storage port and local adapter | Planned |
| F0-08 | Magic-link login, session and CSRF protection | Planned |
| F0-09 | PIN and inactivity lock | Planned |
| F0-10 | Role-based permissions and user administration API | Planned |
| F0-11 | Audit log query and export | Planned |
| F0-12 | Base frontend: sign-in, users and audit | Planned |
| F0-13 | Security headers and technical logs | Planned |
| F0-14 | Deployment environment (Docker Compose, PostgreSQL, proxy, HTTPS) | Blocked on infrastructure |
| F0-15 | Local backups and restore rehearsal | Planned |
| F0-16 | Cloud storage adapter and test file | Blocked on authorization |
| F0-17 | Encrypted backup copy in cloud storage | Blocked on authorization |
| F0-18 | Workflow-based mail adapter and real mail test | Blocked on infrastructure |
| F0-19 | Phase closing | Planned |

## Recommended order

1. F0-01 → F0-02 → F0-03 → F0-04 → F0-05
2. F0-06 and F0-07 (independent of each other)
3. F0-08 → F0-09 → F0-10 → F0-11
4. F0-13 (after F0-08) and F0-12 (after F0-11)
5. F0-14 → F0-15 once the infrastructure is verified
6. F0-16, F0-17, F0-18 once their blockers are lifted
7. F0-19

Blocked items do not stop F0-01 to F0-13, which can be completed with the local and console
adapters and a development database.
