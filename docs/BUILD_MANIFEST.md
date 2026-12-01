# Build manifest

| Field | Value |
|---|---|
| Product | AEC Workflow Intelligence Engine |
| Last merged build | AEC-WE-M1-0.4.0 |
| Candidate build | AEC-WE-M1-0.5.0 (PR #3; not merged) |
| Milestone | 1 — EvidenceAsset, SHA-256 integrity, EvidenceLink, supersession and decision-basis snapshots and independent reconstruction candidate |
| Specification baseline | AEC-MVIS-001 v0.1 |
| Runtime target | Python 3.12; Django 5.2.8; PostgreSQL 17 |
| Deployment shape | Modular Django application; PostgreSQL service; local media storage adapter |
| Source status | EvidenceAsset, EvidenceLink, EvidenceSupersession, ReviewDecision and DecisionBasisSnapshot merged to main; merge commit 97f57ffa2c523377c9ae7555fee334923ce8657a. Independent reconstruction candidate is on feature/independent-decision-reconstruction. |
| Last merged verification | GitHub Actions run 46640950371; 27/27 tests |
| Candidate verification | GitHub Actions run 46645812899; 37/37 tests; PR #3 not merged |

Build 0.2.1 verification evidence is recorded in docs/validation/M1-CI-VERIFICATION-0.2.1.md. Build AEC-WE-M1-0.3.0 source commit 0c5aa59eb4ea555c4852ddfa5794b0e930ff20d7 passed run [46620097185](https://github.com/Seek-Techs/aec-workflow-engine/actions/runs/46620097185) with 19/19 tests. Build AEC-WE-M1-0.4.0 supersession source commit 6f8c955891c7d7b5bffaeecfad8741ec63858512 passed run [46640950371](https://github.com/Seek-Techs/aec-workflow-engine/actions/runs/46640950371) with 27/27 tests. Django checks, migration consistency, PostgreSQL migrations, HTTP/database health smoke test and the full test suite passed. See docs/validation/M1-EVIDENCE-SUPERSESSION-CI-VERIFICATION.md, docs/implementation/M1-EVIDENCE-SUPERSESSION.md and docs/validation/M1-DECISION-BASIS-SNAPSHOT-CI-VERIFICATION.md.
