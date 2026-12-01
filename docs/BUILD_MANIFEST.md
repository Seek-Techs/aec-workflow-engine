# Build manifest

| Field | Value |
|---|---|
| Product | AEC Workflow Intelligence Engine |
| Last merged build | AEC-WE-M1-0.4.0 |\n| Candidate build | AEC-WE-M1-0.5.0 (PR #3; not merged) |
| Milestone | 1 — EvidenceAsset, SHA-256 integrity, EvidenceLink, supersession and decision-basis snapshot candidate |
| Specification baseline | AEC-MVIS-001 v0.1 |
| Runtime target | Python 3.12; Django 5.2.8; PostgreSQL 17 |
| Deployment shape | Modular Django application; PostgreSQL service; local media storage adapter |
| Source status | EvidenceAsset, EvidenceLink and EvidenceSupersession merged to main; ReviewDecision and DecisionBasisSnapshot candidate in PR #3, source commit 91c471e9a0034f7ca58948fa1245399b1f4065d4 |
| Last merged verification | GitHub Actions run 46640950371; 27/27 tests |\n| Candidate verification | GitHub Actions run 46645812899; 37/37 tests; PR #3 not merged |

Build 0.2.1 verification evidence is recorded in docs/validation/M1-CI-VERIFICATION-0.2.1.md. Build AEC-WE-M1-0.3.0 source commit 0c5aa59eb4ea555c4852ddfa5794b0e930ff20d7 passed run [46620097185](https://github.com/Seek-Techs/aec-workflow-engine/actions/runs/46620097185) with 19/19 tests. Build AEC-WE-M1-0.4.0 supersession source commit 6f8c955891c7d7b5bffaeecfad8741ec63858512 passed run [46640950371](https://github.com/Seek-Techs/aec-workflow-engine/actions/runs/46640950371) with 27/27 tests. Django checks, migration consistency, PostgreSQL migrations, HTTP/database health smoke test and the full test suite passed. See docs/validation/M1-EVIDENCE-SUPERSESSION-CI-VERIFICATION.md, docs/implementation/M1-EVIDENCE-SUPERSESSION.md and docs/validation/M1-DECISION-BASIS-SNAPSHOT-CI-VERIFICATION.md.
