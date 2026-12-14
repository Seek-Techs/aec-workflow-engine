# HIS-01.C.5 — Migration and Test Plan v0.1

**Status:** Supporting specification derived from the owner-approved C.5 Implementation Plan v0.1  
**Scope:** Additive migration sequence, migration safety, automated test execution and evidence required for C.5 verification.  
**Non-authorisation:** This plan does not authorise implementation or claim that migrations/tests have run.

## 1. Migration principles

- Implement additive, reviewable Django migrations.
- Preserve existing ReviewDecision, DecisionBasisSnapshot and DecisionBasisItem records.
- Do not infer historical identities, memberships, role occupancy, grants, delegations or effective dates.
- New account bindings default to Pending.
- No synthetic Verified backfill.
- Use PostgreSQL in CI; SQLite-only evidence is insufficient.
- Test fresh database creation and upgrade from the latest accepted main schema.
- Assess database-level integrity enforcement for project consistency and immutable history.
- Rollback must not delete historical records; define forward-recovery where reversal would destroy evidence.

## 2. Migration sequence

| ID | Scope | Required safeguard |
|---|---|---|
| C5-MIG-01 | IndividualIdentity and IndividualAccountBinding foundation | No automatic user-to-person mapping; immutable provider/account subject; project-safe references. |
| C5-MIG-02 | Binding status history and policy/verification references | New bindings Pending; no synthetic Verified records; append-only transitions. |
| C5-MIG-03 | ProjectMembership and role occupancy history | No inferred historic membership or role appointments; unknown periods remain unknown. |
| C5-MIG-04 | ApprovalAuthority, ApprovalAuthorityRevision, ApprovalAuthorityScope, ScopeSchemaVersion, UnresolvedScopeAssertion, UnresolvedScopeAssertionResolution, ApprovalAuthorityScopeSourceMapping and attributable lifecycle records | Preserve immutable grant content/revisions and unresolved source assertions; separately attribute resolution without rewriting the original assertion; preserve exact project/grant-revision integrity, schema pinning, source provenance, source-mapping cardinality and edge uniqueness, and correction/resolution/history traceability. |
| C5-MIG-05 | Delegation and child dispositions | Validate project consistency, cycles, scope/validity containment and source-defined parent effects. |
| C5-MIG-06 | AuthorityExercise and decision snapshot integration | Preserve legacy decisions; atomic decision/exercise/snapshot creation. |
| C5-MIG-07 | Reconstruction/export integration | Version package schema; preserve earlier export compatibility or document explicit version boundary. |

Each migration stage must have its own code review and migration test evidence. Do not combine all authority entities and decision workflow changes in one migration.

## 3. Required migration tests

For each stage: migration graph consistency; fresh PostgreSQL database migration; upgrade from the previous accepted schema; representative populated-database upgrade; foreign-key and project-scope integrity; no fabricated default actor, date, identity, membership or authority; preservation of existing decision and snapshot rows; and forward-recovery/rollback behaviour as documented.

Test database-level constraints for cross-project references and immutable historical rows where the design relies on them. If a constraint is not enforceable at database level, record the limitation and compensating control; do not imply model-level validation is tamper-proof.

## 4. Test environments and fixtures

Use an isolated test database and storage. Synthetic identities, account subjects, project memberships, role appointments, grants, delegations and approval rules must be marked ILLUSTRATIVE. No fixture may imply a real project authority appointment. Fixtures must include reliable and unreliable time cases, date-only validity, offset-aware timestamps, late-recorded events, conflicting grants, parent/child delegation and account reassignment. Keep the HIS-01 drainage timeline synthetic and distinct from C.5 authority fixtures.

## 5. C5-AT test suite

The authoritative setup and expected result for each C5-AT test remains in Design Acceptance Matrix v0.2 and Design Resolution Register v0.3. The implementation must not weaken those expectations.

| Test IDs | Required evidence group |
|---|---|
| C5-AT-01–05 | Named/role/combined holder basis, historical role evidence and separate alternative grants. |
| C5-AT-06–07 | Membership prerequisite unknown versus explicit required membership failure. |
| C5-AT-08–09 | Date-only validity precision and ambiguous end-date boundary. |
| C5-AT-10–11 | Compatible overlapping grants and contradictory grants without precedence. |
| C5-AT-12–13 | Source-defined parent effect and unresolved child authority where no rule exists. |
| C5-AT-14–15 | Two-approver requirement not satisfied by single-step MVP; absent cardinality remains unknown. |
| C5-AT-16–18 | Two historical views, account reassignment and immutable prior decision snapshot. |
| C5-AT-19–20 | Permission/authority separation in both directions. |
| C5-AT-21–28 | AD-4 binding states, evidence/verifier requirements, status history, two views and reassignment. |
| AD3-SCOPE-01 | Single-step MVP exposed; no multi-party workflow capability; unsupported project rule is not marked satisfied. |

Every test must assert both the positive/negative outcome and the preserved reason/source/history needed to explain it.

## 6. Atomicity and concurrency tests

At minimum: failure during AuthorityExercise creation leaves no ReviewDecision or snapshot; failure during snapshot/basis creation rolls back exercise and decision; decision cannot commit with missing required authority context; concurrent grant suspension/revocation versus decision recording produces a consistent, explainable result; concurrent binding dispute/revocation versus decision recording produces a consistent, explainable result; same-time events have deterministic domain ordering without relying on insertion order; retries do not create duplicate exercises or snapshots where idempotency is required.

The implementation review must identify exact rows/records to lock and transaction isolation assumptions. Passing tests are required before any race-safety claim.

## 7. Snapshot and reconstruction regression tests

- Snapshot contains the exact authority context used at decision time.
- Snapshot digest includes authority payload.
- Later binding, membership, role, grant, scope, lifecycle or delegation changes do not alter the earlier snapshot.
- Reconstruction uses frozen snapshot content rather than current authority tables.
- Offline verifier validates package/snapshot digests and renders authority context.
- Legacy decisions remain not_implemented/unknown and are not silently upgraded.
- Package schema is versioned and backward compatibility is explicitly tested.
- Export contains source identities/revisions, timestamps, outcomes, unknowns and exclusions.

## 8. CI evidence required

A C.5 candidate build is not verified until CI evidence identifies exact source commit SHA; exact CI run ID and workflow; PostgreSQL version and migration result; Django system-check result; migration consistency result; full test count and pass/fail summary; HTTP/database health smoke-test result; skipped tests and reasons; build identifier and test report artefact.

A PR merge commit is distinct from the tested PR-head commit. Record both. Do not claim the merge commit itself was tested unless a CI run verifies that exact commit.

## 9. Exit evidence

C.5 implementation verification package must include implemented model/service/API inventory; migration inventory and upgrade evidence; C5-AT-01–28 and AD3-SCOPE-01 results; integration and concurrency test results; snapshot/export examples; offline verification output; source/commit/CI provenance; known limitations and unresolved project-specific dependencies; independent review record; and explicit owner acceptance decision.

Passing automated tests does not itself constitute HIS-01, HIS-02, P5-T01, acceptance criteria or MVP readiness.

## 10. Governance

WP-02 remains frozen. HIS-01/HIS-02 remain NOT PASSED. P5-T01 remains BLOCKED. Acceptance criteria remain unchanged and MVP readiness remains unestablished. This document does not authorise implementation.


## 11. Project Owner clarification to C5-MIG-04 inventory — 14 December 2026

The Project Owner approved preservation of the C5-MIG-04 scope and expressly required the migration inventory to identify `UnresolvedScopeAssertion`, `UnresolvedScopeAssertionResolution` and `ApprovalAuthorityScopeSourceMapping`. Their associated controls must be visible in the implementation inventory and migration evidence:

- **Integrity:** project and exact grant-revision consistency; applicable exact immutable scope-schema pinning; source-mapping edge uniqueness on the approved key; valid mapping cardinality only where source meaning supports it; structural source-pointer validation.
- **Traceability:** original source wording and source instrument/version/location; source field and field-relative JSON Pointer; provenance and actor attribution; exact typed-scope target; separately attributable resolution.
- **History:** immutable retention of the original unresolved assertion; append-only or otherwise immutable resolution/disposition history; no silent reassignment, overwrite or erasure of source-mapping edges; correction and supersession history remains retrievable.

This is a documentation/inventory clarification only. It does not authorise migration creation or execution. The detailed accepted semantics remain in C5-IMPL-03 Definition v0.2 §22 and the controlling design specifications.
