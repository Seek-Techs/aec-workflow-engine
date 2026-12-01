# Build manifest

| Field | Value |
|---|---|
| Product | AEC Workflow Intelligence Engine |
| Build identifier | AEC-WE-M1-0.2.1 |
| Milestone | 1 — EvidenceAsset and SHA-256 integrity |
| Specification baseline | AEC-MVIS-001 v0.1 |
| Runtime target | Python 3.12; Django 5.2.8; PostgreSQL 17 |
| Deployment shape | Modular Django application; PostgreSQL service; local media storage adapter |
| Verification | Passed GitHub Actions run 46597679584 |

Build AEC-WE-M1-0.2.1 passed Django checks, migration consistency, PostgreSQL migrations, HTTP server startup, database health verification and 12 automated tests. See docs/validation/M1-CI-VERIFICATION-0.2.1.md for the evidence record.
