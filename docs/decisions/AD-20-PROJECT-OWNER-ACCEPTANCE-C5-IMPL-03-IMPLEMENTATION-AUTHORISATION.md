# AD-20 — Project Owner Acceptance of C5-IMPL-03 Implementation Authorisation

**Decision date:** 8 December 2026  
**Decision authority:** Project Owner  
**Work package:** HIS-01.C.5 / C5-IMPL-03 — Authority Grant Identity, Scope and Lifecycle  
**Assessment:** Final Implementation-Authorisation Effectiveness Assessment (revised)  
**Decision:** ACCEPT  
**Implementation Authorisation:** EFFECTIVE

## 1. Project Owner decision

The Project Owner expressly accepts the revised Final Implementation-Authorisation Effectiveness Assessment for C5-IMPL-03.

The Project Owner's decision is:

> ACCEPT.

Qualification:

> I accept the IA-03-04 administrator-attested qualification and the stated implementation boundaries.

This is the explicit Project Owner acceptance required by the revised effectiveness assessment. C5-IMPL-03 Implementation Authorisation is effective from this decision, subject to the approved implementation definition, increment-specific test allocation, baseline and governance controls recorded below.

## 2. IA-03 precondition disposition accepted

The Project Owner accepts the following final dispositions:

| Control | Accepted disposition |
|---|---|
| IA-03-01 — Record AD-14 and Definition v0.2 | COMPLETE |
| IA-03-02 — Increment-specific test allocation | COMPLETE |
| IA-03-03 — Supporting-document reconciliation | COMPLETE |
| IA-03-04 — Main branch protection | ADMINISTRATOR-ATTESTED |
| IA-03-05 — Baseline and verification reconciliation | COMPLETE |

### IA-03-04 qualification

The branch-protection disposition remains **ADMINISTRATOR-ATTESTED**, not independently API-verified. The Project Owner accepts this qualification. The recorded integration access limitation (HTTP 403) is not represented as independent verification.

### IA-03-05 accepted baseline

- Integrated `main` baseline / proposed implementation starting point: `8230d410dd481a702db241fc84fc663571f856a3`
- PR #21: https://github.com/Seek-Techs/aec-workflow-engine/pull/21
- PR #21 merge commit: `8230d410dd481a702db241fc84fc663571f856a3`
- Post-merge CI run: `48067517923`
- Post-merge CI conclusion: `success`
- Migration: `backend/apps/history/migrations/0014_c5_impl_02r_membership_role_remediation.py`
- Migration blob SHA: `e1715fc99643383bde9c65ced7fa253277048c6a`

The CI migration execution occurred in the CI PostgreSQL service and does not assert the state of any production or shared database.

If `main` advances before implementation work begins, the implementation starting point and relevant verification evidence must be refreshed and recorded before work is based on the changed baseline.

## 3. Scope of effective authorisation

This decision makes implementation authorisation effective for the approved C5-IMPL-03 work package, in accordance with the accepted Definition v0.2 and the increment-specific test allocation.

The authorised scope is limited to implementation of the defined authority-grant identity, scope, revision and lifecycle representation, including the approved models, services, persistence, validation and tests assigned to C5-IMPL-03.

Implementation must preserve the established separation of responsibilities:
- C5-IMPL-03 represents and preserves authority grants, scope, revisions, provenance and lifecycle history.
- C5-IMPL-05 owns authority evaluation, holder matching, role occupancy evaluation, grant evaluation, conflict resolution and authority outcomes.
- Delegation, decision integration, project-wide reconstruction and export verification remain assigned to their respective later increments.
- The approved Single-Step Approval MVP boundary remains in force; multi-party and approval-chain workflows are excluded.

No implementation result is technically accepted merely because this authorisation is effective. Each increment remains subject to its allocated tests, technical review, acceptance evidence, normal pull-request governance and separate merge authorisation.

## 4. Explicit boundaries and exclusions

This decision does not:
- Accept or validate implementation code that has not yet been produced.
- Authorise work outside C5-IMPL-03.
- Authorise C5-IMPL-04 delegation implementation.
- Authorise C5-IMPL-05 authority verification implementation.
- Authorise C5-IMPL-06 decision integration.
- Authorise C5-IMPL-07 reconstruction and export.
- Authorise C5-IMPL-08 consolidated verification.
- Authorise C5-MIG-04 execution outside the approved C5-IMPL-03 implementation definition and migration boundary.
- Change the frozen WP-02 conceptual baseline.
- Make HIS-01 or HIS-02 passed.
- Unblock P5-T01.
- Establish overall MVP readiness.
- Waive independent review or other normal governance requirements for future pull requests.

AD-19 remains exclusive to PR #21. It does not extend to this or any future implementation pull request.

## 5. Continuing acceptance and governance requirements

All implementation work must:
1. Start from the accepted baseline or a refreshed, recorded baseline if `main` has advanced.
2. Follow the approved Definition v0.2 and increment-specific test allocation.
3. Preserve immutable history, provenance, project isolation, time semantics and explicit unknown/incomplete/ambiguous outcomes.
4. Keep representation/persistence tests distinct from authority-evaluation tests.
5. Pass the required CI checks on the exact PR head.
6. Receive the normal independent technical review and governance approvals required for each future PR; no self-approval or implied waiver.
7. Preserve evidence of implementation, tests, review, integration and post-merge verification.
8. Obtain the applicable technical and owner acceptance for each increment before treating it as complete.

## 6. Continuing project status

| Area | Status |
|---|---|
| C5-IMPL-03 Implementation Authorisation | **EFFECTIVE** |
| WP-02 conceptual baseline | FROZEN |
| HIS-01 | NOT PASSED |
| HIS-02 | NOT PASSED |
| P5-T01 | BLOCKED |
| MVP readiness | UNESTABLISHED |
| C5-IMPL-03 technical acceptance | NOT YET ASSESSED |
| C5-IMPL-03 implementation | NOT YET STARTED / not evidenced by this decision |

## 7. Project Owner's rationale and intended outcome

The Project Owner records the following observation:

> We have now spent a significant amount of effort ensuring that the governance model is strong enough to govern itself. While it has occasionally felt slow, that discipline is one of the things that will make this platform credible when it is eventually used on real projects.

> I am eager to see the product move beyond governance preparation and into actual implementation. The goal has never been to produce decision records or pull requests. The goal is to deliver a system that can explain, years later, who had authority to make a decision, why they had that authority, and what the organisation knew at the time.

That remains the outcome we are working toward.

## 8. Decision record integrity

This record captures the Project Owner's explicit acceptance on 8 December 2026. It is not an independent review, technical review, code acceptance, merge approval or evidence that implementation has occurred.

**Final decision: ACCEPT.**

**C5-IMPL-03 IMPLEMENTATION AUTHORISATION: EFFECTIVE.**
