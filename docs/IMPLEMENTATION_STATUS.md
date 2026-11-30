# Implementation status

**Product:** AEC Workflow Intelligence Engine  
**Implementation baseline:** AEC-MVIS-001 v0.1 (approved)  
**Current work package:** Milestone 0 — executable Django/PostgreSQL foundation  
**Build identifier:** AEC-WE-M0-0.1.0  
**Status:** Source foundation prepared; runtime verification pending.

## Scope delivered in this milestone

- Django project entry point and settings.
- PostgreSQL-only application database configuration.
- PostgreSQL 17 Docker Compose service with readiness health check.
- Environment-variable configuration and `.env.example`.
- Database-aware `GET /health/` endpoint.
- Initial Django test cases.
- GitHub Actions workflow to execute Django checks and tests against PostgreSQL.

## Verification status

| Check | Status | Evidence |
|---|---|---|
| Source files created | Complete | Repository tree |
| Python syntax compilation | Pass (local) | `python -m compileall -q manage.py backend tests` |
| Django system check | Pending | Django unavailable in current execution environment |
| Application startup | Pending | Django unavailable in current execution environment |
| PostgreSQL service startup | Pending | Docker unavailable in current execution environment |
| Database connectivity | Pending | Requires running PostgreSQL service |
| Automated tests | Pending | Requires Django dependencies and PostgreSQL |
| GitHub CI execution | Pending | Triggered by commit; result to be inspected |

No test is represented as passed until its result is captured. P5-T01 remains BLOCKED. Acceptance criteria statuses remain unchanged.

## Local run instructions

1. Install Python 3.12+ and Docker Compose.
2. Copy `.env.example` to `.env` and set a unique `DJANGO_SECRET_KEY` and database password.
3. Start PostgreSQL with `docker compose up -d db`.
4. Create and activate a virtual environment.
5. Install dependencies: `pip install -r requirements.txt`.
6. Run `python manage.py check`.
7. Run `python manage.py runserver`.
8. Visit `http://127.0.0.1:8000/health/`; expected response when PostgreSQL is available: `{"status":"ok","database":"connected"}`.
9. Run `pytest`.

This is a foundation only. Evidence and decision domain models, migrations, APIs and P5-T01 test implementation are not yet delivered.
