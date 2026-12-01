# Build manifest

| Field | Value |
|---|---|
| Product | AEC Workflow Intelligence Engine |
| Build identifier | AEC-WE-M1-0.3.0 |
| Milestone | 1 — EvidenceAsset, SHA-256 integrity and EvidenceLink |
| Specification baseline | AEC-MVIS-001 v0.1 |
| Runtime target | Python 3.12; Django 5.2.8; PostgreSQL 17 |
| Deployment shape | Modular Django application; PostgreSQL service; local media storage adapter |
| Source status | EvidenceLink implementation committed to main |
| Verification | Passed GitHub Actions run 46620097185; 19/19 tests |

Build 0.2.1 verification evidence is recorded in docs/validation/M1-CI-VERIFICATION-0.2.1.md. Build AEC-WE-M1-0.3.0 source commit 0c5aa59eb4ea555c4852ddfa5794b0e930ff20d7 passed PostgreSQL-backed GitHub Actions run [46620097185](https://github.com/Seek-Techs/aec-workflow-engine/actions/runs/46620097185). Django checks, migration consistency, PostgreSQL migrations, HTTP/database health smoke test and 19/19 tests passed. See docs/validation/M1-EVIDENCE-LINK-CI-VERIFICATION.md for the run record. See docs/implementation/M1-EVIDENCE-LINK.md for the implemented behaviour and limitations.
