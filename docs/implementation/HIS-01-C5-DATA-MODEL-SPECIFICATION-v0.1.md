# HIS-01.C.5 — Data Model Specification v0.1

**Status:** Supporting specification derived from the owner-approved C.5 Implementation Plan v0.1  
**Authority:** C.5 Design Acceptance Matrix v0.2; Design Resolution Register v0.3; AD-3; AD-4  
**Scope:** Logical domain records, relationships and invariants for the approved single-step MVP.  
**Non-authorisation:** This document does not freeze a production schema or authorise application-code or migration changes.

## 1. Purpose and precedence

This specification translates the controlling implementation plan into a data-model contract. It clarifies what each domain record must represent and what it must not imply. If this specification conflicts with the controlling plan or accepted design sources, those sources prevail. No new authority concept or workflow capability is introduced.

## 2. Model boundaries

Keep these concerns distinct: stable person identity; authenticated account identity and its time-aware binding to a person; project membership and evidenced role occupancy; approval-authority grant and delegation; authority verification/exercise for one decision; immutable decision-basis snapshot; and application permission/authentication.

No relationship in this list implicitly creates another.

## 3. Logical records

| Record | Required responsibility | Essential relationships |
|---|---|---|
| IndividualIdentity | Stable domain identity for one person, independent of login accounts. | Referenced by account bindings, membership/role records, grant holder basis and authority exercise. |
| IndividualAccountBinding | Historical relationship between one IndividualIdentity and an immutable provider/account subject. | One individual; account issuer/provider and immutable subject identifier; status history; evidence and policy references. |
| IdentityBindingStatusEvent | Append-only transition between Pending, Verified, Disputed and Revoked. | One binding; previous/new state; actor; reason; evidence; policy basis; occurrence, record and effective times. |
| IdentityPolicyReference | Versioned reference to applicable identity evidence and verifier policy. | Referenced by binding establishment and status/verification events. Absence does not imply a default policy. |
| ProjectMembership | Dated participation of an individual in a project, optionally in an organisation context. | Project and IndividualIdentity; optional organisation; membership events and source. |
| RoleOccupancy | Dated evidence that an individual occupied a specified role in a project/organisation context. | Project, IndividualIdentity, role identifier, organisation context, source and validity. Never inferred from current profile labels. |
| ApprovalAuthority | Identifiable authority grant/instrument with immutable material content or revision identity. | Project, holder basis, issuer, source instrument/version, scope, validity, lifecycle events and optional parent grant. |
| ApprovalAuthorityScope | One operative typed scope dimension covered by a grant revision. | Exact ApprovalAuthorityRevision; exact immutable ScopeSchemaVersion, directly or through a strictly enforced parent relationship; stable dimension/value and comparison semantics. |
| ScopeSchemaVersion | Immutable, version-identified schema governing typed-scope dimensions and comparison semantics. | Exact schema identity/version and immutable definition; referenced by the parent grant revision and its operative typed scope. |
| UnresolvedScopeAssertion | Immutable source assertion whose meaning cannot currently be represented as operative typed scope. | Exact ApprovalAuthorityRevision; source instrument/version/location; source_field_name and field-relative source_json_pointer; original wording, reason, provenance/evidence, attribution and times. It is not ApprovalAuthorityScope. |
| UnresolvedScopeAssertionResolution | Immutable, attributable later disposition of one unresolved assertion. | One original UnresolvedScopeAssertion; disposition, actor, reason, evidence/source and times; any resulting typed scope is separately created under the exact immutable schema. The original assertion is not mutated. |
| ApprovalAuthorityScopeSourceMapping | One explicit source-location-to-typed-scope mapping edge. | Exact grant revision, source field and JSON Pointer, one target ApprovalAuthorityScope, project/revision consistency, provenance and correction/supersession history. Unique edge key: (grant_revision_id, source_field_name, source_json_pointer, target_scope_id). |
| AuthorityGrantEvent | Append-only issue, suspension, reinstatement, revocation, supersession or correction event. | Grant; actor; source; occurrence, record and effective times. |
| DelegationRelationship | Distinct child grant derived from a parent grant where the parent instrument permits it. | Parent and child grant; issuer/delegator identity; source permission; scope/validity containment; chain validation. |
| DelegationDisposition | Explicit source-defined or authorised treatment of a parent event on a child grant. | Parent event, child grant, disposition, source/actor/reason and times. |
| AuthorityExercise | Authority assessment/exercise for the single individual making one decision. | Actual IndividualIdentity, account/binding where supported, decision, assessed grants, verification result and frozen basis. |
| AuthorityExerciseBasisItem | One preserved identity, membership, role, grant, scope, delegation or source fact considered. | One AuthorityExercise; identifies relied-on versus considered-not-relied-on status and frozen content/reference. |
| ReviewDecision / DecisionBasisSnapshot | Existing decision and immutable basis, extended to include authority context. | AuthorityExercise and existing evidence-basis records captured atomically. |

These are logical responsibilities. Exact Django class names, field types, table names and normalisation are implementation decisions subject to this contract and review.

## 4. Relationship rules

- IndividualIdentity is not a Django User and is not a username.
- An account binding does not grant project membership, application permission or approval authority.
- Authentication proves use of an account, not the real-world identity of its user.
- Project membership does not itself grant authority.
- Role occupancy does not itself grant authority.
- A role-based grant requires evidenced matching role occupancy at the relevant time.
- A combined named-individual-and-role holder basis is conjunctive: both conditions must match the same person.
- Alternative authority bases are represented and evaluated separately; do not add implicit OR semantics to a combined basis.
- The actual person exercising authority is distinct from grant issuers and delegators.
- A delegated authority is a distinct child grant, not a free-text annotation.
- Every relationship must be project-consistent. Cross-project references are rejected.
- The MVP records one decision-maker per AuthorityExercise. Do not introduce multi-approver or approval-chain entities.

## 5. Identity-binding contract

Binding states are exactly Pending, Verified, Disputed and Revoked. A new binding defaults to Pending. A binding may become Verified only where an applicable identity policy, authorised verifier and sufficient evidence are present and the attributable verification disposition is preserved.

Each binding must preserve, as applicable: immutable provider/account subject identifier and issuer; stable IndividualIdentity; establishing actor; supporting evidence references and provenance; occurred_at, server-assigned recorded_at and effective interval; source time precision/timezone and time-quality; status history, transition actor, reason and policy basis; verification/dispute disposition; correction, revocation and replacement relationships.

A Pending or Disputed binding cannot support positive attribution. A Revoked binding cannot support new attribution after its effective revocation. Prior events and decision snapshots remain unchanged.

## 6. Authority grant content

A grant must preserve stable grant identity and material content/revision; project; holder-basis type and exact named individual and/or role/organisation basis; permitted action/decision category; typed matter/subject/work-package scope and comparison semantics; limits and delegation permission where stated; issuer identity and attribution; exact source instrument/version/location; validity precision, timezone and boundary interpretation; lifecycle events and correction/supersession links.

Do not derive scope, validity, precedence or holder conditions from labels or recency. A material change must be represented by a new immutable content revision or explicit correction/supersession history.

## 7. Delegation model constraints

A delegation is represented by a child grant and an explicit parent relationship. Validation must be capable of checking parent existence and same-project scope; express permission to delegate; delegator identity and authority at issue time; child scope and validity containment; express permission for sub-delegation where applicable; an acyclic complete root-to-leaf chain; and source-defined effects of parent lifecycle events.

No universal cascade is assumed. If a parent is suspended or revoked and the governing source is silent, the affected child authority remains unresolved until an attributable disposition exists.

## 8. Time and history fields

For material history, preserve distinct occurred_at (when the event happened, if reliably known), server-assigned immutable recorded_at (when the system recorded it), and effective instant/interval (when the fact applies). Also preserve source precision, timezone/interpretation, time_quality, source reference, actor and correction/supersession relationships. Unknown time remains unknown; do not substitute another timestamp.

## 9. Immutability and protection

- Material historical assertions are append-only.
- Corrections create attributable records and retain the corrected assertion.
- Lifecycle changes are events, not silent overwrites.
- Snapshot content is immutable and digest-checked under the existing decision-basis pattern.
- Foreign-key deletion behaviour must protect facts required by historical reconstruction.
- Critical project consistency and immutability must be assessed for database-level enforcement; model validation alone is not assumed sufficient.
- No database-tamper-proof or digital-signature claim is made.

## 10. Legacy decisions

Existing ReviewDecision and DecisionBasisSnapshot records created before C.5 remain unchanged. No historical user-to-person binding, membership, role or authority is inferred or backfilled. Where authority history was not implemented, reconstruction reports not_implemented/unknown or incomplete under the agreed response contract.

## 11. Acceptance linkage

This model must support C5-AT-01–28 and AD3-SCOPE-01 as defined by Design Acceptance Matrix v0.2. The test traceability matrix maps each test to the records and invariants above.

## 12. Open implementation choices (not design gaps)

Exact field and table normalisation; UUID/foreign-key implementation details consistent with project scope; JSON snapshot canonicalisation and schema versioning; exact database constraints/triggers where needed; and whether immutable grant content is represented as grant revisions or equivalent frozen content records remain implementation decisions. They must preserve the accepted semantics and may not weaken any safe outcome.

## 13. Governance

WP-02 remains frozen. HIS-01 and HIS-02 remain NOT PASSED. P5-T01 remains BLOCKED. Acceptance criteria remain unchanged and MVP readiness remains unestablished. This specification does not authorise implementation.

## 14. WP03 typed scope and unresolved-source harmonisation

This section supplements §6 and supersedes any inconsistent implication elsewhere in this specification.

The four WP02 JSON fields permitted_action, matter_conditions, subject_conditions and limits_conditions remain immutable grant-revision content assertions. They are not overwritten, deleted, backfilled or silently reinterpreted by WP03.

ApprovalAuthorityScope represents operative typed scope and must be associated with the exact parent ApprovalAuthorityRevision and exact immutable ScopeSchemaVersion. A typed-scope revision requires that pin. An unresolved-only revision may remain unpinned. A mixed revision requires the exact pin for its typed records. Null pin, no typed rows or an empty source JSON object never establishes unrestricted scope or absence of conditions.

UnresolvedScopeAssertion preserves valid source information whose meaning cannot be established. It is not operative scope and cannot establish/extend authority, satisfy a required typed dimension, produce a positive scope match or evidence unrestricted scope. Preserve original wording, source instrument/version/location, source field/pointer, grant/revision, reason, provenance/evidence, actor/attribution quality and occurrence/recording times. UnresolvedScopeAssertionResolution records later attributable disposition without mutating the original assertion.

Source-to-typed-scope mapping is represented by ApprovalAuthorityScopeSourceMapping. One source location may support multiple typed scope records and multiple source locations may support one typed scope record only where source meaning supports it. Each row is one explicit edge. Enforce uniqueness on (grant_revision_id, source_field_name, source_json_pointer, target_scope_id): this rejects a duplicate edge without prohibiting source-supported one-to-many or many-to-one mappings. The source revision, source field and target scope must belong to the same project and exact grant revision. Preserve mapping provenance and correction/supersession history; no silent reassignment or deletion.

Source locations use source_field_name and a field-relative RFC 6901 source_json_pointer. Empty pointer "" means the root of the named source field; a missing pointer is not root. Non-empty pointers must follow RFC 6901 syntax; reject malformed pointer syntax and escape tokens other than ~0 and ~1. Reject invalid or out-of-range array indexes, including non-canonical leading-zero indexes. Structural pointer errors are not unresolved source meaning and must not fall back to root. Resolve against the exact immutable grant revision and preserve original source JSON unchanged.

Material discrepancy between WP02 assertions and WP03 typed scope remains explicit and blocks positive scope interpretation wherever material. No automatic backfill, overwrite, silent conversion or selection of the more permissive representation is permitted.
