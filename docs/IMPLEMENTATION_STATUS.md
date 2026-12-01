# Implementation status

**Product:** AEC Workflow Intelligence Engine  
**Implementation baseline:** AEC-MVIS-001 v0.1 (approved)  
**Current work package:** Milestone 1 — EvidenceAsset and integrity  
**Build identifier:** AEC-WE-M1-0.2.0  
**Status:** Source committed; Milestone 0 CI passed; Milestone 1 CI verification pending.

## Milestone 0 verification

GitHub Actions run [46502724407](https://github.com/Seek-Techs/aec-workflow-engine/actions/runs/46502724407), commit 05b06a859b05646af9cf3ac152b66d1035ad42f1, completed successfully. The job started PostgreSQL, installed dependencies, ran the Django system check and pytest, and completed with success.

## Milestone 1 scope added

- EvidenceAsset with UUID identity and project UUID scope.
- File registration with uploader, timestamps, capture/source metadata and provenance trust level.
- SHA-256 digest captured from uploaded bytes.
- Integrity re-check against stored bytes.
- Authenticated metadata retrieval and verified file download.
- Refusal of download when the file is missing or its hash mismatches.
- Application-level refusal of ordinary model update/delete.
- Automated integrity, registration, retrieval and access-control tests.

## Verification status

| Check | Status | Evidence |
|---|---|---|
| Milestone 0 CI | Passed | Workflow run 46502724407 |
| Milestone 1 source committed | Complete | Current repository commit |
| Django system check | Pending | Milestone 1 CI |
| Migration consistency | Pending | Milestone 1 CI |
| PostgreSQL migrations | Pending | Milestone 1 CI |
| Evidence registration tests | Pending | Milestone 1 CI |
| SHA-256 alteration detection | Pending | Milestone 1 CI |
| Evidence retrieval/download tests | Pending | Milestone 1 CI |

The local execution environment used for this work does not have Django or Docker installed. Milestone 1 verification will therefore rely on the committed PostgreSQL-backed GitHub Actions execution, with its job steps and logs inspected before reporting results.

## Known limitations

- EvidenceLink, asset replacement/supersession, link withdrawal and decision-basis snapshots are not yet implemented.
- ProjectMembership and organisation-level access control are not yet implemented. As an interim safeguard, only the uploader or staff/superuser can retrieve an asset.
- ORM-level immutability is not a database-level tamper-proof guarantee.
- Retention, restricted access, lawful deletion and object-store versioning remain unresolved.

P5-T01 remains BLOCKED until the required evidence relationships, replacement/withdrawal history and decision-basis capabilities exist and are tested. Acceptance-criteria statuses remain unchanged.
