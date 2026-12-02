# HIS-01.C.5 — API and Service Specification v0.1

**Status:** Supporting specification derived from the owner-approved C.5 Implementation Plan v0.1  
**Scope:** Service responsibilities, candidate resource boundaries, request/response obligations and access-control separation.  
**Non-authorisation:** Candidate routes are not frozen API contracts. This document does not authorise application code.

## 1. Principles

Keep the existing modular Django application and decision-recording/reconstruction path. Authority evaluation is implemented in a named service layer, not duplicated across views, serializers or model save methods. Public endpoints expose only operations required by the single-step MVP. Domain identity, account authentication, project membership, application permission and approval authority remain separate. Every write is project-scoped, attributable and historically preserved. No caller may self-assert verified identity or create authority for themselves. Historical exports read frozen decision context, not current mutable authority records.

## 2. Service boundaries

| Service responsibility | Input | Output/side effect |
|---|---|---|
| Resolve account binding | Authenticated provider/account subject, individual binding candidates, time/view | Explicit verified/pending/disputed/revoked/unknown attribution result. |
| Evaluate identity policy | Binding, policy revision, evidence references, verifier attribution | Status-transition eligibility and attributable disposition. |
| Resolve membership/role | Project, individual, time/view, source rules | Reconstructed membership/role facts and explicit uncertainty. |
| Resolve authority requirement | Decision category/matter, project rule and applicability | required / not_required / unknown with source and determination. |
| Evaluate grants | Individual, holder basis, matter, scope, validity, lifecycle, candidate grants | Per-grant checks, conflicts, selected grant basis or unresolved result. |
| Validate delegation | Parent/child chain and source permissions | Per-edge result, chain result, source references and unknowns. |
| Assess authority | All above results | Structured assessment outcome; no write unless invoked within decision transaction. |
| Record decision with authority | Decision payload, evidence basis and authority assessment context | Atomic AuthorityExercise, ReviewDecision and DecisionBasisSnapshot. |
| Reconstruct decision | Decision identity and authorised access context | Versioned package built from frozen snapshot and basis items. |
| Reconstruct project history | Project, at, view | HIS-01.D future project-wide response; not part of C.5 implementation unless the controlling plan explicitly sequences integration. |

## 3. Candidate resource boundaries

These are candidate routes from the controlling plan, not approved endpoint contracts.

| Resource | Candidate route | Minimum responsibility |
|---|---|---|
| Individual identity | /api/individuals/ | Create/retrieve stable individual identities under controlled access. |
| Account binding | /api/identity-bindings/ | Create Pending binding; retrieve binding and status history. |
| Binding transition | /api/identity-bindings/{id}/... | Record verification, dispute resolution or revocation under configured policy. |
| Project membership | /api/projects/{project_id}/memberships/ | Record/retrieve sourced dated membership history. |
| Role occupancy | /api/projects/{project_id}/role-occupancies/ | Record/retrieve sourced role appointment/occupancy history. |
| Authority grant | /api/projects/{project_id}/authority-grants/ | Register grant content/revision, scope and source. |
| Grant history | /api/authority-grants/{id}/history/ | Retrieve lifecycle/revision events. |
| Delegation | /api/authority-grants/{id}/delegations/ | Record/retrieve child grants and dispositions. |
| Authority assessment | Internal service first | Assess proposed decision context without prematurely recording an exercise. |
| Decision recording | Existing decision endpoint/service, extended | Record decision, authority exercise and basis atomically. |
| Decision reconstruction | Existing reconstruction endpoint, extended | Export frozen decision and authority context. |

A public authority-assessment endpoint is optional and must not be added unless a demonstrated MVP workflow requires it.

## 4. Write-operation requirements

Every write endpoint/service must authenticate the account; separately enforce operation permission; establish project scope; capture actor/account attribution available to the system; validate source/evidence references and project consistency; preserve occurred_at and server-assigned recorded_at distinctly; reject client attempts to overwrite recorded_at or silently rewrite history; return the created domain identity and lifecycle/history result; and preserve unknown/unverified status where evidence or policy is absent.

For identity verification, the endpoint must not accept a client-supplied Verified status as sufficient. The service must evaluate configured policy, authorised verifier and evidence references.

For grants and delegation, a caller's platform role does not itself establish issuer authority. The applicable source instrument and authority to issue the grant/delegation must be evaluated and preserved.

## 5. Decision recording contract

The existing decision-recording service is the integration point. Do not create a parallel decision API.

The authority-aware operation must:
1. validate target and project;
2. identify the authenticated account;
3. evaluate individual attribution and authority;
4. create AuthorityExercise and immutable basis records;
5. create ReviewDecision;
6. create DecisionBasisSnapshot including authority context;
7. create existing evidence-basis items;
8. calculate canonical digest;
9. commit all records atomically.

Any required failure rolls back all records. Existing pre-C.5 decisions retain their original snapshot and not_implemented/unknown authority status.

## 6. Response contract

An authority assessment response must preserve outcome (verified, unverified, unknown, incomplete, ambiguous, unsupported, or explicitly justified not_required); individual attribution result and binding identity/status; authority requirement and applicability; candidate grants and per-grant outcomes; selected grant(s), if validly selected; holder and scope checks; validity/lifecycle checks; delegation chain and per-edge outcomes; source references/revisions; verifier/service attribution and assessment time; unknowns, conflicts, exclusions and reasons.

Do not return only is_authorised true/false. Do not expose sensitive identity evidence beyond the caller's permitted access.

## 7. Access control

Application permission and approval authority are independent:
- A user with a grant but without permission to perform the application operation is denied access.
- An administrator with operation permission but without a valid approval grant cannot approve.
- Platform administration does not automatically confer identity-verifier authority.
- Permission and authority checks must each be attributable and independently testable.
- Project and organisation visibility rules remain governed by the existing project access model; do not infer broad visibility from membership alone.

## 8. Error and refusal semantics

The API/service contract must distinguish unauthenticated operation; authenticated but insufficient operation permission; project-scope mismatch; invalid or unsupported lifecycle transition; missing or invalid source/evidence; authority unverified/unknown/incomplete/ambiguous; requested approval pattern unsupported by single-step MVP; and concurrency conflict where source facts changed during assessment.

The exact HTTP status mapping and error codes are to be fixed in implementation review. The domain outcome must remain explicit regardless of HTTP mapping.

## 9. Historical reconstruction and export

Extend the existing one-decision reconstruction package. Include frozen AuthorityExercise identity and result; frozen identity/account attribution and binding context; membership/role facts relied upon; authority requirement and applicability; exact grant content and scope checks; validity/lifecycle and delegation chain; source references and revisions; unknowns/conflicts/exclusions; occurrence/record/effective times; snapshot and package digests and schema version.

Export must not query current mutable membership, account binding, grant or delegation records to reconstruct the decision's authority basis. A separate future HIS-01.D project-wide historical endpoint must not be conflated with this one-decision reconstruction endpoint.

## 10. Security and audit controls

Do not expose account/provider identifiers or identity evidence to unauthorised project members. Avoid logging sensitive evidence payloads. Record security-relevant refused operations where the established audit design requires it. AuditEvent may corroborate operations; it does not replace domain history. No digital-signature or tamper-proof claim is made.

## 11. Governance

WP-02 remains frozen. HIS-01/HIS-02 remain NOT PASSED. P5-T01 remains BLOCKED. Acceptance criteria remain unchanged and MVP readiness remains unestablished. This specification does not authorise implementation.
