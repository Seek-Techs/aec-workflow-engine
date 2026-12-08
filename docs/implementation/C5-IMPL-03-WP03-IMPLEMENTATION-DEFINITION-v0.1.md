# C5-IMPL-03 — WP03 Typed Grant Scope Implementation Definition v0.1

**Workstream:** HIS-01.C.5 / C5-IMPL-03  
**Proposed increment:** C503-WP03 — Typed Grant Scope  
**Status:** DRAFT FOR TECHNICAL REVIEW AND PROJECT OWNER AUTHORISATION  
**Implementation authorisation:** NOT GRANTED  
**Coding/migration authorisation:** NOT GRANTED  
**Controlling definition:** C5-IMPL-03 Implementation Definition v0.2, especially §§4.3, 4.4, 7, 12–15  
**Integrated dependency baseline:** `ef103e20ef0c7edf53122494e095e62aafd9d1c8`

## 1. Purpose

WP03 implements the typed scope-dimension records associated with an immutable `ApprovalAuthorityRevision` and bound to the exact immutable `ScopeSchemaVersion` already implemented in WP01.

The objective is to preserve grant scope as structured, typed and version-pinned facts rather than relying solely on unstructured source paragraphs.

WP03 is a representation and persistence increment. It does not decide whether a grant covers a particular project activity, person, decision, work package or asset.

## 2. Preconditions and dependencies

WP03 depends on the accepted and integrated WP01/WP02 foundation:
- `ScopeSchemaVersion` provides immutable, project-scoped schema versions, typed dimension definitions, value types, operators, comparison semantics and canonical digest.
- `ApprovalAuthorityRevision` provides immutable grant revision identity, project scope, source provenance, holder basis and an optional exact schema-version pin.
- `ApprovalAuthority` provides stable grant identity.

The current integrated baseline is:
`ef103e20ef0c7edf53122494e095e62aafd9d1c8`.

WP03 must be implemented on a separately created branch from a refreshed and verified `main` baseline after explicit authorisation. It must not assume the historical implementation branch remains current.

## 3. Included scope

WP03 may implement:

1. `ApprovalAuthorityScope` — one typed scope dimension belonging to one exact `ApprovalAuthorityRevision`.
2. Mandatory exact `ScopeSchemaVersion` reference for every scope-bearing revision and scope record, with a single unambiguous source of schema identity.
3. Typed dimension identity and value representation.
4. Explicit comparison operator/semantics reference as defined by the pinned schema version.
5. Stable subject/reference identity where the source scope names a project matter, work package, area, asset or other identifiable subject.
6. Exact source wording and source-location provenance for each scope dimension where supplied.
7. Explicit representation of unknown, unsupported or uninterpretable scope facts.
8. Explicit unrestricted-scope representation only where the source instrument expressly establishes unrestricted scope.
9. Project, revision, schema and identity integrity constraints.
10. Immutable scope-record behaviour and protective deletion.
11. Focused tests and regression coverage for the WP03 acceptance criteria.
12. An additive, reviewable schema migration for the WP03 scope records, subject to the overall C5-MIG-04 boundary and later WP08 migration consolidation/verification.

Exact model field design remains subject to technical review. The implementation must preserve the approved semantics and must not introduce unapproved inference.

## 4. Scope data contract

Each typed scope record must preserve, as applicable:

- Stable scope-record identity.
- Project identity.
- Exact parent `ApprovalAuthorityRevision`.
- Exact `ScopeSchemaVersion` identity and version.
- Stable dimension code/identity defined by the pinned schema.
- Declared value type.
- Typed value or explicitly represented unknown/unsupported value state.
- Permitted operator or comparison-semantics identifier from the pinned schema.
- Stable subject/reference identifier where available.
- Original source wording.
- Exact source instrument/version/location reference or explicitly external provenance.
- Creator account and available identity-binding attribution context.
- Occurrence/record times where the source and record model require them.
- Explicit unrestricted-scope declaration only where supported by the source.

A scope record must not store a free-form dimension label as a substitute for the schema-defined dimension identity.

## 5. Mandatory semantic rules

### 5.1 Exact schema pinning

- Every scope-bearing revision must resolve to one exact immutable `ScopeSchemaVersion`.
- Every scope dimension must resolve to that same exact version.
- No implicit `latest` schema lookup.
- A newer schema must not silently reinterpret an earlier revision.
- Missing, unsupported, cross-project or otherwise invalid schema reference must not produce a positive scope interpretation.

### 5.2 Typed values and operators

- The value type must be supported by the exact pinned schema.
- The operator must be permitted for the exact dimension and schema version.
- The stored value must conform to the declared type.
- Type coercion must not silently alter source meaning.
- Unsupported value types, operators or comparison semantics must be preserved as unresolved/unsupported, not guessed.
- If schema definition includes enumerated values, the stored value must be validated against that version's allowed values.

### 5.3 Explicit unrestricted scope

- Absence of scope rows does not mean unrestricted scope.
- Empty scope collections do not mean unrestricted scope.
- Unrestricted scope is represented explicitly only where the source instrument says so and the pinned schema supports that representation.
- If the source does not establish whether scope is restricted or unrestricted, retain an unknown/unresolved state.

### 5.4 Source traceability

- Each scope dimension must preserve source wording and exact source location where supplied.
- Source references must resolve to the same project and exact source version where registered.
- External source provenance must not be represented as a verified registered document.
- Structured values do not replace the original source evidence.

### 5.5 Immutability and correction

- Scope records are immutable after creation.
- A correction creates a new immutable grant revision and its associated scope records, or uses another explicitly authorised correction model consistent with Definition v0.2.
- Earlier scope records remain retrievable.
- Scope records cannot be silently moved to another grant revision or schema version.
- Destructive delete/update paths must be prevented at application and appropriate database boundaries.

### 5.6 Project and relationship integrity

- Scope record, parent revision, grant, schema version and source references must be project-consistent.
- Cross-project foreign-key combinations must be rejected.
- A scope record must not reference a schema version that is not the exact version pinned by its parent revision.
- Database-level enforcement is required for critical project/version boundaries where PostgreSQL can enforce them; limitations must be explicit and supported by compensating controls.

## 6. Explicit exclusions

WP03 shall not implement or claim:

- Decision-specific scope evaluation.
- Comparing a real decision context with grant scope.
- Authority verification or positive authority outcomes.
- Holder-to-individual matching or role-occupancy evaluation.
- Validity or lifecycle evaluation.
- Grant lifecycle events (WP04).
- Grant revision lineage completion (WP05).
- Grant-level supersession (WP06).
- Per-grant historical reconstruction (WP07).
- Delegation/sub-delegation (C5-IMPL-04).
- `AuthorityExercise` or decision integration (C5-IMPL-06).
- Project-wide historical reconstruction or export verification.
- Multi-party approval.

A scope record or successful schema validation must not be interpreted as proof that the grant authorises an action.

## 7. Acceptance criteria proposed for WP03

These criteria refine the approved Definition v0.2 criteria and remain subject to review. They do not replace C503-AC06–08.

| Proposed ID | Acceptance criterion |
|---|---|
| WP03-AC01 | A typed scope dimension can be created and retrieved against one exact immutable grant revision. |
| WP03-AC02 | Every scope-bearing revision and scope record resolves to the exact immutable ScopeSchemaVersion required by Definition v0.2. |
| WP03-AC03 | Dimension identity is defined by the pinned schema; arbitrary free-text dimensions cannot bypass schema validation. |
| WP03-AC04 | Typed values conform to the pinned schema's declared value types and supported value constraints. |
| WP03-AC05 | Operators/comparison semantics are explicitly identified and permitted by the pinned schema version. |
| WP03-AC06 | Missing, unsupported, mismatched or cross-project schema references are rejected or retained as explicitly unresolved without positive interpretation. |
| WP03-AC07 | Explicit unrestricted scope is represented only when expressly supported by the source and schema; absence of scope rows never means unrestricted. |
| WP03-AC08 | Original scope wording and exact source provenance remain linked to each structured scope assertion. |
| WP03-AC09 | Scope records are immutable; corrections preserve earlier revision and scope records. |
| WP03-AC10 | PostgreSQL integrity controls reject cross-project and parent-revision/schema-version mismatch cases. |
| WP03-AC11 | Existing WP01/WP02 creator attribution, schema immutability/digest and WP02 holder-basis integrity regressions remain passing. |
| WP03-AC12 | No authority evaluation, delegation, lifecycle, decision integration or other excluded capability is introduced. |

## 8. Proposed test allocation

The following test IDs are proposed for the WP03 increment:

- WP03-T01: create/retrieve a typed scope dimension with exact parent revision and schema version.
- WP03-T02: reject schema version mismatch between parent revision and scope row.
- WP03-T03: reject missing schema reference for a scope-bearing revision.
- WP03-T04: reject unsupported schema version without substitution.
- WP03-T05: reject unknown dimension code not defined by pinned schema.
- WP03-T06: reject value-type mismatch and unsupported value.
- WP03-T07: reject operator not permitted by pinned schema.
- WP03-T08: preserve comparison semantics version and exact schema digest reference.
- WP03-T09: distinguish absent scope, unknown scope and explicit unrestricted scope.
- WP03-T10: preserve source wording and exact source location.
- WP03-T11: reject cross-project revision/schema/source references at database boundary.
- WP03-T12: reject update/delete or reassignment of immutable scope records.
- WP03-T13: preserve earlier scope facts when a new grant revision is created.
- WP03-T14: direct PostgreSQL negative tests for critical integrity constraints.
- WP03-T15: fresh and upgrade migration tests in PostgreSQL.
- WP03-T16: existing WP01/WP02 and repository regression suite.
- WP03-T17: negative boundary tests proving no decision-specific authority evaluation or later capability is introduced.

Expected outcomes must be defined before execution. Each result must record fixture identities and ILLUSTRATIVE status, tested SHA, database environment, actual result, CI run and relevant output.

## 9. Migration approach and WP08 boundary

WP03 requires the database representation needed for typed scope. Any migration introduced with WP03 must be additive, project-safe, reversible or have a documented forward-recovery strategy, and preserve existing grant revisions and decision snapshots.

The overall C5-MIG-04 acceptance remains assigned to WP08 in the approved work-package decomposition. WP03's migration is an incremental schema change, not a claim that C5-MIG-04 is complete. WP08 must consolidate the complete grant/scope/lifecycle migration evidence, populated-database upgrade, preservation, integrity and recovery requirements.

No production/shared database migration or rollback rehearsal is implied by CI.

## 10. Review, verification and acceptance gates

Before implementation authorisation:
1. Technical review this WP03 definition against Definition v0.2, WP01/WP02 integrated models and the exact baseline.
2. Resolve review findings and freeze the WP03-specific test allocation.
3. Confirm migration ownership and WP08 C5-MIG-04 boundary.
4. Submit a separate Project Owner implementation-authorisation decision.

After authorisation:
1. Create a new implementation branch from a refreshed and verified `main`.
2. Implement only WP03.
3. Run focused PostgreSQL tests and full regression CI on the exact PR head.
4. Obtain normal independent technical review.
5. Submit a separate technical-acceptance assessment.
6. Obtain separate Project Owner acceptance and merge authorisation.
7. Merge only when authorised and verify post-merge CI on the exact merge commit.

No prior review waiver applies. AD-20's overall C5-IMPL-03 authorisation does not by itself replace the separate WP03 implementation gate directed by the Project Owner.

## 11. Requested Project Owner decision

The proposed decision is limited to authorising WP03 implementation after technical review and resolution of findings:

> I approve the WP03 Typed Grant Scope implementation definition v0.1 as the bounded implementation baseline and authorise C503-WP03 implementation from the refreshed, verified main baseline. The authorisation is limited to typed ApprovalAuthorityScope representation, exact ScopeSchemaVersion pinning, explicit unrestricted/unknown/unsupported scope representation, source traceability, immutability, project/schema integrity, its additive migration and allocated tests. It does not authorise WP04–WP09, C5-IMPL-03 completion, lifecycle evaluation, delegation, authority verification, AuthorityExercise, decision integration, project-wide reconstruction, export verification, multi-party approval, HIS-01/HIS-02 acceptance or MVP readiness.

This is a proposed decision text only. No implementation authorisation is granted by this document.
