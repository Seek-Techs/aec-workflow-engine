# AEC Workflow Intelligence Engine

**Build:** AEC-WE-M1-0.3.0  
**Milestone:** 1 — EvidenceAsset, SHA-256 integrity and EvidenceLink  
**Implementation baseline:** AEC-MVIS-001 v0.1

The product is an AEC workflow system for preserving traceable relationships among project requirements, engineering evidence, professional reviews, decisions and deliverables. The first implementation is deliberately limited to the approved evidence-and-decision vertical slice.

## Current status

Milestone 0 passed its PostgreSQL-backed GitHub Actions checks. Milestone 1 implements authenticated evidence registration, SHA-256 integrity checking, metadata retrieval, integrity-checked download and EvidenceLink creation/listing/withdrawal. The EvidenceLink source increment passed PostgreSQL-backed GitHub Actions run [46620097185](https://github.com/Seek-Techs/aec-workflow-engine/actions/runs/46620097185), with 19/19 tests passing. See docs/IMPLEMENTATION_STATUS.md and docs/implementation/M1-EVIDENCE-LINK.md.

P5-T01 remains BLOCKED. Asset replacement/supersession, decision-basis snapshots, historical reconstruction and export are not yet implemented. No MVP acceptance criterion is claimed as passed. No MVP acceptance criterion is claimed as passed.

## Run locally

    cp .env.example .env
    docker compose up -d db
    python -m venv .venv
    pip install -r requirements.txt
    python manage.py migrate
    python manage.py check
    python manage.py runserver

Create an application user with python manage.py createsuperuser. The current interim access rule allows the uploader or staff/superuser to retrieve an evidence asset and its links.

Run automated tests with pytest.

Health endpoint: http://127.0.0.1:8000/health/

## Evidence API

- POST /api/evidence/ — multipart registration (project_id UUID and file required).
- GET /api/evidence/{evidence_asset_id}/ — metadata and current SHA-256 verification.
- GET /api/evidence/{evidence_asset_id}/download/ — download only if stored bytes still match the registered hash.
- GET /api/evidence/{evidence_asset_id}/links/ — list active and withdrawn relationships.
- POST /api/evidence/{evidence_asset_id}/links/create/ — create a relationship to an exact target revision.
- POST /api/evidence-links/{evidence_link_id}/withdraw/ — withdraw a relationship with actor, time and reason.

See docs/implementation/M1-EVIDENCE-ASSET.md and docs/implementation/M1-EVIDENCE-LINK.md for request fields, lifecycle semantics and limitations.

## Scope boundary

The approved MVP vertical slice includes evidence registration and SHA-256 verification, evidence links, replacement and withdrawal history, basic decision recording, decision-basis preservation, and historical reconstruction/export of evidence relationships.

AI/OCR, BIM, BOQ, programme generation, mobile applications, microservices and full project-management features are out of scope for this implementation stage.
