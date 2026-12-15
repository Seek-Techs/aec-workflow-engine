# C503-WP03 — C5-MIG-04 Implementation Design and Data-Model Specification v0.2

**Product:** AEC Workflow Intelligence Engine  
**Workstream:** HIS-01.C.5 / C5-IMPL-03  
**Increment:** C503-WP03 — Typed Grant Scope and Unresolved Source Traceability  
**Status:** DESIGN FROZEN v0.2 — APPROVED FOR WP03 IMPLEMENTATION  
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
| `ApprovalAuthorityScopeSourceMappingCorrection` | Supporting immutable history event for same-key mapping rationale/provenance corrections; not a fifth scope-domain entity. |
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
    ApprovalAuthorityScope o|--o{ UnresolvedScopeAssertion : disputed_by
    UnresolvedScopeAssertion ||--o{ UnresolvedScopeAssertionResolution : receives
    ApprovalAuthorityRevision ||--o{ ApprovalAuthorityScopeSourceMapping : maps_from
    ApprovalAuthorityScope ||--o{ ApprovalAuthorityScopeSourceMapping : maps_to
    ApprovalAuthorityScopeSourceMapping ||--o{ ApprovalAuthorityScopeSourceMappingCorrection : has_corrections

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
      uuid disputed_scope_id FK
      string source_field_name
      string source_json_pointer
      text original_wording
      text reason
    }
    UnresolvedScopeAssertionResolution {
      uuid resolution_id PK
      uuid assertion_id FK
      uuid project_id
      integer sequence_no
      uuid supersedes_resolution_id FK
      string disposition_code
      string materiality_outcome
      uuid resulting_scope_id FK
      text reason
    }
    ApprovalAuthorityScopeSourceMapping {
      uuid mapping_id PK
      uuid revision_id FK
      uuid target_scope_id FK
      uuid project_id
      string source_field_name
      string source_json_pointer
      uuid supersedes_mapping_id FK
    }
    ApprovalAuthorityScopeSourceMappingCorrection {
      uuid correction_id PK
      uuid mapping_id FK
      uuid project_id
      integer correction_sequence
      text corrected_mapping_reason
      text corrected_source_reference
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
| `disputed_scope_id` | Nullable FK to `ApprovalAuthorityScope`, PROTECT | Where a typed/source discrepancy is identified | Must belong to the same exact revision and project; never promotes the assertion to typed scope. |
| `source_field_name` | Controlled short string | Yes | Exactly one of the four WP02 fields. |
| `source_json_pointer` | Text | Yes | Field-relative RFC 6901 pointer. Empty string means the named field root; NULL/missing is invalid. |
| `original_wording` | Text | Where textual wording exists | Preserve the source wording; do not rewrite the parent JSON. |
| `reason` | Text | Yes | Why the source assertion cannot currently be represented as typed scope. |
| `source_reference` | Text | Yes | Provenance reference; the exact grant revision remains the controlling source container. |

| `created_by` | FK to authenticated account, PROTECT | Yes | Recording account. |
| `creator attribution fields` | Existing grant attribution pattern | Yes | Preserve attribution quality; do not infer a person from an account. |
| `occurred_at` | Timestamp with time zone, nullable | Where known | Source occurrence time. |
| `recorded_at` | Server-assigned timestamp | Yes | Immutable recording time. |

**Semantic controls**

1. The assertion must point to a valid value in one of the four immutable WP02 JSON fields on its exact parent revision.
2. A malformed pointer, invalid escape token, invalid array index or missing path is a structural error. It must be rejected, not recorded as unresolved source meaning.
3. The original assertion, source field, pointer, parent revision, wording, reason, provenance and attribution remain retrievable; supporting evidence is linked through the existing EvidenceLink target mechanism.
4. An unresolved assertion cannot establish or extend authority, satisfy a required typed dimension, produce a positive scope match or evidence unrestricted scope.
5. An unresolved assertion must not be silently converted into an `ApprovalAuthorityScope`.
6. An unresolved-only revision may have a NULL `scope_schema_version`; this does not mean unrestricted scope.
7. A material unresolved assertion or material source/typed discrepancy must remain visible and block any later positive scope interpretation where material. WP03 itself does not implement the evaluator.

**Materiality representation — frozen decision DD-01:** an unresolved assertion may optionally identify the typed row it disputes through nullable `disputed_scope_id`. This reference must point to a scope row on the same grant revision and project. Materiality is not inferred from wording, operator permissiveness, or a comparison heuristic. It is recorded on each immutable resolution as `materiality_outcome` with the controlled values `not_applicable`, `unassessed`, `material`, or `non_material`, together with the resolution reason, source reference, actor attribution and occurrence/recording times. The initial state, before any resolution, is `unassessed`. `material` and `unassessed` remain blocking for any later positive scope interpretation. `non_material` records an attributable professional disposition that the identified discrepancy is not material; it does not itself establish typed scope, satisfy a required dimension or produce a positive scope result. A later reassessment is a new resolution in the append-only chain.

### 5.3 UnresolvedScopeAssertionResolution — new

**Responsibility:** one immutable, attributable disposition or reassessment of one unresolved assertion. It never updates or deletes the original assertion.

| Field | Proposed type | Required | Rule |
|---|---|---:|---|
| `resolution_id` | UUID primary key | Yes | Stable disposition identity. |
| `project_id` | UUID, indexed | Yes | Must equal the assertion project. |
| `assertion_id` | FK to `UnresolvedScopeAssertion`, PROTECT | Yes | Exact original assertion. |
| `sequence_no` | Positive integer | Yes | Starts at 1 and increases by exactly 1 within the assertion's chain. |
| `supersedes_resolution_id` | Nullable self-FK, PROTECT | First row only | Each later resolution points to the immediately preceding resolution. |
| `disposition_code` | Controlled short string | Yes | One of the frozen codes below. |
| `materiality_outcome` | Controlled short string | Yes | `not_applicable`, `unassessed`, `material`, or `non_material`. |
| `reason` | Text | Yes | Explain the disposition and assessment basis. |
| `source_reference` | Text | Yes | Exact source/evidence or authorised basis. |
| `resulting_scope_id` | Nullable FK to `ApprovalAuthorityScope`, PROTECT | Conditional | Required only for `typed_scope_recorded`; same project and exact parent revision. |
| `effective_at` | Timestamp with time zone, nullable | Where established | Effective time is distinct from occurrence and recording time; unknown remains unknown. |
| Historical attribution | Existing `HistoricalEventMixin` | Yes | Actor kind, account where applicable, display snapshot, organisation snapshot, occurrence time/quality, recording time, source reference and reason. |

**Frozen disposition vocabulary — DD-02**

- `typed_scope_recorded`: the source assertion is now represented by a separately created typed-scope row. Requires `resulting_scope_id` and a matching source-mapping edge from the assertion's exact field/pointer to that scope, created in the same transaction.
- `confirmed_not_scope`: attributable source/professional evidence confirms that the preserved wording is not an operative scope condition. No resulting scope is permitted.
- `source_withdrawn`: the source assertion has been formally withdrawn by an identifiable source or authorised basis. No resulting scope is permitted.
- `unable_to_resolve`: the matter remains unresolved. No resulting scope is permitted and the unresolved state remains blocking.

No arbitrary disposition code is accepted. Free text explains a controlled disposition; it does not replace it. A source superseded by a later grant instrument is handled against that later immutable grant revision; this WP03 resolution does not rewrite or re-parent the original assertion.

**Required behaviour**

- With no resolution row, the assertion's current materiality state is `unassessed` and it remains a blocking unresolved assertion. The highest `sequence_no` is the current recorded disposition. `unable_to_resolve` remains blocking regardless of materiality; otherwise `material` and `unassessed` remain blocking. A non-blocking disposition does not itself establish operative scope.
- The original assertion remains unchanged and queryable after every resolution.
- If typed scope results, it is a separately created immutable `ApprovalAuthorityScope` under the exact immutable schema pinned to the same parent revision.
- The source mapping and resolution are created atomically; the database checks that the resulting scope and mapping belong to the assertion's exact revision/project.
- The resolution is a source-interpretation disposition, not an authority-verification result.
- `material` or `unassessed` materiality remains blocking even if a typed row exists. `non_material` does not independently prove that the typed row is correct or sufficient.

**Append-only chain — frozen decision DD-03**

Resolution history is a single append-only chain per assertion, not a mutable current-status field and not multiple competing branches. The first record has sequence 1 and no predecessor. Each subsequent record points to the immediately preceding resolution and has the next sequence number. Enforce a unique root per assertion, unique `(assertion_id, sequence_no)`, and at most one successor per predecessor. A PostgreSQL trigger must verify same-assertion linkage, contiguous sequence and absence of cycles under a transaction-safe lock. The latest sequence is the current recorded disposition; all earlier resolutions remain retrievable.

### 5.4 ApprovalAuthorityScopeSourceMapping — new

**Responsibility:** one explicit edge from one source location in one immutable grant revision to one exact typed-scope record.

| Field | Proposed type | Required | Rule |
|---|---|---:|---|
| `mapping_id` | UUID primary key | Yes | Stable edge identity. |
| `project_id` | UUID, indexed | Yes | Must equal the revision and target-scope project. |
| `revision_id` | FK to `ApprovalAuthorityRevision`, PROTECT | Yes | Exact source revision. |
| `source_field_name` | Controlled short string | Yes | One of the four WP02 JSON fields. |
| `source_json_pointer` | Text | Yes | Field-relative RFC 6901 pointer; empty string is valid root pointer. |
| `target_scope_id` | FK to `ApprovalAuthorityScope`, PROTECT | Yes | Exact typed-scope target; must belong to the same revision/project. |
| `mapping_reason` | Text | Yes | Why the source location supports this target scope. |
| `source_reference` | Text | Yes | Provenance reference; the parent revision remains the exact source container. |
| `supersedes_mapping_id` | Nullable self-FK, PROTECT | Where correcting an edge | New edge may supersede one earlier edge only; same project/revision and correction reason required. |
| `correction_reason` | Text | Conditional | Required when `supersedes_mapping_id` is populated. |
| Creator attribution | Existing `GrantCreatorAttributionMixin` | Yes | Account plus accepted attribution-quality fields. |
| `occurred_at` / `recorded_at` | Timestamps | As applicable / Yes | Preserve source occurrence and system recording separately. |

**Mandatory edge key**

`(revision_id, source_field_name, source_json_pointer, target_scope_id)`

Enforce this key with a PostgreSQL unique constraint. It rejects duplicate edges while preserving source-supported cardinality:

- One source location may map to multiple typed-scope records.
- Multiple source locations may map to one typed-scope record.

Do not add uniqueness on source location alone or target scope alone. A mapping row is immutable.

**Correction/history — frozen decision DD-04**

- If the corrected source location or target scope changes, create a new mapping row with a different four-part edge key, set `supersedes_mapping_id` to the original mapping, and provide a correction reason. The original edge remains unchanged. Enforce at most one direct successor per mapping and same-revision/project linkage.
- If the four-part edge key is unchanged and only the mapping rationale or provenance metadata needs correction, retain the original mapping and append an `ApprovalAuthorityScopeSourceMappingCorrection` event. This supporting history table stores the mapping FK, correction sequence, complete corrected rationale/provenance values, correction reason, actor attribution, occurrence time and recording time. It does not create a second edge or change the original mapping.
- A same-key duplicate mapping is never accepted. The correction event is not a fifth scope-domain entity; it is a dedicated immutable history record analogous to existing evidence withdrawal and supersession events.

**Supporting evidence — frozen decision DD-05**

Use the existing `EvidenceLink` mechanism; do not add an inline evidence-asset field or a new generic association table. Multiple links are permitted for each assertion, resolution and mapping by using the existing `target_type`, `target_record_id` and `target_revision_id` fields. Register these exact target types: `unresolved_scope_assertion`, `unresolved_scope_assertion_resolution`, and `approval_authority_scope_source_mapping`. For each new target type, PostgreSQL insert-time integrity triggers must verify that the target exists, that the target's exact grant revision matches `target_revision_id`, and that the EvidenceAsset and target share a project. Updates must not reassign the target; existing withdrawal history remains available. The service layer must use the same allow-list and exact identifiers. Do not claim that the generic EvidenceLink columns are ordinary foreign keys: the target-specific trigger is the integrity control for these new target types.

### 5.5 ApprovalAuthorityScopeSourceMappingCorrection — supporting history record

**Responsibility:** preserve an attributable correction to the rationale/provenance metadata of an existing mapping when its four-part edge key is unchanged. This is a supporting event table, not a fifth scope-domain entity.

| Field | Proposed type | Required | Rule |
|---|---|---:|---|
| `correction_id` | UUID primary key | Yes | Stable correction identity. |
| `project_id` | UUID | Yes | Same project as the mapping. |
| `mapping_id` | FK to `ApprovalAuthorityScopeSourceMapping`, PROTECT | Yes | Exact unchanged edge being annotated. |
| `correction_sequence` | Positive integer | Yes | Starts at 1 and increases contiguously for that mapping. |
| `corrected_mapping_reason` | Text | Yes | Complete corrected rationale, not a partial patch. |
| `corrected_source_reference` | Text | Yes | Complete corrected provenance reference. |
| `correction_reason` | Text | Yes | Why the metadata correction is required. |
| Historical attribution | Existing `HistoricalEventMixin` | Yes | Actor, actor-kind, display/organisation snapshot, occurrence time/quality and recording time. |

The row is append-only. A direct PostgreSQL trigger verifies project consistency, sequence continuity and immutable UPDATE/DELETE protection. For reads, the highest `correction_sequence` supplies the effective mapping rationale and provenance; if no correction exists, the original mapping values apply. The original mapping remains unchanged and retrievable.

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

Do not silently coerce values or substitute a schema. **Decimal representation — frozen decision DD-06:** where a pinned schema dimension has `value_type = "decimal"`, the JSON value is a JSON string containing a canonical base-10 decimal, never a JSON number or binary float. Apply the schema's precision/scale constraints before canonicalisation. Canonical form has no leading plus sign, no exponent, no unnecessary leading zeroes, no trailing fractional zeroes, no decimal point for an integer, and represents all zero values as `"0"`. The accepted grammar is `-?(0|[1-9][0-9]*)(\.[0-9]*[1-9])?`; reject negative zero and non-canonical input rather than silently coercing it. Parse with exact decimal arithmetic in Python and validate the same lexical/value contract in PostgreSQL. This changes no `ScopeSchemaVersion.canonical_sha256` rule because that digest remains exclusively over the immutable schema definition.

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

**Application/service layer:** parse and resolve the complete pointer; validate array indexes; compare the resolved source value with the recorded source assertion/mapping; validate schema dimension, type, operator and decimal canonical form.

**PostgreSQL layer — frozen decision DD-07:** implement a deterministic PL/pgSQL RFC 6901 resolver over the exact JSONB source field. It must support the empty root pointer, decode only `~0` and `~1`, preserve empty object-key tokens, require non-empty pointers to begin with `/`, reject malformed escapes, reject non-canonical/out-of-range array indexes and `-`, reject traversal through scalars or absent object keys, and return the exact resolved JSONB value. The assertion/mapping insert trigger must call it against the exact immutable parent revision and named field. Application and database implementations must be tested against the same table-driven vectors. The trigger also checks allowed source-field names, project/revision/target consistency, uniqueness, immutability and schema-pin equality. No unsupported claim about validation is permitted: direct PostgreSQL tests must exercise the parser and resolver, not merely a Django validator.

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

**Migration dependency:** `history.0016_c503_wp01_wp02_corrective_integrity` and the current evidence migration head `evidence.0004_evidencelinkwithdrawal`. The history migration chain is extended additively as `0017_c503_wp03_typed_scope_assertions_mapping.py`; it must not rewrite 0015/0016 or evidence migrations 0001–0004.

In dependency order:

1. Create the four core WP03 tables and the supporting `ApprovalAuthorityScopeSourceMappingCorrection` history table.
2. Add protective foreign keys, controlled-field checks, positive sequence checks, unique root/sequence/successor constraints and lookup indexes.
3. Add PostgreSQL relationship-integrity triggers: scope↔revision/schema pin/project; assertion↔revision/project/disputed scope; resolution↔assertion/resulting scope/chain; mapping↔revision/target scope/project; correction↔mapping.
4. Add the PL/pgSQL RFC 6901 resolver and insert triggers for assertion and mapping source pointers.
5. Add immutable-row UPDATE/DELETE triggers for all five new tables.
6. Extend `EvidenceLink` target validation for the three new target types, including exact target revision and same-project asset checks; preserve existing withdrawal behaviour.
7. Add direct PostgreSQL test coverage for every trigger, FK relationship, unique key and immutability rule.
8. Run migration graph, fresh-database and populated-upgrade verification.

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

A rollback must not delete WP03 historical assertions or resolutions as a shortcut. The Django migration must include a conditional irreversible guard: rollback may proceed only while all five WP03 tables are empty and no EvidenceLink uses a WP03 target type. If any WP03 historical record or WP03 EvidenceLink exists, the reverse operation raises Django's irreversible-migration error before any reverse DDL runs. Once persisted records exist, use a reviewed forward-recovery strategy or a separately authorised data-preserving recovery plan. Do not claim a destructive reverse migration is safe.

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
| This design package | DESIGN FROZEN v0.2 — APPROVED FOR WP03 IMPLEMENTATION WITHIN BOUNDARY |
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


## 14. Design-freeze decision

**Decision:** DESIGN FROZEN — APPROVED FOR C503-WP03 IMPLEMENTATION.

**Freeze baseline:** this design v0.2 and companion verification matrix v0.2, committed to PR #31 after disposition of DD-01–DD-07.

The freeze confirms the four core WP03 entities, their relationship constraints, source-pointer contract, evidence-link integration, append-only resolution and mapping-correction history, decimal representation, migration dependency/order and verification obligations as specified above. The mapping-correction event table is a supporting immutable history record, not a fifth scope-domain entity.

The freeze is limited to the approved C5-IMPL-03 Definition v0.2 and C5-MIG-04 WP03 boundary. It does not authorise excluded capabilities, automatic source backfill, changes to the four WP02 JSON fields, changes to WP01 canonical digest semantics, or alteration of migrations 0015/0016.

**Implementation gate:** migration/model/test implementation may begin only against this frozen baseline. Any change to the four core entity responsibilities, accepted semantics, unique edge key, schema pin, source-field set, or WP03 exclusions requires a controlled design-change record and, where it changes accepted meaning, a separate Project Owner decision.

**Acceptance boundary:** design freeze is not test execution, technical acceptance, production acceptance, merge approval, or wider MVP v3 Phase 4 acceptance. All WP03-HARM, TECH-01, migration, regression and acceptance verification obligations remain NOT EXECUTED until evidenced against an implementation commit.
