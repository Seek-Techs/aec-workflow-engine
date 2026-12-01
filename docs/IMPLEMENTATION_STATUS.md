# Implementation status

**Product:** AEC Workflow Intelligence Engine  
**Implementation baseline:** AEC-MVIS-001 v0.1 (approved)  
**Current work package:** Milestone 1 — EvidenceAsset and integrity  
**Build identifier:** AEC-WE-M1-0.2.1  
**Status:** Milestone 1 foundation, evidence tests and startup/database smoke test passed in GitHub Actions.

## Milestone 0 verification

GitHub Actions run [46502724407](https://github.com/Seek-Techs/aec-workflow-engine/actions/runs/46502724407), commit 05b06a859b05646af9cf3ac152b66d1035ad42f1, completed successfully. PostgreSQL started, dependencies installed, Django system check passed and pytest passed.

## Milestone 1 implementation

- EvidenceAsset with UUID identity and project UUID scope.
- File registration with uploader, timestamps, capture/source metadata and provenance trust level.
- SHA-256 digest captured from uploaded bytes.
- Integrity re-check against stored bytes.
- Authenticated metadata retrieval and verified file download.
- Refusal of download when the file is missing or its hash mismatches.
- Application-level refusal of ordinary model update/delete.
- Automated integrity, registration, retrieval and access-control tests.

## Verification evidence

Build AEC-WE-M1-0.2.0, commit 85f05eec4aa4f208f89c502dd3578b0e201a1318, passed GitHub Actions run [46597442225](https://github.com/Seek-Techs/aec-workflow-engine/actions/runs/46597442225). It completed Django checks, migration consistency, PostgreSQL migrations and 12/12 tests.

Build AEC-WE-M1-0.2.1, commit 6ac47510572365e965709be0048f0526d2444b88, passed GitHub Actions run [46597679584](https://github.com/Seek-Techs/aec-workflow-engine/actions/runs/46597679584).

| Check | Result | Evidence |
|---|---|---|
| PostgreSQL 17 service startup | Passed | CI service container healthy |
| Dependency installation | Passed | CI pip install step |
| Django system check | Passed | No issues reported |
| Migration consistency | Passed | makemigrations --check --dry-run |
| PostgreSQL schema migration | Passed | Evidence, auth and session migrations applied |
| Django HTTP application startup | Passed | runserver started and /health/ returned HTTP success |
| Database connectivity from running app | Passed | Health response: {"status": "ok", "database": "connected"} |
| Automated tests | Passed: 12/12 | 10 evidence tests + 2 health tests |

The detailed run evidence is filed in docs/validation/M1-CI-VERIFICATION-0.2.1.md.

## Known limitations

- EvidenceLink, asset replacement/supersession, link withdrawal and decision-basis snapshots are not yet implemented.
- ProjectMembership and organisation-level access control are not yet implemented. As an interim safeguard, only the uploader or staff/superuser can retrieve an asset.
- ORM-level immutability is not a database-level tamper-proof guarantee.
- Retention, restricted access, lawful deletion and object-store versioning remain unresolved.
- A user-facing login interface is not yet implemented; authenticated API access is currently exercised through Django authentication sessions.

P5-T01 remains BLOCKED until the required evidence relationships, replacement/withdrawal history and decision-basis capabilities exist and are tested. Acceptance-criteria statuses remain unchanged.
