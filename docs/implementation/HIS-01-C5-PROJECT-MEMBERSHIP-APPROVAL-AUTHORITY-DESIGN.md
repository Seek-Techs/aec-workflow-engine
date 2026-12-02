# HIS-01.C.5 — ProjectMembership and ApprovalAuthority History Design

**Work package:** HIS-01.C.5  
**Baseline:** AEC-MVIS-001 v0.1; WP-02 frozen; HIS-01.A/B accepted  
**Branch:** design/his-01-c5-membership-authority-history  
**Status:** Design proposal for technical/owner review; no application implementation in this increment

## 1. Objective

Implement authoritative, project-scoped history that can answer, at a specified historical time:

- which individuals were members of a project;
- which organisation and project-role context was recorded for each member;
- when each membership/role was effective, suspended, reinstated, ended or revoked;
- which approval authority grants existed, their holder(s), scope and validity period;
- whether a grant was active, suspended, expired, revoked or superseded at the relevant time;
- whether a grant was delegated, who delegated it, what parent authority permitted the delegation, and whether sub-delegation was permitted;
- which actual individual exercised authority for a recorded decision, and the exact authority grant relied upon.

This work package must not infer authority from a staff flag, project membership, job title or role label. Membership, application permissions and approval authority remain separate concepts.

## 2. Governing constraints

1. WP-02 remains frozen. This design translates its accepted rules; it does not reopen conceptual modelling.
2. Historical Attribution Preservation: retain the actual individual and the organisation/role context represented at the time, even if an account, membership, authority grant or organisation later becomes inactive.
3. Occurrence/effective time and system record time remain distinct.
4. A later-recorded fact must not appear in an As Known Then result before its record time.
5. As Now Understood may include a reliably dated earlier effective event recorded later, while exposing both timestamps.
6. Authority is bounded by project, holder, action and subject/work-package scope, validity period and any parent delegation.
7. Delegated authority cannot exceed the delegator's authority. Sub-delegation is permitted only when expressly allowed by the parent grant.
8. Revocation/suspension does not silently invalidate a decision made while the grant was valid. Any reassessment is a separate attributable decision.
9. Unknown or incomplete historical information remains explicitly unknown/incomplete. No role or authority is inferred from current account settings.
10. Application-level append-only controls must not be described as database-level tamper resistance.

## 3. Proposed domain model

The preferred approach is typed, domain-owned records using the existing historical event conventions. Do not introduce a generic HistoryEvent table or treat AuditEvent as the authoritative membership/authority history.

### 3.1 ProjectMembership — stable membership identity

One identity represents an individual's continuing membership relationship with a project.

Proposed fields:

- membership_id: immutable UUID.
- project_id: immutable project scope (consistent with current repository conventions).
- member_user: protected reference to the actual individual account.
- organisation_id: nullable external organisation UUID where known; not a substitute for the individual.
- organisation_name_snapshot: organisation name/context as represented when the membership was recorded.
- membership_reference: optional project-side reference.
- recorded_at: server-assigned identity record time.
- created_by: protected creator attribution.

A user may have more than one membership relationship over time or in different organisational contexts, but duplicate concurrent membership identities for the same project/person/context should be prevented or explicitly governed. Do not hard-delete referenced users.

### 3.2 ProjectMembershipEvent — membership and role history

Append-only events record the history of the membership relationship. Proposed event types:

- granted
- role_assigned
- role_changed
- organisation_context_changed
- suspended
- reinstated
- ended
- revoked
- expired
- corrected (only if correction is represented as a new attributable fact with a reason and a link to the fact being corrected)

Each event should preserve:

- stable event ID and project/membership references;
- actor attribution using the shared historical attribution fields;
- occurred_at and server-assigned recorded_at;
- time-quality and source/provenance reference;
- effective-from/effective-to values where the event establishes or changes a validity interval;
- role label and organisation snapshot applicable after the event, where relevant;
- reason for suspension, ending, revocation or correction;
- optional exact source document/evidence reference where available.

A role label is descriptive organisational context only. It does not confer approval authority or application permission.

Membership state at time T must be derived from the membership events and their effective intervals, not a mutable is_active field.

### 3.3 ApprovalAuthority — immutable authority grant identity

One record represents one issued authority grant. A change in holder, scope, delegation rights or validity is a new grant or a separately recorded lifecycle fact; it must not silently overwrite the original grant.

Proposed fields:

- authority_id: immutable UUID.
- project_id: immutable project scope.
- authority_reference: project-issued reference where available.
- holder_user: nullable protected reference to a named individual.
- holder_organisation_id: nullable organisation UUID.
- holder_role_label: nullable role title/label.
- scope: typed set of permitted action codes and applicable subject/work-package references.
- effective_from and optional effective_to: grant validity period.
- delegation_permitted: explicit boolean.
- subdelegation_permitted: explicit boolean.
- parent_authority: nullable protected reference to the grant from which this grant is delegated.
- supersedes_authority: nullable protected reference to an earlier grant explicitly replaced by this grant.
- grantor/issuer attribution, source/provenance reference and server recorded_at.

Holder representation must support the WP-02 alternatives: named individual, organisational role, or both. The actual individual who exercises the authority for a decision must always be separately identifiable. An organisational role holder does not allow the system to invent or assume which individual acted.

An authority grant must identify at least one holder basis (individual and/or organisation plus role). A bare role string without its organisation context is insufficient for a role-based holder.

### 3.4 ApprovalAuthorityScope — explicit scope items

Avoid opaque, arbitrary JSON as the only representation of authority scope. Proposed scope items should use typed fields, for example:

- action_code (such as review, accept, approve, release);
- subject_type and optional subject_reference;
- optional work-package reference;
- optional bounded scope attributes only where their meaning and comparison rules are defined.

Delegation validation must compare the child grant's scope against the parent grant's scope. A child may only contain scope items demonstrably contained within the parent's scope. If a scope dimension cannot be compared reliably, delegation must be rejected for review rather than treated as permitted.

Financial limits, technical thresholds, joint-signature rules and other approval cardinality rules are not assumed by this design; they remain governed by project-specific authority instruments and require explicit modelling if introduced.

### 3.5 ApprovalAuthorityEvent — grant lifecycle history

Append-only lifecycle events should include:

- issued
- suspended
- reinstated
- revoked
- expired
- superseded
- corrected (new attributable correction, never an edit)

Each event preserves actor attribution, event occurrence and record times, source/provenance, reason, and project/grant relationship. Delegation itself is represented by a distinct child ApprovalAuthority linked to its parent grant; it is not merely a free-text event.

A grant's effective interval and its lifecycle events are both relevant. A grant is not valid merely because it exists: the query must evaluate effective dates and recorded lifecycle events for the selected historical view.

## 4. Delegation rules

The implementation must validate, at minimum:

1. Parent authority exists and belongs to the same project.
2. Parent authority expressly permits delegation.
3. Child validity does not extend beyond the parent authority's valid period.
4. Child action/subject/work-package scope is a subset of the parent's scope.
5. Child does not acquire sub-delegation rights unless the parent expressly permits sub-delegation.
6. A delegation chain is acyclic and traceable to its root grant.
7. The individual or organisational-role holder of each grant is preserved.
8. Delegation does not erase the identity of the person who actually issued the child grant.
9. Revocation/suspension of a parent and its effect on delegated grants is represented explicitly under project governance; the system must not silently infer a universal cascade rule where the governing instrument does not specify one.

Where a parent grant is revoked or suspended, child grants should be flagged for an explicit governance disposition unless a source instrument defines the effect. Do not silently rewrite the child grant's historical validity.

## 5. Decision linkage and attribution

The current decision model records the actual decided_by account but explicitly marks authority verification as not implemented. C.5 must close this gap without conflating identity and authority.

For an authority-requiring decision, the implementation should:

- reference the exact ApprovalAuthority grant relied upon;
- preserve the actual individual who exercised it (decided_by);
- preserve the holder/role/organisation context and grant scope/validity as considered at decision time;
- record the authority verification outcome and the basis/time of that verification;
- reject or explicitly flag a decision where the grant is absent, out of scope, not yet effective, expired, suspended or revoked at the relevant decision time;
- preserve an explicit not_required, unverified or unknown state where project rules do not require or do not permit a conclusion.

A later authority revocation must not mutate the original decision's authority basis. Reassessment is a new recorded act linked to the earlier decision.

Exact integration points in ReviewDecision and its frozen decision-basis snapshot should be settled against the existing decision creation/snapshot service before implementation. The implementation must not rely only on a mutable foreign-key relation if the exact authority state relied upon cannot be reconstructed independently later.

## 6. Two-view historical semantics

For query instant T:

### As Known Then

- Include membership/authority facts only when their recorded_at <= T.
- Evaluate effective validity and lifecycle using only facts recorded by T.
- Exclude facts recorded after T even when their effective date is earlier.
- Display both effective/occurred time and recorded_at.

### As Now Understood

- Include facts whose reliable effective/occurrence time is <= T, even if recorded later.
- Preserve and display their later recorded_at.
- Do not imply that the project knew about a later-recorded grant, role change, suspension or revocation at T.
- If the effective date or source reliability is unknown, return unknown/incomplete rather than infer a valid interval.

All comparisons use offset-aware timestamps normalised to UTC; boundaries are inclusive. Preserve original time-quality and source timezone context where supplied.

## 7. Project scope, identity and access boundaries

The current repository uses UUID project_id values and Django's configured authentication user model; it does not yet have a Project or Organisation domain model. C.5 should follow the existing project UUID convention without pretending that these UUIDs constitute validated foreign keys to absent Project/Organisation tables.

Use protected user references and immutable display/organisation snapshots. Do not hard-delete historical identities. Project membership records are domain history, not a replacement for Django authentication, software permissions or production access-control policy.

Cross-project references must be rejected. Add database constraints where the current schema can enforce them; document cross-table checks that remain application-level.

## 8. Required tests

### Project membership

- Grant and role assignment are separately attributable.
- Role change preserves earlier role history.
- Organisation-context change preserves earlier context.
- Suspension, reinstatement, ending, revocation and expiry are distinct events.
- Back-entered membership/role events behave correctly in both historical views.
- Account deactivation does not destroy historical attribution.
- Cross-project membership event references are rejected.
- Unknown or imprecise effective time remains explicit.

### Approval authority

- Individual holder, organisational-role holder and combined holder representations.
- Authority scope and validity are preserved.
- Grant issue, suspension, reinstatement, revocation, expiry and supersession remain distinct.
- A role label or project membership alone never establishes authority.
- Out-of-period and out-of-scope authority is not treated as valid.
- Parent/child project mismatch is rejected.
- Delegation without parent permission is rejected.
- Delegated scope/period cannot exceed parent scope/period.
- Sub-delegation without explicit permission is rejected.
- Delegation cycles are rejected.
- Parent suspension/revocation does not silently mutate child history.
- Back-entered grants and revocations behave correctly in both historical views.
- Historical grant attribution survives account deactivation.

### Decision linkage

- Decision retains the actual individual who exercised authority.
- Decision references the exact authority grant considered.
- Decision snapshot preserves authority scope, holder context and validity at decision time.
- Later grant revocation or amendment does not mutate the earlier decision basis.
- A later reassessment is separately attributable and linked.

## 9. Implementation sequence

1. Confirm existing decision snapshot creation and reconstruction integration points.
2. Implement ProjectMembership identity and append-only membership events.
3. Implement ApprovalAuthority identity, typed scope items and lifecycle events.
4. Implement parent/delegation validation and lifecycle tests.
5. Integrate exact authority grant and frozen authority context into ReviewDecision and its snapshot.
6. Add service-level historical evaluation helpers for membership and authority, without yet claiming project-wide HIS-01.D completion.
7. Add deterministic fixtures for grants, role changes, delegation, suspension, revocation, late recording and decisions.
8. Run full PostgreSQL CI and review migration impact.
9. Provide a technical report distinguishing implemented guarantees, application-level checks and remaining limitations.

## 10. Explicitly unresolved / not frozen by this design

- Whether an authority grant may require multiple concurrent signatories or joint approval.
- Whether a role-based grant requires named individuals to be separately assigned before each exercise.
- Project-specific precedence where multiple grants appear to overlap.
- Automatic or non-automatic effects of parent suspension/revocation on child grants, where the governing instrument is silent.
- Monetary/quantity thresholds and other scope dimensions not represented by current source requirements.
- Production authentication, federation, membership administration and authorisation policy.
- Database-level tamper resistance and cryptographic anchoring.

These are not to be filled by assumptions. Keep the model capable of representing individual, role-based and combined holders, and preserve the exact authority instrument and decision basis. Raise a specific governance question only where a concrete test or implementation conflict requires resolution.

## 11. Exit criteria

C.5 is ready for technical implementation review when:

- membership and authority identities are clearly distinct;
- actor identity, project membership, software permissions and approval authority remain separate;
- membership and authority validity can be reconstructed from immutable domain history;
- both historical views preserve effective/occurrence and record time;
- delegation is bounded and traceable;
- decision attribution identifies the actual individual and exact authority grant relied upon;
- later events cannot mutate an earlier decision's authority basis;
- the required tests and known limitations are agreed.

This document is a technical design proposal. It is not evidence that C.5 has been implemented, that the ten-question oracle has passed, or that HIS-01/HIS-02 or MVP acceptance has been achieved.
