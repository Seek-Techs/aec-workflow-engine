# Implementation status

**Product:** AEC Workflow Intelligence Engine  
**Implementation baseline:** AEC-MVIS-001 v0.1 (approved)  
**Conceptual baseline:** WP-02 frozen for the current validation scope  
**Last accepted/integrated implementation increment:** C5-IMPL-02 — Membership and Role History (accepted and merged under AD-9 / AD-10)  
**Main branch merge commit:** `df976deacc20505fd8e57362d2123ab0537e4358`  
**Next work package:** Continue sequenced HIS-01 implementation; project-wide historical reconstruction and broader acceptance remain outstanding  
**Governance:** HIS-01 NOT PASSED; HIS-02 NOT PASSED; P5-T01 BLOCKED; MVP readiness UNESTABLISHED.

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


## C5 implementation status — 3 December 2026

### C5-IMPL-01 — Identity Foundation

C5-IMPL-01 and its bounded remediation C5-IMPL-01.R were accepted by the Project Owner and integrated following AD-5, AD-6 and AD-7. AD-5's independent-review waiver was explicitly limited to C5-IMPL-01.R and does not extend to C5-IMPL-02.R.

### C5-IMPL-02 — Membership and Role History

- PR [#17](https://github.com/Seek-Techs/aec-workflow-engine/pull/17), branch `implementation/c5-impl-02-membership-role-history`.
- Implementation head `7c03dd79a68b8228ab7277668a4ef1278f5fee47) passed 259/259 tests in both push and pull-request CI workflows, including Django checks, migration consistency, PostgreSQL 17 migrations and database health.
- The Project Owner accepted the implementation/verification report but did not grant technical acceptance or merge authorisation.
- Follow-up technical review identified six findings, C5-TR-01 through C5-TR-06. The Project Owner accepted these findings and approved their remediation baseline under AD-8.

### C5-IMPL-02.R — Membership and Role History Remediation

- **Definition:** Approved under AD-8.
- **Authorised scope:** C5-TR-01 through C5-TR-06 only; mandatory combined scenarios C5R-X01 through C5R-X08.
- **Implementation migration:** `history.0014_c5_impl_02r_membership_role_remediation`.
- **Tested source head:** `1e6fce24201af9d23cddaee0aeaf0e670f277981`.
- **Push CI:** [47171376584](https://github.com/Seek-Techs/aec-workflow-engine/actions/runs/47171376584), run #299 — 287 passed, 0 failed, 0 skipped.
- **Pull-request CI:** [47171385870](https://github.com/Seek-Techs/aec-workflow-engine/actions/runs/47171385870), run #300 — 287 passed, 0 failed, 0 skipped.
- Both workflows passed Django system checks, migration consistency, PostgreSQL 17 migrations and Django/database health smoke tests.
- Implementation record: `docs/implementation/C5-IMPL-02R-MEMBERSHIP-ROLE-REMEDIATION-IMPLEMENTATION.md`.
- CI verification record: `docs/validation/C5-IMPL-02R-CI-VERIFICATION.md`.

### Follow-up review and acceptance gates

- Follow-up technical review: completed; recommendation to proceed to Project Owner acceptance assessment.
- Project Owner acceptance assessment: accepted under AD-9.
- Merge assessment: completed; conditional readiness confirmed.
- PR #17: closed and merged under AD-10; squash merge commit `8fd6c60bb2be9979dacc23684fd62053c6749eb4`.
- Merge authorisation: granted under AD-10 and executed.

### Governance and readiness

- WP-02 remains frozen for the current validation scope.
- HIS-01: NOT PASSED.
- HIS-02: NOT PASSED.
- P5-T01: BLOCKED.
- MVP acceptance criteria: unchanged.
- MVP readiness: UNESTABLISHED.

Implementation and passing CI do not automatically establish technical acceptance, Project Owner acceptance, HIS-01/HIS-02 acceptance or merge authority.


## C5-IMPL-02 — Membership and Role History (AD-9 / AD-10)

- PR [#17](https://github.com/Seek-Techs/aec-workflow-engine/pull/17), branch `implementation/c5-impl-02-membership-role-history`.
- Project Owner acceptance assessment recorded as AD-9; formal decision record: `docs/decisions/AD-9-PROJECT-OWNER-ACCEPTANCE-C5-IMPL-02R.md`.
- Accepted implementation head: `964a92806143b45808325237b189f726f3220702`.
- Accepted verification: 287 passed, 0 failed, 0 skipped; Django system checks, migration consistency, PostgreSQL 17 migrations and database health verification passed.
- C5-IMPL-02.R remediation addresses the six accepted review findings C5-TR-01 through C5-TR-06 and combined scenarios C5R-X01 through C5R-X08.
- PR #17 was merged into `main` on 7 December 2026 under AD-10 after all stated administrative preconditions were completed. Squash merge commit: `8fd6c60bb2be9979dacc23684fd62053c6749eb4`.
- Scope excludes ApprovalAuthority, Delegation, AuthorityExercise, project-wide Historical Reconstruction, Export Verification and overall MVP acceptance/readiness.
- The independent-review obligations for C5-IMPL-08 and MVP-level validation remain unchanged.



## Governance status after AD-10

- HIS-01: **NOT PASSED**.
- HIS-02: **NOT PASSED**.
- P5-T01: **BLOCKED**.
- MVP acceptance criteria: unchanged.
- MVP readiness: **UNESTABLISHED**.



## C5-IMPL-03 — IA-03 precondition closure (AD-15 / AD-16)

- C5-IMPL-03 Definition v0.2 was approved under AD-14 and is now filed verbatim on `governance/ad16-ia03-closure` at `docs/implementation/C5-IMPL-03-IMPLEMENTATION-DEFINITION-v0.2.md` (file commit `5596814fbd75f2c612487a42c86b0000737354d2`). PR #18 remains open/unmerged; IA-03-01 remains partial pending integration and verification on `main`.
- AD-15 was approved with preconditions. AD-16 authorises closure of IA-03-01 through IA-03-05 only. The C5-IMPL-03 implementation gate remains closed pending a final Project Owner decision.
- Governance closure branch: `governance/ad16-ia03-closure`, created from main commit `3a7faf7a8b418d8ac02781a3fb5d14c236fee53c`.
- Closure artefacts on the governance branch: complete Definition v0.2, AD-14 and AD-16 decision records, updated C5-IMPL-03 increment-specific test allocation (including C503-AC01–18 mapping), updated supporting-document crosswalk, baseline record and IA-03 precondition closure register. The allocation and crosswalk have been checked against Definition v0.2 §§3–18; IA-03-02 and IA-03-03 remain partial pending integration on `main`.
- Live GitHub metadata reports `main` as protected, but required status-check contexts and checks are empty. Administrative protection settings could not be fully inspected by the connected integration. IA-03-04 remains NOT SATISFIED.
- Baseline observed: main `3a7faf7a8b418d8ac02781a3fb5d14c236fee53c`; latest history migration `0014_c5_impl_02r_membership_role_remediation`; CI run [47781048816](https://github.com/Seek-Techs/aec-workflow-engine/actions/runs/47781048816) succeeded on the exact main SHA.
- No C5-IMPL-03 implementation branch, application code, model, migration or implementation test has been created.
- HIS-01 and HIS-02 remain NOT PASSED; P5-T01 remains BLOCKED; MVP readiness remains UNESTABLISHED.


## C5-IMPL-03 IA-03 closure update — 7 December 2026

- The complete approved Definition v0.2 was filed verbatim on `governance/ad16-ia03-closure` at `docs/implementation/C5-IMPL-03-IMPLEMENTATION-DEFINITION-v0.2.md`.
- Increment-specific test allocation v0.1 was cross-checked against Definition v0.2 §§14–15 and updated to map C503-AC01–18 and the existing C5-AT allocation.
- Supporting-document crosswalk v0.1 was updated against Definition v0.2 §§3–18 and identifies the exact controlling repository path.
- PR [#18](https://github.com/Seek-Techs/aec-workflow-engine/pull/18) remains open and unmerged. IA-03-01, IA-03-02 and IA-03-03 remain partial pending integration and verification on `main`.
- IA-03-04 remains open: `main` is reported protected, but required status-check contexts/checks are empty; the connected integration cannot access administrator-only protection details. Administrator evidence is outstanding.
- IA-03-05 remains partial: the existing baseline is still `3a7faf7a8b418d8ac02781a3fb5d14c236fee53c`; refresh after documentation integration and reverify migration/CI evidence.
- No C5-IMPL-03 implementation branch, application code, models, migrations or implementation tests have been created. Coding remains NOT AUTHORISED.


## IA-03 post-merge reassessment — 7 December 2026

PR #18 (documentation-only governance package) was merged into `main` at `d10b9a1ef7e154a6d646c448aa63dcf7578bd197`. Post-merge push CI run `47812749049` completed successfully on that exact SHA; Django checks, migration consistency, PostgreSQL migrations, database health smoke test and pytest all completed successfully. Exact pytest count was not extracted.

The complete approved Definition v0.2, AD-14 record, test allocation and supporting-document crosswalk are verified as integrated on `main`. IA-03-01, IA-03-02 and IA-03-03 are assessed COMPLETE, subject to final Project Owner acceptance in the effectiveness assessment.

The post-merge baseline refresh records the main SHA, latest history migration `0014_c5_impl_02r_membership_role_remediation.py` (blob `e1715fc99643383bde9c65ced7fa253277048c6a`) and successful CI run. It is on `governance/ia03-postmerge-baseline` pending its own documentation-only PR integration; IA-03-05 remains PARTIAL.

IA-03-04 remains OPEN. Live branch metadata reports `main` protected, but required status-check contexts/checks are empty. Administrator-verifiable evidence for required check `test`, PR integration/review enforcement, disabled force pushes and disabled branch deletion remains outstanding.

No C5-IMPL-03 implementation branch, application code, model implementation, implementation tests or C5-MIG-04 has been created. Implementation Authorisation remains NOT EFFECTIVE. HIS-01 and HIS-02 remain NOT PASSED; P5-T01 remains BLOCKED; MVP readiness remains UNESTABLISHED.


## Final IA-03 evidence update — 8 December 2026

PR #19 integrated the post-PR #18 baseline refresh at main commit `3104773b3fecbb3a24bda2d8c04e2109250de0c9`. Post-merge CI run [47813414265](https://github.com/Seek-Techs/aec-workflow-engine/actions/runs/47813414265) completed successfully on that exact SHA. The test job passed dependency installation, Django system check, migration consistency, PostgreSQL migrations, Django/database health smoke test and pytest. Exact pytest count was not extracted.

The Project Owner has provided administrator confirmation that the classic `main` branch-protection rule was saved with Require a pull request before merging enabled, Require approvals enabled with one approval, Require status checks enabled with GitHub Actions check `test` selected, and Allow force pushes and Allow deletions unchecked. The connected integration receives HTTP 403 when requesting detailed branch protection, so the configuration is recorded as administrator-attested and not independently API-verified.

The final IA-03-05 baseline refresh records main SHA `3104773b3fecbb3a24bda2d8c04e2109250de0c9`, latest history migration 0014 (blob `e1715fc99643383bde9c65ced7fa253277048c6a`) and successful CI run `47813414265`. It is being integrated through a documentation-only PR. IA-03-05 remains partial until that record is verified on main.

Provisional precondition disposition: IA-03-01 COMPLETE; IA-03-02 COMPLETE; IA-03-03 COMPLETE; IA-03-04 ADMINISTRATOR-ATTESTED (direct API verification unavailable); IA-03-05 pending final baseline-record integration and verification. C5-IMPL-03 Implementation Authorisation remains NOT EFFECTIVE pending final Project Owner assessment and acceptance.

No C5-IMPL-03 implementation branch, application code, models, implementation tests or C5-MIG-04 migration has been created. HIS-01 and HIS-02 remain NOT PASSED; P5-T01 remains BLOCKED; MVP readiness remains UNESTABLISHED.
