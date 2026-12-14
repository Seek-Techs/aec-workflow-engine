# C503-WP03 — C5-MIG-04 Implementation Design and Data-Model Specification v0.1

**Product:** AEC Workflow Intelligence Engine  
**Workstream:** HIS-01.C.5 / C5-IMPL-03  
**Increment:** C503-WP03 — Typed Grant Scope and Unresolved Source Traceability  
**Status:** DRAFT FOR INDEPENDENT TECHNICAL REVIEW  
**Design baseline:** `main` at `e307f2bc123cbbce253ec36e687dde5efdf39b33`  
**Controlling definition:** C5-IMPL-03 Implementation Definition v0.2, including §§22.1–22.3  
**Owner authorisation:** Explicit Project Owner instruction, 14 December 2026; implementation activity authorised within C5-IMPL-03 v0.2 and C5-MIG-04 boundaries  
**Production code:** NOT INCLUDED  
**Migration execution:** NOT PERFORMED  
**Technical acceptance:** NOT GRANTED

---

## 1. Purpose and decision boundary

This document translates the accepted C5-IMPL-03 Definition v0.2 and harmonised WP03 semantics into a concrete logical and physical data-model design for C503-WP03.

The WP03 increment is the typed-scope and unresolved-source-traceability part of C5-MIG-04. It extends the existing WP01/WP02 grant foundation. It does not recreate that foundation and does not claim completion of the entire C5-MIG-04 work package.

The design must preserve the following distinction:

1. The four WP02 JSON fields are immutable source assertions.
2. `ApprovalAuthorityScope` is operative typed scope, represented under the exact immutable schema pinned to its parent grant revision.
3. `UnresolvedScopeAssertion` preserves source information that cannot currently be represented as operative typed scope.
4. `UnresolvedScopeAssertionResolution` records a later attributable disposition without changing the original assertion.
5. `ApprovalAuthorityScopeSourceMapping` records each explicit source-location-to-typed-scope edge.

This is a representation and persistence increment. It does not evaluate whether an authority grant covers a real activity, person, decision, work package or asset. A stored scope record is not an authority-verification result.

## 2. Source baseline and existing implementation

### 2.1 Controlling source set

The design is derived from:

- `docs/implementation/C5-IMPL-03-IMPLEMENTATION-DEFINITION-v0.2.md`, particularly §§3–4, 7–8, 12–15 and 22.1–22.3.
- `docs/implementation/C5-IMPL-03-WP03-IMPLEMENTATION-DEFINITION-v0.1.md`, used for the WP03-specific typed-scope increment boundary, qualified by Definition v0.2.
- `docs/implementation/HIS-01-C5-DATA-MODEL-SPECIFICATION-v0.1.md`, §14.
- `docs/implementation/HIS-01-C5-MIGRATION-AND-TEST-PLAN-v0.1.md`, especially §§1–5.
- `docs/validation/HIS-01-C5-TEST-TRACEABILITY-MATRIX-v0.1.md`, §7.
- `docs/decisions/WP03-DEC-01-UNRESOLVED-SCOPE-ASSERTIONS.md`.
- `docs/decisions/DEC-C5-IMPL-03-OWNER-ACCEPTANCE-2026-12-14.md`.
- Approved DEC-01 Option A and TECH-01 Existing Immutable Interpretation Record semantics.

Where this design proposes a physical field or enforcement mechanism not expressly fixed by those sources, it is labelled as a design choice for review. It does not silently change an accepted semantic rule.

### 2.2 Verified repository baseline

At the design baseline, the `history` Django application already contains the WP01/WP02 grant foundation:

| Existing record | Current implementation location | Existing migration |
|---|---|---|
| `ScopeSchemaVersion` | `backend/apps/history/grants.py` | `0015_c503_wp01_wp02_grant_foundation.py`; corrective controls in `0016_c503_wp01_wp02_corrective_integrity.py` |
| `ApprovalAuthority` | `backend/apps/history/grants.py` | `0015` |
| `ApprovalAuthorityRevision` | `backend/apps/history/grants.py` | `0015` |
| `ApprovalAuthorityHolderBasis` | `backend/apps/history/grants.py` | `0015`; corrective attribution/role controls in `0016` |

The existing `ApprovalAuthorityRevision` already preserves the four WP02 JSON fields:

- `permitted_action`
- `matter_conditions`
- `subject_conditions`
- `limits_conditions`

The existing revision also carries the optional exact `scope_schema_version` foreign key, source-document/external-source fields, source location and validity representation.

The existing `ScopeSchemaVersion` stores a stable schema identity, exact version identity, definition, separate `comparison_semantics_version`, and `canonical_sha256`. Existing PostgreSQL controls protect registered schema and grant-foundation rows from update/delete and validate the canonical definition digest.

**Implementation consequence:** C503-WP03 adds the missing scope/assertion/resolution/mapping records and their integrity controls. It must not create duplicate versions of the four existing foundation models or rewrite migrations 0015/0016.

### 2.3 Existing-code observations requiring care

1. Existing grant models use UUID `project_id` values and project-consistency checks; this design follows that pattern.
2. Existing source JSON is already part of immutable grant-revision content. WP03 must reference that exact revision rather than copying, rewriting or backfilling the four JSON fields.
3. The existing parent revision's schema pin is nullable. That remains necessary for an unresolved-only revision. The presence of typed scope, not the absence of unresolved rows, determines whether a pin is mandatory.
4. The current foundation has no `ApprovalAuthorityScope`, `UnresolvedScopeAssertion`, `UnresolvedScopeAssertionResolution` or `ApprovalAuthorityScopeSourceMapping` model in `grants.py`.
5. Existing WP01/WP02 immutability and attribution controls are regression dependencies, not permission to assume the new tables are automatically protected.

## 3. WP03 scope and exclusions

### 3.1 Included in this increment

| Record / capability | WP03 design treatment |
|---|---|
| `ApprovalAuthorityScope` | New immutable typed-scope dimension record. |
| `UnresolvedScopeAssertion` | New immutable record for valid source assertions whose meaning is not currently representable as operative typed scope. |
| `UnresolvedScopeAssertionResolution` | New append-only, attributable disposition record; original assertion remains unchanged. |
| `ApprovalAuthorityScopeSourceMapping` | New immutable mapping-edge record, with explicit source field and field-relative JSON Pointer. |
| Existing `ApprovalAuthorityRevision` | Reuse exact immutable parent revision and its existing schema pin and WP02 JSON fields. Add no replacement source fields. |
| Existing `ScopeSchemaVersion` | Reuse exact immutable version identity and semantics. No new schema registry or implicit latest lookup. |
| PostgreSQL integrity | Add project/revision/schema consistency, mapping uniqueness, immutable-row and source-pointer protections for the new records. |
| Verification | Execute WP03-HARM-01–12, TECH-01 T31-A–T31-G and the allocated WP03 acceptance/regression tests. |

### 3.2 Explicit exclusions

This WP03 increment does not implement:

- Grant lifecycle event records or lifecycle evaluation (WP04 boundary).
- Completion of grant revision-lineage behaviour or grant-level supersession (WP05/WP06 boundaries).
- Per-grant historical reconstruction service (WP07 boundary).
- Delegation or sub-delegation.
- Delegation child-grant validation.
- Authority-verification service or decision-specific scope comparison.
- Holder-to-individual or role-occupancy evaluation.
- `AuthorityExercise`, `ReviewDecision` modification or decision-basis snapshot integration.
- Project-wide historical reconstruction or export verification.
- Multi-party, sequential, concurrent or joint-signature approval.
- C5-MIG-05, C5-MIG-06 or unrelated MVP v3 Phase 4 work.

The overall C5-MIG-04 inventory remains broader than this WP03 increment. WP03's additive migration is not evidence that the complete C5-MIG-04 acceptance, populated-database consolidation or WP08 migration verification is complete.

## 4. Logical relationship model

```mermaid
erDiagram
    ApprovalAuthority ||--o{ ApprovalAuthorityRevision : has
    ScopeSchemaVersion ||--o{ ApprovalAuthorityRevision : pinned_by
    ApprovalAuthorityRevision ||--o{ ApprovalAuthorityScope : contains
    ScopeSchemaVersion ||--o{ ApprovalAuthorityScope : defines
    ApprovalAuthorityRevision ||--o{ UnresolvedScopeAssertion : preserves
    UnresolvedScopeAssertion ||--o{ UnresolvedScopeAssertionResolution : receives
    ApprovalAuthorityRevision ||--o{ ApprovalAuthorityScopeSourceMapping : maps_from
    ApprovalAuthorityScope ||--o{ ApprovalAuthorityScopeSourceMapping : maps_to

    ApprovalAuthority {
      uuid authority_id PK
      uuid project_id
      string grant_reference
    }
    ApprovalAuthorityRevision {
      uuid revision_id PK
      uuid authority_id FK
      uuid project_id
      uuid scope_schema_version_id FK
      json permitted_action
      json matter_conditions
      json subject_conditions
      json limits_conditions
    }
    ScopeSchemaVersion {
      uuid version_id PK
      uuid schema_id
      uuid project_id
      string schema_code
      string version_label
      json definition
      string comparison_semantics_version
      string canonical_sha256
    }
    ApprovalAuthorityScope {
      uuid scope_id PK
      uuid revision_id FK
      uuid project_id
      uuid schema_version_id FK
      string dimension_code
      json typed_value
      string comparison_operator
    }
    UnresolvedScopeAssertion {
      uuid assertion_id PK
      uuid revision_id FK
      uuid project_id
      string source_field_name
      string source_json_pointer
      text original_wording
      text reason
    }
    UnresolvedScopeAssertionResolution {
      uuid resolution_id PK
      uuid assertion_id FK
      uuid project_id
      string disposition_code
      uuid resulting_scope_id FK
      text reason
    }
    ApprovalAuthorityScopeSourceMapping {
      uuid mapping_id PK
      uuid revision_id FK
      uuid scope_id FK
      uuid project_id
      string source_field_name
      string source_json_pointer
    }
```

The diagram shows logical cardinality only. Physical constraints below are authoritative where they are more restrictive.

## 5. Entity specifications

### 5.1 ApprovalAuthorityScope — new

**Responsibility:** one operative typed scope dimension belonging to one exact immutable grant revision and one exact immutable schema version.

| Field | Proposed type | Required | Rule |
|---|---|---:|---|
| `scope_id` | UUID primary key | Yes | Stable record identity. |
| `project_id` | UUID, indexed | Yes | Must equal the parent revision and schema project. |
| `revision_id` | FK to `ApprovalAuthorityRevision`, PROTECT | Yes | Exact parent grant revision. |
| `schema_version_id` | FK to `ScopeSchemaVersion`, PROTECT | Yes | Direct exact version reference; no implicit inheritance. |
| `dimension_code` | Short string | Yes | Must match exactly one dimension code in the pinned schema definition. |
| `typed_value` | JSONB / Django JSONField | Yes | Must conform to the pinned dimension's declared value type and constraints. |
| `comparison_operator` | Short string | Yes | Must be listed for that dimension in the pinned schema. |
| `subject_reference` | String or UUID reference | Conditional | Stable reference where the schema dimension names an identifiable subject. |
| `source_wording` | Text | Where supplied | Preserve the wording associated with this typed assertion; source JSON itself remains unchanged. |
| `created_by` | FK to authenticated account, PROTECT | Yes | Account actor, not proof of real-world identity. |
| `creator attribution fields` | Existing grant attribution pattern | Yes | Reuse the accepted creator attribution contract. |
| `occurred_at` | Timestamp with time zone, nullable | Where known | Source occurrence time; unknown remains unknown. |
| `recorded_at` | Server-assigned timestamp | Yes | Immutable system recording time. |

**Design decisions**

- Do not persist a second, independently editable `value_type`; derive it from the exact pinned schema dimension. This avoids disagreement between the stored type and schema.
- The exact schema version is stored directly on every scope row, even though the parent revision also carries the pin. This makes historical schema identity unambiguous and permits a database-level equality check.
- Unknown, unsupported or uninterpretable source meaning is not stored as an operative typed value. It is represented by `UnresolvedScopeAssertion`.
- Unrestricted scope is not a special default. It is a typed value only if the source expressly states it and the pinned schema explicitly defines that representation.
- Do not create a unique constraint on `(revision_id, dimension_code)` unless the exact schema definition establishes that a dimension is single-valued. Repeated dimensions may be needed for multiple source-supported subjects.

### 5.2 UnresolvedScopeAssertion — new

**Responsibility:** preserve one valid source assertion whose meaning cannot currently be represented as operative typed scope. It is not an `ApprovalAuthorityScope`.

| Field | Proposed type | Required | Rule |
|---|---|---:|---|
| `assertion_id` | UUID primary key | Yes | Stable assertion identity. |
| `project_id` | UUID, indexed | Yes | Must equal the parent revision project. |
| `revision_id` | FK to `ApprovalAuthorityRevision`, PROTECT | Yes | Exact immutable source revision. |
| `source_field_name` | Controlled short string | Yes | Exactly one of the four WP02 fields. |
| `source_json_pointer` | Text | Yes | Field-relative RFC 6901 pointer. Empty string means the named field root; NULL/missing is invalid. |
| `original_wording` | Text | Where textual wording exists | Preserve the source wording; do not rewrite the parent JSON. |
| `reason` | Text | Yes | Why the source assertion cannot currently be represented as typed scope. |
| `source_reference` | Text | Yes | Provenance reference; the exact grant revision remains the controlling source container. |
| `evidence_link` | FK to existing EvidenceLink, PROTECT | Optional | Supporting evidence, if a registered evidence link exists. |
| `created_by` | FK to authenticated account, PROTECT | Yes | Recording account. |
| `creator attribution fields` | Existing grant attribution pattern | Yes | Preserve attribution quality; do not infer a person from an account. |
| `occurred_at` | Timestamp with time zone, nullable | Where known | Source occurrence time. |
| `recorded_at` | Server-assigned timestamp | Yes | Immutable recording time. |

**Semantic controls**

1. The assertion must point to a valid value in one of the four immutable WP02 JSON fields on its exact parent revision.
2. A malformed pointer, invalid escape token, invalid array index or missing path is a structural error. It must be rejected, not recorded as unresolved source meaning.
3. The original assertion, source field, pointer, parent revision, wording, reason, provenance, evidence and attribution remain retrievable.
4. An unresolved assertion cannot establish or extend authority, satisfy a required typed dimension, produce a positive scope match or evidence unrestricted scope.
5. An unresolved assertion must not be silently converted into an `ApprovalAuthorityScope`.
6. An unresolved-only revision may have a NULL `scope_schema_version`; this does not mean unrestricted scope.
7. A material unresolved assertion or material source/typed discrepancy must remain visible and block any later positive scope interpretation where material. WP03 itself does not implement the evaluator.

**Materiality representation:** the controlling sources require material unresolved assertions/discrepancies to block positive interpretation but do not fully prescribe a materiality field or disposition vocabulary. The implementation must not invent an automatic materiality rule. The design review must decide whether materiality is an attributed assertion property, a separate disposition, or an explicit later-evaluator input before code is written.

### 5.3 UnresolvedScopeAssertionResolution — new

**Responsibility:** one immutable, attributable later disposition of one unresolved assertion. It does not update or delete the original assertion.

| Field | Proposed type | Required | Rule |
|---|---|---:|---|
| `resolution_id` | UUID primary key | Yes | Stable disposition identity. |
| `project_id` | UUID, indexed | Yes | Must equal the assertion project. |
| `assertion_id` | FK to `UnresolvedScopeAssertion`, PROTECT | Yes | Exact original assertion. |
| `disposition_code` | Controlled short string | Yes | Controlled vocabulary to be approved at design review; do not accept arbitrary ungoverned values. |
| `reason` | Text | Yes | Explain the disposition and its basis. |
| `source_reference` | Text | Yes | Exact source/evidence or authorised basis for the disposition. |
| `evidence_link` | FK to existing EvidenceLink, PROTECT | Optional | Supporting evidence where registered. |
| `resulting_scope_id` | Nullable FK to `ApprovalAuthorityScope`, PROTECT | Conditional | Required only when the disposition creates/recognises a separate typed scope record. |
| `created_by` | FK to authenticated account, PROTECT | Yes | Recording account. |
| `creator attribution fields` | Existing grant attribution pattern | Yes | Preserve attribution quality. |
| `occurred_at` | Timestamp with time zone, nullable | Where known | When the disposition occurred. |
| `recorded_at` | Server-assigned timestamp | Yes | When the system recorded it. |
| `effective_at` | Timestamp with time zone, nullable | Where established | Effective time, distinct from occurrence and recording. |

**Required behaviour**

- The original assertion remains unchanged and queryable after every resolution.
- If typed scope results, it is a separately created immutable `ApprovalAuthorityScope` under the exact immutable schema pinned to the same parent revision.
- The resolution must not mutate the four WP02 source JSON fields.
- No resolution may promote a structurally invalid source pointer into an accepted source assertion.
- Resolution is an attributable disposition, not an authority-verification result.

**History design choice requiring review:** the source requires correction/resolution history but does not prescribe whether multiple resolution records form a linear supersession chain or whether a resolution may be replaced only by a new assertion. The proposed default is append-only resolution records with an optional self-reference to the immediately superseded resolution and a one-successor constraint. Confirm this before implementation; do not implement mutable resolution rows.

### 5.4 ApprovalAuthorityScopeSourceMapping — new

**Responsibility:** one explicit edge from one source location in one immutable grant revision to one exact typed scope record.

| Field | Proposed type | Required | Rule |
|---|---|---:|---|
| `mapping_id` | UUID primary key | Yes | Stable edge identity. |
| `project_id` | UUID, indexed | Yes | Must equal the revision and target scope project. |
| `revision_id` | FK to `ApprovalAuthorityRevision`, PROTECT | Yes | Exact source revision. |
| `source_field_name` | Controlled short string | Yes | One of the four WP02 JSON fields. |
| `source_json_pointer` | Text | Yes | Field-relative RFC 6901 pointer; empty string is valid root pointer. |
| `target_scope_id` | FK to `ApprovalAuthorityScope`, PROTECT | Yes | Exact typed scope target. |
| `mapping_reason` | Text | Yes | Why the source location supports this target scope. |
| `source_reference` | Text | Yes | Provenance reference; the parent revision remains the exact source container. |
| `created_by` | FK to authenticated account, PROTECT | Yes | Recording account. |
| `creator attribution fields` | Existing grant attribution pattern | Yes | Preserve attribution quality. |
| `occurred_at` | Timestamp with time zone, nullable | Where known | Source/mapping occurrence time. |
| `recorded_at` | Server-assigned timestamp | Yes | Immutable recording time. |

**Mandatory edge key**

`(revision_id, source_field_name, source_json_pointer, target_scope_id)`

Enforce this key with a database unique constraint. This rejects duplicate edges while preserving source-supported cardinality:

- One source location may map to multiple typed scope records.
- Multiple source locations may map to one typed scope record.

Do not add a uniqueness constraint on source location alone or target scope alone.

**Correction/history behaviour**

Mapping rows are immutable. A mapping must never be silently reassigned, overwritten or deleted. The exact representation of a correction to an existing edge—including a correction that would retain the same four-part edge key—must be settled in technical review. The selected approach must preserve the original edge and an attributable correction record without weakening duplicate-edge prevention. Do not solve this by updating the original row.

## 6. Exact schema pin and typed-value contract

### 6.1 Parent revision and typed scope

- Every revision containing one or more `ApprovalAuthorityScope` rows must have a non-NULL `scope_schema_version`.
- Every scope row must directly reference that exact `ScopeSchemaVersion.version_id`.
- The scope row's schema version must equal the parent revision's schema pin.
- The revision, schema version and scope row must share one project.
- No implicit `latest` schema lookup is permitted.
- A later schema version must not alter or reinterpret existing scope rows.
- An unresolved-only revision may remain unpinned.
- A mixed revision must carry the exact schema pin for its typed rows; unresolved assertions do not become typed merely because the revision is pinned.
- A NULL pin, no typed rows or empty source JSON never means unrestricted scope.

### 6.2 Schema-driven validation

For each typed scope row, validate against the exact `ScopeSchemaVersion.definition`:

1. `dimension_code` exists exactly once in the schema's dimensions.
2. The JSON value conforms to that dimension's `value_type`.
3. The operator is explicitly permitted for that dimension.
4. Any enumerated or other declared value constraints are satisfied.
5. Any required subject/reference is present and structurally valid.
6. The exact `comparison_semantics_version` is retained and retrievable from the pinned schema version.

Do not silently coerce values or substitute a schema. Decimal canonicalisation and JSON representation must avoid lossy floating-point conversion; the precise serializer representation must be frozen in the technical implementation contract before code.

### 6.3 Schema immutability and digest

Preserve TECH-01 exactly:

- Keep the WP01 `canonical_sha256` calculation over canonicalised `ScopeSchemaVersion.definition` unchanged.
- Keep `comparison_semantics_version` as a separate mandatory field.
- Treat exact `ScopeSchemaVersion.version_id` as authoritative schema identity.
- Retain application-level and PostgreSQL whole-row immutability controls.
- Do not introduce a composite fingerprint, external signing or a privileged-database-operator tamper-resistance claim.
- Do not claim runtime comparison-semantics support unless separately specified, implemented and verified.

## 7. Source field and JSON Pointer contract

### 7.1 Allowed source fields

The only WP02 source fields mapped by this increment are:

- `permitted_action`
- `matter_conditions`
- `subject_conditions`
- `limits_conditions`

The source field name is stored separately from the field-relative pointer. Do not use a pointer that silently crosses into another revision field.

### 7.2 RFC 6901 rules

- The empty pointer `""` identifies the root value of the named source field.
- A missing/NULL pointer is not the root and is invalid.
- Non-empty pointers must follow RFC 6901 syntax.
- Only `~0` and `~1` are valid escape tokens.
- Reject malformed pointer syntax and invalid escape sequences.
- Reject invalid or out-of-range array indexes.
- Reject non-canonical array indexes with leading zeroes.
- Reject `-` when resolving an existing array value.
- Resolve the pointer against the exact immutable `ApprovalAuthorityRevision` and named source field.
- A structural pointer error is not unresolved source meaning and must not fall back to the root.

### 7.3 Validation layers

**Application/service layer:** parse and resolve the complete pointer; validate array indexes; compare the resolved source value with the recorded source assertion/mapping; validate schema dimension, type and operator.

**PostgreSQL layer:** enforce allowed source-field names, non-NULL pointer storage, exact project/revision/target consistency, uniqueness, immutability and the schema-pin equality that can be checked relationally. Where full RFC 6901 resolution is not implemented inside PostgreSQL, record that limitation and retain the application validation plus direct-database tests for the database-enforceable invariants. Do not claim a database trigger validates a pointer unless a direct PostgreSQL test proves it.

## 8. Integrity and immutability matrix

| ID | Invariant | Application control | PostgreSQL control |
|---|---|---|---|
| I-01 | Scope row belongs to one exact revision. | Model/service validation. | FK and insert trigger. |
| I-02 | Scope, revision and schema share project. | Model/service validation. | Insert trigger or equivalent database constraint. |
| I-03 | Scope schema equals parent revision pin. | Model/service validation. | Insert trigger; typed scope rejected if parent pin is NULL or differs. |
| I-04 | Typed dimension exists in pinned schema. | Schema-driven validator. | Database trigger where practical; document any non-enforced part. |
| I-05 | Typed value and operator conform to pinned dimension. | Schema-driven validator. | Database trigger where practical; application-only residuals explicit. |
| I-06 | Unresolved assertion points to a valid source field and exact revision. | RFC 6901 resolver. | FK, allowed-field check and project/revision trigger. |
| I-07 | Resolution references one exact assertion. | Service validation. | FK/PROTECT; project trigger. |
| I-08 | Resulting scope, if present, belongs to the same assertion revision and exact schema. | Service validation. | Insert trigger. |
| I-09 | Mapping source and target belong to the same exact revision/project. | Service validation. | Insert trigger. |
| I-10 | Mapping edge key is unique. | Duplicate check for useful error. | Unique constraint on the four-part edge key. |
| I-11 | Source assertions and typed scope remain separate. | Domain/service boundary. | Distinct tables and no implicit conversion path. |
| I-12 | New scope/assertion/resolution/mapping rows are immutable. | Reject update/delete in model/service. | BEFORE UPDATE OR DELETE triggers. |
| I-13 | Existing grant/schema/holder records remain immutable. | Existing controls retained. | Existing 0015/0016 triggers retained and regression-tested. |
| I-14 | No cross-project source/evidence reference. | Model/service validation. | Trigger/constraint for each registered relationship. |
| I-15 | Unknown information is not fabricated. | Required nullable/unknown semantics. | No fabricated defaults or data backfill. |

Use `PROTECT` for relationships required to reconstruct source, schema, grant and resolution history. Do not cascade-delete historical assertions or evidence.

## 9. Additive migration design

### 9.1 Migration placement

The verified `history` migration chain at the design baseline ends at:

`0016_c503_wp01_wp02_corrective_integrity`

The WP03 schema increment should therefore be proposed as the next additive migration:

`0017_c503_wp03_typed_scope_assertions_mapping.py`

This filename is a design proposal, not an existing migration and not evidence that a migration has been generated or run.

### 9.2 Migration operations

In dependency order:

1. Create `ApprovalAuthorityScope`.
2. Create `UnresolvedScopeAssertion`.
3. Create `UnresolvedScopeAssertionResolution`.
4. Create `ApprovalAuthorityScopeSourceMapping`.
5. Add foreign keys with protective deletion behaviour.
6. Add the four-part mapping-edge unique constraint.
7. Add supporting indexes for project, revision, source field/pointer, assertion and target-scope lookups.
8. Add PostgreSQL functions/triggers for project/revision/schema consistency and immutable-row protection.
9. Add insert-time validation for exact schema pin on typed scope.
10. Add direct PostgreSQL integrity tests and migration graph checks.

The migration must not recreate or alter the definitions of `ApprovalAuthority`, `ApprovalAuthorityRevision`, `ApprovalAuthorityHolderBasis` or `ScopeSchemaVersion` already created in 0015/0016. If a parent-table trigger or constraint must be extended, do so additively and document why.

### 9.3 Data migration policy

No automatic backfill is authorised or required by this design.

Specifically:

- Do not convert WP02 JSON into typed scope automatically.
- Do not infer an unresolved assertion from an empty JSON object.
- Do not infer unrestricted scope from missing scope rows or NULL schema pin.
- Do not fabricate source wording, source pointers, actors, identities, evidence, occurrence times or recording times.
- Do not rewrite existing grant revisions or existing decision/snapshot records.
- Existing grant revisions with no WP03 scope rows remain unchanged.

Any future manually sourced conversion must be separately attributable, evidence-backed and tested. It must not be hidden in a schema migration.

### 9.4 Migration safety and recovery

Required evidence:

- Migration graph consistency.
- Fresh PostgreSQL database migration.
- Upgrade from the latest accepted `main` schema.
- Representative populated-database upgrade using synthetic/ILLUSTRATIVE fixtures.
- Existing grant, schema, holder, identity, membership and role rows preserved.
- Existing ReviewDecision and DecisionBasisSnapshot rows unchanged.
- Foreign-key and cross-project integrity tests.
- Direct PostgreSQL immutability and schema-pin tests.
- Documented forward-recovery and rollback strategy.

A rollback must not delete WP03 historical assertions or resolutions as a shortcut. Once persisted records exist, use a reviewed forward-recovery strategy or a separately authorised data-preserving recovery plan. Do not claim a destructive reverse migration is safe.

## 10. Implementation sequence after design review

| Step | Work | Exit evidence |
|---|---|---|
| 1 | Resolve the open design decisions in §12. | Recorded technical dispositions; no silent assumptions. |
| 2 | Update Django model definitions and model registration for the four new records. | Model inventory and review diff. |
| 3 | Implement service validation for schema-driven typed values and RFC 6901 source resolution. | Focused unit tests and explicit error cases. |
| 4 | Generate the additive 0017 migration. | Reviewed migration graph and SQL. |
| 5 | Add PostgreSQL constraints/triggers and immutable-row guards. | Direct database negative tests. |
| 6 | Implement append-only assertion resolution and mapping history behaviour. | History tests proving original records remain unchanged. |
| 7 | Execute WP03-HARM-01–12 and TECH-01 T31-A–T31-G. | Test oracle, actual result and CI provenance for every case. |
| 8 | Run C503-AC06–08, AC11, AC16–18 allocations and WP03-T01–17, plus required WP01/WP02 regression. | Complete traceability and test report. |
| 9 | Obtain independent technical review and prepare separate technical-acceptance assessment. | Review record, findings disposition and acceptance evidence. |

This sequence does not authorise API, evaluator, decision integration or excluded work.

## 11. Acceptance and verification boundary

This design must support, at minimum:

- C503-AC06–08: typed scope, exact schema version and unsupported-schema behaviour.
- C503-AC11: immutable lifecycle/source history dependency where applicable; WP03-specific assertion/resolution history must be demonstrated.
- C503-AC16: cross-project and invalid identity/role relationship regressions at the appropriate boundaries.
- C503-AC17: existing WP01/WP02 and repository regression preservation.
- C503-AC18: explicit negative boundary proof that excluded capabilities have not been introduced.
- WP03-AC01–AC12 and WP03-T01–T17 from the recovered WP03 v0.1 increment definition, as refined by Definition v0.2.
- WP03-HARM-01–12 from the accepted harmonisation traceability matrix.
- TECH-01 T31-A–T31-G direct-PostgreSQL verification.

The detailed test-to-entity mapping is in the companion document:

`docs/validation/C503-WP03-C5-MIG-04-VERIFICATION-TRACEABILITY-MATRIX-v0.1.md`

No test is passed by being listed, designed or implemented. It passes only when executed against an identified candidate commit and database environment with the expected result and evidence recorded.

## 12. Design decisions requiring technical disposition before coding

These matters are not permission to change the accepted semantics. They are physical-model choices that the source documents do not fully settle.

| ID | Question | Proposed safe direction | Required disposition |
|---|---|---|---|
| DD-01 | How is materiality of a source/typed discrepancy represented and attributed? | Preserve the assertion and discrepancy explicitly; do not infer materiality from text or permissiveness. | Technical reviewer to recommend a minimal representation; Owner decision if it changes accepted semantics or adds a new domain record. |
| DD-02 | What exact controlled disposition vocabulary is used by `UnresolvedScopeAssertionResolution`? | Small, explicit vocabulary; no arbitrary free text as the only disposition. | Freeze codes and transition rules before model implementation. |
| DD-03 | Can an assertion have multiple resolution records over time? | Append-only history; if later dispositions supersede earlier ones, use an explicit attributable chain. | Confirm one-resolution-only versus append-only resolution chain. |
| DD-04 | How is a mapping correction represented when the corrected edge would have the same four-part unique key? | Preserve original edge; record correction separately; never update the original edge or weaken uniqueness. | Select a correction-record pattern before implementation. |
| DD-05 | How are multiple supporting evidence links associated with an assertion, resolution or mapping? | Reuse existing EvidenceLink records; avoid embedding unvalidated arbitrary identifiers. | Confirm one link versus a small explicit relation table. |
| DD-06 | What is the canonical JSON representation for decimal typed values? | Exact decimal representation; no binary-float rounding. | Freeze serializer and database round-trip behaviour before code. |
| DD-07 | Which portions of RFC 6901 validation are repeated in PostgreSQL? | Full parser/resolution in the application; database enforces relational integrity and only claims pointer checks actually tested. | Technical review to identify database-enforceable subset. |

Do not begin coding against an unresolved DD where doing so would require an invented semantic rule. A technical reviewer may recommend a design choice within the accepted definition; changes to the accepted meaning require a separate controlled Project Owner decision.

## 13. Governance and status

| Item | Status |
|---|---|
| C5-IMPL-03 Definition v0.2 | ACCEPTED BY PROJECT OWNER FOR GOVERNANCE PURPOSES |
| WP03 implementation authorisation | AUTHORISED by explicit Project Owner instruction, 14 December 2026 |
| This design package | DRAFT FOR INDEPENDENT TECHNICAL REVIEW |
| Production code | NOT STARTED / NOT INCLUDED |
| C5-MIG-04 migration | NOT CREATED / NOT EXECUTED |
| WP03-HARM-01–12 | REQUIRED; NOT YET EXECUTED |
| TECH-01 T31-A–T31-G | REQUIRED; NOT YET EXECUTED |
| Technical acceptance | NOT GRANTED |
| Production acceptance | NOT ESTABLISHED |
| HIS-01 / HIS-02 | NOT PASSED |
| P5-T01 | BLOCKED |
| Wider MVP v3 Phase 4 | NOT COMPLETE / NOT READY |

The Project Owner's authorisation permits implementation activity within the approved boundary. It does not itself accept this design, pass tests, grant technical or production acceptance, or authorise excluded work.
