# Build manifest

| Field | Value |
|---|---|
| Product | AEC Workflow Intelligence Engine |
| Last accepted/integrated implementation increment | C5-IMPL-01.R — Identity Foundation remediation (Project Owner accepted and integrated following AD-5 to AD-7) |
| Next work package | Project Owner acceptance assessment for C5-IMPL-02.R, followed by a separate merge assessment (PR #17 remains open, draft and unmerged) |
| Milestone | 1 — EvidenceAsset, SHA-256 integrity, EvidenceLink, supersession, decision-basis snapshots and independent decision reconstruction |
| Specification baseline | AEC-MVIS-001 v0.1 |
| Runtime target | Python 3.12; Django 5.2.8; PostgreSQL 17 |
| Deployment shape | Modular Django application; PostgreSQL service; local media storage adapter |
| Merged source status | EvidenceAsset, EvidenceLink, EvidenceSupersession, ReviewDecision, DecisionBasisSnapshot and independent decision reconstruction merged to main in commit `df976deacc20505fd8e57362d2123ab0537e4358` |
| Last merged verification | Candidate source commit `1d09671b575cf15ac556c5c18ce9a3c2af2b2934`; GitHub Actions run [46650006175](https://github.com/Seek-Techs/aec-workflow-engine/actions/runs/46650006175); 40/40 tests |
| Pull request | [#4 — Add independent decision reconstruction export and verifier](https://github.com/Seek-Techs/aec-workflow-engine/pull/4), merged 1 December 2026 |
| Merge commit | `0d4b77c0e47c8d79ea6331aa675c3594b1876666` |

The 0.6.0 CI run verified Django checks, migration consistency, PostgreSQL migrations, HTTP/database health smoke test and 40/40 tests on the PR source commit. The squash merge commit itself is a distinct Git commit; do not describe it as the tested source commit.

Earlier verification records: build 0.2.1 — [46597679584](https://github.com/Seek-Techs/aec-workflow-engine/actions/runs/46597679584); build 0.3.0 — [46620097185](https://github.com/Seek-Techs/aec-workflow-engine/actions/runs/46620097185); build 0.4.0 — [46640950371](https://github.com/Seek-Techs/aec-workflow-engine/actions/runs/46640950371); build 0.5.0 — [46646234461](https://github.com/Seek-Techs/aec-workflow-engine/actions/runs/46646234461). See `docs/validation/` for detailed verification records.

HIS-01 and HIS-02 remain NOT PASSED. The current planning branch contains a proposed plan, an illustrative timeline fixture and a ten-question oracle; these are not application implementation or acceptance evidence.


## HIS-01.C implementation candidate

- Accepted technical design: HIS-01.B, PR [#6](https://github.com/Seek-Techs/aec-workflow-engine/pull/6), merge commit `35e10cd0100b5c634edf8b1c68b52750b58113e2`.
- Candidate implementation branch: `implementation/his-01-c-history-primitives`.
- Increment: HIS-01.C.1 — shared historical mixins, document/requirement revision and determination records, and EvidenceLink withdrawal events.
- Corrective increment: shared event mixin and explicit project/actor snapshot for EvidenceLinkWithdrawal; predecessor-reference validation; issue-time single-source semantics; regression tests and documentation.
- Corrective CI verification: tested source commit `b84f06d8458db3a8d8514db926765a29a12fc2d8`; GitHub Actions run [46719280671](https://github.com/Seek-Techs/aec-workflow-engine/actions/runs/46719280671); Django checks, migration consistency, PostgreSQL migrations, HTTP/database health and 60/60 tests passed. The latest PR head `f2bce435893586779e75c07080d7fa72b4b3a830` was also verified by run [46719663032](https://github.com/Seek-Techs/aec-workflow-engine/actions/runs/46719663032), 60/60 tests passed.
- Verification record: `docs/validation/HIS-01-C1-CORRECTIVE-CI-VERIFICATION.md`.
- PR #7 remains open for technical review; no merge commit or accepted build has been created. No HIS-01/HIS-02 acceptance or readiness change.


## HIS-01.C.1 merge and HIS-01.C.2 candidate

- HIS-01.C.1 PR [#7](https://github.com/Seek-Techs/aec-workflow-engine/pull/7) merged into main on 1 December 2026.
- Tested PR head: `fe6194ab5a656965957130dd745e7fcb402c9755`; CI run [46719984045](https://github.com/Seek-Techs/aec-workflow-engine/actions/runs/46719984045), 60/60 tests passed with Django checks, migration consistency, PostgreSQL migrations and application/database health smoke test.
- Squash merge commit: `df976deacc20505fd8e57362d2123ab0537e4358`. The merge commit is distinct from the tested PR head.
- HIS-01.C.2 candidate branch: `implementation/his-01-c2-observation-action-history`.
- Scope: Observation and CorrectiveAction identities, immutable revisions, append-only status events, project/parent/revision validation and regression tests.
- C.2 PR-head verification: tested commit `79749f8d0518744f3a22dfd71c2b613cf032adb9`; GitHub Actions run [46723409827](https://github.com/Seek-Techs/aec-workflow-engine/actions/runs/46723409827); 69/69 tests passed, with Django check, migration consistency, PostgreSQL migrations and HTTP/database health all passed. PR #8 remains open; owner review and acceptance are pending. Do not represent the candidate as merged.
- HIS-01/HIS-02 remain NOT PASSED; P5-T01 remains BLOCKED; acceptance criteria and MVP readiness are unchanged.


C.2 verification record: `docs/validation/HIS-01-C2-CI-VERIFICATION.md`. The initial run 46723204771 failed four test constructors due to duplicate project_id keyword arguments; the corrected head passed run 46723409827. No HIS-01/HIS-02 acceptance or readiness change.


## C.5 design and planning baselines

- C.5 design package: PR [#11](https://github.com/Seek-Techs/aec-workflow-engine/pull/11), merged to main; merge commit `450b0095dac649d163dba03c0dc855b3ebfea0e2`.
- C.5 implementation plan and five supporting specifications: PR [#12](https://github.com/Seek-Techs/aec-workflow-engine/pull/12), merged to main; merge commit `259ed8202bef0e7783b6d4f6f461e9177dc787cf`.
- Project Owner separately authorised C.5 implementation on 2 December 2026, starting with C5-IMPL-01.

## C5-IMPL-01 — Identity Foundation candidate

- PR [#13](https://github.com/Seek-Techs/aec-workflow-engine/pull/13), branch `implementation/c5-impl-01-identity-foundation`.
- Candidate source currently includes stable IndividualIdentity, project-scoped IndividualAccountBinding, IdentityPolicyReference, AD-4 status events, controlled lifecycle services, migration `history.0007_identity_foundation`, focused tests and an implementation record.
- The exact candidate source SHA is tracked by the live PR #13 head. No CI run or check result is currently associated with the candidate.
- CI check-runs were not returned for the candidate head at this time. No tests, migrations or CI runs are claimed as passed.
- C5-IMPL-01 and C5-IMPL-01.R were subsequently accepted by the Project Owner and integrated under AD-5, AD-6 and AD-7. The earlier candidate-status text in this historical section is superseded by the current status section below.
- Known limitations: policy source authenticity/registration authority not verified; overlapping interval enforcement is application/model-level only; ORM immutability is not database tamper-proofing.
- Governance unchanged: WP-02 frozen; HIS-01/HIS-02 NOT PASSED; P5-T01 BLOCKED; acceptance criteria unchanged; MVP readiness unestablished.


## Current implementation status — 3 December 2026

### C5-IMPL-01 and C5-IMPL-01.R

- Identity Foundation and its bounded remediation were accepted by the Project Owner and integrated following AD-5, AD-6 and AD-7.
- The independent-review waiver under AD-5 applied only to C5-IMPL-01.R. It does not extend to later work.

### C5-IMPL-02 — Membership and Role History

- PR [#17](https://github.com/Seek-Techs/aec-workflow-engine/pull/17), branch `implementation/c5-impl-02-membership-role-history`.
- Implemented and CI-verified at the original candidate head `7c03dd79a68b8228ab7277668a4ef1278f5fee47`: 259 passed in both push and pull-request workflows.
- Project Owner accepted the implementation/verification report but explicitly withheld technical acceptance and merge authorisation.
- Follow-up technical review identified C5-TR-01 through C5-TR-06; all six were accepted for remediation under AD-8.

### C5-IMPL-02.R — Membership and Role History Remediation

- Remediation definition approved under AD-8; scope strictly C5-TR-01 through C5-TR-06 and combined scenarios C5R-X01 through C5R-X08.
- Implemented on the PR #17 branch with migration `history.0014_c5_impl_02r_membership_role_remediation`.
- Tested source head: `1e6fce24201af9d23cddaee0aeaf0e670f277981`.
- Push CI run [47171376584](https://github.com/Seek-Techs/aec-workflow-engine/actions/runs/47171376584), run #299: 287/287 tests passed.
- Pull-request CI run [47171385870](https://github.com/Seek-Techs/aec-workflow-engine/actions/runs/47171385870), run #300: 287/287 tests passed.
- Both runs passed Django checks, migration consistency, PostgreSQL 17 migrations and Django/database health smoke tests.
- Implementation record: `docs/implementation/C5-IMPL-02R-MEMBERSHIP-ROLE-REMEDIATION-IMPLEMENTATION.md`.
- CI verification record: `docs/validation/C5-IMPL-02R-CI-VERIFICATION.md`.
- Follow-up technical review and Project Owner acceptance assessment remain separate gates. PR #17 remains open, draft and unmerged; merge authorisation has not been granted.

### Governance status

- HIS-01: NOT PASSED.
- HIS-02: NOT PASSED.
- P5-T01: BLOCKED.
- MVP acceptance criteria: unchanged.
- MVP readiness: UNESTABLISHED.

Passing CI does not automatically grant technical acceptance, Project Owner acceptance, HIS-01/HIS-02 acceptance or merge authority.
