# HIS-01.C.5 — Implementation Plan v0.1

**Work package:** HIS-01.C.5 — ProjectMembership and ApprovalAuthority History  
**Repository:** `Seek-Techs/aec-workflow-engine`  
**Status:** OWNER-APPROVED CONTROLLING IMPLEMENTATION-PLANNING DOCUMENT — approved 2 December 2026  
**Planning authority:** Project Owner approval of C.5 implementation planning, 2 December 2026  
**Design baseline:** C.5 Design Acceptance Matrix v0.2; Design Resolution Register v0.3; owner decisions AD-3 and AD-4  
**Implementation baseline:** `main` at `259ed8202bef0e7783b6d4f6f461e9177dc787cf`, including the C.5 design baseline merged through PR #11 (`450b0095dac649d163dba03c0dc855b3ebfea0e2`) and the approved planning package merged through PR #12  
**Scope:** Plan implementation of the accepted C.5 MVP authority-history design. This document does not authorise application-code changes.

---

## 1. Purpose

This document is the controlling implementation-planning document for HIS-01.C.5. It translates the accepted design into an ordered, testable implementation work package.

The implementation objective is to demonstrate that the system can:

1. attribute a decision to a stable individual identity without inferring identity from account possession;
2. reconstruct that individual's project membership and role occupancy where relevant;
3. establish whether an applicable authority grant covered the individual, matter, scope and decision time;
4. validate any delegation chain without inventing permission or precedence rules;
5. preserve the exact authority context relied upon in the decision snapshot; and
6. reconstruct that context under both **As Known Then** and **As Now Understood**.

The work is implementation-led. It must not reopen the accepted conceptual model or add approval-workflow capabilities outside the agreed MVP.

## 2. Status and decision boundaries

### 2.1 Accepted planning baseline

The following are accepted design constraints for this work package:

- Stable `IndividualIdentity` is distinct from an authenticated account.
- `IndividualAccountBinding` is a separate, time-aware and evidence-based relationship.
- AD-4 binding states are Pending, Verified, Disputed and Revoked.
- Project membership, role occupancy, operational permission and approval authority remain distinct.
- Authority grants are dated, scoped, attributable and source-backed.
- Delegation is represented as a bounded parent-to-child grant relationship.
- Authority exercise is explicit and preserved with the decision.
- The MVP supports **one authorised individual making one decision** (AD-3).
- Both HIS-01 historical perspectives apply.
- Missing, unreliable or conflicting information remains explicit.

### 2.2 Separate gates

| Gate | Meaning | Current status |
|---|---|---|
| C.5 design gate | Accepted domain semantics and safe outcomes | Complete |
| C.5 implementation planning | Define implementation sequence, interfaces and tests | Authorised |
| C.5 plan review | Technical review and owner approval of this plan | Approved 2 December 2026 |
| C.5 implementation authorisation | Separate permission to change application code, migrations, APIs and tests | Granted by Project Owner, 2 December 2026 |
| C.5 implementation verification | Code, automated tests, CI and reconstruction evidence | Not started |
| C.5 acceptance | Formal assessment against the accepted design and evidence | Not assessed |

Approval of this plan originally authorised completion of the supporting planning package only; it did not itself authorise application-code, migration, API or implementation-test changes. The Project Owner subsequently granted that separate implementation authorisation on 2 December 2026 by approving commencement of C5-IMPL-01. Neither approval passes HIS-01, HIS-02, P5-T01, the MVP acceptance criteria or overall MVP readiness.

## 3. Governing sources and scope control

The implementation must remain consistent with:

1. C.5 Design Acceptance Matrix v0.2.
2. C.5 Design Resolution Register v0.3.
3. C.5 refinement v0.2.
4. AD-3 — Single-Step Approval for MVP.
5. AD-4 — Controlled Identity-Binding Lifecycle.
6. HIS-01.B accepted historical primitives and timestamp semantics.
7. Existing M1 evidence, decision-snapshot and independent decision-reconstruction implementation.
8. MVP v3 acceptance criteria, particularly GOV-01–GOV-06, as product acceptance obligations.
9. MVP v3 entity review and logical architecture, as baseline design sources.
10. Validation Report historical-reconstruction oracle and governance findings.

The C.5 design package was merged through PR #11 (merge commit `450b0095dac649d163dba03c0dc855b3ebfea0e2`). The approved implementation-planning package was subsequently merged through PR #12 (merge commit `259ed8202bef0e7783b6d4f6f461e9177dc787cf`). The design and planning baselines remain separate review units in repository history.

### 3.1 Included

- Individual identity and account binding.
- Identity-binding policy reference and controlled lifecycle.
- Project membership and role occupancy history.
- Approval authority grants, scope, validity and lifecycle.
- Delegation and sub-delegation history.
- Authority verification service.
- AuthorityExercise and decision snapshot integration.
- Historical reconstruction under both views.
- Export and offline verification implications.
- Executable C5-AT-01 through C5-AT-28 and integration tests.

### 3.2 Explicitly excluded

- Multi-party, joint-signature, sequential or concurrent approval workflows.
- General approval-chain orchestration.
- Automatic authority precedence or universal grant hierarchy.
- Invented membership prerequisites, role appointments, identity-proofing standards or delegation rules.
- Automatic cascade of parent suspension/revocation to child grants where no governing rule exists.
- Retrospective rewriting of decisions or snapshots.
- A general-purpose generic event store replacing domain-owned history.
- Production identity-provider federation, enterprise SSO or external organisation-directory integration unless separately authorised.
- A production security/compliance certification claim.

## 4. Existing implementation baseline

The current `main` implementation provides a foundation that C.5 should extend rather than replace.

| Existing component | Current capability | C.5 implication |
|---|---|---|
| `ReviewDecision` | Immutable decision record with project, exact target and revision, decision kind/outcome, Django user, occurred and recorded times. Authority status remains `not_implemented`. | Extend through a controlled service; preserve compatibility with existing decisions. |
| `DecisionBasisSnapshot` | Immutable decision context JSON and snapshot hash. | Add frozen authority context without depending on live authority tables during export. |
| `DecisionBasisItem` | Immutable evidence basis items with captured evidence/link state. | Preserve existing evidence snapshot behaviour. |
| `record_decision_with_basis` | Atomic decision plus evidence-basis recording. | Introduce an authority-aware recording service or a safely extended service with explicit compatibility behaviour. |
| `build_decision_reconstruction_package` | Builds an export from frozen decision snapshot and basis items. | Extend package version/schema to include frozen authority exercise context. |
| `HistoricalAttributionMixin` / `HistoricalEventMixin` | Shared abstract fields and guards for actor attribution, project scope and historical times. | Reuse these primitives where their semantics fit; do not duplicate timestamp conventions. |
| Existing history models | Immutable revisions and events for document/requirement, observation/action, submissions/responses and verification attempts. | Follow established project-scoped, domain-owned history patterns. |
| `VerificationAttemptEvidence` | Captures exact evidence/link facts at verification time. | Use as a pattern for freezing authority and source context, not as an authority record. |

The implementation must inspect the exact current source and migrations before each work package. This plan does not assume that a proposed model name or field already exists.

## 5. Domain records and relationships to implement

The following records are the implementation target. Exact field definitions, constraints and migration dependencies are to be documented in the supporting data-model specification. The accepted concepts and separation rules are not reopened.

| Record | Purpose | Principal relationships |
|---|---|---|
| `IndividualIdentity` | Stable identity of a person independent of login account. | One individual may have multiple time-aware account bindings and project relationships. |
| `IndividualAccountBinding` | Time-aware association between an immutable provider/account subject and an individual. | References one individual; has append-only binding status history and supporting evidence/policy basis. |
| Identity-binding status event | Records Pending, Verified, Disputed and Revoked transitions. | Belongs to one binding; records prior/new status, actor, reason, evidence, policy basis and times. |
| Identity policy/version reference | Identifies the project-configured rules for identity evidence and authorised verification. | Referenced by binding verification and status transitions. No default policy may silently confer verification authority. |
| `ProjectMembership` | Stable dated project participation relationship for an individual. | References project and individual; may reference organisation context; has lifecycle events. |
| Role occupancy record/history | Preserves an individual's evidenced role in its organisation/project context over time. | References individual, project and relevant organisation; used by role-based grant evaluation. |
| `ApprovalAuthority` | One identifiable authority grant/instrument. | References project, holder basis, issuer, source instrument and one or more typed scope dimensions; may be parent or child in delegation. |
| `ApprovalAuthorityScope` | Typed scope of permitted action/matter/subject/work package. | Belongs to a grant and uses stable identifiers and defined comparison semantics. |
| Authority grant lifecycle event | Records issue, suspension, reinstatement, revocation, supersession and correction. | Belongs to one grant; preserves actor, source and event/record/effective times. |
| Delegation relationship | Connects a child grant to its parent grant. | References parent and child grants, delegator/issuer and source permission; chain must be acyclic. |
| Delegation disposition | Records source-defined or authorised treatment of parent lifecycle effects on a child. | References parent event, affected child and disposition source/actor/times. |
| `AuthorityExercise` | Records the authority assessment/exercise for one decision-maker and decision. | References individual, account binding, selected grant(s), decision and frozen authority facts. |
| Authority exercise basis item | Preserves each material identity, membership, role, grant, scope, delegation and source fact considered. | Belongs to one exercise and is copied into the decision snapshot. |

### 5.1 Relationship invariants

- Account binding does not create membership, permission or authority.
- Membership does not create approval authority.
- Role occupancy does not create approval authority.
- A role-based grant requires historical role-occupancy evidence at the decision time.
- A combined named-individual-and-role holder basis requires both conditions to match the same person.
- An authority grant must identify its source and typed scope.
- Delegated authority is a distinct child grant, not merely a text annotation.
- An authority exercise records the actual decision-maker, not only the grant holder or grant issuer.
- Every reference must be project-consistent; cross-project relationships are refused.
- Existing historical decisions without supported identity/authority records remain unknown or incomplete. They are not retrospectively assigned a verified authority.

## 6. Historical event and timestamp implementation

Use the established HIS-01 historical primitive pattern: shared abstract mixins where suitable, concrete domain-owned event tables, immutable material history and no generic event-store substitution.

Each material C.5 event should preserve, as applicable:

- stable event ID and project ID;
- target binding, membership, role, grant or delegation identity;
- event type and typed domain-specific facts;
- actor identity/actor kind and account attribution where available;
- source instrument, source revision and evidence references;
- `occurred_at`;
- server-assigned immutable `recorded_at`;
- effective start/end or effective instant where applicable;
- source precision, timezone and time-quality metadata;
- reason and correction/supersession relationship.

### 6.1 Timestamp rules

- `occurred_at`, `recorded_at` and effective validity are distinct.
- `recorded_at` is server assigned and cannot be backdated by a client.
- Unknown occurrence time remains unknown; do not substitute record time.
- Preserve date-only/date-time precision and source timezone/interpretation.
- Use offset-aware query instants and UTC-normalised comparisons.
- Preserve the original source time context where it affects interpretation.
- Ambiguous validity wording remains unresolved until an authorised interpretation or source rule is recorded.
- Historical ordering must be deterministic and must not use database insertion order as a substitute for domain sequence.

### 6.2 Historical views

For query time T:

**As Known Then**
- Include binding, membership, role, grant and delegation facts only when `recorded_at <= T`.
- A fact recorded after T is excluded even if its occurrence/effective time is earlier.

**As Now Understood**
- Include reliable facts where `occurred_at <= T`, even if recorded after T.
- Display the later `recorded_at` and identify the back-entry.
- Do not imply the project knew the fact at T.

Both views must disclose incomplete or unreliable time data. They must not treat missing records as proof that no event occurred.

## 7. Validation and authority-verification service

Authority verification must be a named service-layer responsibility. Views, serializers and model save methods must not independently implement fragments of the authority decision.

### 7.1 Proposed service responsibilities

The implementation specification should define service boundaries equivalent to:

- resolve authenticated account to individual binding at a specified time/view;
- evaluate binding status against the applicable identity policy;
- resolve membership and role occupancy where a governing rule requires them;
- resolve whether authority is required for the decision category;
- identify all candidate grants;
- evaluate holder, action, subject, scope, validity and lifecycle;
- validate the complete delegation chain;
- identify conflicts and unresolved dependencies;
- return a structured authority assessment;
- create the immutable AuthorityExercise and frozen basis;
- integrate the exercise atomically with ReviewDecision and DecisionBasisSnapshot.

These are service responsibilities, not a requirement to expose every operation as a public endpoint.

### 7.2 Structured outcomes

The service must distinguish at least:

- `verified`: all material required checks passed on supported evidence;
- `unverified`: a required check failed or has not been established;
- `unknown`: a material fact or governing rule is absent;
- `incomplete`: required historical evidence is missing or incomplete;
- `ambiguous`: competing or contradictory applicable facts cannot be resolved;
- `unsupported`: the requested governance pattern is outside MVP capability;
- `not_required`: only where an explicit applicable rule states authority is not required.

A positive `verified` result is not permitted when a material identity, holder, scope, validity, delegation or requirement check is unknown, incomplete, ambiguous or unsupported.

### 7.3 Required validation sequence

1. Identify the authenticated account used for the operation.
2. Resolve its binding to an `IndividualIdentity` for the relevant historical time.
3. Evaluate binding status, evidence, policy and authorised verifier.
4. Resolve the applicable authority-requirement rule; absent configuration is unknown, not `not_required`.
5. Resolve any membership and role-occupancy conditions expressly required by the source.
6. Retrieve all candidate authority grants; do not preselect a winner by recency or label.
7. Evaluate holder basis, action/matter, typed scope, validity and lifecycle.
8. Validate every delegation edge and the complete root-to-leaf chain.
9. Apply only explicit source-defined precedence, parent/child effects and segregation rules.
10. Produce a structured result including passed checks, failed checks, unknowns, conflicts and source references.
11. Preserve the selected grant(s) and complete authority context for the actual decision.
12. Refuse a positive authority exercise where required checks are unresolved or unsupported.

### 7.4 Mandatory safe behaviours

- Authentication alone is account use, not proof of individual identity.
- Pending or Disputed binding cannot support positive identity attribution.
- Revoked binding cannot support new attribution after its effective revocation; prior snapshots remain unchanged.
- Current username/display name cannot establish historical identity.
- Current role title cannot establish historical role occupancy.
- No universal membership prerequisite is assumed.
- No automatic grant precedence is applied.
- No automatic parent suspension/revocation cascade is applied without a source rule or authorised disposition.
- A multi-party approval requirement is unsupported by this MVP's single-step approval capability.
- Operational permission and platform administration do not confer approval authority.

## 8. Decision and snapshot integration

### 8.1 Existing integration point

The existing `record_decision_with_basis` service atomically records a `ReviewDecision`, its decision snapshot and evidence basis. The current decision snapshot includes the acting Django user and an authority status of `not_implemented`; it does not yet contain a grant, holder basis, scope, delegation path or authority verification record.

C.5 must extend this existing decision-basis pattern. It must not create a second competing decision mechanism or rely on live authority records during reconstruction.

### 8.2 Required frozen authority context

The authority context captured with a decision must preserve, as applicable:

- `AuthorityExercise` identity and assessment time;
- actual `IndividualIdentity`;
- immutable authenticated account/provider identity used;
- exact account-binding identity, state and policy basis;
- identity verification result, verifier and relevant times;
- membership and role occupancy facts used;
- authority requirement and applicability determination;
- exact selected grant identity and grant content/revision;
- holder basis and typed scope comparison results;
- validity interval, source precision and lifecycle state;
- complete delegation chain and each edge's validation result;
- source instrument identities, revisions and locations;
- conflicts, exclusions, unknowns and unresolved dependencies;
- actor/verifier attribution and occurred/recorded/effective times.

The snapshot must identify which facts were relied upon and which were considered but not relied upon where that distinction is material.

### 8.3 Atomic recording

The authority-aware decision service must perform the following within one database transaction:

1. validate the decision target and project scope;
2. resolve and validate authority using a consistent read of the relevant records;
3. create the AuthorityExercise and immutable exercise-basis records;
4. create the ReviewDecision;
5. create the frozen DecisionBasisSnapshot, including authority context;
6. create existing evidence-basis items;
7. calculate the canonical snapshot digest;
8. commit only when the complete operation succeeds.

If any required operation fails, the transaction must roll back. A decision must not be committed with an omitted required authority context.

Use appropriate row locking or equivalent concurrency control for records whose simultaneous lifecycle change could affect verification. The implementation specification must identify the exact records to lock and the transaction isolation assumptions. Do not claim race-free enforcement without tests.

### 8.4 Backward compatibility

Existing decisions created before C.5 must retain their original snapshot and authority status. They must not be silently upgraded to verified. Reconstruction should report their authority status as not implemented/unknown according to the documented response contract.

## 9. Migration strategy

Implement in additive, reviewable Django migrations. Avoid a single large migration that changes the decision workflow and all authority entities simultaneously.

| Migration stage | Scope | Required migration/data safeguards |
|---|---|---|
| C5-MIG-01 | IndividualIdentity and IndividualAccountBinding foundation | No automatic user-to-person mapping; preserve immutable provider/account subject; enforce project-safe references where applicable. |
| C5-MIG-02 | Binding status history and policy/verification references | New bindings default Pending; no synthetic Verified backfill; preserve all status transitions. |
| C5-MIG-03 | ProjectMembership and role occupancy history | No inferred historic membership or role assignments; unknown legacy periods remain unknown. |
| C5-MIG-04 | ApprovalAuthority, ApprovalAuthorityRevision, ApprovalAuthorityScope, ScopeSchemaVersion, UnresolvedScopeAssertion, UnresolvedScopeAssertionResolution, ApprovalAuthorityScopeSourceMapping and attributable lifecycle records | Preserve immutable grant content/revisions and unresolved source assertions; separately attribute resolution without rewriting the original assertion; preserve exact project/grant-revision integrity, schema pinning, source provenance, source-mapping cardinality and edge uniqueness, and correction/resolution/history traceability. |
| C5-MIG-05 | Delegation and child dispositions | Validate project consistency, cycles, scope/validity containment and source-defined parent effects. |
| C5-MIG-06 | AuthorityExercise and decision snapshot integration | Preserve existing decision records; ensure transaction and snapshot compatibility. |
| C5-MIG-07 | Reconstruction/export integration | Version export schema; preserve old export compatibility or document a deliberate version boundary. |

Migration controls:

- Use PostgreSQL in CI, not SQLite-only evidence.
- Run migration consistency checks and fresh-database migrations.
- Test upgrade from the latest `main` schema and from a representative populated database.
- Do not fabricate missing historical dates, actors, account bindings, memberships or authority grants.
- Any approved backfill must be explicit, attributable, evidence-backed and separately testable.
- Use protective foreign-key behaviour for facts required by historical snapshots.
- Assess database-level constraints for project-consistency and immutability; do not rely solely on model `clean()` or `save()` methods for critical integrity.
- Define rollback/forward-recovery behaviour for each migration. Do not delete historical records as a rollback shortcut.

## 10. API and service boundaries

The initial implementation should remain a modular Django application with service-layer authority evaluation. A public API should expose only operations needed by the MVP workflow.

Candidate resource boundaries:

| Resource / operation | Candidate API boundary | Responsibility |
|---|---|---|
| Individual identity | `/api/individuals/` | Create/retrieve stable individual identities under controlled access. |
| Account binding | `/api/identity-bindings/` | Create pending binding and retrieve its history. |
| Binding verification/dispute/revocation | `/api/identity-bindings/{id}/...` | Record attributable status decisions and transitions under configured policy. |
| Project membership | `/api/projects/{project_id}/memberships/` | Record and retrieve dated membership facts/history. |
| Role occupancy | `/api/projects/{project_id}/role-occupancies/` | Record and retrieve sourced role occupancy history. |
| Authority grants | `/api/projects/{project_id}/authority-grants/` | Register grants, scope and source references. |
| Grant history | `/api/authority-grants/{id}/history/` | Retrieve lifecycle and revision history. |
| Delegation | `/api/authority-grants/{id}/delegations/` | Record and retrieve child-grant relationships and dispositions. |
| Authority assessment | Internal service first; API only if required | Evaluate authority for a proposed decision without recording an exercise prematurely. |
| Decision recording | Existing decision API/service, extended | Record decision, authority exercise and basis atomically. |
| Decision reconstruction | Existing reconstruction endpoint, extended | Export frozen decision and authority context. |

The precise routes, methods, request schemas, permissions and error responses belong in the supporting API/service specification. These candidate paths are not approved API contracts.

No endpoint may let a caller self-assert Verified identity, grant themselves authority, alter a recorded event, or bypass project scope checks. Platform administrators do not automatically become identity verifiers or approval-authority holders.

## 11. Automated test and traceability plan

C5-AT-01 through C5-AT-28 are the accepted design acceptance tests. The implementation plan does not redefine their expected outcomes. The supporting test traceability matrix must copy the authoritative setup and expected result from Design Acceptance Matrix v0.2 and map each test to implementation modules, fixtures and CI evidence.

### 11.1 Test allocation

| Test range | Coverage group | Main implementation dependency |
|---|---|---|
| C5-AT-01–05 | Holder semantics and role occupancy | Individual identity, role occupancy, grant holder basis and authority evaluator |
| C5-AT-06–07 | Membership and membership prerequisites | ProjectMembership history and authority requirement evaluation |
| C5-AT-08–09 | Validity precision and boundary interpretation | Grant validity representation and source interpretation |
| C5-AT-10–11 | Overlapping/conflicting grants | Candidate grant evaluation and ambiguity handling |
| C5-AT-12–13 | Delegation chain and parent/child effects | Delegation relationship, chain validator and disposition records |
| C5-AT-14–15 | Authority requirement and approval pattern | Explicit requirement applicability and AD-3 single-step scope |
| C5-AT-16–20 | Historical attribution, reconstruction and permission/authority separation | Historical events, account binding, snapshots and reconstruction |
| C5-AT-21–28 | AD-4 identity-binding lifecycle | Binding policy, evidence, status transitions and historical views |

### 11.2 Required integration tests

In addition to the 28 design tests, implement integrated tests for:

- full account → individual binding → membership/role (where required) → grant → delegation (where applicable) → authority exercise → decision → snapshot → reconstruction;
- transaction rollback when authority verification, snapshot or evidence-basis creation fails;
- binding or grant lifecycle change concurrent with decision recording;
- later account reassignment without historical attribution transfer;
- later membership, role, grant or delegation change without mutation of an earlier snapshot;
- missing/ambiguous project rules returning safe unresolved outcomes;
- cross-project references and unauthorised operations being rejected;
- export-only verification of the authority context;
- backward compatibility for pre-C.5 decisions and exports.

### 11.3 Test evidence requirements

For each test, retain:

- test ID and exact accepted oracle statement;
- code/test location;
- fixture identity and whether synthetic;
- setup and action;
- expected and actual result;
- CI run and tested commit SHA;
- failure evidence where applicable;
- reviewer disposition.

Synthetic fixtures must be labelled illustrative. They cannot establish real project authority or the identity of a real person.

## 12. HIS-01 reconstruction and export implications

C.5 is a domain-history contribution to HIS-01.C and HIS-01.D/E. It is not a replacement for project-wide reconstruction.

### 12.1 Reconstruction answers

C.5 must provide the historical facts required to answer the authority-related oracle questions, particularly:

- who held what project role at the selected time;
- who held the relevant authority grant;
- what the grant permitted and its scope;
- whether the grant and any delegation chain were effective;
- which account was used and whether its binding to the individual was supported;
- whether the relevant facts were recorded by T or only entered later.

### 12.2 Two-view behaviour

Both views must be evaluated from immutable revisions/events and their timestamps. The query must not substitute current account, membership, role or grant state.

The authority reconstruction output must distinguish:
- frozen authority context used by a particular decision;
- current or later-understood domain history;
- facts available by T under As Known Then;
- reliable facts that occurred by T but were recorded later under As Now Understood;
- unknown, incomplete, ambiguous and unsupported facts.

A later identity dispute or grant revocation must not mutate an earlier decision snapshot. It may create a reason to reassess, but reassessment is a separate record.

### 12.3 Export-only independent reconstruction

The independent package must contain the frozen authority context and the identifiers/source references needed to understand it without reading mutable current authority tables.

The offline verifier should check:
- package and snapshot digests;
- authority exercise identity and decision linkage;
- identity/account attribution payload;
- binding state and policy reference;
- membership/role facts captured;
- selected grant content and scope;
- validity/lifecycle and delegation chain;
- timestamps and source references;
- explicit unknowns, exclusions and unresolved dependencies.

A matching SHA-256 digest establishes content consistency against the supplied digest; it does not by itself prove authorship, identity or non-repudiation.

## 13. Work package sequence and exit gates

| Work package | Scope | Exit evidence |
|---|---|---|
| C5-IMPL-01 — Identity foundation | IndividualIdentity, account binding, identity policy reference and AD-4 status events | Model/migration review; binding lifecycle tests; no inferred identity; PostgreSQL CI. |
| C5-IMPL-02 — Membership and role history | ProjectMembership, role occupancy and dated lifecycle events | Historical membership/role tests; project-scope and unknown-history tests. |
| C5-IMPL-03 — Authority grants and scope | Grant identity/content, holder basis, typed scope, validity and lifecycle | Holder, scope, validity and grant-history tests. |
| C5-IMPL-04 — Delegation | Parent/child grants, chain validation, source-dependent dispositions | Complete chain, containment, cycle, sub-delegation and unresolved parent-effect tests. |
| C5-IMPL-05 — Authority verification | Explicit authority assessment service and structured outcomes | C5-AT-01–15 plus permission/authority negative tests. |
| C5-IMPL-06 — Decision integration | AuthorityExercise, atomic decision recording and frozen authority context | Transaction rollback, concurrency and snapshot immutability tests. |
| C5-IMPL-07 — Reconstruction and export | Two-view authority history, decision reconstruction and offline verification | C5-AT-16–28, integrated oracle and export-only review. |
| C5-IMPL-08 — C.5 verification package | Consolidated test evidence, CI, migration and independent review | Complete traceability matrix, reproducible CI and formal acceptance recommendation. |

Each work package should be implemented and reviewed as a small PR or clearly separable change set. Do not combine unrelated domain stages into one large implementation PR. A stage may be split further where required by migration or dependency constraints, but the accepted scope and test mapping must remain unchanged.

## 14. Implementation controls and review requirements

- Work only on an explicitly authorised implementation branch after the implementation gate is granted.
- Before each stage, inspect the current `main` models, migrations, services and tests; do not rely solely on this plan.
- Keep changes within the stage's scope.
- Add tests with the implementation, not retrospectively after the feature is described as complete.
- Run Django system checks, migration consistency checks, PostgreSQL migrations and the relevant test suite.
- Record exact tested PR head SHA and CI run ID.
- Distinguish tested PR head from later documentation commits and merge commit.
- Require review of project isolation, immutable-history enforcement, transaction behaviour and snapshot/export compatibility.
- Do not merge or describe a stage as accepted without the required review and explicit approval.
- Update implementation status and build manifest only from verified repository/CI evidence.

## 15. Project-specific dependencies

The following are configuration/source dependencies, not universal rules to be invented by the product:

| Dependency | Required authoritative input | Safe behaviour while absent |
|---|---|---|
| Identity verification | Project identity policy: acceptable evidence, authorised verifier, dispute and reassignment procedure | Binding remains Pending; no positive individual attribution. |
| Membership prerequisite | Applicable contract, appointment or project rule | Unknown; do not infer required or not required. |
| Named designation | Grant or approval instrument | Do not positively verify if a potentially material condition is unresolved. |
| Validity interpretation | Source wording or authorised interpretation | Ambiguous boundary remains unresolved. |
| Grant precedence | Explicit governing rule or authorised disposition | Show candidates; do not choose a winner. |
| Parent/child effects | Delegation instrument or attributable authorised disposition | Affected child grant remains unresolved. |
| Approval matrix/reserved matters | Project-approved approval matrix or contract | If multiple decision-makers are required, mark unsupported by this MVP. |
| Segregation of duties | Explicit project rule | No invented universal segregation rule. |
| Role/organisation source | Appointment, organisation chart or reliable project role record | Role occupancy remains unknown/unverified. |

The uploaded MVP v3 acceptance criteria define product obligations, not the actual authority of any real project participant. A positive project-specific result requires the relevant authoritative project instruments and configured rules.

## 16. Risks and controls

| Risk | Planned control |
|---|---|
| Login account mistaken for real-world identity | Separate stable identity and controlled AD-4 binding lifecycle. |
| Account reassignment transfers historical actions | Immutable account subject and time-aware binding history. |
| Current role substituted for historical occupancy | Dated role occupancy and source evidence. |
| Membership confused with authority | Separate domain records and independent validation. |
| Grant edited after issue | Immutable grant content/revisions and lifecycle events. |
| Arbitrary precedence applied to overlapping grants | Candidate-set evaluation and explicit ambiguous outcome. |
| Delegation accepted without a valid parent chain | Complete root-to-leaf validation and source checks. |
| Parent lifecycle silently changes child grant | Explicit source rule/disposition requirement. |
| Decision commits without authority context | Atomic decision/exercise/snapshot transaction. |
| Later facts mutate old decisions | Frozen authority snapshot and export from frozen data. |
| Missing legacy history represented as negative fact | Explicit unknown/incomplete reconstruction coverage. |
| Implementation expands into approval workflow engine | AD-3 scope guard and unsupported outcome for multi-party requirements. |

## 17. Planning deliverables derived from this plan

The following supporting documents may be prepared after this controlling plan is reviewed. They must derive from this plan and must not independently expand scope.

| Supporting document | Repository path | Required content |
|---|---|---|
| Data Model Specification | `docs/implementation/HIS-01-C5-DATA-MODEL-SPECIFICATION-v0.1.md` | Model fields, relationships, constraints, indexes, project isolation and immutability. |
| Event and Validation Specification | `docs/implementation/HIS-01-C5-EVENT-AND-VALIDATION-SPECIFICATION-v0.1.md` | Event schemas, timestamp rules, state transitions, authority checks and structured outcomes. |
| API and Service Specification | `docs/implementation/HIS-01-C5-API-SERVICE-SPECIFICATION-v0.1.md` | Service contracts, candidate endpoints, request/response/error semantics and permission boundaries. |
| Migration and Test Plan | `docs/implementation/HIS-01-C5-MIGRATION-AND-TEST-PLAN-v0.1.md` | Staged migrations, legacy handling, test environments, transaction/concurrency tests and CI requirements. |
| Test Traceability Matrix | `docs/validation/HIS-01-C5-TEST-TRACEABILITY-MATRIX-v0.1.md` | C5-AT-01–28 implementation mapping, fixture requirements, product-criterion links, execution evidence and CI references; the accepted matrix remains the authoritative oracle text. |

The supporting specifications are implementation-planning artefacts. They do not authorise code changes.

## 18. Planning acceptance criteria

This plan is ready for owner approval when technical review confirms:

- [x] The scope and exclusions match AD-3 and AD-4.
- [x] Existing implementation baseline and extension points are correctly identified.
- [x] Required domain records and relationships are covered without conceptual expansion.
- [x] Historical event and timestamp semantics match HIS-01.B.
- [x] Authority verification is a defined service responsibility.
- [x] Unknown, incomplete, ambiguous and unsupported outcomes are preserved.
- [x] Decision and authority context are recorded atomically.
- [x] Existing decision snapshots and legacy records are protected.
- [x] Migration stages and safeguards are implementable.
- [x] API/service boundaries preserve project scope and permission/authority separation.
- [x] C5-AT-01–28 are retained as the acceptance contract.
- [x] Reconstruction and export requirements support both historical views.
- [x] Project-specific dependencies remain source-dependent.
- [x] No multi-party approval or implicit authority precedence has been introduced.

**Review disposition:** The Project Owner approved this controlling plan on 2 December 2026. The supporting specifications listed in §17 have been prepared and checked for consistency with this plan. This checklist records planning review only; it is not implementation verification.

## 19. Governance position

Unchanged:

- WP-02 remains frozen.
- HIS-01 remains NOT PASSED.
- HIS-02 remains NOT PASSED.
- P5-T01 remains BLOCKED.
- Acceptance criteria remain unchanged.
- MVP readiness remains unestablished.
- C.5 design is complete for the agreed MVP scope.
- C.5 implementation planning is authorised.
- C.5 implementation plan v0.1 is owner-approved.
- C.5 implementation authorisation was granted separately by the Project Owner on 2 December 2026.
- C5-IMPL-01 — Identity Foundation is in candidate implementation PR #13; CI verification and owner acceptance remain pending.

**Plan conclusion:** This plan establishes the proposed controlled route from the accepted C.5 design to an implementable, testable authority-history capability. It is not evidence that the capability has been implemented, verified or accepted.

## 20. WP03-specific readiness gate and harmonised source semantics

This section qualifies the programme-level gate table in §2.2 for WP03.

AD-20 records programme-level C5-IMPL-03 implementation authorisation as effective within its approved definition and boundaries. It does not dispense with the separate WP03-specific readiness gate. WP03 remains NOT AUTHORISED until the Project Owner separately accepts the completed WP03 readiness assessment, closes or formally dispositions all WP03 readiness blockers, and issues explicit WP03 implementation authorisation. A documentation merge, independent review PASS or CI result does not satisfy that gate.

For WP03, the four WP02 JSON fields permitted_action, matter_conditions, subject_conditions and limits_conditions remain immutable source assertions. Operative typed scope requires the exact immutable schema pin. An unresolved-only revision may be unpinned; a mixed revision requires the pin for typed records. Null pin, empty typed scope and empty source JSON do not mean unrestricted scope.

Source-to-typed mapping must be explicit, source-supported, provenance-backed, project/revision-consistent and support one-to-many/many-to-one only where source meaning supports it. Each mapping row is one ApprovalAuthorityScopeSourceMapping edge. Enforce uniqueness on (grant_revision_id, source_field_name, source_json_pointer, target_scope_id), rejecting duplicate edges without prohibiting supported one-to-many/many-to-one relationships. The source revision and target scope must belong to the same project and exact grant revision. Source locations use source_field_name and field-relative RFC 6901 JSON Pointer. The empty pointer identifies the named field root; a missing pointer is not root. Reject malformed pointer syntax, invalid escape tokens other than ~0/~1, and invalid/out-of-range array indexes (including non-canonical leading-zero indexes); do not classify structural pointer errors as unresolved source meaning. Resolve against the exact immutable grant revision and preserve source JSON unchanged. Material discrepancies remain visible and block positive scope interpretation until authorised disposition.


### C5-MIG-04 Project Owner inventory requirement — 14 December 2026

The C5-MIG-04 implementation inventory must explicitly enumerate `UnresolvedScopeAssertion`, `UnresolvedScopeAssertionResolution` and `ApprovalAuthorityScopeSourceMapping`. For each, the detailed inventory and migration/test evidence must identify the relevant project and exact grant-revision integrity controls, source provenance and mapping traceability, immutable original assertion preservation, separately attributable resolution, mapping cardinality/uniqueness, and correction/history requirements. This clarification records the Project Owner's accepted scope; it does not authorise implementation or migration execution.
