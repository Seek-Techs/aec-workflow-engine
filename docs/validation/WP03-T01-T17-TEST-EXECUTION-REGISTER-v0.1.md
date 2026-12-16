# WP03-T01–T17 Test Execution Register v0.1

**Work package:** C503-WP03  
**Implementation baseline:** `main` `9ea7cd0cc5aa56d00a85e1e3ab5987d69c81e365`  
**Remediation branch:** `implementation/wp03-ta-remediation`  
**Latest test code head with a complete CI run:** `df7bccff27ffdb508f57a6b1a9c14457080458fc`  
**Current branch head at register update:** `08df0d5efe362c028576bbe8556ad6083a3a0aa8` (additional T10 provenance test; CI pending)  
**Status:** Execution register updated through CI #455/#456; T10 follow-up test pending current-head CI.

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
| WP03-T03 | Reject missing schema reference for typed scope. | New `test_wp03_t03_postgresql_rejects_typed_scope_when_parent_schema_pin_is_null`. | PASS on `df7bccff`; CI #455/#456, 370 tests passed. | Direct PostgreSQL insert rejected with expected SQLSTATE; no scope row persisted. |
| WP03-T04 | Reject unsupported schema version without substitution. | T31-E/T31-F: newer schema creation does not repin existing revision/scope; exact pinned version retrieval. | PASS for exact pin preservation on CI #443/#444 at `f1c8f29`; no separate service-level unsupported-version test. | Document why exact immutable FK pin prevents substitution; retain the limitation that WP03 has no schema lookup/evaluator service. |
| WP03-T05 | Reject unknown dimension code. | New `test_wp03_t05_unknown_dimension_code_is_rejected_by_pinned_schema`. | PASS on `df7bccff`; CI #455/#456, 370 tests passed. | ValidationError asserted; no scope row persisted. |
| WP03-T06 | Reject value-type mismatch and unsupported value. | `test_typed_scope_decimal_is_exact_canonical_string`; `test_typed_scope_rejects_float_and_noncanonical_decimal`. | PASS for tested decimal type/canonicalisation cases on baseline. | Record exact positive/negative value vectors; no claim beyond tested types. |
| WP03-T07 | Reject operator not permitted by pinned schema. | New `test_wp03_t07_operator_not_permitted_by_pinned_schema_is_rejected`. | PASS on `df7bccff`; CI #455/#456, 370 tests passed. | ValidationError asserted; no scope row persisted. |
| WP03-T08 | Preserve comparison semantics version and exact schema digest reference. | T31-A, T31-B, T31-D, T31-E, T31-F, T31-G tests. | PASS for covered cases on CI #443/#444 at `f1c8f29`. | Preserve direct SQL, SQLSTATE, unchanged-state and independent digest evidence. |
| WP03-T09 | Distinguish absent scope, unknown scope and explicit unrestricted scope. | TA-B01 tests: NULL-pin unresolved-only revision; empty typed-scope collection; empty optional WP02 condition objects; blocking unresolved assertion. | PARTIAL. Three negative storage/semantic-boundary cases passed CI #443/#444 at `f1c8f29`. | The pinned schema fixture contains no explicit unrestricted-scope representation. Record the positive unrestricted fixture as NOT APPLICABLE to this frozen schema unless the Owner-approved schema explicitly defines one. No evaluator exists in WP03; do not claim evaluator behaviour. |
| WP03-T10 | Preserve source wording and exact source location. | Existing append-only resolution and pointer tests; new `test_wp03_t10_non_typed_resolution_preserves_original_assertion_provenance`. | PENDING CI on current head `08df0d5`. | If current-head CI passes, the before/after snapshot covers wording, source reference, source field and root pointer after a separate resolution record. |
| WP03-T11 | Reject cross-project revision/schema/source references at database boundary. | Direct PostgreSQL tests for cross-project scope, wrong revision, mapping, resolution, correction and EvidenceLink targets. | PASS for the identified tested relationship cases on baseline. | Include the relationship-by-relationship SQL evidence; do not generalise beyond the tested matrix. |
| WP03-T12 | Reject update/delete or reassignment of immutable scope records. | `test_postgresql_update_and_delete_are_blocked_for_all_wp03_tables`; mapping correction immutability tests. | PASS for all five WP03 tables on baseline. | Retain individual UPDATE/DELETE outcomes and unchanged-state checks. |
| WP03-T13 | Preserve earlier scope facts when a new grant revision is created. | TA-B02 now creates a later revision/new schema and asserts original scope fields, mapping revision, pointer value and schema pin remain unchanged. | PASS for covered cases on CI #443/#444 at `f1c8f29`. | Include before/after source and scope record snapshots in final package. |
| WP03-T14 | Direct PostgreSQL negative tests for critical integrity constraints. | Direct SQL tests for schema/project/revision integrity, JSON Pointer validity, duplicate mapping edges, resolution sequencing, evidence target integrity and immutability. | PASS for identified negative tests on baseline. | Attach individual SQL statements, SQLSTATEs and state oracles; this register is not the raw SQL report. |
| WP03-T15 | Fresh and upgrade migration tests in PostgreSQL. | CI fresh migration and migration graph checks; existing populated 0014 upgrade test; four new TA-B04 migration-remediation tests. | PASS for tested branches on `df7bccff`; CI #455/#456, 370 tests passed. | Populated 0016→0017 preservation, empty executor rollback, populated-record guard and EvidenceLink-only guard function branch all passed. EvidenceLink-only case is a synthetic guard-function test because normal integrity prevents orphan links. |
| WP03-T16 | Existing WP01/WP02 and repository regression suite. | Main CI #434 at `9ea7cd0`; remediation CI #443/#444 at `f1c8f29`, 363 tests; CI #455/#456 at `df7bccff`, 370 tests. | PASS on `df7bccff`; CI #455/#456 successful. | The additional T10 provenance test at `08df0d5` remains pending current-head CI. |
| WP03-T17 | Negative boundary tests proving no decision-specific authority evaluation or later capability is introduced. | `WP03-SCOPE-EXCLUSION-VERIFICATION-v0.1.md` with bounded model, service, API and route inventory. | COMPLETE AS A SOURCE INVENTORY; INDEPENDENT REVIEW OUTSTANDING. | Gatty1 must review the bounded inventory and confirm no excluded capability was introduced. |

## 3. Recovered identifiers not included

The following identifiers were not recovered from the source set and must not be reconstructed:
- WP03-AC13–AC18.
- WP03-T18–T40.
- OQ-WP03-01–10.
- Separate authoritative WP03 v0.2 review package and other missing source artefacts.

## 4. Current execution summary

- Existing baseline evidence is reusable only where its exact test and commit are identified.
- TA-B01, TA-B02, T31-A–T31-G, T03, T05 and T07 passed on `df7bccff` in CI #455/#456 (370 tests passed).
- TA-B04 migration tests passed on `df7bccff`, including the documented synthetic EvidenceLink-only guard-function case.
- WP03-T10 has a further provenance snapshot test on `08df0d5`; current-head CI is pending.
- WP03-T15 passed for the tested upgrade/rollback branches.
- WP03-T17 source inventory is complete; independent review remains outstanding.
- No WP03-T01–T17 register is complete for acceptance until current-head execution and evidence references are finalised.

## 5. Acceptance boundary

This register does not close TA-B01–TA-B05, does not constitute Gatty1's independent review and does not grant WP03 technical or production acceptance.
