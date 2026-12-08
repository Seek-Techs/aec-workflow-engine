# C5-IMPL-03 WP01/WP02 Corrective Verification Report v0.1

**Date:** 8 December 2026  
**PR:** #23 — Implement C503-WP01 scope schema and WP02 grant identity foundation  
**Implementation branch:** `implementation/c5-impl-03`  
**Corrective implementation commit verified by CI:** `680737e325091807cf35037db54e7383c1c6fde3`  
**Approved implementation baseline:** `8230d410dd481a702db241fc84fc663571f856a3`

## 1. Purpose and disposition

This report records implementation corrections and verification evidence for the four formal WP01/WP02 technical-review findings:

- F-01 — Creator attribution.
- F-02 — Schema digest trust boundary.
- F-03 — Populated-database upgrade evidence.
- F-04 — Role-occupancy evidential requirement.

The corrections remain within the approved WP01/WP02 boundary. They do not introduce typed grant-scope rows (WP03), lifecycle evaluation, delegation, authority verification, AuthorityExercise, decision integration, project-wide reconstruction or export verification.

**Current disposition:** corrective implementation and CI verification complete for this candidate; independent technical review outstanding; technical acceptance not granted; merge authorisation not granted; HIS-01 acceptance not granted.

## 2. Finding dispositions

### F-01 — Creator attribution

**Corrective implementation**

Migration `0016_c503_wp01_wp02_corrective_integrity` adds creator-attribution context to:

- `ScopeSchemaVersion`
- `ApprovalAuthority`
- `ApprovalAuthorityRevision`
- `ApprovalAuthorityHolderBasis`

The records retain the authenticated `created_by` account and now also preserve, where evidenced:

- Exact `IndividualIdentity` reference.
- Exact `IndividualAccountBinding` reference.
- Exact `IdentityBindingStatusEvent` reference.
- Explicit attribution status.

A positive `verified_individual` attribution requires the identity, binding and exact Verified event to match the project and authenticated creating account; the selected event must be the latest recorded binding status and the binding must establish Verified status at record creation.

Pending or revoked bindings remain account-only/unverified. Disputed bindings are explicitly marked disputed and do not assert a positive individual identity. Unknown/imported attribution states do not invent identity or binding references.

Existing rows receive the conservative `account_only_unverified` default through the additive migration. No historical identity or Verified status is backfilled.

**Verification**

- Focused test preserves a Pending binding and its exact status event as account-only creator context.
- Focused test rejects a Verified individual claim based only on a Pending binding.
- Direct PostgreSQL insert test rejects a Verified creator claim without identity, binding and status evidence.
- Direct PostgreSQL checks enforce project/account/identity/event consistency.

**Qualification**

Where no reliable binding exists, the record remains account-attributed but not positively attributable to a real-world individual. This is an explicit unresolved attribution state, not a verified identity claim.

### F-02 — Schema digest trust boundary

**Corrective implementation**

PostgreSQL now independently canonicalises the persisted JSONB schema definition and calculates SHA-256 using the `pgcrypto` digest function. A database trigger rejects an insert where the supplied canonical digest does not match the persisted definition.

The application continues to calculate the digest. Database enforcement is no longer dependent solely on the Django model save path. Schema rows remain protected against later update/delete by the existing immutability trigger.

**Verification**

- Direct PostgreSQL insert with a deliberately incorrect digest is rejected.
- Direct PostgreSQL insert with the matching canonical digest succeeds.
- Existing canonical-order test remains in the focused suite.

**Qualification**

The digest establishes consistency between the stored schema definition and its digest; it is not a digital signature, proof of source authenticity or proof of who authored the schema. The migration installs `pgcrypto`; deployment database privileges/extension policy must permit that installation or have the extension pre-provisioned.

### F-03 — Populated-database upgrade evidence

**Corrective implementation**

Added `tests/test_c503_populated_baseline_upgrade.py`. On PostgreSQL, the test:

1. Moves the history app to accepted migration `0014_c5_impl_02r_membership_role_remediation`.
2. Seeds an illustrative pre-existing `ReviewDecision`.
3. Seeds an illustrative `DecisionBasisSnapshot` with preserved snapshot JSON and hash.
4. Upgrades history through the current leaf migrations.
5. Reloads the decision and snapshot and compares their identifying and decision-basis fields with the pre-upgrade values.

**Verification**

The populated-baseline test passed in CI run `48080162270`.

**Qualification**

This is a reproducible CI database upgrade test with illustrative records. It is not a production/shared database migration, backup restoration exercise or production rollback rehearsal.

### F-04 — Role-occupancy evidential requirement

**Corrective implementation**

Role-only and combined individual-plus-role holder bases now require an exact historical `RoleOccupancy` reference. Free-text `role_reference` alone is insufficient. A combined basis must identify the same `IndividualIdentity` as the referenced role occupant.

The PostgreSQL insert guard enforces the role-occupancy requirement and same-individual relationship in addition to application-level validation.

**Verification**

- Model test rejects role-only basis without `RoleOccupancy`.
- Model test rejects combined basis without `RoleOccupancy`.
- Direct PostgreSQL insert test rejects role basis without `RoleOccupancy`.
- Existing combined-basis mismatch test remains in the focused suite.

**Qualification**

WP01/WP02 preserve the historical role evidence reference. They do not evaluate whether that role occupancy was effective or sufficient at a particular decision time; authority evaluation remains outside this increment.

## 3. CI and regression evidence

### Corrective CI run — successful

- **Run ID:** `48080162270`
- **Run number:** 371
- **Workflow:** Django foundation CI
- **Event:** push
- **Exact tested head:** `680737e325091807cf35037db54e7383c1c6fde3`
- **Result:** success
- **Pytest:** 313 passed in 33.56 seconds
- Django system check: passed.
- `makemigrations --check --dry-run`: no changes detected.
- PostgreSQL 17 migrations: passed.
- Django/database health smoke test: passed.
- Populated-baseline upgrade/preservation test: passed.
- Focused WP01/WP02 tests: passed, including the new direct-SQL and creator-attribution checks.

CI URL: https://github.com/Seek-Techs/aec-workflow-engine/actions/runs/48080162270

### Earlier corrective CI attempt — retained as failed evidence

- **Run ID:** `48079830106`
- **Exact tested head:** `72bc2dfd0b0d85e19fbef2a594f3123ee1770b24`
- Django system check, migration consistency, PostgreSQL migration and database health smoke test passed.
- Populated-baseline upgrade test passed.
- Full suite failed on a PL/pgSQL variable/column name collision in the creator-attribution trigger.

The collision was corrected in the subsequent commit and the full suite passed on the exact later head recorded above. The failed attempt is not concealed or counted as a successful run.

## 4. Review and acceptance gates

At the time of this report:

- PR #23 remains open and unmerged.
- The GitHub review submission list contains no independent review.
- No independent technical reviewer has reviewed this corrective candidate.
- The implementation self-review and CI evidence are not substitutes for independent review.
- Technical acceptance remains not granted.
- Project Owner implementation acceptance remains not granted.
- Merge authorisation remains not granted.
- HIS-01 and HIS-02 remain not passed.
- P5-T01 remains blocked.
- MVP readiness remains unestablished.

## 5. Required next action

Obtain an independent technical review of the exact corrective PR head and this verification report. The reviewer should examine the four findings, the new migration, PostgreSQL trigger behaviour, identity-binding attribution semantics, populated-baseline test and residual qualifications.

Only after independent review and disposition of any further findings should an updated WP01/WP02 technical-acceptance assessment be submitted to the Project Owner.

No technical acceptance, merge authorisation or HIS-01 acceptance is requested or implied by this report.
