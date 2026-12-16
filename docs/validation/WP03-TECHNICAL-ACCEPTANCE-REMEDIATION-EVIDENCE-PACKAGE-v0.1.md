# WP03 Technical Acceptance Remediation Evidence Package v0.1

**Package ID:** WP03-TAREP-01  
**Work package:** C503-WP03  
**Implementation base:** `main` `9ea7cd0cc5aa56d00a85e1e3ab5987d69c81e365`  
**Evidence tested commit:** `a4cbba19179aa7a247764e6a83c75d8a6c6cbfaa`  
**CI runs:** #461 (push) and #462 (pull_request), both SUCCESS; 371 tests passed.  
**Evidence date:** 16 December 2026  
**Status:** SUBMITTED FOR INDEPENDENT REVIEW — NOT YET APPROVED.

## 1. Purpose and governing baseline

This package consolidates evidence for the WP03 technical acceptance remediation plan TA-B01–TA-B05.

Governing sources:
- `docs/implementation/C503-WP03-C5-MIG-04-DATA-MODEL-AND-MIGRATION-DESIGN-v0.1.md`
- `docs/validation/C503-WP03-C5-MIG-04-VERIFICATION-TRACEABILITY-MATRIX-v0.1.md`
- `docs/validation/C503-WP03-INDEPENDENT-TECHNICAL-REVIEW-AND-DESIGN-FREEZE-v0.1.md`
- `docs/validation/WP03-TECHNICAL-ACCEPTANCE-EVIDENCE-PACKAGE-2026-12-15.md`
- `docs/validation/WP03-TECHNICAL-ACCEPTANCE-ASSESSMENT-2026-12-15.md`
- `docs/validation/WP03-TECHNICAL-ACCEPTANCE-REMEDIATION-PLAN-v0.1.md`

The frozen WP03 design is preserved. The remediation includes one implementation correction required to conform to the frozen RFC 6901 root-pointer rule; no new evaluator, authority lifecycle or out-of-scope workflow is introduced.

## 2. Exact tested commit and CI

The evidence was executed against:

`a4cbba19179aa7a247764e6a83c75d8a6c6cbfaa`

- CI #461 — push: https://github.com/Seek-Techs/aec-workflow-engine/actions/runs/49893953190
- CI #462 — pull_request: https://github.com/Seek-Techs/aec-workflow-engine/actions/runs/49893965658

Both workflows completed successfully:
- Django system check: PASS.
- Migration consistency check (`makemigrations --check --dry-run`): PASS.
- Fresh PostgreSQL migration: PASS.
- Django startup/database health smoke test: PASS.
- Pytest: **371 passed**.

Runtime:
- Python 3.12.16.
- Django 5.2.8.
- PostgreSQL 17 CI service.

## 3. Blocker-by-blocker evidence

### TA-B01 — HARM-03: unrestricted-scope semantics

Evidence:
- `test_ta_b01_null_schema_pin_and_unresolved_only_revision_are_not_unrestricted`
- `test_ta_b01_empty_typed_scope_collection_does_not_create_unrestricted_scope`
- `test_ta_b01_empty_wp02_condition_objects_do_not_create_unrestricted_scope`

Result:
- NULL schema pin plus unresolved-only revision creates no typed scope; unresolved assertion remains blocking and `unassessed`.
- Empty typed-scope collection creates no typed or unrestricted scope record.
- Empty optional WP02 condition objects create no typed scope; unresolved assertion remains blocking and `unassessed`.
- The tested pinned schema defines only `work_package` and `cost_limit`, not an unrestricted-scope representation.

Disposition:
- Negative cases PASS.
- Positive unrestricted fixture: NOT APPLICABLE to the tested pinned schema; no representation is defined by that schema. Do not invent a positive fixture or infer unrestricted authority.
- Recommendation: CLOSE subject to Gatty1 accepting the positive-case N/A rationale and confirming the evidence is sufficient.

### TA-B02 — HARM-09: historical source-pointer resolution

Evidence:
- `test_ta_b02_original_source_pointer_remains_bound_after_later_revision_and_schema`.

Result:
- Original mapping remains bound to the original revision, source field and pointer.
- Original scope remains bound to its original schema version.
- Original source pointer resolves to `approve_work` after a later revision and newer schema exist.
- The same pointer against the later revision resolves to `approve_work_replaced`.
- Application and direct PostgreSQL resolver results agree.

Recommendation: CLOSE subject to Gatty1 confirming the exact original-versus-later revision oracle.

### TA-B03 — TECH-01: T31-A–T31-G

All seven tests passed:
- T31-A direct UPDATE comparison semantics version: SQLSTATE `P0001`; value unchanged.
- T31-B direct UPDATE schema definition: SQLSTATE `P0001`; definition and digest unchanged.
- T31-C direct DELETE unreferenced registered schema version: SQLSTATE `P0001`; row remains.
- T31-D independent canonical digest: digest over canonical definition only matches stored `canonical_sha256`; semantics version remains separate.
- T31-E newer schema creation: original revision and scope retain exact original pin.
- T31-F exact pinned schema retrieval: ID, definition, semantics version and digest match.
- T31-G direct UPDATE grant revision schema pin: SQLSTATE `P0001`; pin unchanged.

Recommendation: CLOSE subject to Gatty1 reviewing each individual test and unchanged-state oracle.

### TA-B04 — MIG-04/MIG-08: migration and recovery

Evidence:
- Populated 0016→0017 upgrade and before/after WP01/WP02 data comparison.
- Empty WP03 migration-executor rollback.
- Populated WP03 record blocks rollback before reverse DDL; record/table remain.
- EvidenceLink-only defensive guard function branch raises when WP03 target tables are empty but a WP03 EvidenceLink exists in the synthetic historical app registry.
- Existing populated 0014-to-latest upgrade test preserves decision and decision-basis snapshot records.

Recommendation: CLOSE subject to Gatty1 accepting the direct guard-function test for the EvidenceLink-only branch. The branch is intentionally tested without disabling database triggers to create an orphan state that normal integrity controls prohibit.

### TA-B05 — WP03-T01–T17 and scope exclusions

Evidence:
- `WP03-T01-T17-TEST-EXECUTION-REGISTER-v0.1.md`.
- `WP03-SCOPE-EXCLUSION-VERIFICATION-v0.1.md`.

All recovered T01–T17 IDs are individually accounted for. Partial findings remain explicitly marked; no PASS is invented. The bounded inventory found no WP03 addition of grant evaluation, delegation, AuthorityExercise, decision-basis integration, project-wide reconstruction or multi-party approval.

Unrecovered WP03-AC13–AC18, WP03-T18–T40 and OQ-WP03-01–10 remain unrecovered.

Recommendation: READY FOR INDEPENDENT REVIEW; Gatty1 must confirm the register is complete and the bounded exclusion inventory is acceptable.

## 4. Test and evidence index

| Evidence area | File / location |
|---|---|
| TA-B01, TA-B02, T31-A–G, T03, T05, T07, T10 | `tests/test_c503_wp03_typed_scope.py` |
| TA-B04 migration tests | `tests/test_c503_wp03_migration_remediation.py` |
| Existing populated upgrade | `tests/test_c503_populated_baseline_upgrade.py` |
| Per-ID register | `docs/validation/WP03-T01-T17-TEST-EXECUTION-REGISTER-v0.1.md` |
| Scope exclusions | `docs/validation/WP03-SCOPE-EXCLUSION-VERIFICATION-v0.1.md` |
| Root-pointer correction | `backend/apps/history/grants.py`; migration `0018_wp03_allow_root_json_pointer.py` |
| CI #461 | https://github.com/Seek-Techs/aec-workflow-engine/actions/runs/49893953190 |
| CI #462 | https://github.com/Seek-Techs/aec-workflow-engine/actions/runs/49893965658 |

## 5. Supporting partial findings disposition

The original assessment also recorded partial supporting findings. They are dispositioned as follows:

| Finding | Remediation evidence / disposition | Status |
|---|---|---|
| HARM-01 — exact immutable schema pin | T03 direct PostgreSQL insert against a NULL-pinned revision is rejected; T31-E/F prove exact version pin and retrieval; T31-G proves direct pin UPDATE is rejected. | PASS for the tested pin cases. |
| HARM-02 — unresolved-only and mixed revisions | TA-B01 proves unresolved-only NULL-pin revision remains blocking; `test_unresolved_assertion_blocker_state_is_derived_from_latest_disposition` exercises assertion resolution alongside typed-scope records under the pinned revision. | PASS for the tested cases. |
| HARM-04 — unresolved assertion is non-operative | Unresolved assertions remain blocking/unassessed until separately resolved. WP03 has no evaluator by frozen scope; no decision-specific positive scope result is claimed. | DISPOSITIONED WITHIN WP03 BOUNDARY; downstream evaluator remains outside this increment. |
| HARM-05 — original assertion preserved | T10 provenance snapshot test confirms original wording, source reference, source field and pointer remain unchanged after a separate non-typed resolution record. | PASS on tested fields. |
| HARM-07 — cross-project/wrong-revision integrity | Direct PostgreSQL tests cover scope/project/schema, mapping/target revision, assertion disputed-scope revision, resolution resulting-scope revision, mapping correction sequence, EvidenceLink target/revision and project consistency. | PASS for identified tested relationships; no broader untested matrix is claimed. |
| HARM-08 — RFC 6901 validation | Application and PostgreSQL vectors cover root pointer, escaped/empty keys, invalid escape, invalid array index, missing/invalid structures. Root pointer model validation corrected by migration 0018. | PASS for tested vector corpus. |
| HARM-10 — material discrepancy blocks positive interpretation | Unresolved assertion blocker state is derived from the latest disposition; no evaluator exists in WP03. Material/unassessed remains blocking; no positive decision result is inferred. | DISPOSITIONED WITHIN WP03 BOUNDARY; downstream evaluator remains outside this increment. |
| HARM-11 — duplicate mapping edge rejected | Four-part uniqueness and direct PostgreSQL duplicate/successor tests remain in the WP03 suite. | PASS. |
| HARM-12 — T31-A–G | All seven individually identified direct PostgreSQL tests pass. | PASS. |
| MIG-01/MIG-02 — graph consistency and fresh migration | Current-head CI runs `makemigrations --check --dry-run` and fresh PostgreSQL migration. | PASS. |
| MIG-03/MIG-04 — predecessor and populated upgrade | Existing populated 0014-to-latest test plus new populated 0016-to-0017 WP01/WP02 before/after comparison. | PASS for tested predecessor paths. |
| MIG-05 — project/revision integrity | Direct PostgreSQL relationship tests listed under HARM-07. | PASS for tested relationships. |
| MIG-06 — WP03 immutability | Direct PostgreSQL UPDATE and DELETE attempts across all five WP03 tables. | PASS. |
| MIG-07 — existing data preservation | Existing decision/snapshot preservation test and new WP01/WP02 schema/authority/revision before/after comparison. | PASS for tested records. |
| MIG-08 — recovery | Empty migration-executor rollback, populated-record rollback guard and EvidenceLink-only defensive guard function test. | PASS for tested branches; EvidenceLink-only method limitation is disclosed under TA-B04. |

The partial findings are either resolved for the tested cases or explicitly dispositioned within the frozen WP03 boundary. The absence of an evaluator is not converted into a claim that decision-specific scope evaluation has passed.

## 6. Reviewer disposition record

**Independent reviewer:** Gatty1  
**Evidence package commit:** to be recorded after package PR head is frozen.  
**Review date:** PENDING  
**TA-B01:** PENDING REVIEW  
**TA-B02:** PENDING REVIEW  
**TA-B03:** PENDING REVIEW  
**TA-B04:** PENDING REVIEW  
**TA-B05:** PENDING REVIEW  
**Overall evidence completeness:** PENDING REVIEW  
**Required corrections:** PENDING REVIEW  
**Final reviewer disposition:** PENDING

No prior approval of PR #31, #33, #34 or #35 is treated as approval of this remediation evidence.

## 7. Acceptance gate

This package is not a technical acceptance assessment. It does not grant WP03 technical acceptance, production acceptance or full C5-MIG-04 acceptance.

A new WP03 technical acceptance assessment must not be commissioned until:
1. Gatty1 has explicitly reviewed this exact package and supporting evidence.
2. Each of TA-B01–TA-B05 has an explicit reviewer disposition.
3. Any review findings are addressed and the evidence package is re-frozen against the final tested commit.
4. The Project Owner authorises the next assessment step.
