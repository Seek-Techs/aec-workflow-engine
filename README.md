# AEC Workflow Intelligence Engine

**Last merged build:** AEC-WE-M1-0.5.0  
**Candidate build:** AEC-WE-M1-0.6.0  
**Milestone:** 1 — EvidenceAsset, EvidenceLink, supersession and decision-basis snapshots  
**Implementation baseline:** AEC-MVIS-001 v0.1

The product is an AEC workflow system for preserving traceable relationships among project requirements, engineering evidence, professional reviews, decisions and deliverables. The first implementation is deliberately limited to the approved evidence-and-decision vertical slice.

## Current status

Milestone 0 passed its PostgreSQL-backed GitHub Actions checks. Milestone 1 implements authenticated evidence registration, SHA-256 integrity checking, EvidenceLink relationships, EvidenceAsset supersession, immutable ReviewDecision records and frozen DecisionBasisSnapshot records. Build AEC-WE-M1-0.5.0 was merged to main through PR #3 (merge commit `97f57ffa2c523377c9ae7555fee334923ce8657a`) after PostgreSQL-backed GitHub Actions run [46646234461](https://github.com/Seek-Techs/aec-workflow-engine/actions/runs/46646234461) passed with 37/37 tests. Candidate build AEC-WE-M1-0.6.0 adds a portable decision-reconstruction export and an offline verifier; it has passed PostgreSQL-backed CI run [46649633976](https://github.com/Seek-Techs/aec-workflow-engine/actions/runs/46649633976) with 40/40 tests and is awaiting owner review in PR #4. See docs/IMPLEMENTATION_STATUS.md and the Milestone 1 implementation records.

P5-T01 remains BLOCKED. Decision-basis snapshots are merged. A snapshot-only reconstruction package has passed CI in candidate build 0.6.0, but project-wide historical reconstruction and deliverable export are not yet implemented. Formal ApprovalAuthority and ProjectMembership enforcement also remain outstanding. No MVP acceptance criterion is claimed as passed.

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
- POST /api/evidence/{evidence_asset_id}/replace/ — upload a new asset and record its supersession of the original.
- GET /api/evidence/{evidence_asset_id}/history/?at={ISO-8601}&view={as_known_then|as_now_understood} — retrieve supersession state at a selected time.
- POST /api/decisions/ — record a decision and capture its frozen evidence basis in one transaction.
- GET /api/decisions/{decision_id}/ — retrieve the decision and verify its frozen basis digest.
- GET /api/decisions/{decision_id}/reconstruction/ — export a portable reconstruction package from the frozen snapshot (candidate build 0.6.0).

Verify an exported package offline with `python scripts/verify_decision_reconstruction.py path/to/decision-reconstruction.json`. See docs/implementation/M1-EVIDENCE-LINK.md, docs/implementation/M1-EVIDENCE-SUPERSESSION.md, docs/implementation/M1-DECISION-BASIS-SNAPSHOT.md and docs/implementation/M1-INDEPENDENT-DECISION-RECONSTRUCTION.md for request fields, lifecycle semantics and limitations.

## Scope boundary

The approved MVP vertical slice includes evidence registration and SHA-256 verification, evidence links, replacement and withdrawal history, basic decision recording and decision-basis preservation. Snapshot-only decision reconstruction is the next candidate increment; complete project-wide history and deliverable export remain outstanding.

AI/OCR, BIM, BOQ, programme generation, mobile applications, microservices and full project-management features are out of scope for this implementation stage.
