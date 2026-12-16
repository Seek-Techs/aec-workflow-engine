# WP03 TA-B01–TA-B05 Remediation Execution Register v0.1

**Implementation base:** `main` `9ea7cd0cc5aa56d00a85e1e3ab5987d69c81e365`  
**Remediation tested commit:** `a4cbba19179aa7a247764e6a83c75d8a6c6cbfaa`  
**CI:** #461 push and #462 pull_request — both SUCCESS, 371 tests passed.  
**PR:** #36 — draft; independent review not yet recorded.  
**Status:** Evidence assembled; all five blockers awaiting explicit independent review and final disposition.

## 1. Blocker register

| Blocker | Requirement | Execution evidence | Result | Closure recommendation |
|---|---|---|---|---|
| TA-B01 | HARM-03 — no implicit unrestricted scope from missing pin, empty typed-scope collection or empty WP02 source JSON. | Three focused tests in `tests/test_c503_wp03_typed_scope.py`; current-head CI #461/#462. | Negative cases PASS. Unresolved-only assertion remains blocking and `unassessed`. No explicit unrestricted representation is defined by the pinned schema fixture. | RECOMMEND CLOSE after Gatty1 accepts the positive-case N/A rationale and evidence. No evaluator behaviour is claimed. |
| TA-B02 | HARM-09 — original source pointer remains bound to original immutable grant revision after later revision/schema. | `test_ta_b02_original_source_pointer_remains_bound_after_later_revision_and_schema`; application resolver and direct PostgreSQL resolver; original mapping and scope snapshot assertions. | PASS on exact tested commit; CI #461/#462. | RECOMMEND CLOSE after Gatty1 verifies the original-versus-later revision oracle. |
| TA-B03 | TECH-01 — direct PostgreSQL T31-A–T31-G. | Seven individually named tests; direct SQL, SQLSTATE, unchanged-state and digest/pin retrieval oracles. | PASS on exact tested commit; CI #461/#462. | RECOMMEND CLOSE after Gatty1 verifies each T31 record individually. |
| TA-B04 | MIG-04/MIG-08 — populated predecessor upgrade, data preservation, empty rollback and EvidenceLink-only guard. | Four new migration-remediation tests plus existing populated 0014 upgrade test. Migration executor used for populated 0016→0017, empty rollback and populated-record rollback. | PASS for tested branches; CI #461/#462. EvidenceLink-only branch is tested directly at the migration guard function boundary using a synthetic historical app registry. | RECOMMEND CLOSE subject to Gatty1's explicit acceptance of the defensive EvidenceLink-only test method and the full upgrade/rollback evidence. |
| TA-B05 | WP03-T01–T17 per-ID execution register and bounded scope-exclusion inventory. | `WP03-T01-T17-TEST-EXECUTION-REGISTER-v0.1.md`; `WP03-SCOPE-EXCLUSION-VERIFICATION-v0.1.md`; all recovered IDs individually dispositioned. | REGISTER AND INVENTORY COMPLETE. T10 provenance test passed; some recovered tests are appropriately marked partial or bounded. | READY FOR INDEPENDENT REVIEW. Gatty1 must confirm register completeness and scope boundary. |

## 2. Exact execution baseline

- Repository: `Seek-Techs/aec-workflow-engine`.
- Base branch: `main`.
- Base commit: `9ea7cd0cc5aa56d00a85e1e3ab5987d69c81e365`.
- Tested remediation commit: `a4cbba19179aa7a247764e6a83c75d8a6c6cbfaa`.
- Runtime: Python 3.12.16; PostgreSQL 17 CI service; Django 5.2.8.
- CI #461: https://github.com/Seek-Techs/aec-workflow-engine/actions/runs/49893953190
- CI #462: https://github.com/Seek-Techs/aec-workflow-engine/actions/runs/49893965658
- Both workflows completed successfully. Django system check, migration consistency check, fresh database migration, database health smoke test and pytest passed. Pytest result: **371 passed**.

The CI result applies to the exact tested commit above. Later documentation-only commits do not change the tested code; any later code change requires a new exact-SHA run.

## 3. TA-B01 — HARM-03 results

Executed:
1. `test_ta_b01_null_schema_pin_and_unresolved_only_revision_are_not_unrestricted`
   - Revision schema pin is NULL.
   - No typed-scope rows exist.
   - An unresolved assertion is recorded against the empty condition object root.
   - Assertion remains blocking and current materiality is `unassessed`.
2. `test_ta_b01_empty_typed_scope_collection_does_not_create_unrestricted_scope`
   - Parent revision has an exact schema pin.
   - Typed-scope collection is empty.
   - No typed-scope row or unrestricted-scope record exists.
   - The fixture's pinned schema defines only `work_package` and `cost_limit` dimensions.
3. `test_ta_b01_empty_wp02_condition_objects_do_not_create_unrestricted_scope`
   - Optional WP02 condition fields `matter_conditions`, `subject_conditions` and `limits_conditions` are empty JSON objects.
   - `permitted_action` remains populated because the existing WP02 grant-revision contract requires an action.
   - No typed-scope rows are created; unresolved assertion remains blocking and `unassessed`.

**Positive unrestricted representation:** the frozen schema contract allows an unrestricted representation only where the source expressly states it and the exact pinned schema explicitly defines it. The accepted schema fixture used in these tests does not define such a representation. No positive unrestricted fixture has therefore been invented. This is recorded as **NOT APPLICABLE TO THE TESTED PINNED SCHEMA**, subject to independent reviewer confirmation. WP03 contains no evaluator, and no decision-specific scope result is claimed.

## 4. TA-B02 — HARM-09 results

Test: `test_ta_b02_original_source_pointer_remains_bound_after_later_revision_and_schema`.

Sequence:
1. Create original grant revision and exact schema pin.
2. Create typed scope and source mapping to `permitted_action` at RFC 6901 pointer `/code`.
3. Resolve original pointer value: `approve_work`.
4. Create a newer schema version and a later grant revision with a different source value: `approve_work_replaced`.
5. Re-resolve the pointer using the original revision ID through the application resolver and PostgreSQL function `c503_wp03_resolve_json_pointer`.
6. Resolve the same pointer against the later revision ID.
7. Refresh and compare the original scope and mapping records.

Actual assertions:
- Original revision ID remains the mapping's revision ID.
- Original revision retains its original schema pin.
- Original mapping retains source field `permitted_action` and pointer `/code`.
- Application and database resolution against the original revision still returns `approve_work`.
- Resolution against the later revision returns `approve_work_replaced`.
- Original typed-scope dimension, value, operator, revision ID and schema version remain unchanged.

Result: PASS on the exact tested commit; CI #461/#462.

## 5. TA-B03 — TECH-01 T31-A–T31-G

All direct PostgreSQL negative operations are executed inside transactions. For rejected operations the test captures the PostgreSQL error SQLSTATE, asserts the expected immutable-record message and verifies the protected state is unchanged.

| Test | Direct operation / oracle | Expected and actual result |
|---|---|---|
| T31-A | UPDATE `history_scopeschemaversion.comparison_semantics_version`. | Rejected with SQLSTATE `P0001`; stored comparison semantics version unchanged. |
| T31-B | UPDATE `history_scopeschemaversion.definition` as JSONB. | Rejected with SQLSTATE `P0001`; definition and `canonical_sha256` unchanged. |
| T31-C | DELETE an unreferenced registered `ScopeSchemaVersion`. | Rejected with SQLSTATE `P0001`; schema row remains retrievable. |
| T31-D | Independently compute SHA-256 over canonicalised `definition` only. | Computed digest equals stored `canonical_sha256`; `comparison_semantics_version` remains separate. |
| T31-E | Create newer schema version after an existing revision/scope. | New version has a different version ID; existing revision and scope remain pinned to the original exact version. |
| T31-F | Retrieve exact schema using parent revision's pinned version ID. | Exact version ID, definition, comparison semantics version and digest match. |
| T31-G | Direct UPDATE of parent grant revision's `scope_schema_version_id`. | Rejected with SQLSTATE `P0001`; original pin remains unchanged. |

The direct SQL is preserved in the individually named test functions in `tests/test_c503_wp03_typed_scope.py`. CI #461/#462 confirms all seven test functions passed on the exact tested commit.

## 6. TA-B04 — migration and recovery results

New tests in `tests/test_c503_wp03_migration_remediation.py`:

1. `test_ta_b04_populated_0016_to_0017_upgrade_preserves_wp01_wp02_records`
   - Starts from migration 0016.
   - Creates populated ScopeSchemaVersion, ApprovalAuthority and ApprovalAuthorityRevision records.
   - Captures IDs, project IDs, grant reference, schema definition, comparison semantics version, digest, source fields and exact schema pin.
   - Upgrades through migration 0017.
   - Compares before/after values and verifies the five WP03 tables exist.
2. `test_ta_b04_empty_wp03_migration_executor_rollback_completes_before_any_history_exists`
   - Applies 0017 to empty WP03 tables.
   - Reverses through MigrationExecutor to 0016.
   - Confirms all five WP03 tables are removed.
3. `test_ta_b04_populated_wp03_record_blocks_migration_executor_rollback_before_ddl`
   - Creates a real typed-scope row.
   - Attempts MigrationExecutor rollback.
   - Expects `IrreversibleError`.
   - Confirms the table and scope row remain.
4. `test_ta_b04_evidencelink_only_rollback_guard_branch_is_explicitly_exercised`
   - Calls the migration guard with a synthetic historical app registry in which all five WP03 target tables are empty and a WP03-target EvidenceLink exists.
   - Confirms the EvidenceLink-only guard raises `IrreversibleError`.

**EvidenceLink-only limitation:** under normal database integrity controls a WP03 EvidenceLink must reference a live target, so an EvidenceLink-only state with empty target tables is not reachable through supported application/database operations. The test deliberately avoids disabling triggers or manufacturing an orphan row. It verifies the guard's defensive branch directly with a controlled fake historical app registry. Gatty1 must explicitly assess whether this is sufficient for the plan's branch-coverage requirement.

The existing `tests/test_c503_populated_baseline_upgrade.py` also exercises an earlier populated 0014-to-latest upgrade and preserves decision/decision-basis snapshot records.

All migration-remediation tests passed in CI #461/#462.

## 7. TA-B05 — test register and scope boundary

The recovered WP03-T01–T17 IDs are individually recorded in:
- `docs/validation/WP03-T01-T17-TEST-EXECUTION-REGISTER-v0.1.md`.

The bounded exclusion inventory is recorded in:
- `docs/validation/WP03-SCOPE-EXCLUSION-VERIFICATION-v0.1.md`.

The inventory checks model classes, grant-scope services, decision/evidence services, root API routes, migration 0017 and tests. It identifies no WP03 implementation of:
- grant lifecycle evaluation;
- grant-level supersession evaluation;
- per-grant historical reconstruction;
- delegation/sub-delegation/child-grant validation;
- decision-specific authority/scope evaluation;
- holder-to-individual/role evaluation;
- AuthorityExercise;
- ReviewDecision or DecisionBasisSnapshot integration;
- project-wide historical reconstruction/export;
- multi-party or joint-signature approval.

The inventory is bounded to the inspected repository source and does not claim those features are implemented elsewhere.

Recovered WP03-T01–T17 IDs are accounted for. Unrecovered WP03-AC13–AC18, WP03-T18–T40 and OQ-WP03-01–10 remain explicitly unrecovered and have not been reconstructed.

## 8. Implementation correction included in this evidence

The first remediation test run exposed that the implementation rejected the empty RFC 6901 root pointer during Django model validation, despite the frozen design defining the empty string as the root pointer.

The correction:
- sets `blank=True` for the two `source_json_pointer` model fields;
- adds migration `0018_wp03_allow_root_json_pointer.py` to align Django migration state;
- retains database non-null constraints and PostgreSQL pointer validation;
- adds provenance/root-pointer tests.

This aligns implementation with the frozen design; it does not change the design or add a new WP03 capability.

## 9. Independent review and acceptance status

- Evidence package: assembled in this branch.
- Gatty1 review of TA-B01–TA-B05 evidence: NOT YET RECORDED.
- Blocker closure: NOT YET APPROVED.
- New WP03 technical acceptance assessment: NOT COMMISSIONED.
- WP03 technical acceptance: NOT GRANTED.
- WP03 production acceptance: NOT GRANTED.
- Full C5-MIG-04 acceptance: NOT GRANTED.
- Wider MVP v3 Phase 4 acceptance: NOT GRANTED.

The next permitted gate is Gatty1's explicit independent review of this exact evidence package and the five blocker dispositions. Only after that review and any required corrections may a new technical acceptance assessment be commissioned.
