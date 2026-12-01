# Build manifest

| Field | Value |
|---|---|
| Product | AEC Workflow Intelligence Engine |
| Last merged build | AEC-WE-M1-0.5.0 |
| Candidate build | AEC-WE-M1-0.6.0 — Independent Decision Reconstruction (PR #4; not merged) |
| Milestone | 1 — EvidenceAsset, SHA-256 integrity, EvidenceLink, supersession, decision-basis snapshots and snapshot-only reconstruction |
| Specification baseline | AEC-MVIS-001 v0.1 |
| Runtime target | Python 3.12; Django 5.2.8; PostgreSQL 17 |
| Deployment shape | Modular Django application; PostgreSQL service; local media storage adapter |
| Merged source status | EvidenceAsset, EvidenceLink, EvidenceSupersession, ReviewDecision and DecisionBasisSnapshot merged to main in commit `97f57ffa2c523377c9ae7555fee334923ce8657a` |
| Last merged verification | GitHub Actions run [46646234461](https://github.com/Seek-Techs/aec-workflow-engine/actions/runs/46646234461); 37/37 tests |
| Candidate verification | GitHub Actions run [46649633976](https://github.com/Seek-Techs/aec-workflow-engine/actions/runs/46649633976); 40/40 tests; PR #4 open and not merged |

The 0.5.0 decision-basis snapshot source commit `1f6499ec5cef3d2b83ce96a2bb601047d16dc44a` passed run [46646234461](https://github.com/Seek-Techs/aec-workflow-engine/actions/runs/46646234461). The workflow passed Django checks, migration consistency, PostgreSQL migrations, HTTP/database health smoke test and 37/37 tests.

Earlier verification records: build 0.2.1 — [46597679584](https://github.com/Seek-Techs/aec-workflow-engine/actions/runs/46597679584); build 0.3.0 — [46620097185](https://github.com/Seek-Techs/aec-workflow-engine/actions/runs/46620097185); build 0.4.0 — [46640950371](https://github.com/Seek-Techs/aec-workflow-engine/actions/runs/46640950371). See `docs/validation/M1-INDEPENDENT-DECISION-RECONSTRUCTION-CI-VERIFICATION.md` for the 0.6.0 candidate verification and the corresponding earlier records under `docs/validation/`.
