# Implementation status

**Product:** AEC Workflow Intelligence Engine  
**Implementation baseline:** AEC-MVIS-001 v0.1 (approved)  
**Conceptual baseline:** WP-02 frozen for the current validation scope  
**Last merged implementation increment:** HIS-01.C.1 (60 tests passed on PR head before merge)  
**Main branch merge commit:** `df976deacc20505fd8e57362d2123ab0537e4358`  
**Next work package:** HIS-01.C.2 — Observation and Corrective-Action History (PR #8 open; PR-head CI passed; owner review pending)  
**Governance:** Acceptance criteria unchanged; P5-T01 BLOCKED; MVP readiness not established.

## Milestone 0 verification

GitHub Actions run [46502724407](https://github.com/Seek-Techs/aec-workflow-engine/actions/runs/46502724407), commit `05b06a859b05646af9cf3ac152b66d1035ad42f1`, completed successfully. PostgreSQL started, dependencies installed, Django system check passed and pytest passed.

## Milestone 1 — merged implementation foundations

### EvidenceAsset — AEC-WE-M1-0.2.1

- UUID identity and project UUID scope.
- File registration with uploader, timestamps, capture/source metadata and provenance trust level.
- SHA-256 digest captured from uploaded bytes and rechecked against stored bytes.
- Authenticated metadata retrieval and verified file download.
- Download refused when the file is missing or its hash mismatches.
- Application-level refusal of ordinary model update/delete.

GitHub Actions run [46597679584](https://github.com/Seek-Techs/aec-workflow-engine/actions/runs/46597679584) passed the Django checks, migration checks, PostgreSQL migrations, HTTP/database health smoke test and 12/12 tests.

### EvidenceLink — AEC-WE-M1-0.3.0

- One EvidenceAsset can link to multiple target record revisions without duplicating the file.
- Each link has stable identity, target type/record/revision, purpose, creator and creation timestamp.
- Withdrawal requires actor, timestamp and reason; withdrawn links remain retrievable.
- Withdrawing one link does not delete or modify the asset or its other links.

GitHub Actions run [46620097185](https://github.com/Seek-Techs/aec-workflow-engine/actions/runs/46620097185) passed PostgreSQL migrations, Django checks, application/database health and 19/19 tests.

### EvidenceAsset replacement and supersession — AEC-WE-M1-0.4.0

- Replacement creates a distinct EvidenceAsset and an immutable EvidenceSupersession event.
- Original file and hash remain retrievable.
- Actor, reason, occurred-at and recorded-at are preserved.
- Linear A → B → C supersession is supported; cross-project supersession and duplicate replacement branches are refused.
- Historical query is scoped to the supersession state of one evidence asset.

GitHub Actions run [46640950371](https://github.com/Seek-Techs/aec-workflow-engine/actions/runs/46640950371) passed Django checks, migration consistency, PostgreSQL migrations, HTTP/database health and 27/27 tests. The implementation was merged through PR #2, merge commit `c3d1bfb00084b4989998b9bf80e2f8d6ac39da4c`.

### Decision-Basis Snapshot — AEC-WE-M1-0.5.0

- Immutable ReviewDecision records with exact target record/revision, decision kind/outcome, conditions/comments, actor and occurred-at/recorded-at.
- Frozen DecisionBasisSnapshot and ordered DecisionBasisItem records.
- Captured asset/link metadata and states, including relied-upon versus considered-but-not-relied-upon disposition.
- Snapshot digest verification and protection against ordinary application-level mutation/deletion.

GitHub Actions run [46646234461](https://github.com/Seek-Techs/aec-workflow-engine/actions/runs/46646234461) passed on source commit `1f6499ec5cef3d2b83ce96a2bb601047d16dc44a`: Django checks, migration consistency, PostgreSQL migrations, HTTP/database health and 37/37 tests. Merged through PR #3, merge commit `97f57ffa2c523377c9ae7555fee334923ce8657a`.

Formal ApprovalAuthority and ProjectMembership checks remain unimplemented. A decision identifies its acting user but does not establish that the user held authority.

### Independent Decision Reconstruction — AEC-WE-M1-0.6.0

- Authenticated endpoint: `GET /api/decisions/{decision_id}/reconstruction/`.
- Portable JSON package generated from frozen DecisionBasisSnapshot and DecisionBasisItem records, not current EvidenceAsset, EvidenceLink or EvidenceSupersession state.
- Standard-library offline verifier checks package and snapshot hashes, item identity consistency and renders a readable decision/evidence summary.
- Tests mutate current EvidenceAsset and EvidenceLink rows after decision capture and confirm that the original exported basis remains unchanged.
- Tampering and access-control tests are included.

Candidate source commit `1d09671b575cf15ac556c5c18ce9a3c2af2b2934` passed GitHub Actions run [46650006175](https://github.com/Seek-Techs/aec-workflow-engine/actions/runs/46650006175): Django system check, migration consistency, PostgreSQL 17 migrations, HTTP/database health smoke test and 40/40 tests.

PR [#4](https://github.com/Seek-Techs/aec-workflow-engine/pull/4) was merged on 1 December 2026. Squash merge commit: `0d4b77c0e47c8d79ea6331aa675c3594b1876666`. The tested PR source commit and merge commit are distinct. The merge commit has not been represented here as a separate CI-tested source build.

## HIS-01 — Project-wide Historical Reconstruction

Planning has begun on branch `planning/his-01-project-history`.

Planning artefacts:
- `docs/implementation/HIS-01-PROJECT-WIDE-HISTORICAL-RECONSTRUCTION-PLAN.md`
- `docs/validation/HIS-01-TEN-QUESTION-ORACLE.md`
- `test_data/his01/drainage_timeline_illustrative.json`

The plan follows LOGICAL_ARCHITECTURE.md §10–11, VALIDATION_REPORT.md §5 and MVP_V3_ACCEPTANCE_CRITERIA.md §N. It distinguishes *as known then* (record time) from *as now understood* (event time) and sets out a ten-question acceptance oracle.

The current repository does not yet contain controlled document revision/status models, requirement revisions and applicability/confirmation history, observation/action records, contractor responses, verification attempts, ProjectMembership or ApprovalAuthority. EvidenceLink withdrawal has no separate record-time field. The current evidence history endpoint is limited to one asset's supersession state. The new project-wide historical query is not implemented.

The planning fixture and oracle are explicitly illustrative and are not implementation evidence. HIS-01 and HIS-02 remain NOT PASSED.

## Known limitations

- Target record/revision UUIDs in EvidenceLink are not validated against implemented target-domain models.
- ProjectMembership and organisation-level access control are not implemented. Evidence access remains under an interim uploader/staff/superuser rule.
- ORM-level immutability is not database-level tamper proofing; direct SQL or database administration can bypass model methods.
- Local storage is used; production object-store versioning and retention guarantees are not implemented.
- The independent decision reconstruction package does not include original evidence file bytes.
- One-decision reconstruction is not project-wide historical reconstruction and does not create a DeliverableVersion manifest.
- A user-facing login interface is not implemented; authenticated API access is exercised through Django authentication sessions.

## Governance and readiness

- WP-02 conceptual baseline remains frozen.
- No acceptance criterion status has been upgraded by these implementation increments.
- P5-T01 remains **BLOCKED** until the complete evidence chain and required independent reconstruction are demonstrated.
- HIS-01 and HIS-02 remain **NOT PASSED**.
- MVP readiness is **not established**.


## HIS-01.C — implementation in progress

HIS-01.B was accepted and merged in PR [#6](https://github.com/Seek-Techs/aec-workflow-engine/pull/6), merge commit `35e10cd0100b5c634edf8b1c68b52750b58113e2`.

HIS-01.C.1 is under review on branch `implementation/his-01-c-history-primitives`. The initial CI run passed, but technical review identified gaps in withdrawal attribution/project scope, revision predecessor validation and duplicate document issue-time representation. A corrective increment has been pushed to the same PR branch:

- EvidenceLinkWithdrawal now uses the shared HistoricalEventMixin, carries explicit project scope, actor snapshot, provenance and the shared event identity.
- Withdrawal event project scope is checked against the linked evidence asset; the legacy `withdrawn_by` accessors remain compatible.
- Dangling, self-referential and cross-project revision predecessor references are rejected.
- Document issue time is represented only by the `DocumentVersionEvent` issue event's `occurred_at`; the parallel `DocumentVersion.issued_at` field has been removed.
- Regression tests cover actor snapshots, project scope, predecessor integrity and issue-time semantics.

The EvidenceLink migration remains additive. Existing withdrawn links are not backfilled with invented record times; they remain legacy history with unknown withdrawal-record-time coverage. The corrected source commit `b84f06d8458db3a8d8514db926765a29a12fc2d8` passed GitHub Actions run [46719280671](https://github.com/Seek-Techs/aec-workflow-engine/actions/runs/46719280671): Django system check, migration consistency (`No changes detected`), PostgreSQL migrations, Django/database health smoke test and 60/60 tests. The latest PR head at `f2bce435893586779e75c07080d7fa72b4b3a830` was also verified successfully by run [46719663032](https://github.com/Seek-Techs/aec-workflow-engine/actions/runs/46719663032), with 60/60 tests and all workflow steps passed. The verification record is `docs/validation/HIS-01-C1-CORRECTIVE-CI-VERIFICATION.md`. The PR remains open for technical review and has not been merged. Observation/action history, contractor submissions/responses, verification attempts, ProjectMembership, ApprovalAuthority, the project-wide history endpoint and independent project-history export remain outstanding. HIS-01 and HIS-02 remain NOT PASSED.

## Current position after PR #7 merge (1 December 2026)

PR [#7](https://github.com/Seek-Techs/aec-workflow-engine/pull/7) was merged into main by squash merge. Tested PR head: `fe6194ab5a656965957130dd745e7fcb402c9755`; merge commit: `df976deacc20505fd8e57362d2123ab0537e4358`. GitHub Actions run [46719984045](https://github.com/Seek-Techs/aec-workflow-engine/actions/runs/46719984045) passed 60/60 tests and the recorded Django, migration, PostgreSQL and health checks on the PR head. The merge commit is distinct from that tested source commit.

HIS-01.C.1 is merged. It adds shared historical primitives, document and requirement identity/revision/determination records, and immutable evidence-withdrawal events with explicit project scope and actor snapshot. The model-level and database-level limitations documented in the PR remain in force.

HIS-01.C.2 is being implemented on branch `implementation/his-01-c2-observation-action-history`. The candidate adds Observation and CorrectiveAction identities, immutable revisions and append-only status events, plus tests and an implementation note. PR-head commit `79749f8d0518744f3a22dfd71c2b613cf032adb9` passed GitHub Actions run [46723409827](https://github.com/Seek-Techs/aec-workflow-engine/actions/runs/46723409827), including Django checks, migration consistency, PostgreSQL migrations, application/database health and 69/69 tests. PR #8 remains open for technical review and owner acceptance. Contractor submission/response history, VerificationAttempt, ProjectMembership, ApprovalAuthority, HIS-01.D query service and HIS-01.E export remain outstanding.

Governance remains unchanged: WP-02 frozen; HIS-01 and HIS-02 NOT PASSED; P5-T01 BLOCKED; acceptance criteria unchanged; MVP readiness unestablished.


CI verification record: `docs/validation/HIS-01-C2-CI-VERIFICATION.md`. The initial C.2 run [46723204771](https://github.com/Seek-Techs/aec-workflow-engine/actions/runs/46723204771) exposed four test-construction TypeErrors from duplicate project_id keyword arguments; the corrected PR head was then verified successfully by run 46723409827. No HIS-01/HIS-02 acceptance or readiness change.


## HIS-01.C.5 — implementation authorised; C5-IMPL-01 candidate

The C.5 design baseline was merged through PR [#11](https://github.com/Seek-Techs/aec-workflow-engine/pull/11), merge commit `450b0095dac649d163dba03c0dc855b3ebfea0e2`. The owner-approved implementation plan and five supporting specifications were merged through PR [#12](https://github.com/Seek-Techs/aec-workflow-engine/pull/12), merge commit `259ed8202bef0e7783b6d4f6f461e9177dc787cf`.

The Project Owner separately authorised implementation on 2 December 2026, beginning with C5-IMPL-01 — Identity Foundation.

Candidate PR [#13](https://github.com/Seek-Techs/aec-workflow-engine/pull/13), branch `implementation/c5-impl-01-identity-foundation`, introduces:

- `IndividualIdentity` — stable immutable person identity.
- `IndividualAccountBinding` — project-scoped immutable account-subject binding with provider and time context.
- `IdentityPolicyReference` — immutable project-specific identity policy revision.
- `IdentityBindingStatusEvent` — append-only Pending, Verified, Disputed and Revoked lifecycle events.
- Atomic Pending-binding creation and controlled status-transition services.
- Migration `history.0007_identity_foundation`.
- Focused identity foundation tests and an implementation record at `docs/implementation/C5-IMPL-01-IDENTITY-FOUNDATION-IMPLEMENTATION.md`.

The candidate is not yet CI-verified or owner-accepted. The latest candidate PR head at the time of this update is `fbd9c376ffa30601871c0023f70b778c3f9f0219`. GitHub Actions returned no workflow run, check-run or commit status for that head; no tests are claimed as passed. The exact PR head must receive PostgreSQL migration, Django check, migration consistency, health smoke-test and full pytest evidence before merge/acceptance.

Known stage limitations are documented in the PR: project identity policy source authenticity/registration authority is not authenticated by this stage; overlapping binding intervals are currently checked at application/model level rather than with a database exclusion constraint; ORM immutability is not database tamper-proofing. No membership, role, grant, delegation, decision integration or public API is included.

C.5 implementation is authorised and underway, but C5-IMPL-01 verification/acceptance remains pending. WP-02 remains frozen; HIS-01/HIS-02 remain NOT PASSED; P5-T01 remains BLOCKED; acceptance criteria are unchanged and MVP readiness remains unestablished.
