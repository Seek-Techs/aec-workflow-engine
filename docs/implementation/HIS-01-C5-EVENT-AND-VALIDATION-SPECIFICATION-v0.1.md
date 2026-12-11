# HIS-01.C.5 — Event and Validation Specification v0.1

**Status:** Supporting specification derived from the owner-approved C.5 Implementation Plan v0.1  
**Scope:** Historical event semantics, identity-binding transitions, authority evaluation and safe outcomes.  
**Non-authorisation:** No application implementation or test execution is authorised by this document.

## 1. Governing rules

Apply the accepted HIS-01 timestamp model and C.5 Design Acceptance Matrix v0.2. Domain history is owned by the relevant domain record; AuditEvent may corroborate an operation but is not the sole source of membership, binding, grant or delegation history.

## 2. Event envelope

Each material event must preserve, as applicable: stable event identity and project identity; target domain identity and event type; actor identity/actor kind and authenticated account attribution where available; source instrument/version/location and evidence references; occurred_at; server-assigned immutable recorded_at; effective instant or interval; source precision, timezone/interpretation and time_quality; reason and correction/supersession relationship.

An event with unreliable or missing occurred_at must not be assigned a fabricated occurrence time. recorded_at must not be client-backdated.

## 3. Historical views

For query instant T, boundaries are inclusive.

### As Known Then

Include only facts/events with recorded_at <= T. Exclude later-recorded facts even when their occurred_at or effective time is earlier than T. Reconstruct only from information recorded by T.

### As Now Understood

Include reliable events with occurred_at <= T, even when recorded_at > T. Display the later recorded_at and identify the back-entry. Do not imply the project knew the event at T.

For both views: compare offset-aware instants after UTC normalisation; preserve source timezone and date-only precision where material; evaluate effective validity separately from event inclusion; use deterministic domain ordering, not insertion order or UUID ordering; return unknown/incomplete where required history or time quality is insufficient; absence of a record is not proof that an event did not occur.

## 4. Event families

| Domain | Event/history facts |
|---|---|
| Account binding | Established, verified, disputed, dispute resolved, revoked, corrected or replaced; each transition preserves prior/new state and evidence/policy basis. |
| Membership | Commencement, change, suspension/end, correction and supersession. |
| Role occupancy | Appointment, commencement, change, end, correction and supersession, with role/organisation source. |
| Authority grant | Issued, suspended, reinstated, revoked, superseded and corrected. |
| Delegation | Child grant issued, delegated scope/validity, sub-delegation where expressly permitted, disposition of parent-event effect. |
| Authority exercise | Assessment outcome and facts considered; linked to the decision and frozen with its basis. |

A lifecycle state is derived from the relevant event history; a mutable status field must not become the only historical source.

## 5. Identity-binding validation

Allowed states: Pending, Verified, Disputed, Revoked.

- Creation without sufficient policy/evidence remains Pending.
- Pending cannot produce positive individual attribution.
- Verified requires an applicable identity policy, authorised verifier, sufficient evidence references and attributable verification disposition.
- Disputed blocks positive attribution until resolved.
- Revoked blocks new reliance after its effective time but does not erase past events or snapshots.
- Reassignment to another person requires a separate binding or explicit correction/replacement history; earlier acts must not transfer.
- Username/display name and successful authentication alone are insufficient.

Status transition validation must preserve previous state, new state, actor, reason, evidence, policy basis, occurred_at, recorded_at and effective time where applicable. Invalid transitions are refused rather than silently normalised.

## 6. Authority-verification service contract

Authority verification is a named service-layer responsibility. Views, serializers and model save methods must not implement separate fragments of the authority decision.

The service accepts a decision context, authenticated account context, project, decision target/revision, decision category/matter, relevant time and historical view. Exact request types are specified in the API/service specification.

The service must:
1. identify the immutable account/provider subject used;
2. resolve a time-appropriate IndividualAccountBinding;
3. evaluate binding status, evidence, policy and authorised verifier;
4. resolve the authority-requirement rule and applicability;
5. resolve membership/role conditions only where an authoritative rule requires them;
6. retrieve all candidate grants without preselecting by recency or label;
7. evaluate holder basis, action, matter, typed scope, validity and lifecycle;
8. validate every delegation edge and complete root-to-leaf chain;
9. apply only source-defined precedence, parent/child effects and segregation rules;
10. identify conflicts, exclusions, unknowns and missing sources;
11. return a structured assessment;
12. create an AuthorityExercise and frozen basis only as part of the decision-recording transaction.

## 7. Structured outcomes

The assessment must distinguish:
- verified — every material required check passed on supported evidence;
- unverified — a required check failed or has not been established;
- unknown — a material fact or governing rule is absent;
- incomplete — required historical evidence is missing/incomplete;
- ambiguous — competing or contradictory applicable facts cannot be resolved;
- unsupported — requested governance pattern is outside MVP capability;
- not_required — permitted only when an explicit applicable rule establishes that authority is not required.

A positive verified result is prohibited if any material identity, holder, scope, validity, delegation, approval-requirement or segregation check is unknown, incomplete, ambiguous or unsupported. The API may map these outcomes to HTTP status/error responses, but must not collapse them into a generic boolean.

## 8. Candidate grant and holder evaluation

Evaluate each candidate grant independently. A named-individual basis must match the attributed individual at the relevant time. A role basis requires evidenced role occupancy in the relevant project/organisation context. A combined named-individual-and-role basis requires both conditions to match the same individual. Source-required named designation must be evidenced. Separate alternative grants/bases remain separate candidates. Missing membership prerequisite rule yields unknown, not not_required. A valid grant does not bypass application permission.

## 9. Scope, validity and conflict evaluation

Scope is typed and compared using explicit, versioned semantics. Every material dimension must be comparable; unknown/unsupported dimensions cannot silently pass. Preserve source precision and timezone. “Valid through [date]” includes the full local date where that is the source meaning and timezone is established. Ambiguous “expires on [date]” remains unresolved without an authoritative interpretation. Overlapping compatible grants are all shown; no automatic winner. Contradictory applicable grants without precedence rule are ambiguous. No recency, specificity, hierarchy or role-label precedence is invented.

## 10. Delegation evaluation

For each edge, check parent/child identity and project, express permission to delegate, delegator identity and authority at issue time, child scope and validity containment, sub-delegation permission and acyclic complete chain. Preserve the source instrument for each permission.

A parent suspension/revocation effect is applied only where expressly stated by the source or recorded through an attributable authorised disposition. Otherwise the child authority is unresolved.

## 11. Single-step boundary

The MVP supports one authorised individual as decision-maker for a decision. If the applicable project rule requires two or more distinct approvers, the MVP must not represent one person's decision as satisfying that obligation. Return unsupported/blocked or incomplete as appropriate. No multi-party, sequential, concurrent or joint-signature workflow is implemented.

## 12. Atomic decision boundary

The authority assessment used for a decision must be performed within the same controlled transaction/read-consistency boundary as AuthorityExercise, ReviewDecision and DecisionBasisSnapshot creation. A failed required step rolls back the entire operation. The exact records requiring row locks or equivalent concurrency control must be documented in implementation review and tested.

## 13. Test obligations

Implement the complete C5-AT-01–28 suite, including two-view tests and later mutation tests. Fixtures are synthetic and must be labelled ILLUSTRATIVE. No synthetic grant or identity policy may be presented as real project authority.

## 14. Governance

WP-02 remains frozen. HIS-01/HIS-02 remain NOT PASSED. P5-T01 remains BLOCKED. Acceptance criteria and MVP readiness are unchanged. This specification does not authorise implementation.

## 15. WP03 scope-schema, unresolved assertion and source-mapping validation contract

This section supplements §9 and is a later-evaluator/data-contract requirement; it does not authorise authority-evaluator implementation under WP03.

Operative typed ApprovalAuthorityScope records must use the exact immutable ScopeSchemaVersion pinned to their parent revision. No newer or convenient schema may be substituted. An unresolved-only revision may be unpinned because it contains no operative typed scope; a mixed revision must carry the exact schema pin for its typed records.

Null schema pin, empty typed-scope collection and empty WP02 source JSON do not establish unrestricted scope or absence of conditions. The four WP02 JSON fields remain immutable source assertions. WP03 typed scope is a separate interpretation linked through explicit source mapping.

UnresolvedScopeAssertion is not operative typed scope. It cannot establish/extend authority, satisfy a material typed dimension, produce a positive scope match or evidence unrestricted scope. It remains visible in reconstruction and is not silently converted, discarded or overwritten. Material unresolved assertions and material source/typed discrepancies prevent a positive scope/authority assessment.

Source-to-scope mapping supports one-to-many and many-to-one only where source meaning supports it. Each row is one explicit edge. Duplicate edges, cross-project relationships and wrong-revision relationships are rejected. Preserve exact source_field_name and field-relative RFC 6901 source_json_pointer. Empty pointer means the named field root; missing/invalid pointer is not root. Apply RFC 6901 escaping and array-index semantics. Resolve against the exact immutable grant revision; do not alter source JSON.

Mapping integrity requires an explicit uniqueness rule on (grant_revision_id, source_field_name, source_json_pointer, target_scope_id). This rejects a duplicate edge while preserving source-supported one-to-many and many-to-one mappings. Enforce same-project and exact-grant-revision consistency between source and target. Preserve provenance and correction/supersession history. Do not silently reassign mappings.

For JSON Pointer resolution, accept the empty string only as the root of the named source field; otherwise require valid RFC 6901 pointer syntax. Reject malformed pointer syntax and escape sequences other than ~0 and ~1. Reject invalid or out-of-range array indexes, including non-canonical leading-zero indexes; a structural pointer error is not an unresolved source assertion and must never fall back to the root. Resolve only against the exact immutable grant revision and named source field.

The evaluator must not choose whichever representation produces a positive result or silently reconcile material discrepancies.
