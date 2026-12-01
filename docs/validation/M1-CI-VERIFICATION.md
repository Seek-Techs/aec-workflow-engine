# Milestone 1 CI verification record

**Build:** AEC-WE-M1-0.2.0  
**Commit:** 85f05eec4aa4f208f89c502dd3578b0e201a1318  
**Workflow run:** [46597442225](https://github.com/Seek-Techs/aec-workflow-engine/actions/runs/46597442225)  
**Result:** Success  
**Execution date:** 1 December 2026

## Executed checks

1. PostgreSQL 17 service container initialised and became ready to accept connections.
2. Python 3.12.16 environment prepared and project dependencies installed.
3. Django system check completed successfully.
4. makemigrations --check --dry-run completed successfully; no uncommitted model changes were detected.
5. PostgreSQL migrations completed, including evidence.0001_initial, Django authentication and session migrations.
6. pytest collected 12 tests and completed with 12 passed in 1.78 seconds.

## Test distribution

- tests/test_evidence.py: 10 passed.
- tests/test_health.py: 2 passed.

The evidence tests cover registration metadata and hash, metadata retrieval, altered stored bytes, refusal of download after alteration, verified file download, empty file, invalid project UUID, provenance self-assertion restriction, ORM immutability, uploader access boundary and unauthenticated access.

## Interpretation

This is executed implementation evidence for the capabilities covered by these tests. It is not a pass decision for EVD-01 or EVD-02, and it does not validate evidence linking, replacement/withdrawal history, decision snapshots, historical reconstruction, full project/organisation authorisation or P5-T01. The Project Owner has not authorised acceptance-status changes.

The next source baseline adds an explicit HTTP server startup and database health smoke test; that result is tracked separately.
