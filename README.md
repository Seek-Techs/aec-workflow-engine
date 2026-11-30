# AEC Workflow Intelligence Engine

**Build:** `AEC-WE-M0-0.1.0`  
**Milestone:** 0 — Django/PostgreSQL foundation  
**Implementation baseline:** AEC-MVIS-001 v0.1

The product is an AEC workflow system for preserving traceable relationships among project requirements, engineering evidence, professional reviews, decisions and deliverables. The first implementation is deliberately limited to the approved evidence-and-decision vertical slice.

## Current status

The repository contains the initial Django project foundation, PostgreSQL configuration, a database-aware health endpoint, starter tests and a PostgreSQL-backed CI workflow. Runtime verification is pending; see [`docs/IMPLEMENTATION_STATUS.md`](docs/IMPLEMENTATION_STATUS.md).

P5-T01 remains **BLOCKED** until an identifiable application build and the required evidence-integrity capabilities are implemented and tested. No MVP acceptance criterion is claimed as passed.

## Run locally

```bash
cp .env.example .env
# Edit .env and set unique secret/database credentials
docker compose up -d db
python -m venv .venv
# Activate the virtual environment, then:
pip install -r requirements.txt
python manage.py check
python manage.py runserver
```

Health endpoint: `http://127.0.0.1:8000/health/`

Run automated tests:

```bash
pytest
```

## Scope boundary

In scope for the approved MVP vertical slice: evidence registration and SHA-256 verification, evidence links, replacement and withdrawal history, basic decision recording, decision-basis preservation, and historical reconstruction/export of evidence relationships.

AI/OCR, BIM, BOQ, programme generation, mobile applications, microservices and full project-management features are out of scope for this implementation stage.
