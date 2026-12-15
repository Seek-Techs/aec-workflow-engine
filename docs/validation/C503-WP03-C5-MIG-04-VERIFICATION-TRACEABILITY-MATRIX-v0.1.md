# C503-WP03 — C5-MIG-04 Verification and Traceability Matrix v0.2

**Status:** DESIGN FROZEN v0.2 — VERIFICATION OBLIGATIONS NOT EXECUTED  
**Companion design:** `C503-WP03-C5-MIG-04-DATA-MODEL-AND-MIGRATION-DESIGN-v0.1.md` (document version v0.2)  
**Baseline:** `main` at `e307f2bc123cbbce253ec36e687dde5efdf39b33`  
**Test execution status:** ALL CASES PLANNED / NOT EXECUTED IN THIS PACKAGE

---

## 1. Purpose

This matrix allocates the accepted WP03 harmonisation cases, recovered WP03 increment tests and mandatory TECH-01 PostgreSQL checks to the proposed C5-MIG-04 WP03 data model.

It is a test design and traceability artefact. It is not test code, execution evidence or a pass declaration. Exact original WP03-AC13–AC18, WP03-T18–T40 and OQ-WP03-01–10 remain unrecovered and must not be reconstructed.

## 2. Entity and invariant identifiers

| Ref | Entity / invariant |
|---|---|
| E-01 | Existing `ApprovalAuthorityRevision` and its four immutable WP02 JSON source fields |
| E-02 | Existing `ScopeSchemaVersion` exact immutable identity, definition, comparison semantics and digest |
| E-03 | New `ApprovalAuthorityScope` |
| E-04 | New `UnresolvedScopeAssertion` |
| E-05 | New `UnresolvedScopeAssertionResolution` |
| E-06 | New `ApprovalAuthorityScopeSourceMapping` |
| I-01 | Exact parent revision, project and schema consistency |
| I-02 | Schema-defined dimension, type, value and operator validity |
| I-03 | Unresolved assertion is never operative typed scope |
| I-04 | Original assertion is immutable and resolution is separately attributable |
| I-05 | Mapping edge cardinality and uniqueness |
| I-06 | Field-relative RFC 6901 syntax and exact-revision resolution |
| I-07 | Material discrepancy visibility and safe non-positive interpretation boundary |
| I-08 | Application and PostgreSQL immutability |
| I-09 | No fabricated backfill or change to existing decision/snapshot records |
| I-10 | Excluded capabilities remain absent |

## 3. WP03-HARM-01–12 — mandatory harmonisation tests

| Test ID | Required setup / attack | Expected result | Entity / invariant | Required evidence |
|---|---|---|---|---|
| WP03-HARM-01 | Create a typed scope row against a grant revision with an exact immutable schema pin. Attempt missing or substituted schema identity. | Typed scope is accepted only with the exact pinned immutable schema version. Missing or substituted schema is rejected; no latest-version fallback. | E-01, E-02, E-03; I-01 | Successful exact-pin retrieval; negative missing/mismatch result; DB state and tested SHA. |
| WP03-HARM-02 | Create an unresolved-only revision with NULL schema pin; then attempt a mixed revision with typed scope and unresolved assertions. | Unresolved-only revision may remain unpinned. Mixed revision requires the exact schema pin for typed rows. Unresolved rows do not inherit operative typed status. | E-01, E-03, E-04; I-01, I-03 | Both valid and invalid fixtures; exact parent and row references; DB output. |
| WP03-HARM-03 | Try to infer unrestricted scope from NULL pin, empty typed rows or empty WP02 source JSON. | No unrestricted-scope inference. Explicit unrestricted scope exists only when the source and pinned schema expressly support it. | E-01–E-04; I-02, I-03 | Negative cases and one positive explicit schema-defined unrestricted fixture, if supported by the accepted schema. |
| WP03-HARM-04 | Present an unresolved assertion where a typed dimension would otherwise be required or a positive scope result might be inferred. | The unresolved assertion cannot establish/extend authority, satisfy the typed dimension, produce a positive match or evidence unrestricted scope. | E-04; I-03, I-07 | Stored assertion; later-boundary result showing non-operative status; no evaluator implementation claimed. |
| WP03-HARM-05 | Record a later disposition/resolution for an existing unresolved assertion. | Original assertion, source pointer, wording, provenance, attribution and recorded time remain unchanged and retrievable. Any typed scope is a separate record under the exact schema. | E-04, E-05; I-04, I-08 | Before/after row comparison; original assertion hash or exact field comparison; resolution attribution. |
| WP03-HARM-06 | Map one source pointer to multiple typed scopes and multiple source pointers to one typed scope where source meaning supports each relationship. | Supported one-to-many and many-to-one mappings are representable; no false uniqueness restriction on source or target alone. | E-06; I-05 | Two cardinality fixtures with source-supported rationale and retrieved edge set. |
| WP03-HARM-07 | Attempt mapping with a different project, different grant revision, or target scope belonging to another revision. | Cross-project and wrong-revision mapping is rejected at the database boundary, not only by a form/model check. | E-01, E-03, E-06; I-01, I-05 | Direct PostgreSQL negative tests and SQLSTATE/error evidence. |
| WP03-HARM-08 | Exercise empty pointer, missing pointer, malformed syntax, invalid escape, invalid/out-of-range array index, leading-zero index and '-' array index. | Empty pointer resolves to the named field root. Missing pointer is not root. Malformed syntax/escapes and invalid array indexes are rejected; structural errors are not unresolved meaning and never fall back to root. | E-01, E-04, E-06; I-06 | Table-driven pointer tests with exact source JSON, expected path/value and actual result. |
| WP03-HARM-09 | Resolve the same pointer against the exact immutable revision and named field after a later grant revision or schema version exists. | Resolution remains bound to the original revision/field. Later revisions or newer schema versions do not change the resolved source value. | E-01, E-04, E-06; I-01, I-06 | Exact revision ID, field name, pointer, resolved value and repeated retrieval result. |
| WP03-HARM-10 | Record a material discrepancy between WP02 source assertions and typed scope. Attempt a positive scope interpretation at the later boundary. | Discrepancy remains explicit, attributable and unresolved until authorised disposition; material discrepancy blocks positive scope interpretation. WP03 does not implement the evaluator. | E-01, E-03, E-04, E-06; I-07 | Discrepancy fixture and preserved disposition; boundary contract test or stubbed consumer test only if separately approved. |
| WP03-HARM-11 | Insert an exact duplicate mapping edge; then insert distinct supported edges sharing source or target. | Exact duplicate four-part edge is rejected. Supported one-to-many/many-to-one edges remain accepted. | E-06; I-05, I-08 | PostgreSQL unique-constraint negative test plus positive cardinality fixtures. |
| WP03-HARM-12 | Execute TECH-01 T31-A–T31-G against the registered schema and grant revision. | All seven direct-PostgreSQL immutability/identity/digest/pin checks meet their controlled oracles. | E-01, E-02; I-01, I-08 | Separate T31 evidence records; direct SQL, expected/actual result, DB version, tested SHA. |



## 3A. Frozen design-decision verification obligations

These cases verify the decisions frozen in the companion design. They are additional to, and do not replace, WP03-HARM-01–12, T31-A–T31-G or recovered WP03-T01–T17.

| Test ID | Required setup / attack | Expected result | Evidence |
|---|---|---|---|
| DD-01-T01 | Create an unresolved assertion linked to a disputed typed-scope row; record each materiality outcome. | Only the four controlled outcomes are accepted. With no resolution, materiality is unassessed and blocking. The latest resolution controls the recorded state; material/unassessed and unable_to_resolve remain blocking. Non-material requires attributable reason and does not itself establish scope. | Before/after resolution chain; direct DB rejection of invalid code; actor/time/reason. |
| DD-02-T01 | Insert each permitted resolution disposition and test resulting-scope nullability. | Only the four frozen codes are accepted. `typed_scope_recorded` requires a same-revision scope and matching source mapping; other dispositions prohibit resulting scope. | Service and direct PostgreSQL tests, SQLSTATE and transaction rollback evidence. |
| DD-03-T01 | Create first, second and third resolution records; attempt duplicate root, skipped sequence, branch, cross-assertion predecessor and cycle. | Exactly one append-only linear chain per assertion; original rows remain unchanged; latest sequence is deterministically retrievable. | Direct PostgreSQL concurrency/constraint tests and row snapshots. |
| DD-04-T01 | Correct mapping metadata without changing the four-part edge key; then correct source pointer/target. | Same-key metadata correction is a separate immutable correction event; the highest correction sequence supplies effective metadata. Changed edge is a new mapping with supersedes link. Duplicate four-part edge remains rejected. | Original/correction/new-edge retrieval and uniqueness test. |
| DD-05-T01 | Attach multiple EvidenceLinks to each of the three supported target types; attempt missing target, wrong revision, cross-project asset and target reassignment. | Multiple links are allowed; dangling, wrong-revision and cross-project links are rejected by PostgreSQL; withdrawal preserves the historical link. | Direct SQL and service tests; withdrawal event and target snapshot. |
| DD-06-T01 | Round-trip decimal strings including scale boundaries, negative values, zero, exponent notation, leading zeroes, trailing zeroes and JSON numeric values. | Canonical decimal strings round-trip exactly; non-canonical or lossy representations are rejected; schema digest logic is unchanged. | Python Decimal tests, PostgreSQL tests and stored JSONB values. |
| DD-07-T01 | Run identical RFC 6901 vectors through application and PostgreSQL resolvers, including empty root, escaped keys, empty keys, malformed escapes, scalar traversal and array edge cases. | Both layers return the same exact JSON value or reject the same invalid pointer; no malformed pointer falls back to root. | Shared vector file, direct SQL output, SQLSTATE and service test report. |

## 3B. Relationship-integrity verification

The following direct PostgreSQL cases are mandatory for every new foreign-key relationship. Ordinary single-column foreign keys are not sufficient to establish project/revision consistency.

- Scope: revision, schema version and project all agree; schema version equals the parent's exact pin.
- Assertion: revision and project agree; optional disputed scope belongs to the same revision/project.
- Resolution: assertion and project agree; optional resulting scope belongs to the same revision/project and exact pinned schema; any required source-mapping edge exists.
- Mapping: revision, target scope and project agree; target scope belongs to that exact revision.
- Mapping correction: mapping and project agree; correction sequence is contiguous and immutable.
- EvidenceLink: supported target exists; `target_revision_id` is the target's exact grant revision; EvidenceAsset and target share a project; target identity cannot be reassigned after insertion.

For each relationship, execute a valid insert and negative direct-SQL attempts for cross-project, wrong-revision, wrong-schema, missing-target and post-insert mutation. Record SQLSTATE, tested commit and database version.

## 4. TECH-01 T31-A–T31-G — direct PostgreSQL verification

The following allocation preserves the approved TECH-01 decision. Exact test scripts and expected SQL error conditions must be reviewed against the controlling TECH-01 source before implementation. Do not replace direct PostgreSQL attempts with Django-only tests.

| Test ID | Direct database operation | Required oracle |
|---|---|---|
| T31-A | Attempt to update `ScopeSchemaVersion.comparison_semantics_version` on an already registered version. | PostgreSQL rejects the update; stored value remains unchanged. |
| T31-B | Attempt to update `ScopeSchemaVersion.definition` on an already registered version. | PostgreSQL rejects the update; stored definition and digest remain unchanged. |
| T31-C | Attempt to delete a registered `ScopeSchemaVersion`. | PostgreSQL rejects deletion; schema identity and all referencing history remain retrievable. |
| T31-D | Independently recompute the approved canonical digest for `ScopeSchemaVersion.definition`; inspect whether the digest calculation has been changed to include other fields. | The existing WP01 canonicalisation and SHA-256 coverage of `definition` remains unchanged. `comparison_semantics_version` remains a separate mandatory field; no composite fingerprint is introduced. |
| T31-E | Register a newer version under the same stable schema identity, then retrieve a grant revision and scope rows pinned to the earlier version. | Earlier revision and scope rows retain the exact original `version_id`; no latest-version substitution or repinning occurs. |
| T31-F | Retrieve schema identity, version, definition, comparison semantics and digest for a pinned grant revision. | Exact `ScopeSchemaVersion.version_id` and its separate semantics version are returned without ambiguity. |
| T31-G | Attempt direct PostgreSQL update of an existing grant revision's `scope_schema_version_id`. | PostgreSQL rejects the update; the original exact schema pin remains unchanged. |

**T31-D note:** the oracle above preserves the approved digest boundary. It must not be interpreted as authorising a new hash design. The existing canonical definition digest calculation is to remain unchanged.

## 5. Recovered WP03-T01–T17 allocation

The recovered WP03 v0.1 increment definition contains WP03-T01–T17. These IDs are preserved as recovered; they are not substituted for unrecovered WP03-T18–T40.

| Test ID | Coverage | Proposed implementation evidence |
|---|---|---|
| WP03-T01 | Create/retrieve typed scope with exact parent revision and schema. | Model/service integration test. |
| WP03-T02 | Reject schema mismatch between parent revision and scope row. | Application and direct PostgreSQL tests. |
| WP03-T03 | Reject missing schema reference for typed scope. | Application and direct PostgreSQL tests. |
| WP03-T04 | Reject unsupported schema version without substitution. | Service test; exact schema lookup test. |
| WP03-T05 | Reject unknown dimension code. | Schema-driven validator test. |
| WP03-T06 | Reject value-type mismatch and unsupported value. | Typed-value validator tests, including JSON round-trip. |
| WP03-T07 | Reject operator not permitted by pinned schema. | Schema-driven operator validation. |
| WP03-T08 | Preserve comparison semantics version and exact schema digest reference. | Schema retrieval and T31 evidence cross-reference. |
| WP03-T09 | Distinguish absent scope, unknown scope and explicit unrestricted scope. | Positive/negative semantic fixtures. |
| WP03-T10 | Preserve source wording and exact source location. | Revision/field/pointer provenance retrieval. |
| WP03-T11 | Reject cross-project revision/schema/source references at database boundary. | Direct PostgreSQL integrity tests. |
| WP03-T12 | Reject update/delete or reassignment of immutable scope records. | Direct PostgreSQL trigger tests and application tests. |
| WP03-T13 | Preserve earlier scope facts when a new grant revision is created. | Revision-history integration test. |
| WP03-T14 | Direct PostgreSQL negative tests for critical integrity constraints. | SQL-level test report. |
| WP03-T15 | Fresh and upgrade migration tests in PostgreSQL. | Migration graph and populated upgrade report. |
| WP03-T16 | Existing WP01/WP02 and repository regression suite. | Full CI summary and test artefacts. |
| WP03-T17 | Negative boundary tests proving no decision-specific authority evaluation or later capability is introduced. | Scope-boundary review and negative API/service inventory. |

## 6. C5-IMPL-03 acceptance-criterion allocation

This table distinguishes criteria supported by the WP03 increment from criteria that remain existing-foundation regressions or later-increment responsibilities. WP03 does not claim to pass the full C5-IMPL-03 definition by implementing this increment.

| Criterion | WP03 allocation | Required evidence / boundary |
|---|---|---|
| C503-AC01 | Existing foundation regression | Stable `ApprovalAuthority` identity remains project-scoped; no authority verification inferred. |
| C503-AC02 | Existing foundation regression | Existing immutable `ApprovalAuthorityRevision` content remains unchanged. |
| C503-AC03–05 | Existing foundation regression | Existing holder-basis representations and conjunctive/alternative semantics remain passing. |
| C503-AC06 | Direct WP03 | Typed scope dimensions, values and operators validated against the exact pinned schema. |
| C503-AC07 | Direct WP03 | Parent revision and each scope row resolve to the exact same immutable `ScopeSchemaVersion.version_id`. |
| C503-AC08 | Direct WP03 | Missing/unsupported interpretation is retained unresolved; no schema substitution or positive interpretation. |
| C503-AC09 | WP03 traceability support | Typed scope maps to exact source field/pointer and immutable revision; source wording/provenance remain retrievable. |
| C503-AC10 | Existing foundation regression | Existing source precision, timezone and validity-boundary representation remains unchanged; no validity evaluator added. |
| C503-AC11 | Partial WP03 history obligation; lifecycle implementation deferred | Assertion and resolution records are immutable and attributable. Grant lifecycle event implementation remains outside WP03. |
| C503-AC12–13 | Existing/deferred | Existing revision-lineage behaviour is regression-tested; completion of revision lineage and grant-level supersession remains outside WP03. |
| C503-AC14–15 | Deferred | Per-grant historical reconstruction service and reconstruction-state evaluation are later-increment responsibilities. WP03 preserves records needed by them. |
| C503-AC16 | Direct WP03 plus regression | New scope/assertion/resolution/mapping project and exact-revision references rejected when inconsistent; existing identity/role integrity retained. |
| C503-AC17 | Mandatory regression | Existing WP01/WP02, identity, membership, role, decision and snapshot data/tests remain unchanged and passing. |
| C503-AC18 | Mandatory negative boundary | No authority evaluator, delegation, lifecycle engine, decision integration, project-wide reconstruction, export verification or multi-party approval is introduced. |

## 7. Migration verification

| ID | Verification activity | Acceptance evidence |
|---|---|---|
| MIG-01 | Migration graph consistency from the latest accepted migration. | Django migration check output and graph. |
| MIG-02 | Fresh PostgreSQL database migration. | Exact PostgreSQL version, command output and final schema state. |
| MIG-03 | Upgrade from latest accepted `main` schema. | Before/after migration result and commit SHA. |
| MIG-04 | Representative populated-database upgrade using ILLUSTRATIVE grant/schema/identity fixtures. | Preserved row counts and key field comparisons; no fabricated backfill. |
| MIG-05 | Cross-project and exact-revision integrity. | Direct PostgreSQL negative tests for every critical relationship. |
| MIG-06 | Immutable-row protection. | Direct PostgreSQL UPDATE/DELETE attempts rejected for all new immutable records. |
| MIG-07 | Existing data preservation. | Existing grant, schema, holder, identity, membership, role, ReviewDecision and DecisionBasisSnapshot records unchanged. |
| MIG-08 | Recovery behaviour. | Verify empty-schema rollback is permitted; insert a WP03 row and a WP03 EvidenceLink in separate cases and prove the conditional reverse guard raises before reverse DDL; document forward recovery. No destructive historical deletion. |

## 8. Regression and boundary obligations

The implementation candidate must retain:

- WP01 creator-attribution behaviour.
- WP01 scope-schema immutability and canonical digest behaviour.
- WP02 holder-basis and historical RoleOccupancy integrity.
- Existing identity, membership and role-history tests.
- Existing decision and snapshot data without schema mutation or backfill.
- PostgreSQL as the authoritative database test environment; SQLite-only evidence is insufficient.

Explicitly prove that WP03 does not add:

- Authority verification or decision-specific scope matching.
- Grant lifecycle evaluation or AuthorityGrantEvent implementation.
- Delegation or child-grant validation.
- AuthorityExercise or ReviewDecision integration.
- Decision-basis snapshot integration.
- Project-wide reconstruction or export verification.
- Multi-party approval.

## 9. Test evidence record template

Complete one record for every executed test. This is a specification template, not a submitted test result.

| Field | Required value |
|---|---|
| Test ID | Exact controlled ID |
| Specification | Definition v0.2 / WP03 design version |
| Fixture ID | Stable fixture identifier; mark synthetic data ILLUSTRATIVE |
| Setup | Exact database state and source records |
| Action | Exact API/service/database operation |
| Expected result | Exact oracle fixed before execution |
| Actual result | Observed output; include failure details |
| Outcome | PASS / FAIL / BLOCKED / NOT RUN |
| Tested commit | Full Git SHA |
| CI run | Run ID and URL |
| Database | PostgreSQL version and relevant configuration |
| Evidence | SQL output, assertion output, response or artefact reference |
| Reviewer | Reviewer and review date |
| Disposition | Finding/defect reference and resolution status |

A test is not passed merely because code exists or CI is green. It must execute successfully against the identified candidate commit and database environment.

## 10. Verification exit gates

1. Every WP03-HARM case and DD-01-T01–DD-07-T01 executed with evidence.
2. Every new FK/project/revision/schema/evidence relationship tested directly against PostgreSQL.
3. Every T31 case executed directly against PostgreSQL.
4. Recovered WP03-T01–T17 executed or any blocked case explicitly dispositioned without weakening the acceptance requirement.
5. Relevant C503-AC criteria individually evidenced.
6. Fresh and populated-upgrade migration tests pass.
7. Existing WP01/WP02 and repository regression tests pass.
8. Independent technical review completed and findings dispositioned.
9. Separate technical-acceptance assessment prepared.
10. Project Owner implementation acceptance and merge authorisation remain separate decisions.

**Current status:** all verification obligations are REQUIRED / NOT YET EXECUTED. Design freeze does not imply that any verification has passed. This matrix records no test pass, technical acceptance, production acceptance or wider MVP readiness.
