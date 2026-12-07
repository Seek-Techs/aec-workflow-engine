# AD-14 — Approval of C5-IMPL-03 Implementation Definition v0.2

**Decision ID:** AD-14  
**Title:** Approval of C5-IMPL-03 Implementation Definition v0.2  
**Status:** Approved  
**Decision date:** 7 December 2026  
**Repository:** `Seek-Techs/aec-workflow-engine`

## Decision

The Project Owner approved C5-IMPL-03 Implementation Definition v0.2 as the implementation baseline for **Authority Grant Identity, Scope and Lifecycle**, within the approved **C5-MIG-04** boundary.

The Project Owner confirmed that the six technical-review findings TR-03-01 through TR-03-06 had been incorporated.

## Accepted definition controls

1. **Grant revision lineage:** revisions of one stable `ApprovalAuthority` form a linear, acyclic chain. Each revision has at most one direct predecessor and one direct successor. A materially distinct grant has a new stable grant identity.
2. **Grant-level supersession:** explicit source-supported predecessor/successor relationships may represent one-to-many splits or many-to-one consolidations. The graph is acyclic, provenance is preserved, and no holder, scope, validity, permission or lifecycle property is implicitly inherited.
3. **Scope-schema versioning:** every scope-bearing grant revision is pinned to an immutable `ScopeSchemaVersion`. Historical interpretation must not use a later or implicit “latest” schema. Missing or unsupported schema interpretation remains unresolved.
4. **Reconstruction quality:** per-grant reconstruction uses the distinct states `COMPLETE`, `INCOMPLETE`, `UNRESOLVED` and `CONTRADICTORY`. These describe reconstruction quality and do not replace authority-assessment outcomes.
5. **Test boundary:** C5-IMPL-03 tests grant representation and preservation. It does not implement holder matching, role occupancy evaluation, candidate-grant evaluation, scope-to-decision authority assessment or conflict winner selection; those belong to later authority-verification work.
6. **Historical semantics:** As Known Then and As Now Understood retain the established occurrence-time, record-time and effective-validity distinctions.
7. **Provenance:** recording an issuer assertion and source reference does not prove issuer authority or source authenticity. Positive authority verification remains outside C5-IMPL-03.

## Approved implementation scope

- `ApprovalAuthority`
- `ApprovalAuthorityRevision`
- `ApprovalAuthorityScope`
- `ScopeSchemaVersion`
- `AuthorityGrantEvent`
- Grant revision lineage
- Grant-level supersession
- Grant provenance
- Grant validity
- Per-grant reconstruction
- C5-MIG-04

## Explicit exclusions

- Delegation and sub-delegation
- Authority Verification
- `AuthorityExercise`
- Decision Integration
- Project-wide Reconstruction
- Export Verification
- Multi-party Approval

## Decision effect and limits

The definition is accepted as complete and sufficiently deterministic to proceed to a separate implementation-authorisation assessment.

AD-14 did **not** itself authorise coding, migrations, technical acceptance, merge or wider HIS-01 work. Implementation authorisation was subsequently addressed by AD-15, subject to preconditions.

This repository record records the decision and its accepted controls. It is not a verbatim copy of the full Definition v0.2. The complete approved Definition v0.2 must be filed separately without reconstruction or substitution before IA-03-01 can be closed.

## Governance status

- WP-02: frozen for the current validation scope.
- HIS-01: NOT PASSED.
- HIS-02: NOT PASSED.
- P5-T01: BLOCKED.
- MVP readiness: UNESTABLISHED.
