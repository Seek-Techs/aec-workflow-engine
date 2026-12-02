# HIS-01.C.5 — Owner Decision AD-4: Controlled Identity-Binding Lifecycle for MVP

**Decision date:** 2 December 2026  
**Decision authority:** Project Owner  
**Work package:** HIS-01.C.5 — ProjectMembership and ApprovalAuthority History  
**Related design:** C.5 v0.2 refinement; C.5 v0.3 Design Resolution Register; C.5 Design Acceptance Matrix v0.1; AD-3  
**Status:** OWNER-APPROVED MVP DESIGN RULE  
**Implementation status:** Not yet authorised

## 1. Decision

The Project Owner approves a controlled pending/unverified identity-binding approach as the MVP design rule.

The system shall not infer that an authenticated account belongs to a particular real-world individual solely because a person can authenticate to, possess, or control that account. Authentication establishes use of an account; it does not, by itself, prove the historical identity of the human actor.

An IndividualAccountBinding is a separate, evidence-based, time-aware domain relationship between an IndividualIdentity and an account identity.

## 2. MVP binding states

The MVP may represent these binding states:

- Pending
- Verified
- Disputed
- Revoked

A binding's current displayed state must be derived from its preserved status history, not silently overwritten as an untraceable mutable field.

## 3. Required binding information

A binding and its history shall preserve, as applicable:

1. stable IndividualIdentity;
2. immutable account/provider identity (not merely a mutable username or display name);
3. establishing actor;
4. supporting evidence references and their provenance;
5. event occurrence time (occurred_at);
6. system record time (recorded_at);
7. effective period, including source precision and timezone where relevant;
8. status history;
9. actor, reason and source/policy basis for each status transition;
10. verification or dispute disposition, including verifier/decision-maker and evidence considered;
11. correction, revocation or replacement relationships where applicable.

The binding must remain independently identifiable from the authenticated account and from project membership, operational permissions and approval authority.

## 4. Verification and safe behaviour

A binding may be treated as Verified only when the configured identity-binding policy and required evidence checks have been satisfied and the verification decision is attributable and preserved.

Where no applicable identity policy, authorised verifier, or sufficient evidence is available:

- the binding remains Pending;
- identity attribution remains pending/unverified;
- no positive individual-attribution result may be asserted on the basis of that binding;
- any dependent approval-authority result must remain unknown, incomplete or unverified where the identity is material.

A Disputed binding cannot support a positive identity-attribution or authority-verification result while the dispute remains unresolved.

A Revoked binding cannot be relied upon for new attribution after its effective revocation. Revocation does not erase the historical binding, past events or decisions that relied on it; any reassessment is a separate attributable event.

## 5. Status-history requirements

Every status change is a distinct historical event. It must preserve:

- binding identity;
- previous and resulting status;
- actor who made or recorded the transition;
- reason;
- supporting evidence references;
- applicable policy or authority basis;
- occurred_at;
- recorded_at;
- effective time/period where applicable;
- source and correction/supersession relationships.

No status transition may silently rewrite or delete an earlier status event. A correction must preserve the original assertion and the correcting event.

The system must preserve both:
- **As Known Then:** only binding/status events recorded by query time T; and
- **As Now Understood:** reliable binding/status events that occurred by T, including later-recorded events with their later recorded_at visible.

## 6. Governance and unresolved policy inputs

This decision resolves the product-level design question of how the MVP behaves when identity evidence or identity policy is incomplete. It does not invent the evidence standard or authorise arbitrary users to verify identity.

An applicable identity policy must identify:
- acceptable evidence types and sufficiency criteria;
- which actor or role may establish, verify, dispute, resolve or revoke a binding;
- how conflicting evidence and reassignment are handled;
- the effective-time and correction rules for identity changes.

Until those policy inputs are configured, the product may record a binding in Pending state and preserve its provenance, but must not promote it to Verified.

Project-specific identity policies and authoritative evidence remain inputs to project configuration. Platform administration or account possession alone does not confer authority to certify real-world identity.

## 7. Design consequences

- IndividualIdentity and IndividualAccountBinding remain separate concepts.
- A binding's status history is append-only in the domain model.
- Binding validity, status-event occurrence and system record time remain distinct.
- Binding history is included in authority-exercise decision snapshots whenever identity attribution is material.
- A later dispute or revocation does not mutate a past decision snapshot; any reassessment is separately recorded.
- Missing or unreliable historical binding evidence returns unknown/incomplete, not inferred identity.
- This decision does not change AD-3: the MVP remains single-step approval.

## 8. Acceptance implications

The design acceptance matrix shall include tests demonstrating:
1. account authentication without a verified binding does not establish an individual;
2. a pending binding cannot produce positive authority verification;
3. a verified binding has attributable evidence and an authorised verification basis;
4. a disputed binding blocks positive attribution while unresolved;
5. revocation preserves history and does not rewrite earlier decision snapshots;
6. status transitions preserve actor, reason, evidence and both timestamps;
7. later-recorded status events are distinguished under the two historical views;
8. account reassignment does not transfer historical acts to a different individual.

This decision is a design rule, not evidence that these tests have been implemented or passed.

## 9. Governance status

Unchanged:

- WP-02 remains frozen.
- HIS-01 remains NOT PASSED.
- HIS-02 remains NOT PASSED.
- P5-T01 remains BLOCKED.
- Acceptance criteria remain unchanged.
- MVP readiness remains unestablished.
- No application implementation, migration, API or CI acceptance is authorised by this decision.
- Implementation requires separate explicit Project Owner authorisation after the C.5 design gate is completed.

## 10. Owner decision statement

The Project Owner approves the controlled pending/unverified identity-binding approach and the four MVP binding states: Pending, Verified, Disputed and Revoked. Identity attribution must be evidence-based and historically traceable. Account possession or successful authentication alone is insufficient.