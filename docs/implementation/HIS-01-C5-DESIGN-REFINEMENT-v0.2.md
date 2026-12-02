# HIS-01.C.5 — Design Review and Refinement v0.2

**Work package:** HIS-01.C.5 — ProjectMembership and ApprovalAuthority History  
**Repository:** Seek-Techs/aec-workflow-engine  
**Related design proposal:** `HIS-01-C5-PROJECT-MEMBERSHIP-APPROVAL-AUTHORITY-DESIGN.md`  
**Status:** Refined design for owner review; not implementation approval  
**Baseline:** AEC-MVIS-001 v0.1; WP-02 frozen; HIS-01.A/B accepted  
**Scope:** Design review, clarification and oracle coverage only. No application code, migrations, APIs or tests are added by this document.

---

## 1. Review conclusion

The five proposed domain records remain appropriate:

- `ProjectMembership`
- `ProjectMembershipEvent`
- `ApprovalAuthority`
- `ApprovalAuthorityScope`
- `ApprovalAuthorityEvent`

However, the original proposal needs additional precision before implementation. In particular, it must not treat a Django login account as the complete identity of a person, infer role occupancy, infer delegation rights from a role label, or let a mutable authority relation stand in for the authority context preserved at decision time.

**Recommendation:** retain the original proposal as the design history and use this refinement as the proposed v0.2 technical direction. Resolve the explicit design questions in §11 before declaring C.5 design-agreed. Do not begin implementation until that review is complete.

This refinement does not reopen WP-02 or change any acceptance status.

## 2. Findings against the existing implementation

### 2.1 Decision model and snapshot integration

The current `ReviewDecision` model contains:

- project and exact target record/revision identifiers;
- decision kind, outcome, conditions and comments;
- `decided_by` as a Django user reference;
- `occurred_at` and server-assigned `recorded_at`;
- `authority_verification_status`, currently fixed to `not_implemented`.

The current `record_decision_with_basis` service creates the decision and freezes its decision context and evidence items in `DecisionBasisSnapshot` / `DecisionBasisItem`. The frozen decision JSON currently includes the acting user and the unimplemented authority status, but no authority grant, scope, holder basis, delegation path or authority verification record.

The reconstruction exporter reads the frozen snapshot rather than current evidence/link state. C.5 must extend this same preservation pattern so the authority basis is also exported from frozen snapshot content. It must not reconstruct the historical authority basis by following only a live foreign key to the current grant or its current lifecycle state.

**Design consequence:** define an immutable authority-exercise record or equivalent frozen authority payload captured atomically with the decision. The decision must identify the actual individual, exact selected grant, authority verification result, the root-to-leaf delegation chain, and the relevant source and time context. The offline reconstruction package must include this frozen material.

### 2.2 Existing historical event convention

The repository's shared historical event convention distinguishes:

- `occurred_at`: when the underlying event occurred;
- `recorded_at`: when the system recorded it;
- `time_quality` and `source_reference`: reliability/provenance context.

C.5 also needs effective validity boundaries. These are not interchangeable with event occurrence time. For example, a delegation instrument may be issued on one date but become effective later.

**Design consequence:** retain three distinct concepts:
1. event occurrence / instrument issue time;
2. system record time;
3. effective validity interval.

Do not overload `occurred_at` to mean the effective start or end of a grant.

## 3. Identity and account separation

The accepted principle distinguishes an individual from their project membership and from the account they use to access the application. The current proposal's direct `member_user` reference does not fully express that distinction.

### Proposed refinement

Introduce a stable `IndividualIdentity` record as the domain identity of a person. It should have an immutable identifier and retain the display/identity context needed for historical attribution.

Represent the association between an individual identity and one or more login accounts through a separately attributable, time-aware account-binding record (proposed name: `IndividualAccountBinding`). This mapping must not itself confer project membership, application permissions or approval authority.

Use the following distinctions:

| Concept | What it establishes | What it does not establish |
|---|---|---|
| IndividualIdentity | Which real-world individual a preserved act is attributed to | Project participation or authority |
| User account / account binding | Which authenticated account performed an operation and its historical mapping to an individual | Authority to make a technical or contractual decision |
| ProjectMembership | The individual's participation and project/organisation/role context over a period | Approval authority |
| ApprovalAuthority | The grant and scope under which an authorised act may be exercised | Login permission or proof that a particular person exercised it |
| Authority exercise | The actual individual, decision, time and exact grant relied upon | A new or implied grant of authority |

Membership and authority records should reference the stable individual identity. Events should preserve both the authenticated account where applicable and the attributable individual identity/display snapshot. A deactivated account must not erase the individual or historical acts. Account reassignment must not silently transfer historical acts to another person.

If an account cannot be reliably mapped to an individual identity at the relevant time, the system must return an explicit unknown/incomplete attribution state. It must not infer identity from a current username or display name.

### 3.1 Owner-accepted identity foundation

**Owner decision: accepted.** The separation between stable individual identity and authenticated system accounts is now an agreed C.5 design principle.

The identity and authority relationship is:

```text
IndividualIdentity
        |
        v
ProjectMembership
        |
        v
ApprovalAuthority
        |
        v
AuthorityExercise

IndividualAccountBinding
        |
        v
System Access
```

The two paths are related through attributable actions and preserved account-binding history. An account binding does not create membership, application permission or approval authority.

The implementation-ready design must preserve, independently:

- the individual identity to whom an act is attributed;
- the account authenticated when the act was performed, where applicable;
- the historical account-to-individual binding relied upon;
- the project membership and role context;
- the authority grant and any delegation chain;
- the actual authority exercise linked to the decision.

Membership and authority records reference `IndividualIdentity`, not a Django user as the permanent identity of the person. An account may be deactivated, replaced or unbound without deleting or reassigning the individual's historical acts. If the account-to-individual relationship cannot be established reliably for the relevant time, attribution remains explicitly unknown/incomplete.

This owner decision accepts the **separation principle and the two-record identity foundation**. It does not yet decide the operational evidence required to establish or administer an account binding; that narrower question remains open in §11.8.


## 4. Project membership and role occupancy

### 4.1 Membership identity

A `ProjectMembership` remains a stable relationship between one `IndividualIdentity` and one project, optionally in an organisation context. It is not a user permission record.

The model should preserve the project UUID convention currently used by the repository. It must not pretend that project or organisation UUIDs are validated foreign keys while those domain tables do not exist.

### 4.2 Membership event content

Each immutable `ProjectMembershipEvent` should preserve:

- membership and project identity;
- event type;
- actor account and actor individual identity, where known;
- occurrence time, record time and time-quality;
- effective-from and effective-to values where the event changes validity;
- organisation identity and display snapshot;
- role label and role-context snapshot;
- source/provenance reference and reason;
- explicit correction/supersession relationship where a prior fact is corrected.

Role assignment and role change are historical facts. They must not overwrite the earlier role context.

### 4.3 Role occupancy for role-based authority

A role-based authority grant cannot be exercised by an individual merely because that person has a matching current job title or account label.

For a role-based grant, the decision-time check must establish that the actual individual occupied the specified project/organisation role at the relevant time, using preserved membership/role history or another explicitly accepted source.

A role assignment remains membership context; it does not create authority. The grant remains the source of authority.

Where the role occupant cannot be established from reliable historical records, the authority result is unknown/incomplete and must not be treated as verified.

### 4.4 Membership is not an implicit authority condition

Project membership must neither create authority nor automatically revoke an authority grant. Whether membership is also a precondition for exercising a particular grant must come from an explicit project governance rule or authority instrument. If such a condition exists, evaluate it separately and preserve the rule relied upon.

Ending or suspending membership must not silently rewrite the authority grant. Any resulting authority effect must be an explicit, attributable governance event or disposition.

## 5. ApprovalAuthority grant and holder representation

### 5.1 Immutable grant content

One `ApprovalAuthority` identity represents one issued authority instrument/grant. Its substantive content must not be silently edited.

A change to holder, scope, delegation permission or validity should be represented as a new grant or an explicitly attributable correction/supersession event, preserving the earlier grant and its source.

The grant should preserve:

- project identity and grant reference;
- holder basis;
- permitted actions and subject/work-package scope;
- effective validity interval;
- delegation and sub-delegation permissions;
- parent grant, if delegated;
- superseded grant, if explicitly replaced;
- issuer/grantor individual and account attribution;
- exact source instrument/version/location where available;
- occurrence/issue time, record time, time quality and provenance.

### 5.2 Holder basis must be explicit

Nullable holder fields alone can make the meaning of a combined person-and-role grant ambiguous. Add an explicit holder-basis discriminator, with semantics agreed before implementation. At minimum, it should distinguish:

- named individual;
- organisational role;
- named individual acting in a specified organisational role (where both conditions apply).

For a role holder, organisation context is required. A bare role label is insufficient.

The actual individual exercising authority must always be separately recorded. The grant's holder basis and the decision-maker's identity are different facts.

### 5.3 Validity and lifecycle

Keep the grant's effective validity interval distinct from lifecycle events.

- Effective start/end establish the period stated by the instrument.
- Issuance, suspension, reinstatement, revocation and supersession are attributable events with occurrence and record times.
- Expiry caused solely by reaching the grant's stated end boundary should be derived from the validity interval; do not create a second contradictory expiry fact unless a source instrument or project action records a distinct expiry event.
- A suspension or revocation must have its own effective time and record time.
- A later event must not rewrite an earlier decision snapshot.

The design must specify boundary treatment for validity intervals and preserve any source-defined date/time precision. Do not assume a source date-only expiry means midnight UTC.

## 6. Scope and overlapping grants

### 6.1 Typed scope

Retain `ApprovalAuthorityScope` as typed data, not an opaque JSON-only field. It should identify, as applicable:

- action code;
- subject type and subject reference;
- work-package reference;
- any additional bounded dimension only where its meaning and comparison rule are defined;
- scope schema/version or equivalent stable interpretation basis.

The project/work-package and subject identifiers may remain UUID references until their domain models exist, but project consistency must be validated.

### 6.2 Delegated scope comparison

Delegation is allowed only when the system can demonstrate that every child scope dimension is contained within the parent scope. Exact-match dimensions may be compared directly. Any broader/narrower or wildcard rule must be explicitly defined and versioned.

If a dimension is unknown, unsupported or not safely comparable, the child grant must not be treated as a validly bounded delegation. Return a validation failure or an explicit unresolved state for review.

### 6.3 Overlapping grants

Do not invent a universal precedence hierarchy.

At a historical query time, return all grants whose recorded/effective/lifecycle facts make them candidates, with each grant's validity and scope result shown independently. Do not select a winner merely because one grant is newer, more specific, role-based, individually named or delegated.

For an actual decision, preserve the exact grant selected by the decision-maker and validate that grant against the decision's matter, scope, time, holder and delegation path. If project governance requires multiple grants, joint signatures or a sequence of approvals, the decision must be evaluated against that explicit rule; one selected grant must not be assumed sufficient.

## 7. Delegation — complete chain and exercise validation

A delegated grant is a distinct child `ApprovalAuthority` linked to its parent. It is not just a text event.

Before a child grant can be treated as validly delegated, the model/service must establish:

1. The parent grant exists and is in the same project.
2. The parent instrument expressly permits delegation.
3. The individual who issued the child grant is identifiable.
4. That individual was entitled to exercise the delegation power under the parent grant at the time the child grant was issued.
5. The child validity period is contained within the parent's permitted validity.
6. Every child scope dimension is demonstrably within the parent's scope.
7. Sub-delegation is allowed only where the parent expressly permits it.
8. Every further delegation is validated against its immediate parent and the complete root chain.
9. The chain is acyclic and every link remains traceable to its source instrument.

At the time authority is exercised, re-evaluate the complete chain against the selected historical view and the decision time. A child grant must not be treated as valid merely because its own dates appear valid if the required parent/delegation facts are absent or invalid.

### Parent suspension or revocation

Do not apply a universal cascade rule where the governing instrument is silent. Preserve the parent event and require an explicit governance disposition for each affected child grant, or a source-defined rule that determines the effect.

Until the effect is established, report the child grant as requiring disposition / authority status unresolved. Do not silently mark it valid or invalid. Preserve the disposition, source, actor, effective time and record time.

## 8. Historical query semantics

For query instant T, preserve the accepted HIS-01 definitions:

### As Known Then

- Include relevant events/facts only when `recorded_at <= T`.
- Evaluate the state using only the facts recorded by T.
- Exclude later-recorded facts even when their occurrence/effective time is earlier.
- Show occurrence/issue time, effective interval and record time separately.

### As Now Understood

- Include relevant events when their reliable `occurred_at <= T`, even if recorded later.
- Preserve and display the later `recorded_at`.
- Evaluate whether the grant or membership was effective at T using its separate effective interval.
- Do not imply that the project knew of a later-recorded fact at T.
- Unknown or unreliable occurrence/effective time produces unknown/incomplete coverage, not an inferred state.

All timestamp comparisons must use offset-aware values normalised to UTC. Preserve original timezone and time-quality context where supplied. The query boundary for event inclusion is inclusive as defined by the HIS-01 oracle.

### Important distinction

An authority instrument may be issued before it becomes effective. An event can therefore be included in a historical view while the grant is not yet effective at T. Conversely, a revocation event may have an occurrence time before T but a later effective time; the grant remains valid until that effective time, subject to the source instrument.

A query must not collapse event occurrence, record time and effective validity into one timestamp.

### Same-time conflicting events

If two incompatible events have the same effective time and the source does not establish their order or relationship, the result must be ambiguous/unknown. UUID ordering or database insertion order is not a substitute for a professional or contractual precedence rule.

Corrections must identify the exact fact corrected, the correction reason, actor, occurrence and record times. The original fact remains preserved. A generic `corrected` event without a target relationship is insufficient.

## 9. Decision authority exercise and frozen snapshot

### 9.1 Authority requirement determination

The system must establish whether a decision requires authority by reference to an explicit project governance rule, contract/instrument or other approved source. It must preserve the exact rule/version and its result.

- `required`: a valid grant is mandatory.
- `not_required`: only where an explicit applicable rule says so.
- `unknown`: no reliable rule or applicability determination is available; do not silently treat as not required.

The absence of a configured rule must not be interpreted as permission to approve without authority.

### 9.2 Decision-time validation

For an authority-required decision, validate:

- actual individual identity of the person acting;
- exact selected grant;
- holder-basis match, including role occupancy where relevant;
- project, matter, action, subject and work-package scope;
- effective validity at decision occurrence time;
- lifecycle status under the selected historical view;
- complete delegation chain and delegation issuer authority;
- any explicit project-specific approval rule, including joint-signature or segregation requirements where configured.

An out-of-scope, not-yet-effective, expired, suspended, revoked or unproven grant must not be reported as verified. The system should refuse the formal decision where a required authority check fails, or preserve an explicit non-authoritative/unverified record only where the workflow explicitly permits it. Such a record must not be represented as an approved decision.

### 9.3 Frozen authority exercise record

The decision snapshot must include, at minimum:

- decision ID, actual individual identity and authenticated account attribution;
- authority requirement rule identity/revision and determination;
- selected authority grant identity and exact grant content snapshot;
- holder basis and role-occupancy evidence where applicable;
- all scope items and the comparison result;
- grant effective interval and lifecycle facts considered;
- complete root-to-leaf delegation path, including each delegator, child grant, permission, scope and validity check;
- source instrument/version/reference for each grant;
- authority verification outcome, reason, verifier/service identity and verification time;
- the decision occurrence time and system record/capture times;
- explicit unknown/incomplete fields and exclusions.

The frozen authority content must be included in the canonical decision snapshot digest and in the independent reconstruction export. The exporter must read the frozen snapshot, not current authority or membership tables.

The selected grant may also be referenced relationally for navigation, but the foreign key is not the historical evidence. Later grant changes, account deactivation, membership changes or authority revocation must not mutate the frozen decision basis.

### 9.4 Atomicity and concurrent changes

Decision creation, authority validation, selected-grant capture and decision-basis snapshot creation must form one controlled transaction. The design must specify how concurrent suspension/revocation or grant changes are serialised against decision recording, using the database's supported locking/transaction behaviour. A validation performed before the transaction and then copied later is insufficient.

A subsequent reassessment is a new attributable decision linked to the earlier decision; it does not rewrite the original decision or snapshot.

## 10. HIS-01 oracle coverage

The following mapping makes the authority work package testable against the ten-question oracle without claiming that C.5 alone implements the project-wide query.

| Oracle question | C.5 contribution | Required preserved facts |
|---|---|---|
| Q1 — document versions received | Source context for authority instruments | Exact source document/version and receipt/record context where relevant |
| Q2 — construction-authorised revision | No direct authority substitution | C.5 must not confuse construction-document authorisation with a person's approval grant |
| Q3 — requirement wording/confirmation | No direct requirement-state implementation | Authority source may be linked, but requirement history remains its own domain |
| Q4 — observation/corrective-action status | Authority for verification/closure | Actual individual, exact grant, matter/scope, validity and decision link |
| Q5 — contractor responses | No direct response lifecycle implementation | Contractor membership/role may provide attribution context, not authority |
| Q6 — verification attempts | Verification actor's membership/role and any required authority | Actual verifier identity; role context; exact grant if the act requires authority |
| Q7 — evidence linked then | Authority instrument/source evidence links | Exact source version and historical link state; no current-link inference |
| Q8 — who held what role and authority | **Primary C.5 responsibility** | Individual identity; membership; organisation/role context; exact grant; scope; effective interval; lifecycle; delegation chain; actual decision-maker |
| Q9 — recorded or later back-entered | Both membership and authority event times | Occurred/effective time, recorded time, source and time quality |
| Q10 — whether Rev 03 was knowable | No direct document receipt implementation | C.5 must not infer project knowledge from issue date or authority-holder status |

### Q8 expected result for the illustrative 20 March 2026 query

The oracle expects the contractor representative, site inspector and consultant engineer memberships to be valid. It also expects the named consultant engineer to hold the recorded, time-bounded authority for corrective-action verification/closure within the drainage work-package scope.

The answer must identify the actual individual and exact grant, not merely return the label “consultant engineer”. It must show the grant's scope and validity and any delegation chain. The source fixture is explicitly illustrative; it is not a real project fact.

### Q9 and the 15 March back-entry query

For a fact occurring/effective before 15 March but recorded after the query time:

- `as_known_then` excludes it;
- `as_now_understood` includes it only if the earlier occurrence/effective time is reliable;
- both views expose the original occurrence/effective time and later record time.

The same rule applies to membership, role assignment, grant issue, suspension, revocation and delegation events. A role/authority state must not be reconstructed from present-day fields.

## 11. Decisions still requiring explicit agreement

These items are intentionally not guessed or silently resolved:

1. **Role holder semantics:** whether a role-based grant may be exercised by any historically assigned occupant, or requires a separately named designation for each holder.
2. **Combined holder semantics:** whether “individual and role” means both conditions must be met or records two independent permitted holder bases. The holder-basis discriminator must express the agreed meaning.
3. **Membership prerequisite:** whether any decision category requires active project membership in addition to a valid grant, and where that rule is sourced.
4. **Validity end boundary:** how source-defined date-only and date-time end dates are interpreted, including whether the final date is inclusive.
5. **Overlapping grants:** how project-specific instruments resolve conflicts or concurrent grants. Until a rule is supplied, show all candidates and return ambiguous where necessary.
6. **Parent suspension/revocation:** whether the governing instrument defines automatic effect on child grants; otherwise require explicit disposition.
7. **Joint signatures / approval cardinality:** whether a decision may require multiple people or sequential approvals.
8. **Identity/account mapping source:** what evidence is sufficient to establish that an authenticated account belongs to a particular individual identity, and who is authorised to maintain that mapping.

These are governance/source questions, not reasons to invent a universal policy. A concrete implementation conflict should be documented with the relevant source and test before requesting a decision.

## 12. Required design acceptance tests

Before implementation approval, the refined design must have deterministic expected outcomes for:

- account deactivation and account replacement without loss or reassignment of historical individual attribution;
- role change before and after a decision;
- a role-based grant exercised by a person whose role occupancy is not established;
- a grant held by an individual, by a role, and by an explicitly combined holder basis;
- two overlapping grants with no precedence rule;
- a grant issued now but effective later;
- a back-entered grant, role assignment, suspension and revocation in both historical views;
- delegation by a person who holds a grant but lacks delegation permission;
- delegation by a role occupant whose role occupancy is uncertain;
- child scope wider than parent scope, child validity beyond parent validity, and prohibited sub-delegation;
- parent suspension/revocation with no source-defined cascade rule;
- a multi-level delegation chain and a cycle attempt;
- same-time conflicting lifecycle events;
- decision snapshot stability after later grant revocation, membership change, account deactivation and source revision;
- independent export containing enough frozen authority context to answer Q8 without querying live authority tables;
- transaction/concurrency behaviour when a grant is suspended or revoked while a decision is being recorded.

Each test fixture must identify whether its facts are sourced or ILLUSTRATIVE. Expected outcomes must be set before execution.

## 13. Implementation boundary and exit criteria

C.5 design is ready for implementation review only when:

- the stable individual identity/account relationship is agreed;
- membership and role occupancy semantics are explicit;
- holder-basis semantics are explicit;
- grant validity and lifecycle time semantics are explicit;
- delegation issuance, chain validation and parent-event disposition are explicit;
- overlap and unknown-state handling are explicit;
- the decision service and frozen snapshot integration are specified field by field;
- the ten-question oracle mapping, especially Q8 and Q9, has deterministic test cases;
- all unresolved governance matters are either answered from an authoritative source or explicitly retained as unresolved with safe system behaviour.

Implementation remains a separate approval. This document is not evidence of application implementation, CI verification, oracle execution, HIS-01/HIS-02 acceptance or MVP readiness.


## 15. Owner decision record — identity foundation

The Project Owner has accepted the following C.5 design direction:

1. `IndividualIdentity` is the stable domain identity of a person and is independent of any login account or authentication provider.
2. `IndividualAccountBinding` separately records the time-aware association between an individual identity and an authenticated account.
3. Project membership, approval authority and authority exercise are anchored to the individual identity, not defined by the login account.
4. System access is provided through the account-binding path; account binding does not confer project membership or approval authority.
5. Historical reconstruction must be able to identify the individual, their membership, their authority, the authority exercised and the account used for the action, where the preserved evidence supports those conclusions.
6. Account deactivation, replacement or reassignment must not erase or silently transfer historical attribution.

The owner has accepted the design principle, not a particular authentication provider, account-verification procedure, administrative permission model or database schema.

**Decision effect:** the identity/account separation is part of the C.5 design baseline. The detailed account-binding evidence and administration rules remain an explicit design question. This acceptance does not authorise application implementation, migrations, APIs or CI work and does not change any programme-level acceptance status.

## 14. Governance status

Unchanged:

- WP-02 frozen.
- HIS-01 NOT PASSED.
- HIS-02 NOT PASSED.
- P5-T01 BLOCKED.
- Acceptance criteria unchanged.
- MVP readiness unestablished.
