# C5-IMPL-03 — Increment-Specific Test Allocation v0.1

**Work package:** HIS-01.C.5 / C5-IMPL-03  
**Status:** Cross-checked against the complete approved Definition v0.2; controlled precondition-closure document  
**Controlling decision:** AD-14  
**Implementation boundary:** C5-MIG-04  
**Repository:** `Seek-Techs/aec-workflow-engine`

## 1. Purpose

This document separates **Grant Representation** from **Authority Evaluation** and prevents broader C.5 planning documents or the overall C5-AT programme from being read as authority to implement later-increment behaviour in C5-IMPL-03.

The complete approved C5-IMPL-03 Definition v0.2 is the controlling increment-specific implementation baseline. This allocation does not amend it.

## 2. Grant Representation — C5-IMPL-03

C5-IMPL-03 may implement and test the faithful representation, persistence, provenance and per-grant historical reconstruction of the following:

- Stable `ApprovalAuthority` identity.
- Immutable `ApprovalAuthorityRevision` content and linear, acyclic revision lineage.
- Typed `ApprovalAuthorityScope` records pinned to mandatory immutable `ScopeSchemaVersion` records.
- `AuthorityGrantEvent` lifecycle facts and their occurrence, record and effective-time distinctions.
- Grant issuer assertions and source provenance, without treating either as proof of issuer authority or source authenticity.
- Grant validity representation with source precision, timezone and boundary semantics preserved.
- Explicit, source-supported grant-level supersession relationships, including permitted split and consolidation patterns, with acyclicity and provenance.
- Per-grant reconstruction states: `COMPLETE`, `INCOMPLETE`, `UNRESOLVED`, `CONTRADICTORY`.
- As Known Then and As Now Understood per-grant projections using the approved timestamp semantics.

A representation test verifies that facts are stored, related, protected and reconstructed according to the approved definition. It does not establish that a person is authorised to exercise a grant.

## 3. C5-AT allocation

| Existing test family | C5-IMPL-03 allocation | Boundary |
|---|---|---|
| C5-AT-01–05 | Representation and persistence only | Preserve holder-basis references and source conditions structurally. Do not evaluate holder satisfaction or individual/role matching. |
| C5-AT-06–07 | Deferred | Authority/holder evaluation belongs to C5-IMPL-05. |
| C5-AT-08–09 | Representation and preservation | Preserve source date/time precision, timezone, validity boundaries and unresolved ambiguity. Do not decide ambiguous source wording. |
| C5-AT-10–11 | Representation and preservation | Preserve distinct grant identities and explicit source-supported conflict/supersession facts. Do not select a winning grant or assess authority. |
| C5-AT-12–13 | Deferred | Delegation and sub-delegation belong to C5-IMPL-04. |
| C5-AT-14–15 | Deferred | Authority evaluation and decision integration belong to C5-IMPL-05 / C5-IMPL-06 as allocated by the approved sequence. |
| C5-AT-16–20 | Deferred | Later authority exercise, decision, reconstruction and export increments. |
| C5-AT-21–28 | Retained regression coverage | Preserve identity-binding behaviours established in C5-IMPL-01 and its remediation. These are not new C5-IMPL-03 authority-evaluation requirements. |

The above mapping allocates existing design acceptance tests to the C5-IMPL sequence. It does not claim that deferred tests have passed.

## 4. Explicitly excluded from C5-IMPL-03

C5-IMPL-03 must not implement or claim acceptance for:

- Actual holder-to-individual matching.
- Historical role-occupancy evaluation.
- Combined holder-basis satisfaction.
- Candidate-grant selection or evaluation.
- Decision-context-to-grant-scope authority comparison.
- Overlap/conflict winner selection.
- Delegation or sub-delegation validation.
- Positive authority verification.
- `AuthorityExercise`.
- Decision integration.
- Project-wide historical query or export verification.
- Multi-party approval.

A service that attempts these behaviours in C5-IMPL-03 would cross the approved increment boundary.

## 5. Reconstruction quality is not authority outcome

The four per-grant reconstruction states describe whether the grant's historical facts can be reconstructed. They do not mean the grant is valid, applicable, held by the person acting or verified for a decision.

Authority-assessment outcomes remain a later-increment responsibility. A `COMPLETE` reconstruction must never be interpreted as a positive authority-verification result.

## 6. Test evidence requirements

Each C5-IMPL-03 test must identify:
- exact requirement/acceptance criterion from Definition v0.2;
- test case and expected result fixed before execution;
- source fixture and whether it is sourced or illustrative;
- grant, revision, scope-schema and event identities involved;
- occurrence, record and effective times where relevant;
- test environment and database;
- observed result and pass/fail disposition;
- CI run, commit SHA and relevant test output.

Tests must cover invalid revision branching/cycles, unsupported or missing scope-schema versions, schema immutability, explicit unrestricted scope, source-supported grant split/merge relationships, supersession cycles, missing provenance, ambiguous validity, all four reconstruction-quality states, both historical views and preservation of secondary conditions.

No test result is accepted merely because the test is present or the test suite passes.

## 7. Governing precedence

If a broader C.5 planning document, API/service specification, event/validation specification, migration/test plan or historical traceability matrix appears to allocate authority evaluation, delegation, decision integration or project-wide reconstruction to C5-IMPL-03, that broad allocation is not applicable to this increment.

For C5-IMPL-03, the precedence is:
1. AD-14 and the complete approved Definition v0.2;
2. this increment-specific test allocation;
3. supporting C.5 planning and specification documents, read only within the increment boundary.

This document does not rewrite the overall C.5 design acceptance matrix or remove later-increment requirements from the programme.

## 8. Definition v0.2 cross-check and acceptance-criterion traceability

The complete approved Definition v0.2 is filed at `docs/implementation/C5-IMPL-03-IMPLEMENTATION-DEFINITION-v0.2.md`. The allocation above was checked against its §§3, 5–15, particularly §§14–15. The following acceptance-criterion mapping is the implementation test allocation; it does not claim test execution or acceptance:

| Definition v0.2 criterion | C5-IMPL-03 test responsibility |
|---|---|
| C503-AC01 | Stable project-scoped grant identity creation and retrieval; explicitly no authority verification implied. |
| C503-AC02 | Immutable material grant revisions; prior revision remains retrievable. |
| C503-AC03–05 | Distinct named-individual, role-based and combined holder-basis structures; conjunctive combined references; separate alternative bases. |
| C503-AC06–08 | Typed scope dimensions, mandatory exact schema-version references, schema immutability and unresolved handling for missing/unsupported schemas. |
| C503-AC09 | Exact source instrument/version/location or explicitly external provenance; no false registered-document assertion. |
| C503-AC10 | Source precision, timezone, boundary semantics and unresolved ambiguous validity. |
| C503-AC11 | Append-only attributable lifecycle events and per-grant historical reconstruction. |
| C503-AC12 | Linear, acyclic revision lineage; predecessor/successor cardinality and invalid relationship rejection. |
| C503-AC13 | Explicit source-supported split/merge supersession, provenance, acyclicity, duplicate rejection, concurrency and no implied inheritance. |
| C503-AC14–15 | Both historical views and four reconstruction-quality states with deterministic primary-state precedence and preserved secondary conditions. |
| C503-AC16 | Project/identity/role integrity at application and appropriate database boundaries. |
| C503-AC17 | Existing identity, membership, role and evidence regression coverage; no mutation of existing decisions/snapshots. |
| C503-AC18 | Negative scope-boundary tests proving excluded capabilities are not introduced. |

The test implementation must identify exact test IDs, expected results, fixtures, environment, commit and CI evidence as required by Definition v0.2 §15.4. This mapping does not replace the detailed test cases or their execution evidence.

## 9. Governance

This document is a precondition-closure artefact. It does not authorise coding, migration work, implementation branch creation, technical acceptance, merge or wider HIS-01/HIS-02 acceptance.

## 10. WP03 harmonisation acceptance/test allocation

The following planned cases derive from Project Owner-approved WP03-§5-DEC-01 Option A, TECH-01 and the accepted PIG-WP03-01 harmonisation package. They are new harmonisation traceability identifiers, not reconstructions of missing WP03-T18–T40. All are PLANNED and NOT EXECUTED.

| Test ID | Required assertion | Expected evidence / negative condition |
|---|---|---|
| WP03-HARM-01 | Operative typed scope requires exact immutable schema pin. | Typed revision without pin rejected; exact version identity retrievable. |
| WP03-HARM-02 | Unresolved-only revision may be unpinned; mixed revision requires pin for typed records. | Unresolved-only remains unresolved; mixed typed scope without pin rejected. |
| WP03-HARM-03 | Null pin, empty typed collection and empty source JSON do not mean unrestricted. | No positive unrestricted-scope outcome. |
| WP03-HARM-04 | Unresolved assertion is distinct from operative typed scope. | Cannot establish/extend authority, satisfy typed dimension, produce positive match or evidence unrestricted scope. |
| WP03-HARM-05 | Original unresolved assertion and provenance remain immutable after resolution. | New typed scope/resolution separately attributable; original assertion remains retrievable. |
| WP03-HARM-06 | Source mapping supports source-justified one-to-many and many-to-one edges. | Each row is one edge; supported cardinality is preserved. Duplicate-edge rejection is allocated separately to HARM-11. |
| WP03-HARM-07 | Mapping project and revision consistency enforced. | Cross-project, wrong-parent and wrong-revision relationships rejected. |
| WP03-HARM-08 | JSON Pointer follows RFC 6901 field-relative semantics and rejects structurally invalid references. | Test empty root, missing pointer, malformed pointer syntax, invalid escapes (for example ~2), valid ~0/~1 decoding, nested objects, valid array indexes, invalid/out-of-range indexes, non-canonical leading-zero indexes and '-' for an existing array value. Structural errors must be rejected, not reclassified as unresolved source meaning or resolved as root. |
| WP03-HARM-09 | Pointer resolves against exact immutable grant revision and named source field. | Missing pointer is not root; source JSON unchanged; resolution reproducible. |
| WP03-HARM-10 | Material source/typed discrepancy blocks positive scope interpretation. | No automatic backfill, overwrite, silent reconciliation or permissive-source selection. |
| WP03-HARM-11 | Duplicate mapping edges prevented by explicit uniqueness integrity. | Repeated (grant_revision_id, source_field_name, source_json_pointer, target_scope_id) edge rejected at persistence boundary. |
| WP03-HARM-12 | TECH-01 T31-A–T31-G immutability checks retained. | Direct PostgreSQL verification of schema definition/semantics identity and revision pin immutability. |

These cases do not recreate missing original WP03 acceptance criteria or test IDs. WP03-AC13–AC18 and WP03-T18–T40 remain UNRECOVERED. C503-AC01–AC18 are not substitutes. Test code and execution remain prohibited until separate WP03 implementation authorisation.
