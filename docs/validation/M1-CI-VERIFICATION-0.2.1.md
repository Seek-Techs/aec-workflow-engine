# Milestone 1 CI verification record

**Build:** AEC-WE-M1-0.2.1  
**Commit:** 6ac47510572365e965709be0048f0526d2444b88  
**Workflow run:** [46597679584](https://github.com/Seek-Techs/aec-workflow-engine/actions/runs/46597679584)  
**Result:** Success  
**Execution date:** 1 December 2026

## Executed checks

1. PostgreSQL 17 service container became healthy.
2. Python 3.12.16 environment and project dependencies installed.
3. Django system check completed with no issues.
4. Migration consistency check completed with no uncommitted model changes.
5. PostgreSQL migrations completed, including evidence, authentication and session tables.
6. Django development server started on 127.0.0.1:8000.
7. HTTP request to /health/ returned: {"status": "ok", "database": "connected"}.
8. pytest collected 12 tests and completed with 12 passed in 1.83 seconds.

## Test distribution

- tests/test_evidence.py: 10 passed.
- tests/test_health.py: 2 passed.

Evidence tests cover registration metadata and SHA-256, metadata retrieval, altered stored bytes, refusal of download after alteration, verified file download, empty-file rejection, invalid project UUID, provenance self-assertion restriction, ORM immutability, uploader access restriction and unauthenticated access.

## Interpretation and limits

This is executed implementation evidence for the capabilities covered by these tests. It is not an acceptance decision for EVD-01 or EVD-02. It does not validate evidence linking, replacement/withdrawal history, decision snapshots, historical reconstruction, full project/organisation authorisation or P5-T01.

The application has been demonstrated in the CI environment, not deployed as a production service. Local execution on the user's workstation has not been verified. The Project Owner has not authorised acceptance-status changes.
