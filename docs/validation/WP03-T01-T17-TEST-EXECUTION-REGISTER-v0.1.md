# WP03-T01–T17 Test Execution Register v0.1

**Work package:** C503-WP03  
**Implementation baseline:** `main` `9ea7cd0cc5aa56d00a85e1e3ab5987d69c81e365`  
**Remediation branch:** `implementation/wp03-ta-remediation`  
**Current remediation head at register preparation:** `5313e871ea952920f5d64b84efbea890488f59cb`  
**Status:** Execution register in progress; current-head CI pending.

## 1. Evidence and status rules

This register preserves the recovered WP03-T01–T17 identifiers from the original WP03 v0.1 definition and the accepted verification traceability matrix. It does not invent WP03-T18–T40 or other unrecovered identifiers.

- **PASS** means the identified test was executed successfully on the stated exact commit and its complete acceptance oracle is satisfied.
- **PARTIAL** means some relevant test evidence exists, but the full acceptance condition is not demonstrated.
- **PENDING CI** means the test has been added or changed on the remediation branch but has not yet been executed against the current head.
- **NOT TESTED** means no adequate test or evidence has been identified.
- **NOT APPLICABLE** must be supported by the frozen design and recorded separately; it is not a PASS.

## 2. Execution register

| ID | Recovered test requirement | Identified test/evidence | Status at current head | Remaining evidence or action |
|---|---|---|---|---|
| WP03-T01 | Create/retrieve typed scope with exact parent revision and schema. | `tests/test_c503_wp03_typed_scope.py::test_typed_scope_requires_exact_parent_schema_pin`; T31-F exact pinned schema retrieval. | PASS on baseline; T31-F passed CI #443/#444 at `f1c8f29`. | Retain test output and exact row values in final evidence package. |
| WP03-T02 | Reject schema mismatch between parent revision and scope row. | `test_typed_scope_rejects_schema_not_pinned_to_parent`; `test_postgresql_rejects_scope_with_schema_other_than_parent_pin`. | PASS for tested application and direct PostgreSQL cases on baseline. | Include SQL and database error/state evidence. |
| WP03-T03 | Reject missing schema reference for typed scope. | New `test_wp03_t03_postgresql_rejects_typed_scope_when_parent_schema_pin_is_null`. | PENDING CI at `5313e871`. | Confirm SQLSTATE and prove no scope row was created. |
| WP03-T04 | Reject unsupported schema version without substitution. | T31-E/T31-F: newer schema creation does not repin existing revision/scope; exact pinned version retrieval. | PASS for exact pin preservation on CI #443/#444 at `f1c8f29`; no separate service-level unsupported-version test. | Document why exact immutable FK pin prevents substitution; retain the limitation that WP03 has no schema lookup/evaluator service. |
| WP03-T05 | Reject unknown dimension code. | New `test_wp03_t05_unknown_dimension_code_is_rejected_by_pinned_schema`. | PENDING CI at `5313e871`. | Confirm ValidationError and no scope row persisted. |
| WP03-T06 | Reject value-type mismatch and unsupported value. | `test_typed_scope_decimal_is_exact_canonical_string`; `test_typed_scope_rejects_float_and_noncanonical_decimal`. | PASS for tested decimal type/canonicalisation cases on baseline. | Record exact positive/negative value vectors; no claim beyond tested types. |
| WP03-T07 | Reject operator not permitted by pinned schema. | New `test_wp03_t07_operator_not_permitted_by_pinned_schema_is_rejected`. | PENDING CI at `5313e871`. | Confirm ValidationError and no scope row persisted. |
| WP03-T08 | Preserve comparison semantics version and exact schema digest reference. | T31-A, T31-B, T31-D, T31-E, T31-F, T31-G tests. | PASS for covered cases on CI #443/#444 at `f1c8f29`. | Preserve direct SQL, SQLSTATE, unchanged-state and independent digest evidence. |
| WP03-T09 | Distinguish absent scope, unknown scope and explicit unrestricted scope. | TA-B01 tests: NULL-pin unresolved-only revision; empty typed-scope collection; empty optional WP02 condition objects; blocking unresolved assertion. | PARTIAL. Three negative storage/semantic-boundary cases passed CI #443/#444 at `f1c8f29`. | The pinned schema fixture contains no explicit unrestricted-scope representation. Record the positive unrestricted fixture as NOT APPLICABLE to this frozen schema unless the Owner-approved schema explicitly defines one. No evaluator exists in WP03; do not claim evaluator behaviour. |
| WP03-T10 | Preserve source wording and exact source location. | `test_resolution_chain_is_append_only_and_sequential`; pointer validation and mapping tests; TA-B02 original pointer test. | PARTIAL. | Add a before/after snapshot assertion for all original assertion provenance fields, including wording, source reference, source field and pointer, after resolution/correction. |
| WP03-T11 | Reject cross-project revision/schema/source references at database boundary. | Direct PostgreSQL tests for cross-project scope, wrong revision, mapping, resolution, correction and EvidenceLink targets. | PASS for the identified tested relationship cases on baseline. | Include the relationship-by-relationship SQL evidence; do not generalise beyond the tested matrix. |
| WP03-T12 | Reject update/delete or reassignment of immutable scope records. | `test_postgresql_update_and_delete_are_blocked_for_all_wp03_tables`; mapping correction immutability tests. | PASS for all five WP03 tables on baseline. | Retain individual UPDATE/DELETE outcomes and unchanged-state checks. |
| WP03-T13 | Preserve earlier scope facts when a new grant revision is created. | TA-B02 now creates a later revision/new schema and asserts original scope fields, mapping revision, pointer value and schema pin remain unchanged. | PASS for covered cases on CI #443/#444 at `f1c8f29`. | Include before/after source and scope record snapshots in final package. |
| WP03-T14 | Direct PostgreSQL negative tests for critical integrity constraints. | Direct SQL tests for schema/project/revision integrity, JSON Pointer validity, duplicate mapping edges, resolution sequencing, evidence target integrity and immutability. | PASS for identified negative tests on baseline. | Attach individual SQL statements, SQLSTATEs and state oracles; this register is not the raw SQL report. |
| WP03-T15 | Fresh and upgrade migration tests in PostgreSQL. | CI fresh migration and migration graph checks; existing `tests/test_c503_populated_baseline_upgrade.py`; new TA-B04 migration-remediation tests. | PARTIAL; new TA-B04 tests PENDING CI at `5313e871`. | Execute populated 0016→0017 upgrade, before/after comparison, empty migration-executor rollback and populated rollback guard. |
| WP03-T16 | Existing WP01/WP02 and repository regression suite. | Main CI #434 at `9ea7cd0`; remediation CI #443/#444 at `f1c8f29`, 363 tests passed. | PASS at the stated earlier commits; current head PENDING CI. | Record the full-suite run for current head after TA-B04/T03/T05/T07 additions. |
| WP03-T17 | Negative boundary tests proving no decision-specific authority evaluation or later capability is introduced. | Source inventory in `WP03-SCOPE-EXCLUSION-VERIFICATION-v0.1.md`; model/API/service search. | PENDING completion of bounded inventory and independent review. | Complete and review the model/API/service/route exclusion inventory; preserve WP03 boundary. |

## 3. Recovered identifiers not included

The following identifiers were not recovered from the source set and must not be reconstructed:
- WP03-AC13–AC18.
- WP03-T18–T40.
- OQ-WP03-01–10.
- Separate authoritative WP03 v0.2 review package and other missing source artefacts.

## 4. Current execution summary

- Existing baseline evidence is reusable only where its exact test and commit are identified.
- TA-B01, TA-B02 and T31-A–T31-G new remediation tests passed on `f1c8f29` in CI #443/#444 (363 tests passed).
- Current branch head `5313e871` adds T03/T05/T07 and TA-B04 migration tests; current-head CI is pending.
- WP03-T10 remains partial.
- WP03-T15 remains partial pending the new migration tests.
- WP03-T17 remains pending the bounded scope-exclusion inventory.
- No WP03-T01–T17 register is complete for acceptance until current-head execution and evidence references are finalised.

## 5. Acceptance boundary

This register does not close TA-B01–TA-B05, does not constitute Gatty1's independent review and does not grant WP03 technical or production acceptance.
