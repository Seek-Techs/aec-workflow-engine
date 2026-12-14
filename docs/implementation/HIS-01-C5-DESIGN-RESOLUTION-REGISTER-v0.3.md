# HIS-01.C.5 — Design Resolution Register v0.3

**Work package:** HIS-01.C.5 — ProjectMembership and ApprovalAuthority History  
**Repository:** Seek-Techs/aec-workflow-engine  
**Status:** Proposed design resolution for owner review; not implementation approval  
**Baseline:** AEC-MVIS-001 v0.1; WP-02 frozen; HIS-01.A/B accepted  
**Supersedes:** No prior design record. This register supplements, and does not replace, the v0.2 refinement.  
**Scope:** Resolve system semantics where they can be defined safely; map governance questions to existing project criteria/instruments; retain matters for which no authoritative rule has been supplied.

---

## 1. Purpose and decision discipline

The Project Owner has accepted the C.5 identity foundation and the refined design direction. This register reviews the eight outstanding questions in v0.2 §11.

Each question receives one of three treatments:

- **Defined design semantic:** the system rule can be stated without inventing project-specific authority.
- **Mapped to governing source:** an existing project baseline identifies the governing criterion or decision point, but the substantive project rule must come from an authorised instrument.
- **Retained unresolved:** no supplied source establishes the answer. The system must expose the uncertainty and must not infer a result.

This document does not create a contract term, delegation instrument, approval matrix, appointment, or legal interpretation. The uploaded MVP v3 documents are proposed product-baseline artefacts, not project-specific authority instruments. No real project authority instruments were supplied for this review.

## 2. Accepted identity foundation — retained unchanged

The following owner-accepted principle remains part of the C.5 baseline:

- `IndividualIdentity` is the stable domain identity of a person.
- `IndividualAccountBinding` records a separate, time-aware relationship between an individual and an authenticated account.
- `ProjectMembership`, `ApprovalAuthority`, and `AuthorityExercise` are anchored to the individual identity.
- Account binding does not itself create project membership, application permission, or approval authority.
- Account deactivation, replacement, or reassignment must not erase or silently transfer historical attribution.
- Where the historical account-to-individual mapping is not reliably established, reconstruction returns unknown/incomplete attribution.

The account-binding evidence and administration procedure remain unresolved; acceptance of the identity separation principle is not acceptance of a particular identity-proofing process.

## 3. Resolution summary

| Ref. | Question | Treatment in v0.3 | Design outcome |
|---|---|---|---|
| C5-Q1 | Role-holder semantics | Defined semantic; instrument may impose stricter condition | A role grant is exercisable only by a person whose matching role occupancy is evidenced at the decision time. Separate named designation is required only where the instrument says so. |
| C5-Q2 | Combined holder semantics | Defined semantic | “Named individual acting in role” is conjunctive: both identity and role occupancy must match. Alternative bases are represented separately, not inferred from a combined basis. |
| C5-Q3 | Membership prerequisite | Mapped; project rule unresolved | No universal membership prerequisite. Apply one only where an applicable governing rule explicitly requires it. |
| C5-Q4 | Validity end boundary | Defined representation semantic; ambiguous source wording unresolved | Preserve source precision and timezone. Use explicit inclusive/exclusive boundary semantics; never guess ambiguous date-only wording. |
| C5-Q5 | Overlapping grants | Defined safe system behaviour; project precedence unresolved | Show all candidates. No automatic winner. Preserve the grant selected for an exercise; contradictory or unresolved terms produce ambiguity. |
| C5-Q6 | Parent suspension/revocation | Mapped; instrument-dependent | No inferred cascade. Require a source rule or explicit authorised disposition; until then affected child authority is unresolved. |
| C5-Q7 | Joint signatures / cardinality | Mapped to existing open decision; MVP scope unresolved | Model only explicit approval rules. Do not assume one signer or multiple signers. AD-3 remains open pending owner scope decision. |
| C5-Q8 | Identity/account mapping source | Retained unresolved | Require attributable, time-bounded evidence and authorised administration; evidence sufficiency and administrator authority need an approved policy. |

## 4. C5-Q1 — Role-holder semantics

### Defined design semantic

A role-based grant identifies an organisational role in a defined project and organisation context. It is not exercisable by a person merely because their current job title resembles the role label.

At the decision occurrence time, the system must establish:
1. the exact role and organisation context named by the grant;
2. the individual identity of the person acting;
3. a reliable historical role-occupancy record for that individual covering the decision time;
4. any additional holder condition stated in the grant or applicable governance rule.

A separate named designation is **not a universal prerequisite** for a role-based grant. It becomes mandatory only where the source instrument requires nomination, appointment, or individual designation. If the instrument does require it, the designation itself must be preserved as a time-bounded, attributable fact.

If role occupancy or a required designation cannot be established, the authority result is unknown/unverified, not verified.

### Source mapping

- `GOV-01` requires a grant valid for matter, scope and date.
- `GOV-05` requires membership and authority history to be retrievable as at any date.
- LOGICAL_ARCHITECTURE §9 distinguishes operational permission from authority and describes authority as a dated grant with matter and scope.

These criteria support historical role/authority verification but do not establish a real project's appointment method or whether a role requires a separately named holder.

## 5. C5-Q2 — Combined holder semantics

### Defined design semantic

The holder-basis discriminator has three distinct meanings:

1. **Named individual:** the identified individual is the holder.
2. **Organisational role:** an eligible occupant of the specified role and organisation context may exercise the grant, subject to the instrument.
3. **Named individual acting in specified role:** both conditions must be satisfied by the same person at the decision time.

The third meaning is conjunctive. It must not be interpreted as “named person OR role occupant”.

Where an instrument intends two alternative permitted holder bases, represent them as two explicit holder bases or grants, linked to the same source instrument where appropriate. Do not overload the combined value with OR semantics.

### Required validation outcomes

- Named individual matches, role occupancy absent: combined basis fails/unverified.
- Role occupancy matches, named individual differs: combined basis fails/unverified.
- Both match at decision time: holder-basis check may pass, subject to all other authority checks.
- Historical identity or role evidence incomplete: unknown/incomplete.

This is a data-meaning decision, not a claim that any particular project instrument uses a combined holder.

## 6. C5-Q3 — Project-membership prerequisite

### Defined default

Project membership is not a universal precondition for exercising an approval grant. Membership, role occupancy, and approval authority remain separate facts.

A project-specific rule may require active membership, membership in a specified organisation, or another participation condition. If so, the system must preserve:
- the exact rule and revision;
- its project and decision-category applicability;
- the required membership condition;
- the determination made at decision time;
- the result and evidence relied upon.

The absence of a configured rule is **unknown**, not proof that membership is unnecessary. The system must not silently convert missing configuration into `not_required`.

### Source mapping and open matter

- `GOV-01` requires a valid authority grant.
- `GOV-04` says operational permission does not confer approval authority.
- `GOV-05` requires historical membership and authority.
- LOGICAL_ARCHITECTURE §9 separates permission from authority.

None of these establishes a universal membership prerequisite. A project contract, appointment, governance plan, or approval matrix must supply any additional membership condition. Until then, membership remains independently reconstructed and the prerequisite determination is `unknown` unless an explicit rule establishes otherwise.

## 7. C5-Q4 — Validity interval and end boundary

### Defined representation semantic

The data model must preserve:
- source-stated start and end values;
- whether each boundary is date-only or date-time;
- source timezone or governing project timezone where established;
- the interpreted comparison boundary;
- the interpretation rule and its source;
- any uncertainty in the source wording.

For unambiguous date-time instruments:
- start is inclusive;
- an explicitly stated “until” instant is represented according to the instrument's wording (inclusive or exclusive), not silently normalised.

For an unambiguous date-only instrument:
- “valid through [date]” means the full stated local calendar date is included. Internally it may be represented as an exclusive boundary at the start of the following local calendar day, while preserving the original date-only source value and timezone.
- “expires at the start of [date]” means that date is excluded from the validity interval.
- “expires on [date]” without further wording is not assigned an interpretation by software. It is unresolved until an authorised interpretation or instrument rule is recorded.

Do not convert a date-only value to midnight UTC. Preserve daylight-saving/timezone rules where relevant; compare normalised instants only after the source timezone and boundary interpretation are established.

### Historical evaluation

Evaluate the grant against the decision's `occurred_at` time and the applicable lifecycle events. Do not substitute `recorded_at` for effective validity. If precision or timezone is insufficient to determine whether the grant was valid at the decision instant, return unknown/ambiguous.

### Source mapping

HIS-01's event/record/effective-time separation and the C.5 v0.2 §§5 and 8 support this representation. No supplied project instrument defines a universal end-boundary convention. The source wording governs.

## 8. C5-Q5 — Overlapping grants and conflicts

### Defined safe system behaviour

The system must not choose a winning grant using recency, specificity, named-person status, role status, or delegated status unless an applicable source rule explicitly establishes that precedence.

For a historical query, return every candidate grant with:
- holder basis and holder evidence;
- scope match result;
- effective interval result;
- lifecycle state as reconstructed in the selected historical view;
- delegation-chain result;
- source instrument and any conflict/overlap indicator.

For an actual authority exercise:
- preserve the exact grant or grants selected;
- validate each selected grant independently against the decision matter, scope, holder, time and delegation path;
- apply any explicit precedence, reserved-matter, exclusivity, or cumulative-authority rule from the governing source.

Where two applicable grants contain contradictory terms and no source resolves the conflict, return `ambiguous` / `unresolved`. Do not mark authority verified merely because at least one candidate appears valid.

Multiple compatible grants do not by themselves prove that multiple approvals are required. Cardinality comes from an explicit approval rule.

### Source mapping

- `GOV-01` supplies the matter/scope/date validity criterion.
- `GOV-03` requires configured segregation of duties.
- LOGICAL_ARCHITECTURE §9 requires the grant and delegation path to be recorded.
- VALIDATION_REPORT §10 XG-08 says a precedence rule is conditional on the contract defining one; the system records rather than infers it.

No supplied source defines a universal precedence hierarchy.

## 9. C5-Q6 — Parent suspension or revocation and child grants

### Defined safe system behaviour

A parent grant's suspension or revocation must not silently rewrite the child grant's own historical record. Nor may the system assume that a child remains exercisable without examining the governing delegation instrument.

The system must:
1. preserve the parent event and its occurrence, record and effective times;
2. identify child grants in the delegation chain that may be affected;
3. find an explicit source-defined cascade rule, if one exists;
4. otherwise require an attributable disposition by an actor whose authority to make that disposition is independently established;
5. preserve the disposition, its source, effective time, record time, actor and rationale.

Until a source rule or valid disposition resolves the effect, the affected child grant is `unresolved` for authority verification. It must not be treated as verified.

The historical query must apply the source-defined effect only from its effective time and must preserve later-recorded dispositions under the two HIS-01 views. No retroactive mutation of an earlier decision snapshot is permitted.

### Source mapping

C.5 v0.2 §7 already requires explicit disposition or a source-defined rule. GOV-02 requires dated, bounded, traceable delegation. The supplied baseline does not specify a cascade rule.

## 10. C5-Q7 — Joint signatures, approval cardinality and sequence

### Existing source mapping

This is an existing product-scope question, not a matter that can be settled by the C.5 data model alone:

- LOGICAL_ARCHITECTURE §15, AD-3 explicitly leaves single-step versus sequenced multi-party approval open.
- VALIDATION_REPORT §15 identifies approval sequence as a Project Owner decision.
- VALIDATION_REPORT §6.2 notes reserved matters, countersignature and multi-step client approval are not representable in the earlier model.
- `GOV-03` requires configured segregation of duties, but does not define the required approval sequence or number of signatories.
- `GOV-06` requires configured contractor, consultant and client actions, but does not settle cardinality.

### Safe design constraint

The authority model and decision snapshot must be capable of preserving an explicit approval rule where one exists, including:
- required number of distinct individuals;
- required roles or authority bases;
- whether approvals are concurrent or sequential;
- any order or prerequisite;
- segregation-of-duties constraints;
- the exact decision/approval instances satisfying each requirement.

However, C.5 must not invent a general joint-signature requirement or assume that one signature is sufficient for every decision category.

### Status

**Retain unresolved for MVP scope.** The Project Owner must decide which approval patterns the MVP must support. For each real project, the governing contract, delegation schedule, approval matrix or reserved-matters schedule supplies the substantive rule. Until configured and applicable, the required cardinality is `unknown`, not one by default.

## 11. C5-Q8 — Evidence for identity/account binding and authorised administration

### Accepted principle retained

The system must distinguish the stable individual from the authenticated account and preserve the historical binding. This is accepted and is not reopened.

### Minimum design requirements

An account-binding record should be attributable and time-aware and preserve, as applicable:
- stable individual identity;
- immutable account/provider subject identifier (not merely a mutable username);
- authentication provider or account issuer;
- effective start and end of the binding;
- event occurrence and system record times;
- evidence type and exact evidence reference;
- who asserted the relationship;
- who verified or authorised it;
- verification/approval outcome and reason;
- correction, suspension, unbinding or replacement history.

The same account must not be silently reassigned from one individual to another. A new binding or explicit correction event must preserve the prior relationship and its historical interval.

A self-asserted profile name or current display name alone is not sufficient evidence of historical identity. If evidence is absent, conflicting, or does not cover the relevant time, reconstruction returns unknown/incomplete.

### Retained unresolved governance questions

No supplied source establishes:
- which identity documents, organisational records, or identity-provider attestations are sufficient;
- whether one or more independent checks are required;
- which project or platform role may create, verify, suspend or correct bindings;
- whether an external identity administrator is recognised;
- how disputed identity mappings are escalated.

These require an approved identity and access-administration policy. Do not infer that a platform administrator has authority to certify a person's real-world identity merely because they can administer accounts.

## 12. Historical reconstruction requirements for both views

The C.5 implementation must apply the established HIS-01 semantics without collapsing event time, record time and effective validity.

For query instant T:

### As Known Then
- Include membership, grant, delegation, account-binding and disposition events only where `recorded_at <= T`.
- Reconstruct state using only facts recorded by T.
- Exclude later-recorded corrections or back-entered events, even if their occurrence/effective time is earlier.
- Report incomplete attribution/authority where the evidence available by T was insufficient.

### As Now Understood
- Include reliable events whose `occurred_at <= T`, even if recorded after T.
- Evaluate membership, account-binding and grant validity using their separate effective intervals.
- Preserve and display the later `recorded_at`.
- Do not imply that a later-recorded event was known to the project at T.
- Where occurrence time, effective interval, identity mapping or source reliability is unknown, return unknown/incomplete rather than infer a state.

For both views:
- use offset-aware timestamps and normalise instants to UTC for comparison;
- retain source timezone, date-only precision and time-quality;
- preserve actor identity even where an account or membership later becomes inactive;
- never infer authority from a role label, current membership, current username, or present-day grant state;
- never infer absence of authority from missing history.

## 13. AuthorityExercise and decision-snapshot minimum

The decision must preserve an immutable authority-exercise basis, captured atomically with the decision and included in the canonical snapshot digest and independent export.

At minimum, preserve:
1. actual `IndividualIdentity`;
2. authenticated account identifier and the historical `IndividualAccountBinding` relied upon, where known;
3. identity-attribution result and any unknown/incomplete reason;
4. membership and role-occupancy records relied upon;
5. authority requirement rule, revision, applicability and determination (`required`, `not_required`, or `unknown`);
6. selected grant(s), exact grant content, holder basis and source instrument/version;
7. scope dimensions and each comparison result;
8. effective validity and lifecycle facts considered;
9. complete root-to-leaf delegation chain and each delegator's authority to issue the next grant;
10. any parent-event disposition relied upon;
11. joint-approval/cardinality rule and the approvals satisfying it, if applicable;
12. verification outcome, reason, verifier/service identity and verification time;
13. decision occurrence and record/capture times;
14. explicit unknowns, exclusions, conflicts and unresolved matters.

The exporter must answer Q8 from frozen decision content and the historical membership/authority timeline from preserved domain events. It must not rely solely on current membership, account, grant or role records. Later changes must not mutate the earlier snapshot.

## 14. Design acceptance tests added/clarified

The following expected outcomes are fixed before implementation. All synthetic fixtures must be labelled ILLUSTRATIVE.

| Test | Setup | Expected result |
|---|---|---|
| C5-AT-01 | Role grant; individual has matching role occupancy at decision time | Holder check passes, subject to other checks |
| C5-AT-02 | Role grant; current job title matches but historical role occupancy is absent | Unknown/unverified; never pass from current title |
| C5-AT-03 | Role grant with source-required named designation; designation absent | Unverified |
| C5-AT-04 | Combined individual-and-role grant; only one of the two conditions matches | Fail/unverified |
| C5-AT-05 | Two separate alternative grants/bases; one validates and one does not | Evaluate separately; no OR semantics inferred inside a combined basis |
| C5-AT-06 | No membership prerequisite rule exists in available project configuration | Membership is reconstructed; prerequisite result remains unknown, not silently not-required |
| C5-AT-07 | Explicit rule says membership is required and individual membership is inactive at decision time | Required condition fails |
| C5-AT-08 | Date-only instrument says “valid through 20 March” in established project timezone | 20 March is included; following local day is excluded |
| C5-AT-09 | Date-only instrument says “expires on 20 March” with no interpretive rule | Boundary unresolved; no verified result at disputed boundary |
| C5-AT-10 | Two overlapping compatible grants; no precedence rule | Both shown; no automatic winner; selected grant(s) must be explicitly recorded and validated |
| C5-AT-11 | Two contradictory applicable grants; no precedence rule | Ambiguous/unresolved; no verified authority |
| C5-AT-12 | Parent grant suspended; instrument expressly defines child effect | Apply source-defined effect from its effective time |
| C5-AT-13 | Parent grant suspended; no cascade rule or disposition | Child authority unresolved; not verified |
| C5-AT-14 | Decision rule requires two distinct approvers but only one approval exists | Approval requirement incomplete; decision not represented as fully approved |
| C5-AT-15 | No approval cardinality rule is available | Cardinality unknown; do not assume one |
| C5-AT-16 | Account binding was recorded after T but reliably occurred before T | Excluded from As Known Then; included in As Now Understood with later record time |
| C5-AT-17 | Account identifier has been reassigned and historical binding evidence is absent | Individual attribution unknown; never transfer prior acts to current account holder |
| C5-AT-18 | Later membership, role, grant or account change occurs after decision | Earlier authority snapshot and export remain unchanged |
| C5-AT-19 | Authority grant is valid but actor lacks permission to perform the application operation | Access denied; approval authority does not bypass operational permission |
| C5-AT-20 | User has operational administrator permission but no valid approval grant | May administer permitted access settings; cannot approve the engineering decision |

## 15. Source and governance mapping register

| Source | What it establishes | What it does not establish |
|---|---|---|
| MVP_V3_ACCEPTANCE_CRITERIA §K, GOV-01 | Grant valid for matter, scope and date; recorded with decision | Holder semantics, end-date interpretation, project-specific precedence |
| MVP_V3_ACCEPTANCE_CRITERIA §K, GOV-02 | Delegation dated, bounded and traceable | Parent cascade rule |
| MVP_V3_ACCEPTANCE_CRITERIA §K, GOV-03 | Configured segregation of duties enforced | Universal separation rule or approval sequence |
| MVP_V3_ACCEPTANCE_CRITERIA §K, GOV-04 | Operational permission does not confer authority | Identity proofing procedure |
| MVP_V3_ACCEPTANCE_CRITERIA §K, GOV-05 | Membership and authority retrievable historically | Specific membership eligibility rule |
| LOGICAL_ARCHITECTURE §9 | Permission and authority are separate; decision records grant and delegation path | Joint approval cardinality |
| LOGICAL_ARCHITECTURE §15, AD-3 | Single-step vs sequenced multi-party approval is open | The Project Owner's final MVP scope choice |
| VALIDATION_REPORT §6.2 | Client reserved matters/countersignature and segregation were not represented | Which such rules apply to the target projects |
| VALIDATION_REPORT §10, XG-08 | Precedence rule is conditional on the contract defining one | Any universal precedence hierarchy |
| VALIDATION_REPORT §15 | Approval sequence is a Project Owner decision | The actual approval matrix for a project |
| HIS-01 accepted semantics / C.5 v0.2 §§8–10 | Two historical views, separate event/record/effective times, Q8/Q9 responsibilities | Real-world authority instruments or identity administration policy |

The supplied artefacts are product design and acceptance materials. They are not substitutes for a signed contract, approved delegation schedule, project organisation chart, appointment letter, approval matrix, identity policy, or other authoritative project instrument.

## 16. Design exit assessment

### Resolved sufficiently for design

- Stable individual identity and account separation: owner accepted.
- Role occupancy evidence requirement: defined.
- Combined holder semantics: defined.
- Default membership treatment and unknown handling: defined.
- Validity boundary representation and ambiguity handling: defined.
- Overlapping-grant handling: defined.
- Parent suspension/revocation safe behaviour: defined.
- Both historical perspectives: defined.
- Frozen AuthorityExercise/decision snapshot content: specified.
- Deterministic acceptance tests: specified.

### Still requiring an authoritative source or owner decision

1. Project-specific membership prerequisites.
2. Any named-designation condition for a role grant.
3. Interpretation of ambiguous validity wording in a particular instrument.
4. Precedence between conflicting grants.
5. Parent-to-child suspension/revocation effects where the instrument is silent.
6. MVP approval cardinality and sequence (AD-3).
7. Identity-binding evidence standard and authorised administrators.

These open items do not require the system to guess. They can be represented as unresolved and block a positive authority-verification result wherever material.

### Gate conclusion

The design has a more complete and deterministic safe-behaviour specification, but **C.5 is not yet declared fully design-agreed or implementation-ready**. The remaining source-dependent matters and the MVP approval-sequence scope must be reviewed by the Project Owner or resolved through identified authoritative instruments.

No application implementation is authorised by this register.

## 17. Governance status

Unchanged:

- WP-02 frozen.
- HIS-01 NOT PASSED.
- HIS-02 NOT PASSED.
- P5-T01 BLOCKED.
- Acceptance criteria unchanged.
- MVP readiness unestablished.
- No C.5 application implementation, migrations, APIs, or CI acceptance is claimed.
- PR #11 remains a design-only pull request until separately reviewed and explicitly authorised for merge.

## 18. OQ-WP03-11 — WP02 source assertions and WP03 typed scope

**Question:** How should the four existing WP02 revision JSON fields relate to WP03 typed scope and unresolved source assertions without creating competing operative representations?

**Project Owner semantic direction:** APPROVED — WP03-§5-DEC-01 Option A, 8 December 2026.

### 18.1 Approved semantics

1. Preserve permitted_action, matter_conditions, subject_conditions and limits_conditions as immutable grant-revision content assertions.
2. Represent operative typed scope separately through ApprovalAuthorityScope, under the exact immutable ScopeSchemaVersion pinned to the parent revision.
3. Preserve valid but uninterpretable source assertions through UnresolvedScopeAssertion; preserve later attributable dispositions through UnresolvedScopeAssertionResolution.
4. An unresolved-only revision may remain unpinned. A mixed revision requires the exact schema pin for typed scope. Null pin, no typed rows or empty source JSON never means unrestricted scope.
5. An unresolved assertion cannot establish/extend authority, satisfy a required typed dimension, produce a positive scope match or evidence unrestricted scope. No silent conversion is permitted.
6. Resolution creates separately traceable typed scope under the exact immutable schema; the original unresolved assertion remains unchanged and retrievable.
7. Source mapping supports one-to-many and many-to-one only where source meaning supports it. Each mapping row is one ApprovalAuthorityScopeSourceMapping edge. Enforce uniqueness on (grant_revision_id, source_field_name, source_json_pointer, target_scope_id), rejecting duplicate edges without prohibiting supported cardinalities. Source and target must belong to the same project and exact grant revision.
8. Source locations use source_field_name and field-relative RFC 6901 JSON Pointer. Empty pointer means the named field root; missing pointer is not root. Reject malformed non-empty pointer syntax and escape tokens other than ~0/~1. Reject invalid/out-of-range array indexes, including non-canonical leading-zero indexes and '-' when resolving an existing array value. Structural errors are not unresolved source meaning and must not fall back to root.
9. Material discrepancies remain explicit and block positive scope interpretation until authorised disposition.
10. Do not introduce a general-purpose GrantScopeSourceAssertion entity unless a later evidenced design review demonstrates necessity.

### 18.2 Closure conditions

OQ-WP03-11 remains OPEN until evidence establishes all of the following:

- All five parent specifications consistently incorporate the approved semantics.
- WP03 definition distinguishes typed scope, unresolved assertions and immutable WP02 source assertions.
- Mapping cardinality, uniqueness, project/revision integrity, provenance and correction history are explicit.
- JSON Pointer root, missing, escaping, array-index and exact immutable-revision resolution semantics are controlled.
- Acceptance/test traceability covers schema-pin cases, unresolved preservation/resolution, mapping integrity, pointer handling and material-discrepancy blocking.
- Gatty1's R-03 uniqueness/integrity observation is carried into the controlled test baseline.
- BR-02 source-governance disposition of unrecovered WP03 source material — SATISFIED by formal Project Owner approval dated 11 December 2026. The source items remain UNRECOVERED; no missing source requirements/tests are reconstructed by inference.
- Cross-document review confirms no competing operative representation or contradictory parent wording remains.
- The Project Owner explicitly accepts closure. Closure does not itself authorise WP03 implementation.

### 18.3 Status

**CLOSED — Project Owner acceptance recorded 14 December 2026.**

The Project Owner reviewed the merged PR #26 harmonisation updates, post-merge verification evidence, approved DEC-01 and TECH-01, this Design Resolution Register, WP03 Readiness Assessment v0.3 and the independent review evidence. The Project Owner expressly accepted closure of OQ-WP03-11.

The approved semantic direction, source-preservation requirements, mapping requirements, unresolved-assertion handling and closure conditions are accepted as satisfactorily documented at the current baseline.

**Closure effective date:** 14 December 2026.  
**Closure authority:** explicit Project Owner decision in the project record.

This closure records satisfaction of the OQ-WP03-11 closure conditions and the Project Owner's required acceptance. It does not alter the approved semantics, reconstruct unrecovered source materials, or claim that planned WP03-HARM cases have been executed.

The closure decision does **not**:
- authorise WP03 implementation;
- freeze the WP03 definition;
- establish WP03 readiness; or
- grant implementation authority.

The governance status remains: WP03 definition **NOT FROZEN**; WP03 readiness **NOT READY**, pending a separate fresh readiness assessment; WP03 implementation **NOT AUTHORISED**. WP03-HARM-01–12 remain **PLANNED, NOT EXECUTED**.

No automatic backfill, deletion, overwrite, silent reinterpretation, coding, migration or implementation-test activity is authorised by this closure entry. A separate explicit Project Owner implementation authorisation remains mandatory after readiness reassessment.


## 19. Project Owner decision — C5-IMPL-03 Definition v0.2 — 14 December 2026

**Decision record:** `docs/decisions/DEC-C5-IMPL-03-OWNER-ACCEPTANCE-2026-12-14.md`.

The Project Owner made the following determinations:

1. AD-13 amendments incorporated — **APPROVED — YES**.
2. C5-MIG-04 scope preserved — **APPROVED — YES**. The implementation inventory must explicitly identify `UnresolvedScopeAssertion`, `UnresolvedScopeAssertionResolution` and `ApprovalAuthorityScopeSourceMapping`, together with associated integrity, traceability and history requirements.
3. Revised acceptance criteria and test boundary suitable — **APPROVED — YES**.
4. Proceed to a separate implementation-authorisation decision — **APPROVED — CONDITIONALLY YES**.

Definition v0.2 is accepted for governance purposes and may proceed to a separate WP03 implementation-authorisation consideration. This does not freeze the WP03 definition, establish WP03 readiness or authorise implementation. A separate readiness assessment and separate explicit Project Owner implementation-authorisation decision remain mandatory.

No coding, migrations or implementation-test activity is authorised. WP03-HARM-01–12 and TECH-01 T31-A–T31-G remain **PLANNED — NOT EXECUTED**.
