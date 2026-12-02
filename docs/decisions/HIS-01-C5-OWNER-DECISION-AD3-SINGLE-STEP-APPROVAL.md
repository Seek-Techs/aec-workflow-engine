# HIS-01.C.5 — Owner Decision AD-3: Single-Step Approval for MVP

**Decision date:** 2 December 2026  
**Decision authority:** Project Owner  
**Work package:** HIS-01.C.5 — ProjectMembership and ApprovalAuthority History  
**Related design:** `HIS-01-C5-DESIGN-REFINEMENT-v0.2.md`; `HIS-01-C5-DESIGN-RESOLUTION-REGISTER-v0.3.md`  
**Status:** OWNER-APPROVED MVP SCOPE DECISION  
**Implementation status:** Not yet authorised

## 1. Decision

The Project Owner approves **Single-Step Approval** as the approval capability within the MVP.

The MVP shall support one authorised individual making a decision. The decision record and its immutable decision-basis snapshot must preserve sufficient information to reconstruct:

- who made the decision;
- the authority grant relied upon;
- the authority context and evidence preserved with the decision;
- the authority position under both **As Known Then** and **As Now Understood** historical perspectives.

This decision is made to validate identity, authority, evidence and historical reconstruction before introducing additional approval-workflow complexity.

## 2. Included in MVP scope

The MVP shall support:

1. One authorised individual exercising approval authority for a decision.
2. Verification of that individual's identity and applicable authority, subject to the configured and evidenced governing rules.
3. Historical preservation of the exact authority grant relied upon.
4. Preservation of the authority context within the decision snapshot, including relevant identity/account attribution, membership or role evidence, grant, scope, validity, lifecycle and delegation-chain facts where applicable.
5. Reconstruction of authority under both HIS-01 historical perspectives.
6. Explicit unknown, incomplete or ambiguous outcomes where the historical evidence or governing rule is insufficient.
7. Preservation of the decision and authority snapshot against later changes to current identity bindings, membership, grants, role occupancy or delegation records.

Single-step means one individual is the decision-maker for the decision being recorded. It does not mean that the system may assume that every individual, role or grant is authorised; the authority requirements and grant must still be established.

## 3. Explicitly deferred from MVP

The following capabilities are outside the MVP implementation scope:

- multi-party approval;
- sequential approval;
- concurrent approval;
- joint signatures or countersignatures;
- approval chains requiring multiple decision-makers;
- configurable approval cardinality involving multiple approvers;
- other multi-stage approval orchestration.

These capabilities are deferred and must not be represented as implemented MVP functionality or used to expand the current C.5 acceptance scope.

## 4. Extensibility requirement

Deferring multi-party approval must not force redesign of the accepted foundations.

The implementation shall retain clean separation between:

- `IndividualIdentity`;
- `IndividualAccountBinding`;
- `ProjectMembership`;
- `ApprovalAuthority`;
- delegation records and relationships;
- `AuthorityExercise`;
- the decision and its immutable basis snapshot.

The single-step implementation should not hard-code identity, membership, grant or authority-exercise structures in a way that prevents future approval patterns from being added. However, extensibility is a design constraint, not permission to implement deferred multi-party workflow features now.

## 5. Design consequences for C.5

- The authority-exercise snapshot shall represent one decision-maker and the exact authority basis relied upon.
- A delegation chain may still be relevant to the single decision-maker's authority and must be preserved and validated where applicable. Delegation is not the same thing as a multi-party approval chain.
- The model must distinguish the individual who exercises authority from the issuer(s) in a delegation chain.
- The decision snapshot must be self-contained for later reconstruction and must not depend on current mutable membership or authority records.
- The historical query must apply the accepted As Known Then and As Now Understood rules to membership, role occupancy, grants, delegation and identity/account bindings.
- No multi-approver cardinality, sequencing or concurrent-approval engine is required for MVP acceptance.

## 6. Acceptance implications

This decision resolves the MVP scope question previously recorded as AD-3 in the logical architecture and the approval-sequence owner decision identified in the validation report.

It does **not**:
- establish any project-specific approval matrix or reserved-matter rule;
- define the authority of a particular person or role;
- supply a contract, delegation instrument or appointment;
- make missing authority configuration equivalent to `not_required`;
- change any existing acceptance-criteria status;
- constitute implementation, CI, HIS-01 or MVP acceptance.

## 7. Governance status

Unchanged:

- WP-02 remains frozen.
- HIS-01 remains NOT PASSED.
- HIS-02 remains NOT PASSED.
- P5-T01 remains BLOCKED.
- Acceptance criteria remain unchanged.
- MVP readiness remains unestablished.
- C.5 implementation requires a separate explicit owner authorisation after the design gate is completed.

## 8. Owner decision statement

The Project Owner has approved Single-Step Approval as the MVP scope. Multi-party, sequential, concurrent and other approval-chain capabilities are deferred. The identity, membership, authority, delegation and authority-exercise foundations must remain extensible for future approval patterns without redesign.
