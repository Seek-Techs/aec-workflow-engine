# C503-WP03 — Technical Acceptance Evidence Package

**Package:** WP03-TAEP-01  
**Assessment date:** 15 December 2026  
**Increment:** C503-WP03 — Typed Grant Scope and Unresolved Source Traceability  
**Implementation baseline:** PR #33 implementation head `9ee0c1c431413ef35fa267e499409350e80b676a`  
**Merged main commit:** `ecb9e0ed02cb676154c49ef96aff34d3915c4d38`  
**Design baseline:** PR #31 merge `0680a93c1c729b6508e0c90c86c6a05454792f46`  
**Evidence status:** Repository and CI evidence reconciled; acceptance obligations individually assessed below.  
**Decision status:** Evidence package submitted for technical assessment. This document does not grant Project Owner acceptance or production acceptance.

---

## 1. Purpose and evidence rules

This package reconciles the frozen WP03 verification matrix against the merged implementation, test source, migration and recorded CI/review evidence.

The evidence status vocabulary is:

- **PASS** — the required behaviour is directly demonstrated by an executed test or independently inspectable artefact meeting the specified oracle.
- **PARTIAL** — relevant implementation/tests exist, but at least one required setup, attack, oracle or evidence item is not demonstrated.
- **NOT TESTED** — the required behaviour is not demonstrated by an identified executed test.
- **BLOCKED** — the obligation cannot be accepted because a prerequisite, boundary implementation or evidence is absent.
- **NOT APPLICABLE** — only where the frozen specification expressly makes the case inapplicable.

A test passing in CI is evidence only for the behaviour asserted by that test. A model validator is not equivalent to a direct PostgreSQL attack. A migration succeeding on a fresh database is not evidence of a populated upgrade or rollback/recovery scenario. No missing test IDs or requirements are reconstructed.

Synthetic fixtures in the focused test module are explicitly labelled `ILLUSTRATIVE`; they are test data, not real authority instruments or engineering approvals.

## 2. Controlling baseline and source integrity

| Item | Evidence / disposition |
|---|---|
| C5-IMPL-03 Definition v0.2 | Accepted by Project Owner for governance purposes; WP03 implementation separately authorised. |
| WP03 design | Frozen v0.2; PR #31 merged. |
| WP03 verification matrix | Frozen v0.2; defines HARM-01–12, DD-01–07, T31-A–G, recovered WP03-T01–17, C503-AC allocation and migration/regression obligations. |
| Unrecovered source IDs | WP03-AC13–18, WP03-T18–40 and OQ-WP03-01–10 remain unrecovered. No reconstruction attempted. |
| Implementation | PR #33 merged; migration 0017 present on main. |
| Technical acceptance | Not granted by merge, review or CI. |

The design and verification matrix are authoritative for this exercise. The separate uploaded MVP v3 acceptance criteria and Phase 4 validation report are broader product-level artefacts; this package does not reinterpret them as WP03-specific tests.

## 3. Implementation and CI evidence

### 3.1 Repository evidence

- Design PR #31: https://github.com/Seek-Techs/aec-workflow-engine/pull/31
- Implementation PR #33: https://github.com/Seek-Techs/aec-workflow-engine/pull/33
- Design specification: [C503-WP03 data-model and migration design](../implementation/C503-WP03-C5-MIG-04-DATA-MODEL-AND-MIGRATION-DESIGN-v0.1.md)
- Verification allocation: [C503-WP03 verification and traceability matrix](C503-WP03-C5-MIG-04-VERIFICATION-TRACEABILITY-MATRIX-v0.1.md)
- Focused tests: `tests/test_c503_wp03_typed_scope.py`
- WP01/WP02 regression tests: `tests/test_c503_wp01_wp02_grant_foundation.py`
- Migration: `backend/apps/history/migrations/0017_c503_wp03_typed_scope_assertions_mapping.py`
- Services: `backend/apps/history/grant_scope_services.py`
- Models: `backend/apps/history/grants.py`

### 3.2 Review and CI

| Evidence | Recorded result |
|---|---|
| Gatty1 review on exact implementation head `9ee0c1c431413ef35fa267e499409350e80b676a` | APPROVED, 15 December 2026 19:40:10 UTC |
| Inline review threads | None |
| CI run | #428; run ID `49628949230` |
| CI head | Exact PR implementation head `9ee0c1c431413ef35fa267e499409350e80b676a` |
| CI conclusion | SUCCESS |
| PostgreSQL | 17.12 |
| Python | 3.12.16 |
| Django system check | Passed |
| `makemigrations --check --dry-run` | Passed |
| Migration and application health smoke test | Passed |
| Pytest suite | 352 passed |

The CI job record confirms successful completion of the setup, database container, Django check, migration consistency check, migration execution, health smoke test and pytest steps. The recorded 352-test count is taken from the CI execution record associated with run #428.

**Limit:** CI #428 was run against the PR head before merge. The merge commit contains that exact implementation head as its second parent. No separate post-merge push-triggered run is asserted here.

## 4. WP03-HARM-01–12 evidence reconciliation

| Test | Evidence found in merged source / CI | Status | Outstanding evidence or qualification |
|---|---|---|---|
| HARM-01 Exact immutable schema pin | `test_typed_scope_requires_exact_parent_schema_pin`; `test_typed_scope_rejects_schema_not_pinned_to_parent`; `test_postgresql_rejects_scope_with_schema_other_than_parent_pin`. CI #428 passed. | **PARTIAL** | Exact pin and mismatch are tested. A dedicated direct-SQL missing-pin typed-row attempt is not separately identified. |
| HARM-02 Unresolved-only and mixed revision | `test_unresolved_assertion_can_exist_without_schema_pin`; focused tests create typed scope and unresolved assertions against a pinned revision. | **PARTIAL** | Unresolved-only case is explicit. A named test proving the full mixed-revision rule and rejection of typed scope on a NULL-pinned revision is not identified. |
| HARM-03 No inferred unrestricted scope | No dedicated test identified for NULL pin, empty typed rows, empty WP02 JSON and explicit schema-defined unrestricted representation. | **NOT TESTED** | Requires the frozen positive/negative semantic fixtures. |
| HARM-04 Unresolved assertion is non-operative | `test_unresolved_assertion_blocker_state_is_derived_from_latest_disposition`; assertion model exposes blocking state. | **PARTIAL** | Storage/blocker semantics are tested; no evaluator exists in WP03 and no consumer-boundary test proves a positive scope match cannot be produced. The design explicitly excludes an evaluator. |
| HARM-05 Original assertion preserved after resolution | `test_resolution_chain_is_append_only_and_sequential`; `test_typed_scope_service_rolls_back_scope_and_mapping_if_resolution_fails`; immutability tests cover assertion/resolution rows. | **PARTIAL** | Append-only and transactional behaviour are tested. No explicit before/after full-row/hash comparison of all original assertion source and attribution fields was identified. |
| HARM-06 Mapping one-to-many and many-to-one | `test_source_mapping_allows_many_to_many_cardinality_without_duplicate_edges`; three distinct edges are created. | **PASS** | Test demonstrates shared source and shared target cardinality with duplicate-edge rejection. |
| HARM-07 Cross-project / wrong-revision rejection | Direct PostgreSQL tests: `test_postgresql_rejects_direct_scope_project_or_schema_pin_mismatch`; `test_postgresql_rejects_scope_with_schema_other_than_parent_pin`; `test_postgresql_rejects_assertion_disputed_scope_from_other_revision`; `test_postgresql_rejects_mapping_target_from_other_revision`; `test_postgresql_rejects_resolution_resulting_scope_from_other_revision`. | **PARTIAL** | Strong direct-SQL coverage for core relationships. The full frozen matrix requires valid and negative inserts for every relationship, including all project and missing-target permutations. |
| HARM-08 RFC 6901 validation | `test_pointer_resolver_supports_root_escaped_and_empty_keys`; `test_pointer_resolver_rejects_invalid_escape_and_array_index`; `test_assertion_rejects_structurally_invalid_pointer`; `test_postgresql_rejects_direct_invalid_json_pointer`; `test_postgresql_json_pointer_resolver_matches_application_vectors`. | **PARTIAL** | Root, escaped keys, empty key, malformed escape, missing path, invalid/out-of-range/leading-zero/“-” array indexes are represented. The full shared-vector matrix and parity for every invalid vector need explicit evidence. |
| HARM-09 Exact historical revision resolution | Source pointers are stored with a grant revision; current tests validate source pointers against the referenced revision. | **NOT TESTED** | No identified test creates a later grant revision/newer schema and proves repeated resolution remains bound to the original revision/field/value. |
| HARM-10 Material discrepancy blocks positive interpretation | Materiality choices and unresolved blocker state are implemented; `test_unresolved_assertion_blocker_state_is_derived_from_latest_disposition`. | **PARTIAL** | No evaluator is in WP03 by design. The required consumer-boundary/stub test is absent; do not claim evaluator-level prevention. |
| HARM-11 Duplicate mapping edge rejected | `test_source_mapping_allows_many_to_many_cardinality_without_duplicate_edges` includes a direct PostgreSQL duplicate insert; database uniqueness constraint `c503_scope_map_edge_uniq`. | **PASS** | Exact four-part edge uniqueness and permitted distinct edges are directly exercised. |
| HARM-12 Execute T31-A–T31-G | Some supporting WP01/WP02 schema tests exist; see §5. | **BLOCKED** | HARM-12 cannot pass until all seven T31 cases are separately evidenced against the frozen direct-PostgreSQL oracles. |

## 5. TECH-01 T31-A–T31-G evidence reconciliation

The WP01/WP02 regression test file contains relevant evidence, but it does not separately execute every T31 operation required by the frozen matrix.

| Test | Required direct PostgreSQL oracle | Identified evidence | Status |
|---|---|---|---|
| T31-A | Direct UPDATE of registered `comparison_semantics_version` rejected; value unchanged. | `test_postgresql_rejects_direct_mutation_of_registered_foundation_rows` directly updates `version_label`, not `comparison_semantics_version`. Whole-row trigger implementation is present. | **PARTIAL** |
| T31-B | Direct UPDATE of registered `definition` rejected; definition and digest unchanged. | Same generic direct-mutation test updates `version_label`, not `definition`. Digest trigger exists; direct mismatched-digest INSERT is tested separately. | **PARTIAL** |
| T31-C | Direct DELETE of registered ScopeSchemaVersion rejected; row remains retrievable. | Application-level `test_schema_immutable` calls delete; PostgreSQL direct-mutation test does not execute a direct DELETE of the schema row. PostgreSQL whole-row trigger is present. | **PARTIAL** |
| T31-D | Independently recompute existing canonical SHA-256 over canonicalised definition only; confirm semantics version remains separate and digest coverage unchanged. | `test_schema_digest_canonical_order`; `test_schema_database_trigger_rejects_mismatched_digest_on_direct_insert`; `test_schema_database_trigger_accepts_matching_digest_on_direct_insert`. | **PARTIAL** |
| T31-E | Register newer schema version and prove old revision/scope remain pinned to exact earlier version. | `test_schema_versions_share_stable_schema_identity`; `test_scope_schema_exact_pin`; WP03 exact-pin tests. | **PARTIAL** |
| T31-F | Retrieve exact pinned version identity, definition, separate semantics version and digest without ambiguity. | Schema fields are present and used by model/service. No dedicated complete retrieval assertion for all four values from a pinned grant revision was identified. | **NOT TESTED** |
| T31-G | Direct PostgreSQL UPDATE of existing grant revision's `scope_schema_version_id` rejected and original pin retained. | `test_postgresql_rejects_direct_mutation_of_registered_foundation_rows` directly updates `issuer_name`, not the schema pin. Revision immutability trigger is present. | **PARTIAL** |

**TECH-01 conclusion:** T31-A–T31-G are not demonstrated as a complete executed acceptance set. The existing whole-row PostgreSQL triggers and supporting tests are useful evidence, but the acceptance matrix explicitly requires the direct database operations and oracles listed above. The test suite must not be credited with unexecuted operations merely because a broader trigger would be expected to reject them.

## 6. Frozen design-decision and relationship controls

The focused test file additionally identifies the following tests:

- DD-02 disposition allow-list: `test_resolution_dispositions_reject_arbitrary_values`.
- DD-02 typed-scope resolution requires a mapping: `test_typed_resolution_requires_matching_mapping`.
- DD-03 append-only resolution chain: `test_resolution_chain_is_append_only_and_sequential`; `test_postgresql_resolution_chain_rejects_second_root`.
- DD-04 metadata correction as separate immutable record: `test_same_key_mapping_metadata_correction_is_separate_immutable_history`; `test_mapping_correction_latest_record_defines_effective_metadata`; changed edge: `test_mapping_changed_edge_uses_a_new_superseding_row`; direct correction sequence and successor tests.
- DD-05 EvidenceLink multiplicity: `test_multiple_evidence_links_can_attach_to_one_assertion`; wrong revision/reassignment: `test_postgresql_evidence_link_rejects_wrong_revision_and_reassignment`; missing target: `test_postgresql_rejects_missing_wp03_evidence_target`; cross-project asset: `test_postgresql_rejects_cross_project_wp03_evidence_asset`; withdrawal: `test_evidence_link_withdrawal_requires_and_preserves_event`.
- DD-06 Decimal canonicalisation: `test_typed_scope_decimal_is_exact_canonical_string`; `test_typed_scope_rejects_float_and_noncanonical_decimal`.
- DD-07 Application/PostgreSQL pointer parity sample: `test_postgresql_json_pointer_resolver_matches_application_vectors`.

The relationship tests also include direct PostgreSQL attempts for wrong-revision disputed scope, mapping target, resulting scope, mapping correction sequence gaps and duplicate mapping successors.

**Limit:** the above list is a source-level inventory matched to the passing CI run. It does not establish that every detailed DD-01–DD-07 test-vector obligation in the frozen matrix has been completed. In particular, DD-01's full materiality transition matrix and DD-07's complete shared vector corpus are not demonstrated by the named tests.

## 7. Migration behaviour

Migration under review: `0017_c503_wp03_typed_scope_assertions_mapping.py`.

| Migration obligation | Evidence | Status |
|---|---|---|
| MIG-01 Migration graph consistency | CI #428 `makemigrations --check --dry-run` passed. | **PASS** |
| MIG-02 Fresh PostgreSQL migration | CI #428 migration and health smoke test passed on PostgreSQL 17.12. | **PASS** |
| MIG-03 Upgrade from latest accepted main schema | CI migration ran against the workflow database; no separately identified populated predecessor-schema upgrade fixture/report. | **PARTIAL** |
| MIG-04 Representative populated-database upgrade | No row-count and key-field before/after comparison report identified. | **NOT TESTED** |
| MIG-05 Cross-project/exact-revision integrity | Direct PostgreSQL relationship tests listed in §§4 and 6. | **PARTIAL** |
| MIG-06 Immutable-row protection | `test_postgresql_update_and_delete_are_blocked_for_all_wp03_tables` attempts UPDATE and DELETE against all five WP03 tables. | **PASS** |
| MIG-07 Existing data preservation | WP01/WP02 tests and full suite pass; no populated-database before/after comparison for existing grant/schema/holder/identity/membership/role/decision/snapshot rows identified. | **PARTIAL** |
| MIG-08 Recovery behaviour | `test_wp03_migration_rollback_is_blocked_after_historical_data_exists` invokes the reverse guard with a WP03 scope row and expects `IrreversibleError`. | **PARTIAL** |

### Migration safety detail

The migration is additive and includes five WP03 tables, integrity constraints/triggers and the conditional reverse guard. The guard checks all five WP03 tables and the three WP03 EvidenceLink target types before allowing reverse DDL.

The test suite demonstrates the populated-row guard path using a scope row. It does **not** demonstrate:
- rollback through Django's migration executor while all five tables and WP03 EvidenceLinks are empty;
- the separate WP03 EvidenceLink-only rollback-blocking case;
- a populated database upgrade with representative pre-existing WP01/WP02 and identity/decision/snapshot records;
- before/after row counts and exact field comparisons.

No destructive rollback or data-loss claim is made.

## 8. Regression and boundary controls

| Control | Evidence | Status |
|---|---|---|
| WP01 schema, authority, revision and holder-basis immutability | `tests/test_c503_wp01_wp02_grant_foundation.py`; direct PostgreSQL whole-row mutation test. | **PASS** for tested suite |
| WP01 schema digest canonicalisation and DB digest enforcement | Canonical ordering and direct SQL matching/mismatched digest insertion tests. | **PARTIAL** against T31-D exact oracle |
| WP02 holder-basis alternative/conjunctive semantics | `test_holder_basis_alternatives_are_separate_records`; `test_combined_holder_basis_is_conjunctive`; negative different-individual test. | **PASS** |
| Historical role occupancy and identity attribution | Role-basis negative tests and creator attribution tests in WP01/WP02 suite. | **PASS** for tested cases |
| New WP03 table immutability | Direct PostgreSQL UPDATE and DELETE attempts against all five tables. | **PASS** |
| EvidenceLink target integrity | Direct PostgreSQL wrong revision, reassignment, missing target and cross-project asset attempts. | **PASS** for tested cases |
| No authority evaluator / decision-specific matching | Excluded by design; no evaluator is part of WP03. | **NOT TESTED** as an executable negative API/service inventory |
| No delegation / child-grant validation | Excluded by design. | **NOT TESTED** as an executable negative inventory |
| No lifecycle engine / AuthorityGrantEvent | Excluded by design. | **NOT TESTED** as an executable negative inventory |
| No AuthorityExercise / ReviewDecision / snapshot integration | Excluded by design; status and migration scope reviewed. | **PARTIAL** |
| No project-wide reconstruction/export verification or multi-party approval | Excluded by design. | **PARTIAL** |

The suite passing does not prove every excluded capability is absent from all possible routes. A bounded source/API/service inventory should be recorded for the explicit negative boundary obligations.

## 9. Recovered WP03-T01–T17 and C503-AC01–18

The recovered test IDs WP03-T01–T17 remain the only recovered original WP03 test identifiers. WP03-T18–T40 and WP03-AC13–18 remain unrecovered.

The current focused and foundation test modules provide implementation evidence for parts of WP03-T01–T14 and WP03-T16, including exact schema pinning, schema validation, source pointers, immutability, relationship integrity and regression. However, the frozen matrix requires individual execution records for each recovered test ID. No separately filed per-ID execution record was identified in the current repository evidence package.

WP03-T15 requires fresh and upgrade migration evidence; only fresh migration is directly demonstrated. WP03-T17 requires a bounded negative boundary inventory; it is not fully demonstrated.

C503-AC01–18 are a separate allocation and are not substitutes for unrecovered WP03-AC13–18 or WP03-T18–T40. Existing-foundation regression and deferred later-increment criteria must retain their allocations in the frozen matrix.

## 10. Evidence gaps and required closure actions

| Gap | Required closure evidence |
|---|---|
| EG-01 — HARM-03 | Add explicit fixtures proving NULL pin, empty typed-scope set and empty WP02 JSON never imply unrestricted scope; add explicit schema-defined unrestricted positive case only if supported by the accepted schema. |
| EG-02 — HARM-09 | Create later grant revision and newer schema; prove original revision/field/pointer resolves to identical original value. |
| EG-03 — T31-A/B/C/G | Add direct PostgreSQL UPDATE/DELETE tests for the exact fields/rows and assert stored values/records remain unchanged after rejection. |
| EG-04 — T31-D/F | Add independent persisted-definition digest recomputation and complete pinned-schema retrieval assertion (version_id, definition, comparison semantics version, digest). |
| EG-05 — HARM-01/02 | Add direct PostgreSQL missing-pin typed-scope case and explicit mixed-revision rule test. |
| EG-06 — HARM-04/10 | Add an approved consumer-boundary contract test/stub, or formally record that no evaluator consumer exists and that evaluator-level acceptance is deferred outside WP03. Do not claim positive-match prevention at a nonexistent evaluator. |
| EG-07 — HARM-05 | Add before/after assertion snapshot comparison across all source, provenance, attribution and timestamp fields. |
| EG-08 — HARM-07 / relationship integrity | Complete the matrix of valid and direct-SQL negative project/revision/schema/missing-target attempts for each required FK relationship. |
| EG-09 — HARM-08 / DD-07 | Run the complete shared RFC 6901 vector corpus against application and PostgreSQL implementations; record matching values or matching rejection. |
| EG-10 — DD-01 | Execute every controlled materiality outcome, invalid code, no-resolution state, latest-resolution and unable-to-resolve blocker case. |
| EG-11 — MIG-03/04/07 | Execute a representative populated-database upgrade from the accepted predecessor schema and file before/after row counts and key field comparisons for WP01/WP02 and relevant identity/decision/snapshot records. |
| EG-12 — MIG-08 | Exercise rollback via migration executor on empty tables; separately prove WP03 EvidenceLink-only data blocks reverse before reverse DDL. |
| EG-13 — WP03-T01–17 | File a per-ID execution register tied to exact test function(s), fixture, CI run and tested commit; preserve unrecovered ID gaps. |
| EG-14 — WP03-T17 / exclusions | File bounded model/API/service inventory confirming excluded capabilities remain outside WP03. |
| EG-15 — evidence packaging | Attach raw CI job/test output and PostgreSQL SQLSTATE/error details for direct SQL rejection cases; current job summary establishes successful steps but is not a per-case SQL transcript. |

## 11. Overall evidence conclusion

The implementation is merged, independently reviewed and supported by a successful PostgreSQL-backed CI run with 352 passing tests. The code and tests provide substantial evidence for the new entities, immutable records, source mapping cardinality, selected direct-PostgreSQL integrity checks, EvidenceLink integration, source-pointer validation and core WP01/WP02 regression.

However, the frozen acceptance obligations are not all demonstrated. HARM-03 and HARM-09 remain untested; HARM-12 depends on the incomplete T31 set; several other HARM cases are partial. T31-A–G have supporting implementation/tests but not seven separate direct-PostgreSQL acceptance records. Populated-upgrade and complete rollback/recovery evidence is absent.

**Evidence package disposition: SUBMITTED — WITH OPEN VERIFICATION GAPS.**

No WP03 technical acceptance, production acceptance, complete C5-MIG-04 acceptance, or wider MVP v3 Phase 4 acceptance is claimed.

---

## 12. Evidence references

- PR #31 design merge: `0680a93c1c729b6508e0c90c86c6a05454792f46`
- PR #33 implementation merge: `ecb9e0ed02cb676154c49ef96aff34d3915c4d38`
- Exact reviewed implementation head: `9ee0c1c431413ef35fa267e499409350e80b676a`
- CI run #428: `49628949230`
- Focused WP03 test module: `tests/test_c503_wp03_typed_scope.py`
- WP01/WP02 regression test module: `tests/test_c503_wp01_wp02_grant_foundation.py`
- Migration 0017: `backend/apps/history/migrations/0017_c503_wp03_typed_scope_assertions_mapping.py`
- Integration status record: [WP03 implementation integration status](WP03-IMPLEMENTATION-INTEGRATION-STATUS-2026-12-15.md)
