# C5-IMPL-03.1 — Implementation Setup and Work-Package Register v0.1

**Repository:** `Seek-Techs/aec-workflow-engine`  
**Workstream:** HIS-01.C.5  
**Work package:** C5-IMPL-03 — Authority Grant Identity, Scope and Lifecycle  
**Milestone:** C5-IMPL-03.1 — Implementation Setup  
**Status:** COMPLETE — controlled implementation branch established and work-package decomposition filed; implementation code not yet started  
**Authorisation:** EFFECTIVE under Project Owner decision AD-20  
**Approved implementation baseline:** `8230d410dd481a702db241fc84fc663571f856a3`  
**Definition:** `docs/implementation/C5-IMPL-03-IMPLEMENTATION-DEFINITION-v0.2.md`  
**Test allocation:** `docs/validation/C5-IMPL-03-INCREMENT-TEST-ALLOCATION-v0.1.md`

## 1. Purpose and authority

This record establishes the controlled implementation starting point and decomposes the authorised C5-IMPL-03 scope into reviewable work packages.

The controlling implementation definition is v0.2, approved under AD-14. AD-20 makes Implementation Authorisation effective. This setup record does not amend either decision, freeze a production schema, technically accept implementation, or authorise work assigned to later C5 increments.

## 2. Baseline and branch

The implementation branch was created from the exact Project Owner-approved baseline. Setup record commit: `9bf12e29d392fe63b89cf1d0437036caa83f59ac` (subsequently updated to record milestone completion):

- Branch: `implementation/c5-impl-03`
- Starting commit: `8230d410dd481a702db241fc84fc663571f856a3`
- Baseline migration: `0014_c5_impl_02r_membership_role_remediation.py`
- Migration blob SHA: `e1715fc99643383bde9c65ced7fa253277048c6a`
- Baseline CI run: `48067517923`
- Baseline CI conclusion: `success`

The baseline CI run was completed on the exact starting commit. It exercised Django checks, migration consistency, PostgreSQL migrations, database health and pytest. CI migration execution is evidence for the isolated CI database only; it is not a statement about any production or shared database.

The implementation branch is intentionally based on the approved SHA, not on an unmerged governance branch. If `main` advances, this branch is not silently rebased or changed. Any proposed integration with later `main` changes must use normal review and preserve the approved starting-point provenance.

## 3. Controlling implementation boundary

C5-IMPL-03 is limited to grant representation and per-grant historical reconstruction:

- `ApprovalAuthority`
- `ApprovalAuthorityRevision`
- `ApprovalAuthorityScope`
- `ScopeSchemaVersion`
- `AuthorityGrantEvent`
- Holder-basis representation
- Source provenance
- Grant validity representation
- Grant revision lineage
- Explicit grant-level supersession relationships
- Per-grant reconstruction and reconstruction-quality states
- C5-MIG-04
- Focused tests and existing regression verification

C5-IMPL-03 records grant facts. It does not decide whether a grant authorises a particular person to make a particular decision.

### Explicit exclusions

The following are not part of this work package:

- Delegation or sub-delegation (C5-IMPL-04).
- Authority verification, holder matching, role-occupancy evaluation, grant evaluation or conflict winner selection (C5-IMPL-05).
- `AuthorityExercise` and decision integration (C5-IMPL-06).
- Project-wide reconstruction and export verification (C5-IMPL-07).
- Consolidated verification package (C5-IMPL-08).
- Multi-party, sequential, concurrent or joint-signature approval.

No change to `ReviewDecision`, decision-basis snapshots or decision-exercise workflows is included.

## 4. Work-package decomposition

The following sequence is the controlled delivery decomposition. It does not prescribe final class fields or prematurely freeze production schema details.

| WP | Work package | Principal outputs | Required verification |
|---|---|---|---|
| C503-WP01 | Scope-schema foundation | Immutable `ScopeSchemaVersion` identity, versioned definition, supported dimensions/value types/operators, canonical digest and provenance | Exact schema pinning; immutability; new version for semantic change; missing/unsupported schema remains unresolved |
| C503-WP02 | Stable grant identity and immutable revision | `ApprovalAuthority`, `ApprovalAuthorityRevision`, project scope, holder-basis structures, issuer assertion, source provenance and validity terms | Stable identity; immutable content; named/role/combined basis structure; conjunctive combined basis; alternatives remain separate; source and validity preservation |
| C503-WP03 | Typed grant scope | `ApprovalAuthorityScope` dimensions tied unambiguously to the exact schema version | Typed values and operators; mandatory schema reference; explicit unrestricted scope; no implicit latest-schema lookup |
| C503-WP04 | Grant lifecycle history | Append-only `AuthorityGrantEvent` with actor, source, reason, occurrence, recording and effective times | Event attribution and temporal semantics; invalid transitions rejected where determinable; no mutable status as sole history |
| C503-WP05 | Grant revision lineage | Explicit predecessor/successor revision relationships and correction provenance | Linear, acyclic lineage; at most one predecessor and successor; reject self-reference, cycles, cross-project links and unsupported corrections |
| C503-WP06 | Grant-level supersession | Separately identifiable source-supported predecessor/successor grant relationships | One-to-many and many-to-one where source-supported; acyclic graph; duplicate and cross-project relationships rejected; concurrency protected; no implicit inheritance |
| C503-WP07 | Per-grant historical reconstruction | As Known Then and As Now Understood projections; four reconstruction-quality states and explanatory conditions | Inclusive time boundaries; UTC comparison for offset-aware instants; preserve source precision/timezone; deterministic event ordering; secondary conditions retained |
| C503-WP08 | C5-MIG-04 | Additive database migration for the complete approved grant, scope and lifecycle representation | Fresh PostgreSQL migration; upgrade from accepted baseline; populated-database upgrade; database integrity; preservation of existing decisions/snapshots; rollback/forward-recovery plan |
| C503-WP09 | Acceptance and regression evidence | C503-AC01–18 test evidence; allocated C5-AT coverage; existing identity/membership/role/evidence regression results | Exact fixtures, expected results fixed before execution, environment, source commit, CI run, test output and disposition |

Dependencies: WP01 precedes WP03. WP02 establishes grant/revision identities used by WP03–WP07. WP04, WP05 and WP06 remain distinct historical facts and relationship types. WP07 consumes the completed grant, revision, scope, provenance, validity and event records. WP08 is planned against the final reviewed model and must not be combined with C5-MIG-05 or C5-MIG-06. WP09 runs incrementally and again against the integrated candidate.

## 5. Mandatory design and implementation controls

1. **Grant existence is not authority verification.** No positive authority outcome may be inferred from the existence of an `ApprovalAuthority` record or a COMPLETE reconstruction.
2. **Holder basis is representation only.** Named individual, role and combined basis must remain distinguishable. A combined basis is conjunctive and refers to the same individual. Alternative bases are separate.
3. **Role references are historical.** Use evidenced `RoleOccupancy` references, not current profile labels, usernames or free-text titles.
4. **Scope schema is immutable and pinned.** Every scope-bearing revision and dimension must resolve to its exact `ScopeSchemaVersion`. No `latest` lookup. Missing or unsupported schema means UNRESOLVED.
5. **Revision lineage and grant supersession are separate.** Revision lineage is linear. Grant supersession may be split/merge only where the source supports it. Neither relationship silently transfers grant terms.
6. **Provenance is not authenticity.** Record issuer assertions, source instrument/version/location, recorder and actor attribution. Do not claim the issuer was authorised or the source authentic merely because it was recorded.
7. **Validity and lifecycle are separate.** Preserve original precision, timezone, wording and boundary interpretation. Ambiguity remains unresolved. Suspension or revocation is represented by lifecycle events.
8. **Historical time is explicit.** Preserve `occurred_at`, server-assigned `recorded_at`, effective time/interval, source precision, timezone and time quality. Unknown values remain unknown.
9. **Reconstruction states are not authority outcomes.** Primary precedence: CONTRADICTORY, UNRESOLVED, INCOMPLETE, COMPLETE; retain all secondary conditions.
10. **Project integrity is enforced.** Assess critical project/identity/relationship boundaries for PostgreSQL-level enforcement. Model validation alone is not assumed sufficient.
11. **No fabricated backfill.** Do not invent historic grants, issuers, source instruments, lifecycle events, validity dates or verified statuses.
12. **Historical records are protected.** Corrections preserve prior assertions; lifecycle events and supersession relationships are append-only; deletion behaviour protects facts required for reconstruction.
13. **Existing decisions remain unchanged.** Regression tests must show that existing ReviewDecision and decision-basis snapshots are not modified by this increment.
14. **Fixtures are labelled.** Synthetic grant, source, identity and time fixtures must be labelled ILLUSTRATIVE and must not imply a real project appointment or authority grant.

## 6. Test allocation and acceptance evidence

The controlling test allocation is `C5-IMPL-03-INCREMENT-TEST-ALLOCATION-v0.1.md`. The implementation must address C503-AC01–18 in Definition v0.2 and the allocated C5-AT tests.

In particular:

- C5-AT-01–05: holder-basis representation and preservation only.
- C5-AT-06–07: deferred to C5-IMPL-05.
- C5-AT-08–09: validity precision and ambiguity preservation.
- C5-AT-10–11: separate grant identities and contradictory/supersession facts without winner selection.
- C5-AT-12–13: deferred to C5-IMPL-04.
- C5-AT-14–20: deferred to later increments as allocated.
- C5-AT-21–28: retained identity-binding regression coverage.

Every test record must include the exact criterion, test identifier, expected result fixed before execution, fixture/source and ILLUSTRATIVE status, relevant record identities, time values, test environment/database, observed result, pass/fail disposition, source commit, CI run and relevant output. A passing aggregate suite does not automatically pass every acceptance criterion.

## 7. C5-MIG-04 migration safeguards

C5-MIG-04 is limited to ApprovalAuthority, typed scope and lifecycle. It must be additive and reviewable.

Required evidence:

- Fresh PostgreSQL database migration.
- Upgrade from the accepted baseline schema.
- Representative populated-database upgrade.
- Project-scope and foreign-key integrity tests.
- Database-level enforcement for critical cross-project and immutable-history boundaries, or a documented limitation with compensating control.
- Preservation of existing ReviewDecision and decision-basis snapshot records.
- No fabricated defaults or historical backfill.
- Protective deletion behaviour.
- Documented rollback and forward-recovery behaviour.

Do not combine C5-MIG-04 with C5-MIG-05 or C5-MIG-06. No production/shared database execution is implied by CI migration tests.

## 8. Delivery and review gates

Each work package is delivered through a focused implementation change with:

1. Traceability to Definition v0.2 and the allocated test IDs.
2. A reviewable diff and migration impact statement.
3. Tests whose expected outcomes are established before execution.
4. Successful required CI on the exact PR head.
5. Normal independent technical review and repository approval.
6. Separate technical acceptance and Project Owner acceptance where required.
7. Separate merge authorisation.
8. Post-merge verification on the exact merge commit.

No self-approval. AD-19 is limited to PR #21 and provides no exception for implementation PRs. AD-20 authorises the work package but does not accept code, waive review or authorise merge.

## 9. Governance record and current repository qualification

AD-20 was explicitly accepted by the Project Owner on 8 December 2026. PR #22 records that decision. At the time this setup record was prepared, PR #22 was open and unmerged and its own description requires normal independent review and CI. The Project Owner decision is effective; PR #22's repository integration remains a separate pending governance action. No claim is made that PR #22 has merged.

The implementation branch was created from the exact approved baseline SHA. It contains no application code, model changes, migrations or implementation tests at this setup stage.

## 10. Continuing project status

- C5-IMPL-03 Implementation Authorisation: EFFECTIVE.
- C5-IMPL-03.1 Implementation Setup: COMPLETE; controlled branch established and work-package decomposition filed.
- C5-IMPL-03 technical acceptance: NOT YET ASSESSED.
- C5-IMPL-03 implementation completion: NOT YET EVIDENCED.
- WP-02: FROZEN.
- HIS-01: NOT PASSED.
- HIS-02: NOT PASSED.
- P5-T01: BLOCKED.
- MVP readiness: UNESTABLISHED.

**Next controlled activity:** begin the first technical design/implementation increment under C503-WP01 and C503-WP02, after confirming the repository branch head and establishing focused test cases. No authority-evaluation or later-increment capability may be introduced.
