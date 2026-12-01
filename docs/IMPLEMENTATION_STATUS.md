# Implementation status

**Product:** AEC Workflow Intelligence Engine  
**Implementation baseline:** AEC-MVIS-001 v0.1 (approved)  
**Current work package:** Milestone 1 — EvidenceAsset, EvidenceLink, supersession and decision-basis snapshots  
**Last merged build:** AEC-WE-M1-0.4.0  \n**Candidate build:** AEC-WE-M1-0.5.0 (PR #3; not merged)  
**Status:** EvidenceAsset, EvidenceLink and EvidenceSupersession are merged; the decision-basis snapshot candidate passed PostgreSQL-backed CI verification and awaits review/merge.

## Milestone 0 verification

GitHub Actions run [46502724407](https://github.com/Seek-Techs/aec-workflow-engine/actions/runs/46502724407), commit 05b06a859b05646af9cf3ac152b66d1035ad42f1, completed successfully. PostgreSQL started, dependencies installed, Django system check passed and pytest passed.

## Milestone 1 — EvidenceAsset

- EvidenceAsset with UUID identity and project UUID scope.
- File registration with uploader, timestamps, capture/source metadata and provenance trust level.
- SHA-256 digest captured from uploaded bytes.
- Integrity re-check against stored bytes.
- Authenticated metadata retrieval and verified file download.
- Refusal of download when the file is missing or its hash mismatches.
- Application-level refusal of ordinary model update/delete.
- Automated integrity, registration, retrieval and access-control tests.

Build AEC-WE-M1-0.2.0, commit 85f05eec4aa4f208f89c502dd3578b0e201a1318, passed GitHub Actions run [46597442225](https://github.com/Seek-Techs/aec-workflow-engine/actions/runs/46597442225).

Build AEC-WE-M1-0.2.1, source/workflow commit 6ac47510572365e965709be0048f0526d2444b88, passed GitHub Actions run [46597679584](https://github.com/Seek-Techs/aec-workflow-engine/actions/runs/46597679584). The documentation-only follow-up commit 1b934d9383c71ba7a7726cd1fe25d6d261b976e4 also passed run [46597863954](https://github.com/Seek-Techs/aec-workflow-engine/actions/runs/46597863954).

The 0.2.1 verification covered PostgreSQL 17 startup, Python dependency installation, Django system check, migration consistency, PostgreSQL migrations, HTTP server startup, database connectivity through /health/ and 12/12 tests. See docs/validation/M1-CI-VERIFICATION-0.2.1.md.

## Milestone 1 — EvidenceLink increment

Implemented in build AEC-WE-M1-0.3.0:
- One EvidenceAsset can be linked to multiple target record revisions without duplicating the file.
- Each link has a stable UUID, target type, target record UUID, target revision UUID, purpose, creator and creation timestamp.
- Purpose is constrained to supports, contradicts or context.
- Withdrawal requires an actor, timestamp and reason.
- Withdrawn links remain retrievable; repeated withdrawal is refused.
- Application-level update/delete protection preserves link identity and target details.
- Withdrawing one link does not delete or modify the EvidenceAsset or its other links.
- Authenticated API endpoints list, create and withdraw links.
- Automated tests cover reuse, exact target references, purpose, attribution, withdrawal history, retained asset bytes, repeated withdrawal and invalid requests.

Detailed behaviour and limitations: docs/implementation/M1-EVIDENCE-LINK.md.

## Current verification status

Source commit 0c5aa59eb4ea555c4852ddfa5794b0e930ff20d7 was tested through verification PR #1. GitHub Actions run [46620097185](https://github.com/Seek-Techs/aec-workflow-engine/actions/runs/46620097185) completed successfully: PostgreSQL migrations, Django checks, application/database health smoke test and 19/19 automated tests passed. The verification record is docs/validation/M1-EVIDENCE-LINK-CI-VERIFICATION.md.

## Milestone 1 — EvidenceAsset replacement and supersession

Build AEC-WE-M1-0.4.0 implements a separate immutable EvidenceSupersession event linking an original asset to a distinct replacement asset. It records the actor, reason, occurred-at and recorded-at. The original file and hash remain retrievable. A linear replacement chain (A → B → C) is supported; cross-project supersession and a second replacement branch from the same original are refused. Asset lifecycle status is derived from the event rather than written back to the immutable EvidenceAsset.

The authenticated replacement endpoint is POST /api/evidence/{evidence_asset_id}/replace/. Historical state is queried through GET /api/evidence/{evidence_asset_id}/history/?at={ISO-8601}&view=as_known_then|as_now_understood. The query distinguishes event time from record time for supersession history.

GitHub Actions run [46640950371](https://github.com/Seek-Techs/aec-workflow-engine/actions/runs/46640950371) passed: Django checks, migration consistency, PostgreSQL migrations, HTTP/database health check and 27/27 tests. Detailed evidence: docs/validation/M1-EVIDENCE-SUPERSESSION-CI-VERIFICATION.md. Implementation details: docs/implementation/M1-EVIDENCE-SUPERSESSION.md. The implementation was merged through PR #2, merge commit c3d1bfb00084b4989998b9bf80e2f8d6ac39da4c.

## Milestone 1 — Decision and Decision-Basis Snapshot candidate

Candidate build AEC-WE-M1-0.5.0 is proposed in PR #3. It adds:
- Immutable ReviewDecision records with project scope, exact target record/revision, decision kind/outcome, conditions/comments, acting user and occurred-at/recorded-at.
- One DecisionBasisSnapshot per decision, with a frozen decision-context copy, capture actor/time and a canonical SHA-256 digest.
- Ordered DecisionBasisItem records for selected EvidenceAssets and optional exact EvidenceLinks.
- Snapshot copies of asset identity, metadata, SHA-256 integrity state, provenance and supersession state.
- Snapshot copies of link identity, purpose, exact target revision, creator/time and active/withdrawn state including withdrawal actor/time/reason.
- Explicit distinction between evidence relied upon and evidence considered but not relied upon.
- Retrieval from snapshot copies rather than current EvidenceAsset/EvidenceLink state; digest is recomputed on retrieval.
- Authenticated endpoints POST /api/decisions/ and GET /api/decisions/{decision_id}/.

GitHub Actions run [46645812899](https://github.com/Seek-Techs/aec-workflow-engine/actions/runs/46645812899) passed on candidate source commit 91c471e9a0034f7ca58948fa1245399b1f4065d4: Django system check, migration consistency, PostgreSQL migrations, HTTP/database health smoke test and 37/37 tests. This is CI verification of the PR candidate, not acceptance validation or a merged-main build. See docs/implementation/M1-DECISION-BASIS-SNAPSHOT.md and docs/validation/M1-DECISION-BASIS-SNAPSHOT-CI-VERIFICATION.md.

The API explicitly reports authority verification as not implemented. A recorded decision identifies its actor but does not prove that the actor held formal authority.

## Known limitations

- Target record/revision UUIDs are stored, but target existence and cross-project scope cannot yet be validated because the target domain models and ProjectMembership are not implemented.
- Project-wide historical reconstruction and export are not implemented. Decision-basis snapshot retrieval is implemented only in the PR #3 candidate.
- ProjectMembership and organisation-level access control are not implemented. As an interim safeguard, only the uploader or staff/superuser can access an asset and its links.
- ORM-level immutability is not a database-level tamper-proof guarantee; direct SQL or database administration can bypass model methods.
- Retention, restricted access, lawful deletion and object-store versioning remain unresolved.
- A user-facing login interface is not yet implemented; authenticated API access is currently exercised through Django authentication sessions.

P5-T01 remains BLOCKED until the complete evidence chain, including decision-basis snapshots and project-wide historical reconstruction/export, exists and can be tested. Acceptance-criteria statuses remain unchanged.
