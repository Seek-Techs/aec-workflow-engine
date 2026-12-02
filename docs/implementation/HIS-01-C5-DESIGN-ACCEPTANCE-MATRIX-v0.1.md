# HIS-01.C.5 — Design Acceptance Matrix v0.2

**Work package:** HIS-01.C.5 — ProjectMembership and ApprovalAuthority History  
**Repository:** Seek-Techs/aec-workflow-engine  
**Design baseline:** C.5 proposal; v0.2 refinement; v0.3 Design Resolution Register; owner-approved AD-3 and AD-4  
**Date:** 2 December 2026  
**Status:** Revised following owner approval of controlled identity-binding lifecycle — final design-gate assessment  
**Implementation status:** NOT AUTHORISED  
**Scope:** Determine whether the C.5 authority model is sufficiently complete and deterministic to support implementation and the HIS-01 historical-reconstruction oracle. This matrix does not approve implementation, alter WP-02, or change any acceptance status.

---

## 1. Purpose and assessment method

This matrix maps each material C.5 design obligation to:

1. the agreed design rule;
2. its governing source;
3. the historical records and relationships required;
4. the expected result under both HIS-01 historical views;
5. the acceptance test(s) that demonstrate the rule; and
6. any unresolved dependency.

“Governing source” distinguishes **product-level design/acceptance sources** from **project-specific authority instruments**. The supplied design artefacts define what the product must preserve and how it must behave safely. They do not establish who is authorised on a real project. That must come from the applicable contract, appointment, delegation instrument, approval matrix, organisation/role record or identity policy.

### Status meanings

- **DESIGN-RESOLVED:** the product rule and safe outcome are sufficiently deterministic.
- **SOURCE-DEPENDENT:** the product can represent the matter, but a positive project-specific conclusion requires an authoritative instrument or configured determination.
- **OPEN DESIGN DEPENDENCY:** a product governance or operating rule remains insufficiently specified and must be resolved before the relevant mechanism can be treated as implementation-ready.
- **DEFERRED BY AD-3:** explicitly outside the MVP; must not be implemented or represented as supported.

---

## 2. Design acceptance matrix

| ID | Design area | Agreed design rule / expected system behaviour | Governing source | Required records and preserved relationships | Historical reconstruction expectation | Acceptance test(s) | Unresolved dependency | Status |
|---|---|---|---|---|---|---|---|---|
| C5-M01 | Stable individual identity | A person has a stable `IndividualIdentity` independent of login accounts, project membership and authority. Historical acts remain attributable to that individual after account deactivation or membership end. | C.5 v0.2 §§3, 3.1; v0.3 §§3–4; AD-3 §§2, 4 | `IndividualIdentity`; immutable identity key; historically relevant display/identity snapshot; actor references from membership, grant and exercise events. | Both views identify the same preserved individual where reliable evidence exists. Missing or conflicting attribution returns unknown/incomplete; never infer from current username or display name. | C5-AT-16, 17, 18 | Identity proofing and minimum identity attributes must be supplied by an identity policy. | DESIGN-RESOLVED for domain identity; policy is SOURCE-DEPENDENT. |
| C5-M02 | Account-to-individual binding | `IndividualAccountBinding` is a separate, time-aware relationship between an authenticated account and an individual. It grants no membership, application permission or approval authority. Account reassignment must not transfer earlier acts. | C.5 v0.2 §§3, 3.1, 9; v0.3 §§3, 12–13; AD-3 §§2, 4; owner-approved AD-4 §§1–8 | Binding identity; immutable account/provider identifier; individual identity; effective interval; occurrence and record times; establishing actor; supporting evidence references/provenance; Pending/Verified/Disputed/Revoked status events; transition actor, reason and policy basis; verification/dispute disposition; correction, revocation or replacement history; account used on each act. | As Known Then uses only binding/status events recorded by T. As Now Understood may include reliable earlier-occurring binding/status events recorded later and must show the later record time. Pending or Disputed bindings cannot support positive attribution; Revoked bindings do not erase past history. Reassigned accounts do not rewrite past attribution. | C5-AT-16–18, 21–28 | AD-4 defines the controlled Pending/Verified/Disputed/Revoked lifecycle and safe behaviour. Project identity policy must still specify acceptable evidence and authorised verifiers before any binding can be promoted to Verified. | DESIGN-RESOLVED for MVP lifecycle and safe behaviour; project identity policy is SOURCE-DEPENDENT for positive verification. |
| C5-M03 | Project membership identity and history | `ProjectMembership` represents an individual's dated participation in a project and, where applicable, an organisation context. It is not a login permission or approval grant. Membership changes are events, not overwrites. | C.5 v0.2 §§4.1–4.4; v0.3 §§4, 12; MVP_V3_ENTITY_REVIEW §4; LOGICAL_ARCHITECTURE §9 | Stable membership identity; project; individual; optional organisation; membership events; role/organisation snapshots; actor; source; occurrence, record and effective times; correction/supersession links. | Reconstruct membership and role context at T separately in both views. A later-recorded event is excluded from As Known Then and included in As Now Understood only where occurrence is reliable. | C5-AT-06, 07, 16, 18; GOV-05 | Whether membership is a prerequisite for a particular grant is project-specific and must be explicit. | DESIGN-RESOLVED; prerequisite is SOURCE-DEPENDENT. |
| C5-M04 | Role occupancy | A role-based grant can be exercised only where the actual individual’s matching project/organisation role occupancy at the relevant time is evidenced. Current job title, username or role label alone is insufficient. Role occupancy does not itself create authority. | C.5 v0.2 §§4.2–4.4, 5.2; v0.3 §§5, 14; LOGICAL_ARCHITECTURE §9 | Membership/role assignment events with organisation context, effective interval, source and actor; exact role basis referenced by the grant; role-occupancy determination captured at exercise. | Both views reconstruct the role occupant from facts available/occurring under the relevant time semantics. Missing historical role evidence yields unknown/unverified, not a match based on current role. | C5-AT-01, 02, 03, 04, 05, 16, 18 | Any source-required named designation and the authoritative role/organisation source must be identified for each project. | DESIGN-RESOLVED; designation is SOURCE-DEPENDENT. |
| C5-M05 | Approval authority grant identity and immutable content | `ApprovalAuthority` represents one issued grant/instrument. Holder basis, permitted actions, scope, limits, delegation permissions, validity and source are preserved. A material change creates a new grant or explicit correction/supersession history; no silent edit. | C.5 v0.2 §§5.1–5.3; v0.3 §§6, 8; MVP_V3_ACCEPTANCE_CRITERIA §K GOV-01, GOV-05 | Grant identity; project; holder basis; individual/role reference; action/matter; typed scope; limits; validity; delegation permissions; issuer identity/account; source instrument/version/location; issue/occurrence and record times; lifecycle events; correction/supersession relationships. | Reconstruct exact grant content and lifecycle as at T without relying on mutable current grant fields. A later change does not mutate a decision snapshot. | C5-AT-01–05, 08–13, 18; GOV-01, GOV-05 | Actual grant content and authority source must be supplied by the project; product design cannot invent the grant. | DESIGN-RESOLVED; grant configuration is SOURCE-DEPENDENT. |
| C5-M06 | Holder basis semantics | Holder basis is explicit: named individual, organisational role, or named individual acting in a specified role. The combined basis is conjunctive. Alternative authority bases are separate grants/bases, not implicit OR logic within one combined basis. | C.5 v0.2 §5.2; v0.3 §§5, 14; AD-3 §2 | Holder-basis type; named individual and/or role/organisation; source wording and version; role occupancy evidence; actual exercising individual kept separate. | Reconstruct the exact holder basis and evaluate each required component at decision time. Partial match cannot be promoted to verified. | C5-AT-01–05 | Source instrument determines whether named designation is additionally required for a role grant. | DESIGN-RESOLVED; source condition is SOURCE-DEPENDENT. |
| C5-M07 | Authority scope and comparison | Authority scope is typed and interpretable: action, subject, work package and other defined dimensions. A grant is verified only when each required dimension can be compared under a defined rule. Unknown/unsupported dimensions cannot silently pass. | C.5 v0.2 §6; v0.3 §§6, 14; MVP_V3_ACCEPTANCE_CRITERIA §K GOV-01, GOV-02 | Typed `ApprovalAuthorityScope`; stable scope schema/version; subject and work-package identifiers; comparison rule/version; per-dimension comparison results frozen in the exercise. | Reconstruct the scope schema and exact comparison basis used at decision time. Later schema or project-reference changes do not alter the frozen result. | C5-AT-01, 04, 10, 11; GOV-01, GOV-02 | Project-specific matter taxonomy and scope definitions must be configured from authoritative instruments. | DESIGN-RESOLVED; project scope content is SOURCE-DEPENDENT. |
| C5-M08 | Effective validity, precision and lifecycle | Event occurrence, system record time and effective validity are separate. Preserve source precision, timezone and inclusive/exclusive boundaries. Date-only wording is not converted to midnight UTC. Lifecycle events (suspend, reinstate, revoke, supersede) are attributable and separately dated. | C.5 v0.2 §§2, 5.3, 8; v0.3 §§7–9, 14; HIS-01 accepted timestamp semantics | Grant validity interval; source wording/precision/timezone; issue, suspension, reinstatement, revocation and supersession events; effective boundaries; occurred_at; recorded_at; time_quality; source reference; correction relationship. | Evaluate event inclusion and grant effectiveness separately. Ambiguous boundary or unreliable time yields unresolved/unknown. Do not use database order or UUID order to settle same-time conflicts. | C5-AT-08, 09, 12, 13, 16, 18 | Interpretation of ambiguous phrases (for example, “expires on [date]”) requires an applicable rule or authorised interpretation. | DESIGN-RESOLVED; particular instrument interpretation is SOURCE-DEPENDENT. |
| C5-M09 | Overlapping and conflicting grants | Return all candidate grants and evaluate each independently. Do not invent precedence based on recency, specificity, holder type or delegation. Contradictory applicable grants without a governing precedence rule remain ambiguous/unresolved. The selected grant(s) relied upon for a decision are explicitly recorded. | C.5 v0.2 §6.3; v0.3 §§8, 14 | Candidate grant set; each grant's holder, scope, validity and lifecycle results; applicable precedence rule/source if any; explicit selected grant reference(s); conflict disposition, actor, reason and times. | Both views show the candidate set and applicable conflict facts at T. Later precedence decisions do not rewrite earlier snapshots. | C5-AT-10, 11, 18 | A precedence rule is required only where the governing project instruments establish one; no universal hierarchy is supplied. | DESIGN-RESOLVED; conflict resolution is SOURCE-DEPENDENT. |
| C5-M10 | Delegation and sub-delegation chain | A delegated grant is a distinct child grant. Validate parent existence/project, express delegation permission, issuer identity and authority at issue time, child validity containment, scope containment, sub-delegation permission, and an acyclic complete root-to-leaf chain. | C.5 v0.2 §7; v0.3 §§7, 12–13; MVP_V3_ACCEPTANCE_CRITERIA §K GOV-02 | Parent and child grants; issuer identity/account binding; delegation permission; issue/effective/record times; child scope and validity; chain links; source instruments; each delegator's authority exercise/basis; cycle/containment validation result. | Reconstruct the full chain and validate each edge using the selected historical view. A current parent state must not be substituted for the historical parent state. | C5-AT-12, 13; GOV-02 | Whether sub-delegation is permitted and any special limits must come from the parent instrument. | DESIGN-RESOLVED; permission content is SOURCE-DEPENDENT. |
| C5-M11 | Parent suspension/revocation effects | No universal cascade is assumed. Apply an explicit source-defined effect or an attributable disposition for affected child grants. Until then, child authority is unresolved; do not silently treat it as valid or invalid. | C.5 v0.2 §7; v0.3 §§7, 14 | Parent lifecycle event; source rule/version; affected child grant; individual disposition; actor; reason; effective and record times; supersession/correction relationship. | Both views show the parent event and only those child effects established by a rule/disposition available under that view. Missing effect remains unresolved. | C5-AT-12, 13, 18 | Parent-to-child effect where the instrument is silent requires an authorised project disposition; no product default. | DESIGN-RESOLVED; particular effect is SOURCE-DEPENDENT. |
| C5-M12 | Authority requirement and applicability | Before a decision is treated as authority-verified, establish whether authority is required using an explicit applicable project rule. Outcomes are `required`, `not_required` only where explicitly stated, or `unknown`. Missing configuration is never equivalent to `not_required`. | C.5 v0.2 §9.1; v0.3 §§9, 13; MVP_V3_ACCEPTANCE_CRITERIA §K GOV-01, GOV-06 | Requirement rule identity/revision; source instrument/version/location; applicability determination and actor; effective/record times; outcome; reason; exact decision type/matter; unknowns. | Reconstruct the rule and applicability determination at T in both views. Later rules do not silently rewrite the basis of earlier decisions. | C5-AT-06, 07, 14, 15; GOV-01, GOV-06 | Project approval matrix, reserved matters and applicability rules are not supplied by the product design files. | DESIGN-RESOLVED; project rule is SOURCE-DEPENDENT. |
| C5-M13 | AuthorityExercise and single-step decision | The actual individual exercising authority is separately recorded from grant issuer/delegators. MVP supports one authorised individual as decision-maker for a decision. The exact grant and verification context are captured with the decision. Delegation may still be part of that individual's authority chain. | C.5 v0.2 §§9–10; v0.3 §§12–13; AD-3 §§1–5 | `AuthorityExercise`; `ReviewDecision`; actual individual; account and binding; selected grant; decision target/revision; matter and scope; decision occurrence/record times; verifier/result; delegation chain; source and reasons. | Reconstruct the decision-maker and exact authority basis from the frozen decision content; do not infer from current grants, memberships or accounts. | C5-AT-01–05, 18; GOV-01, GOV-04 | A project rule requiring more than one decision-maker cannot be represented as satisfied by the MVP single-step capability. | DESIGN-RESOLVED within AD-3 scope. |
| C5-M14 | Frozen authority context in decision snapshot | Capture the authority exercise atomically with the decision and include it in the canonical snapshot digest and independent export. Preserve selected and considered facts, verification result, sources, unknowns, conflicts and exclusions. Later changes must not mutate the snapshot. | C.5 v0.2 §§2.1, 9.2–9.4; v0.3 §13; AD-3 §§2, 5; existing M1 decision-basis pattern | Immutable authority-exercise payload or equivalent; identity/account attribution; membership/role facts; authority requirement; grant and scope; validity/lifecycle; delegation chain; source versions; verification result/verifier/time; explicit unknowns/exclusions; snapshot digest. | Historical decision reconstruction reads the frozen snapshot, not current mutable domain records. Export remains identical in decision content after later identity, membership, grant or delegation changes. | C5-AT-18; existing decision-snapshot/reconstruction tests; GOV-01, GOV-05; EVD-04 | Exact technical capture mechanism and schema are implementation design, but required payload semantics are specified. | DESIGN-RESOLVED. |
| C5-M15 | As Known Then / As Now Understood | As Known Then includes relevant facts only where recorded_at ≤ T. As Now Understood includes reliable events with occurred_at ≤ T even if recorded later, while showing later recorded_at. Effective validity is evaluated separately. Both boundaries are inclusive and offset-aware times are normalised to UTC while source context is retained. | HIS-01 accepted semantics; C.5 v0.2 §8; v0.3 §§12–14; LOGICAL_ARCHITECTURE §11 | All membership, role, binding, grant, delegation and disposition events with occurred_at, recorded_at, effective interval, time_quality, source and correction links. | Produce two distinct and labelled reconstructions. Unknown or incomplete history is explicit; missing records are not evidence of absence. | C5-AT-16, 17, 18; HIS-01 ten-question oracle Q8–Q9 | Reliability policy for event time and source evidence must be applied; unknown reliability remains unknown. | DESIGN-RESOLVED. |
| C5-M16 | Permission/authority separation | Application permission controls whether an account may perform an operation. Approval authority controls whether an individual may bind a decision. Neither implies the other. Administrator access does not itself confer technical approval authority. | C.5 v0.2 §§3, 9; v0.3 §§3, 13–14; LOGICAL_ARCHITECTURE §9; MVP_V3_ACCEPTANCE_CRITERIA §K GOV-03, GOV-04 | Authenticated account and permission decision; individual attribution; authority grant/exercise; segregation rule where configured; denied-attempt audit/domain record as required by implementation. | Reconstruct both permission and authority outcomes independently. An administrator without a grant cannot approve; a grant holder without operation permission cannot bypass access control. | C5-AT-19, 20; GOV-03, GOV-04; NEG-02 | Project-specific segregation-of-duties rules and permission policy must be configured. | DESIGN-RESOLVED; rule content is SOURCE-DEPENDENT. |
| C5-M17 | Single-step MVP boundary and extensibility | One authorised individual is the MVP decision-maker. Multi-party, sequential, concurrent, joint-signature and other multi-approver workflows are deferred. Do not build or claim those features. If an applicable project instrument requires multiple approvers, the MVP must not mark the requirement as fully satisfied by one person's decision. Keep identity, grant and exercise foundations extensible. | Owner-approved AD-3 §§1–8; v0.3 updated register and PR #11 owner record | One decision-maker per MVP AuthorityExercise; source approval rule and any unsupported multi-party requirement recorded as unresolved/unsupported; no multi-approver workflow entities or orchestration. | Export shows the one individual and source-defined requirement. It must not imply that a single-step decision discharges a multi-party obligation. | AD3-SCOPE-01 (new); C5-AT-14/15 reinterpreted below | Project-specific approval cardinality still comes from the project instrument. | DESIGN-RESOLVED for product scope; multi-party capability DEFERRED BY AD-3. |

---

## 3. Acceptance-test disposition

The v0.3 register defined C5-AT-01 to C5-AT-20. The owner-approved AD-3 decision changes how the former multi-party tests are applied:

| Test | Matrix treatment | Expected result |
|---|---|---|
| C5-AT-01 to C5-AT-13 | Retain | Execute the v0.3 setup and expected result without weakening the negative/unknown outcomes. |
| C5-AT-14 — source rule requires two distinct approvers | **Retain as an MVP boundary/negative test, not a multi-party workflow test.** | The MVP must not represent one person's decision as satisfying the two-approver requirement. Return unsupported/blocked or incomplete for the required approval obligation. No multi-party orchestration is built. |
| C5-AT-15 — no approval cardinality rule is available | **Retain with clarified interpretation.** | Do not invent a project approval matrix or infer that AD-3 is the project's contractual rule. Preserve the product's one-person decision capability, but mark project-level cardinality/applicability unknown where it is material. |
| C5-AT-16 to C5-AT-20 | Retain | Execute as written in v0.3; include AD-3's single-step scope and identity/account separation. |
| AD3-SCOPE-01 | Add | A single authorised individual can make and preserve an MVP decision; no multi-party, sequential, concurrent or joint-signature workflow capability is exposed or claimed. A project rule requiring such capability is not silently treated as met. |

The matrix tests are **design acceptance tests only**. None is claimed as executed in application code or CI.

---

## 4. Source-to-requirement mapping

| Source | Authority in this matrix | Does not establish |
|---|---|---|
| C.5 original design proposal | Original domain concepts and initial membership/authority/delegation structure. | Final owner-approved semantics or project-specific authority. |
| C.5 Design Refinement v0.2 | Detailed identity, account binding, role occupancy, grant, scope, delegation, time and snapshot rules. | Operational identity-proofing policy or real project authority instruments. |
| C.5 Design Resolution Register v0.3 | Resolution of eight design questions, safe outcomes, C5-AT-01–20 and source-dependent matters. | Any real project's approval matrix or authority grant. |
| Owner Decision AD-4 | Controlled Pending/Verified/Disputed/Revoked identity-binding lifecycle; evidence-based verification; append-only status history; safe unknown behaviour. | A project's actual identity evidence standard or the individuals authorised under its policy. |
| Owner Decision AD-3 | Single-step approval is the MVP capability; multi-party patterns deferred; foundations remain extensible. | A project's contractual approval cardinality or authority of any individual. |
| MVP_V3_ACCEPTANCE_CRITERIA §K (GOV-01–06) | Product-level governance acceptance obligations: valid grant, bounded delegation, configured segregation, permission/authority separation, historical membership/authority, configured participant actions. | Holder semantics, validity interpretation, precedence, identity proofing or actual project rules. |
| LOGICAL_ARCHITECTURE §9 and §11 | Permission/authority distinction; decision basis, grant/delegation context; two historical views. | Specific joint-approval rules or actual authority instruments. |
| MVP_V3_ENTITY_REVIEW §4 | Original entity assessment and essential status of ApprovalAuthority. | Final implementation schema. |
| VALIDATION_REPORT §§5–6.2, 10, 15 | Historical oracle questions and conditional governance gaps, including client reserved matters/countersignature and source-dependent precedence. | Which conditional gaps apply to a real target project. |
| HIS-01 accepted semantics and C.5 owner decisions | Event/record/effective-time distinction, inclusive boundary, attribution preservation, AD-3 single-step approval and AD-4 controlled identity binding. | Reliability of a real source not yet supplied. |

---

## 5. Unresolved dependency register

These are not permissions for the software to invent rules. Each must remain visible and produce an unknown, incomplete, ambiguous or unsupported result where material.

| ID | Dependency | Required authoritative input | Safe behaviour while absent | Does it block the core domain model? | Does it block a positive project-specific authority result? |
|---|---|---|---|---|---|
| C5-UD-01 | Project identity evidence and verifier policy | Project identity policy defining acceptable evidence, authorised verifiers/administrators, dispute handling and reassignment controls. | Binding remains Pending; no positive attribution or authority verification based on it. | No. | Yes, wherever identity is material. |
| C5-UD-02 | Project membership prerequisite | Contract, appointment, project governance rule or explicit configuration stating when membership is a condition. | Membership remains separately reconstructible; prerequisite = unknown, not not_required. | No. | Yes, where membership is material. |
| C5-UD-03 | Named designation for role grant | Grant instrument or approval rule stating whether the role holder must also be individually designated. | Require evidenced role occupancy; if source condition cannot be determined, do not positively verify. | No. | Yes, where the condition may apply. |
| C5-UD-04 | Ambiguous validity wording | Source-defined interpretation or authorised, attributable interpretation of the particular instrument. | Boundary unresolved; no positive verification at disputed boundary. | No. | Yes, at the disputed boundary. |
| C5-UD-05 | Conflicting grant precedence | Explicit precedence rule in contract/delegation/approval instruments or an authorised disposition. | Show all candidates; ambiguous/unresolved; no automatic winner. | No. | Yes, where grants conflict. |
| C5-UD-06 | Parent suspension/revocation effect on child grant | Parent instrument's express cascade rule or an authorised disposition for the child. | Child authority unresolved until effect is established. | No. | Yes, for affected child grant. |
| C5-UD-07 | Project approval matrix, reserved matters and cardinality | Approved project approval matrix, contract, appointment or reserved-matters schedule. | Do not infer project approval obligations from AD-3. If multi-party is required, mark unsupported/blocked by MVP. | No. | Yes, for project-level decision compliance. |
| C5-UD-08 | Segregation-of-duties rules | Project-specific segregation rule and roles/actors to which it applies. | No invented universal separation rule; where a configured rule is required but absent, result is unknown. | No. | Yes, where segregation applies. |
| C5-UD-09 | Role and organisation source of truth | Approved organisation chart, appointment/role instrument or project membership evidence with effective dates. | Role occupancy unknown/unverified if reliable history is absent. | No. | Yes, for role-based grants. |

### Dependency classification

- **Product-model dependencies:** none of C5-UD-02 to C5-UD-09 requires a new universal authority hierarchy or a new approval-workflow engine. The model can represent source, scope, time, uncertainty and disposition.
- **Critical operating-policy dependency:** C5-UD-01 must be resolved or explicitly implemented as a controlled, unverified/pending identity-binding process before the system may make positive individual-attribution claims.
- **Project configuration dependencies:** C5-UD-02 to C5-UD-09 are supplied by each project's authoritative instruments. Their absence must block a positive result only where the missing rule is material; it need not prevent implementing the generic records and safe-state logic.

---

## 6. Design gate assessment

### 6.1 Sufficiently deterministic elements

The following rules are sufficiently defined for an implementation design and deterministic oracle:

- stable individual identity is separate from authenticated account;
- account binding is time-aware and does not confer authority;
- membership and role occupancy are distinct from authority;
- role-holder and combined-holder semantics are explicit;
- grants have immutable content, typed scope and separate validity/lifecycle history;
- validity boundaries preserve source precision and ambiguity;
- overlapping grants do not trigger an invented precedence hierarchy;
- delegation is a complete, validated parent-to-child chain;
- parent-event effects are source-defined or remain unresolved;
- authority requirement is required / explicitly not_required / unknown;
- AuthorityExercise and its authority basis are frozen with the decision;
- As Known Then and As Now Understood use separate record/occurrence semantics;
- permission and authority are independently evaluated;
- AD-3 fixes the MVP to one decision-maker and defers multi-party approval.

### 6.2 Remaining source-dependent inputs

AD-4 resolves the product-level design question: the MVP records identity bindings with Pending, Verified, Disputed and Revoked states; status transitions are separately attributable and time-aware; and an unverified or disputed binding cannot support positive identity attribution or authority verification. This is now an accepted product design rule, not an open product-model dependency.

C5-UD-01 remains a project-configuration dependency: each deployment/project must supply an identity policy that identifies acceptable evidence and the actors authorised to verify, dispute, resolve or revoke bindings. Until that policy is configured and its checks are met, a binding remains Pending and no positive attribution may be asserted. The product must not infer that platform administration or account possession confers identity-verification authority.

The other dependencies (membership prerequisites, named designation, ambiguous validity, grant precedence, parent/child delegation effects, approval rules and segregation) are likewise supplied by authoritative project instruments. They do not require the product to invent universal rules. Where a missing rule is material, the result remains unknown, incomplete, ambiguous or unsupported.

### 6.3 Gate conclusion

**C.5 is design-complete for the agreed MVP domain scope and sufficiently deterministic to proceed to a separately authorised implementation work package.**

The design baseline now fixes:
- stable individual identity and distinct account binding;
- controlled identity-binding states and append-only status history;
- membership and role occupancy distinct from permission and authority;
- immutable authority grants, typed scope and dated lifecycle;
- explicit source-dependent handling of conflicting grants and delegation effects;
- single-step approval under AD-3;
- frozen AuthorityExercise context within the decision snapshot;
- both historical reconstruction views and explicit unknown/incomplete outcomes.

This is a design-gate conclusion only. It does not authorise implementation. A separate explicit Project Owner authorisation is still required before application models, migrations, APIs, tests or CI work begins. The implementation plan must include project-configurable identity policy and must default bindings to Pending when no policy/evidence basis is available.

No project-specific authority grant or approval matrix is assumed. No real project may receive a positive authority result from synthetic fixtures.

---



## 6.4 AD-4 identity-binding acceptance tests

The following tests supplement C5-AT-01–20. They are design acceptance expectations and have not been executed in application code or CI.

| Test | Setup | Expected result |
|---|---|---|
| C5-AT-21 | An account authenticates successfully but has no binding to an IndividualIdentity | Authentication is recorded as account use only; no individual attribution is inferred. |
| C5-AT-22 | A binding is Pending because no applicable identity policy or sufficient evidence is available | Binding remains Pending; individual attribution and dependent authority verification remain unknown/unverified. |
| C5-AT-23 | A binding is promoted to Verified | Promotion is refused unless an applicable identity policy, authorised verifier, sufficient evidence references and attributable verification decision are present. |
| C5-AT-24 | A binding is Disputed | Positive attribution and dependent authority verification are blocked while the dispute remains unresolved. |
| C5-AT-25 | A Verified binding is later Disputed or Revoked | New reliance is blocked as applicable; prior binding/status history and frozen decision snapshots remain unchanged. |
| C5-AT-26 | A binding status changes | A separate event preserves prior/new status, actor, reason, evidence, policy basis, occurred_at, recorded_at and effective time where applicable. |
| C5-AT-27 | A binding/status event occurred before T but was recorded after T | Excluded from As Known Then; included in As Now Understood only where occurrence is reliable, with later recorded_at displayed. |
| C5-AT-28 | An account is later bound to a different individual | Earlier acts remain attributed only where the earlier binding is independently supported; no transfer to the later account holder. |

## 7. Governance and status

Unchanged:

- WP-02 remains frozen.
- HIS-01 remains NOT PASSED.
- HIS-02 remains NOT PASSED.
- P5-T01 remains BLOCKED.
- Acceptance criteria remain unchanged.
- MVP readiness remains unestablished.
- PR #11 remains a design-only pull request pending owner review and any separately authorised merge.
- No C.5 application implementation, migrations, APIs, CI acceptance or production authority verification is claimed.
- This matrix does not authorise implementation.

**Design-gate recommendation:** accept C.5 as design-complete for the agreed MVP scope. The remaining project-specific dependencies must be handled as configuration/source inputs, with unknown, incomplete, ambiguous or unsupported outcomes wherever material. Any implementation work requires a separate explicit Project Owner authorisation.
