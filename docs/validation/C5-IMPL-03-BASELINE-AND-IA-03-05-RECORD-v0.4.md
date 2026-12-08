# C5-IMPL-03 — Integrated Implementation Baseline Record v0.4

**Work package:** HIS-01.C.5 / C5-IMPL-03  
**Record status:** Post-merge baseline verified; submitted for normal documentation review and integration  
**Recorded:** 8 December 2026  
**Integrated main baseline:** `ef103e20ef0c7edf53122494e095e62aafd9d1c8`  
**WP01/WP02 status:** Technically accepted, merged and post-merge verified  
**Implementation authority:** AD-20 remains effective within its approved C5-IMPL-03 boundary

## 1. Purpose and supersession

This v0.4 record updates the repository baseline after the authorised squash merge of PR #23 and successful post-merge verification.

It supersedes the factual baseline observation in:
`docs/validation/C5-IMPL-03-BASELINE-AND-IA-03-05-RECORD-v0.3.md`.

Earlier baseline records remain unchanged as historical records. This v0.4 record does not alter AD-20, Definition v0.2, the WP01/WP02 technical acceptance decision or merge authorisation. It does not authorise WP03 implementation.

## 2. Integrated repository baseline

The `main` branch was retrieved after PR #23 merge and verified at:

`ef103e20ef0c7edf53122494e095e62aafd9d1c8`

This is the squash merge commit for PR #23:
https://github.com/Seek-Techs/aec-workflow-engine/pull/23

The merge commit:
- has parent `8230d410dd481a702db241fc84fc663571f856a3`;
- has a GitHub-verified commit signature;
- is the current `main` branch head at the time of this record;
- integrates one squash commit relative to the approved implementation baseline.

PR #23's reviewed implementation head was:
`a598f56c7847adea84e7024d0bd0d90371b7860b`.

## 3. Current migration tree

The latest committed history-app migration is:

`0016_c503_wp01_wp02_corrective_integrity.py`

Preceding WP01/WP02 migration:
`0015_c503_wp01_wp02_grant_foundation.py`.

These are additive implementation migrations integrated by PR #23. Migration execution and upgrade verification described below were performed in the isolated GitHub Actions PostgreSQL 17 CI environment. This record does not claim a production or shared database was migrated.

The accepted pre-implementation migration baseline remains migration 0014:
`0014_c5_impl_02r_membership_role_remediation.py`,
blob SHA `e1715fc99643383bde9c65ced7fa253277048c6a`.

## 4. Post-merge CI on exact integrated baseline

- Workflow: Django foundation CI
- Run ID: `48087051836`
- URL: https://github.com/Seek-Techs/aec-workflow-engine/actions/runs/48087051836
- Event: push
- Head SHA: `ef103e20ef0c7edf53122494e095e62aafd9d1c8`
- Workflow conclusion: SUCCESS
- Job: `test`
- Job conclusion: SUCCESS
- Required branch-protection check: `test`, completed successfully on the exact merge SHA.

Verified execution:
1. PostgreSQL 17 service initialised and healthy.
2. Dependencies installed.
3. Django system check passed.
4. Migration consistency check passed — no changes detected.
5. PostgreSQL migrations passed.
6. Django/database health smoke test passed.
7. Pytest: 313 passed in 34.10 seconds.
8. Job and container cleanup completed.

The workflow run metadata and required check-run both identify the exact merge SHA. The `main` branch endpoint also reports that SHA. GitHub's combined-status summary returned pending despite the successful completed required check-run; the successful exact-SHA workflow and check-run are the controlling CI evidence recorded here.

## 5. WP01/WP02 integration disposition

WP01/WP02 are technically accepted, merged and post-merge verified. The final Merge Verification Report is:

`docs/validation/C5-IMPL-03-WP01-WP02-MERGE-VERIFICATION-REPORT-v1.0.md`.

The accepted implementation includes:
- immutable, project-scoped `ScopeSchemaVersion`;
- stable `ApprovalAuthority`;
- immutable `ApprovalAuthorityRevision`;
- `ApprovalAuthorityHolderBasis`;
- creator attribution and PostgreSQL integrity controls in migration 0016;
- migrations 0015 and 0016;
- focused and regression tests, including populated-baseline upgrade/preservation evidence.

The accepted qualifications remain in force: unresolved identity attribution where binding evidence is unavailable; schema digest is not authorship proof; `pgcrypto` is a deployment dependency; authority validity evaluation and typed `ApprovalAuthorityScope` are outside WP01/WP02; authority verification and production migration rehearsal are not accepted in this increment.

## 6. Work-package progress and baseline for subsequent planning

| Work package | Current status |
|---|---|
| WP01 — Scope-schema foundation | COMPLETE — technically accepted, merged, post-merge verified |
| WP02 — Stable grant identity and immutable revision | COMPLETE — technically accepted, merged, post-merge verified |
| WP03 — Typed grant scope | NOT STARTED — authorisation materials to be submitted separately |
| WP04 — Grant lifecycle history | NOT STARTED |
| WP05 — Grant revision lineage | NOT STARTED |
| WP06 — Grant-level supersession | NOT STARTED |
| WP07 — Per-grant historical reconstruction | NOT STARTED |
| WP08 — C5-MIG-04 consolidated migration | NOT STARTED |
| WP09 — Acceptance and regression evidence | NOT STARTED |

The next proposed technical increment is WP03 only. The work package is expected to add typed `ApprovalAuthorityScope` representation bound to exact immutable `ScopeSchemaVersion` records. It must not implement authority evaluation, lifecycle evaluation, delegation or decision integration.

## 7. Continuing governance status

- AD-20 Implementation Authorisation: EFFECTIVE for C5-IMPL-03 within its approved scope.
- WP01/WP02 technical acceptance: ACCEPTED.
- WP01/WP02 merge verification: PASSED and closed.
- WP03 implementation authorisation: NOT YET GRANTED.
- WP03 technical acceptance: NOT APPLICABLE / NOT STARTED.
- WP03 merge authorisation: NOT GRANTED.
- WP04–WP09: NOT STARTED and not accepted.
- C5-IMPL-03 overall: NOT COMPLETE.
- HIS-01: NOT PASSED.
- HIS-02: NOT PASSED.
- P5-T01: BLOCKED.
- MVP readiness: UNESTABLISHED.

This record is a baseline update only. It does not authorise WP03 coding, migration or tests. WP03 requires its own reviewed implementation definition, test allocation, explicit Project Owner authorisation and controlled implementation start.
