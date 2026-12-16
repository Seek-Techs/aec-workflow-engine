# C5-IMPL-03 — Authority Grant Identity, Scope and Lifecycle

## Implementation Definition v0.2

**Product:** AEC Workflow Intelligence Engine  
**Repository:** `Seek-Techs/aec-workflow-engine`  
**Workstream:** HIS-01.C.5  
**Definition version:** 0.2  
**Controlling owner decisions:** AD-11, AD-12 and AD-13  
**Technical review disposition:** ACCEPT WITH CLARIFICATIONS  
**Definition status:** ACCEPTED BY THE PROJECT OWNER FOR GOVERNANCE PURPOSES on 14 December 2026; separate readiness acceptance and implementation authorisation remain required  
**Implementation status:** Not started  
**Coding authorisation:** Not granted

---

# 1. Purpose

C5-IMPL-03 implements the domain records required to identify, describe, scope and preserve the history of an issued approval-authority grant.

It establishes the foundation for later determining whether a particular individual held applicable authority for a particular decision.

The implementation must preserve the distinction between:

1. Authority grant identity and recorded content.
2. Authority holder basis.
3. Authority scope and validity.
4. Authority lifecycle and historical changes.
5. Authority verification for a particular decision.
6. Authority exercise in making that decision.

C5-IMPL-03 implements items 1–4 only.

It must not establish that an authority grant is valid for a particular decision merely because a grant record exists.

## Implementation objective

An independent reviewer should be able to establish:

- What authority grant was recorded.
- Which source instrument supports it.
- Whom or what role the grant identifies.
- What action, matter and scope it covers.
- What validity conditions it specifies.
- What revisions and lifecycle events occurred.
- What was known at a selected historical time.
- Which facts remain missing, ambiguous, unsupported or contradictory.

The system must preserve the distinction between what can be established and what remains unproven.

# 2. Controlling specifications

This definition is governed by:

1. `docs/implementation/HIS-01-C5-IMPLEMENTATION-PLAN-v0.1.md`
2. `docs/implementation/HIS-01-C5-DATA-MODEL-SPECIFICATION-v0.1.md`
3. `docs/implementation/HIS-01-C5-EVENT-AND-VALIDATION-SPECIFICATION-v0.1.md`
4. `docs/implementation/HIS-01-C5-MIGRATION-AND-TEST-PLAN-v0.1.md`
5. `docs/validation/HIS-01-C5-TEST-TRACEABILITY-MATRIX-v0.1.md`
6. `docs/implementation/HIS-01-C5-DESIGN-ACCEPTANCE-MATRIX-v0.2.md`
7. `docs/implementation/HIS-01-C5-DESIGN-RESOLUTION-REGISTER-v0.3.md`

Relevant owner decisions:

- AD-3 — Single-Step Approval.
- AD-4 — Controlled Identity-Binding Lifecycle.
- AD-11 — Approval of C5-IMPL-03 Definition Preparation.
- AD-12 — Approval of C5-IMPL-03 Definition Review Baseline.
- AD-13 — Acceptance of Technical Review and Definition Revision Request.

The controlling specifications take precedence if an inconsistency is identified. This definition does not reopen the accepted conceptual design or freeze a production database schema.

# 3. Scope

## 3.1 Included

C5-IMPL-03 shall implement:

1. `ApprovalAuthority` — stable grant identity.
2. `ApprovalAuthorityRevision` — immutable material grant content.
3. `ApprovalAuthorityScope` — typed grant scope.
4. `ScopeSchemaVersion` — immutable scope interpretation schema.
5. Grant holder-basis representation.
6. Grant source provenance.
7. Grant validity representation.
8. `AuthorityGrantEvent` — append-only lifecycle history.
9. Grant correction and supersession relationships.
10. Per-grant historical reconstruction and reconstruction-quality states.
11. C5-MIG-04 database migration.
12. Focused automated tests and regression verification.

Exact class and field implementation remains subject to technical review, provided the accepted semantics are preserved.

## 3.2 Explicit exclusions

C5-IMPL-03 shall not implement:

- Delegation or sub-delegation.
- Delegation child-grant validation.
- Authority-verification service.
- AuthorityExercise.
- Decision integration.
- ReviewDecision modification.
- Decision-basis snapshot integration.
- Project-wide historical reconstruction.
- HIS-01.D implementation.
- Export verification.
- Multi-party, sequential, concurrent or joint-signature approval.

These remain assigned to later C.5 increments.

# 4. Model responsibilities

## 4.1 ApprovalAuthority

Represents the stable identity of one identifiable authority grant or instrument.

It shall preserve:

- Stable UUID identity.
- Project identity.
- Grant reference or identifier, where supplied.
- Creation actor and recording time.
- Relationships to grant revisions.
- Relationships to lifecycle events.
- Relationships to grant-level supersession records.

The stable grant identity must not be rewritten when its material content changes.

A grant identity is not proof of authenticity, current effectiveness or decision applicability.

## 4.2 ApprovalAuthorityRevision

Represents one immutable material version of a grant.

It shall preserve:

- Revision identity.
- Parent ApprovalAuthority.
- Project identity.
- Revision identifier.
- Holder-basis type and exact references.
- Permitted action or decision category.
- Matter and subject conditions.
- Typed scope references.
- Explicit limits and conditions.
- Delegation permission only where stated by the instrument, without implementing delegation.
- Issuer information and attribution.
- Exact source instrument, version and location.
- Validity terms and source precision.
- ScopeSchemaVersion reference where scope is represented.
- Correction or revision-lineage relationship.
- Actor attribution.
- Occurrence and server-assigned recording times.

Material grant changes must create a new immutable revision or an explicit correction/supersession relationship.

Earlier grant content must remain retrievable.

A revision must not silently overwrite an earlier revision.

## 4.3 ApprovalAuthorityScope

Represents an individual typed scope dimension belonging to a grant revision.

Potential dimensions include:

- Permitted action or decision category.
- Project matter or subject.
- Work package.
- Defined project area.
- Identifiable asset or subject.
- Quantitative or monetary limits, where stated.
- Other source-defined dimensions supported by a documented type.

Each scope record shall preserve:

- Scope identity.
- Grant revision identity.
- Scope schema version.
- Dimension type.
- Stable subject/reference identifier, where available.
- Typed value.
- Comparison operator or comparison semantics.
- Source wording or source-location reference.
- Explicit unknown or unsupported interpretation where necessary.

An unstructured paragraph may be retained as source wording, but it must not be the only representation of a scope that the system is expected to interpret.

## 4.4 ScopeSchemaVersion

Represents an immutable version of the schema used to interpret typed authority scope.

It shall preserve:

- Stable schema identity.
- Immutable version identifier.
- Schema definition.
- Supported dimension types.
- Typed value definitions.
- Permitted comparison operators.
- Comparison semantics and version.
- Canonical definition digest.
- Creation and recording provenance.
- Applicable source or configuration reference, where relevant.

A schema version must not be silently edited after registration.

A material semantic change requires a new version.

No implicit `latest` schema lookup is permitted for historical interpretation.

## 4.5 AuthorityGrantEvent

Represents an append-only lifecycle event associated with a grant.

Supported event families:

- Issued.
- Suspended.
- Reinstated.
- Revoked.
- Superseded.
- Corrected.

Each event shall preserve, as applicable:

- Stable event identity.
- Project identity.
- Grant identity.
- Relevant grant revision.
- Event type.
- Actor identity and attribution quality.
- Authenticated account context where supported.
- Source instrument and exact location.
- Reason.
- `occurred_at`.
- Server-assigned `recorded_at`.
- Effective instant or interval.
- Source precision and timezone context.
- Correction or supersession relationship.

Lifecycle state must be derived from the event history.

A mutable current-status field must not become the sole historical source.

# 5. Grant holder basis

Holder basis must be explicit and distinguish:

| Holder basis | Required representation |
|---|---|
| Named individual | Exact `IndividualIdentity` reference |
| Organisational/project role | Exact role reference and relevant project/organisation context |
| Named individual acting in a specified role | Both individual and role references |

A combined individual-and-role basis is conjunctive.

Both conditions must identify the same individual.

Alternative bases must be represented separately. The system must not create implicit OR semantics within a combined basis.

Role-based references must use evidenced historical `RoleOccupancy`, not a mutable username, profile title or free-text job description.

C5-IMPL-03 records the holder basis. It does not evaluate whether the holder conditions are satisfied for a decision. That is assigned to C5-IMPL-05.

# 6. Supersession and revision history

This section incorporates technical-review findings TR-03-01 and TR-03-05.

Two different relationships must be implemented.

## 6.1 Grant revision lineage

Revision lineage concerns material revisions belonging to the same stable ApprovalAuthority identity.

Rules:

1. A revision may identify zero or one direct predecessor.
2. A revision may have zero or one direct successor.
3. The revision lineage must be linear.
4. Cyclic revision relationships are prohibited.
5. Self-reference is prohibited.
6. Cross-project predecessor relationships are prohibited.
7. A correction requires an attributable reason and source.
8. Competing material alternatives must not be represented as parallel revisions of the same grant.
9. A material change creating a distinct grant requires a new ApprovalAuthority identity.

This preserves a deterministic revision history.

## 6.2 Grant-level supersession

Grant-level supersession concerns relationships between different ApprovalAuthority identities.

Rules:

1. One predecessor grant may have zero or more successor grants.
2. One successor grant may have one or more predecessor grants.
3. One-to-many supersession is permitted only where the source instrument supports the split or replacement.
4. Many-to-one supersession is permitted only where the source instrument supports the consolidation or replacement.
5. Each predecessor-successor relationship must be separately identifiable.
6. Each relationship must preserve source instrument, version, exact location, actor, reason and relevant times.
7. The supersession graph must be acyclic.
8. Duplicate directed relationships are prohibited.
9. Cross-project relationships are prohibited.
10. Concurrent relationship creation must not permit cycles or inconsistent graph state.

No successor automatically inherits:

- Holder basis.
- Scope.
- Validity.
- Permitted actions.
- Conditions or limits.
- Delegation permissions.
- Issuer identity.
- Lifecycle state.

Every successor is independently represented and sourced.

Where the source does not establish the relationship, it remains unresolved.

## 6.3 Supersession event and relationship separation

The lifecycle event records that a supersession occurred.

The explicit relationship records which predecessor and successor grant identities are connected.

These are distinct historical facts and must not be collapsed into a free-text event description.

# 7. Mandatory scope-schema versioning

This section incorporates TR-03-02.

## 7.1 Mandatory reference

Every scope-bearing grant revision must reference an exact immutable `ScopeSchemaVersion`.

Each `ApprovalAuthorityScope` record must also reference the applicable schema version or inherit it through a strictly enforced revision relationship.

The final database representation must make the schema version unambiguously retrievable for every scope dimension.

A grant revision with no scope must not be interpreted as having unrestricted scope.

Where unrestricted scope is explicitly stated by an instrument, represent that condition explicitly under the applicable schema.

## 7.2 Version immutability

The schema definition and its comparison semantics are immutable after registration.

A material change requires a new schema version.

Historical grant revisions remain pinned to the original schema version.

A newer schema must never silently reinterpret an earlier grant.

## 7.3 Unsupported schema

Where the referenced schema is missing, unsupported or cannot be reliably interpreted:

- Preserve the original grant and scope records.
- Identify the missing or unsupported schema version.
- Mark the affected interpretation UNRESOLVED.
- Do not silently substitute another schema.
- Do not report a positive scope interpretation.

## 7.4 Comparison semantics

Each comparison must identify:

- Schema identity and version.
- Dimension type.
- Comparison semantics/version.
- Source value.
- Compared value, if a comparison is later performed.
- Interpretation status.

C5-IMPL-03 preserves the representation and semantics needed for later comparison.

The decision-specific scope evaluator remains C5-IMPL-05.

# 8. Source provenance and attribution

Every grant revision must identify the source instrument and exact source location.

Where registered, the preferred relationship is to the relevant `DocumentVersion`.

The source location should identify the relevant page, clause, paragraph, schedule, section or other source position.

Where an instrument is external or not registered, preserve its external identity and provenance explicitly.

Do not present an unsupported external reference as a verified registered document version.

Distinguish:

- Issuer: the person or organisation identified as issuing the grant.
- Recorder: the actor creating the system record.
- Reviewer: a separate later responsibility.
- Authority verifier: a separate later responsibility.

Actor attribution must follow the accepted identity-binding and historical attribution rules.

Account possession or username alone does not establish a real-world individual identity.

# 9. Grant validity

Validity belongs to the immutable grant revision. Lifecycle events remain separate.

Preserve:

- Original source-stated start and end values.
- Date-only or date-time precision.
- Source timezone or governing project timezone, where established.
- Inclusive or exclusive boundary interpretation.
- Source wording.
- Authoritative interpretation reference, where required.
- Unresolved validity conditions.

Examples:

- “Valid through 20 March” includes the full local date where that is the established source meaning and timezone.
- “Expires on 20 March” remains unresolved where no authoritative interpretation establishes the boundary.

Do not silently convert ambiguous validity wording into a definite interval.

Validity and lifecycle must be evaluated as separate historical facts. A grant may have an unexpired stated validity period but have been suspended or revoked.

C5-IMPL-03 preserves these facts; it does not implement decision-specific authority verification.

# 10. Lifecycle and historical reconstruction

## 10.1 Lifecycle rules

Lifecycle changes are represented through append-only events.

The system must:

- Preserve the actor and source for each event.
- Preserve occurrence, recording and effective times separately.
- Reject invalid or contradictory transitions where determinable.
- Avoid inferring a missing event from current status.
- Preserve unknown or unreliable times.
- Retain earlier events after correction or supersession.

## 10.2 Historical views

For a query time T:

**As Known Then**

Include only facts/events where:

`recorded_at <= T`

Later-recorded events are excluded even when their occurrence time is earlier.

**As Now Understood**

Include reliable events where:

`occurred_at <= T`

even when recorded later.

Display the later `recorded_at` and identify the back-entry.

For both views:

- Boundaries are inclusive.
- Offset-aware instants are normalised to UTC for comparison.
- Source timezone and date-only precision are preserved.
- Effective validity is evaluated separately from event inclusion.
- Deterministic domain ordering is used.
- Database insertion order and UUID order must not settle conflicting historical events.
- Missing history is not proof that an event did not occur.

## 10.3 Reconstruction scope

C5-IMPL-03 provides per-grant reconstruction of:

- Grant identity.
- Grant revisions.
- Holder-basis records.
- Scope and schema versions.
- Source provenance.
- Validity.
- Lifecycle events.
- Correction and supersession relationships.
- Historical attribution and time-quality information.

It does not provide project-wide history queries, the HIS-01 ten-question reconstruction service or independent export verification.

# 11. Reconstruction-quality states

This section incorporates TR-03-03.

The reconstruction state describes the quality and determinacy of the historical reconstruction.

It does not describe whether the grant is valid or verified for a decision.

The permitted primary reconstruction states are:

### 11.1 COMPLETE

All required records and history for the requested reconstruction scope are available, sufficiently attributable, interpretable and temporally usable.

No material unresolved or contradictory facts remain.

COMPLETE does not mean that the grant is valid, applicable or verified.

### 11.2 INCOMPLETE

Required records, source references, lifecycle events, historical intervals or other material information are missing or unavailable.

The system cannot establish complete historical coverage.

Missing information must not be interpreted as proof that an event did not occur.

### 11.3 UNRESOLVED

Relevant information exists, but its meaning or interpretation cannot be established.

Examples:

- Ambiguous validity wording.
- Unsupported scope schema.
- Missing authoritative interpretation.
- Unreliable event time.
- Unresolved source-dependent lifecycle meaning.

The information may exist, but its interpretation remains indeterminate.

### 11.4 CONTRADICTORY

Two or more attributable, relevant assertions conflict materially and no applicable source-defined precedence or authorised disposition resolves the conflict.

Examples:

- Incompatible source-supported grant assertions.
- Conflicting lifecycle assertions.
- Conflicting source-supported validity or scope conditions.

Do not resolve contradictions using recency, specificity, role hierarchy, database insertion order or arbitrary system preference.

## 11.5 Primary-state selection

Where multiple conditions exist, use this deterministic primary-state precedence:

1. CONTRADICTORY.
2. UNRESOLVED.
3. INCOMPLETE.
4. COMPLETE.

The response must also preserve all detected secondary conditions.

The primary state must not conceal additional missing, unresolved or contradictory facts.

## 11.6 Required reconstruction response

Each per-grant reconstruction response must include:

- Reconstruction state.
- Historical view.
- Query time.
- Grant identity.
- Reconstructed revisions and lifecycle events.
- Scope schema and version references.
- Source provenance.
- Relevant occurrence, record and effective times.
- Detected conditions and their affected records.
- Reasons for incomplete, unresolved or contradictory states.
- Source references supporting each material assertion.
- Explicit unknowns and exclusions.

Where additional evidence or an authorised disposition is needed, identify it where determinable.

## 11.7 Separation from authority-assessment outcomes

The reconstruction states are not replacements for authority-assessment outcomes.

The Event and Validation Specification retains its separate authority-assessment vocabulary, including:

- verified;
- unverified;
- unknown;
- incomplete;
- ambiguous;
- unsupported;
- not_required, only where an explicit applicable rule establishes it.

Examples:

| Reconstruction state | Possible authority situation |
|---|---|
| COMPLETE | Grant history is clear, but the grant is revoked. |
| COMPLETE | Grant content is known, but holder conditions are not satisfied. |
| INCOMPLETE | Required historical source or role evidence is missing. |
| UNRESOLVED | Validity boundary cannot be interpreted. |
| CONTRADICTORY | Source-supported grant assertions conflict without precedence. |

No reconstruction state may itself produce a positive authority-verification result.

# 12. Relationship and database integrity

Mandatory integrity rules:

1. Every grant belongs to one project.
2. Every revision belongs to its stable grant identity.
3. Every holder, scope, source and lifecycle relationship must be project-consistent.
4. Role references must not be substituted with current role labels.
5. Combined holder basis must preserve both required references.
6. Alternative bases remain independently identifiable.
7. Every scope-bearing revision must reference an immutable schema version.
8. Grant revisions cannot be silently edited or deleted through normal application operations.
9. Lifecycle events and supersession relationships are append-only.
10. Corrections preserve the earlier assertion.
11. Source references cannot silently inherit from another revision.
12. Unknown times remain unknown.
13. Cross-project references are rejected.
14. Supersession graphs remain acyclic.
15. Concurrent changes cannot bypass revision or relationship integrity.

Critical integrity safeguards must be assessed for PostgreSQL database-level enforcement.

Model-level validation alone is not assumed sufficient for critical project and historical-integrity boundaries.

No claim of database tamper-proofing or digital-signature authenticity is made.

# 13. Migration boundary — C5-MIG-04

C5-IMPL-03 shall implement only C5-MIG-04:

**ApprovalAuthority, typed scope and lifecycle.**

The migration shall cover:

- ApprovalAuthority.
- ApprovalAuthorityRevision.
- ApprovalAuthorityScope.
- ScopeSchemaVersion.
- Holder-basis representation.
- Source provenance.
- Grant validity representation.
- AuthorityGrantEvent.
- Grant revision lineage.
- Explicit grant-level supersession relationships.

## Migration safeguards

- Additive, reviewable migrations.
- No fabricated historic grant records.
- No synthetic issuers or lifecycle events.
- No fabricated validity dates.
- No automatic Verified or effective status.
- Unknown historical values remain unknown.
- Protective deletion behaviour for historical facts.
- Project-scope integrity controls.
- Revision and lifecycle immutability safeguards.
- PostgreSQL fresh-database migration tests.
- Upgrade tests from the latest accepted `main` schema.
- Representative populated-database upgrade tests.
- Documented rollback and forward-recovery behaviour.

Do not combine C5-MIG-04 with C5-MIG-05 or C5-MIG-06.

# 14. Acceptance criteria

| ID | Acceptance criterion |
|---|---|
| C503-AC01 | Stable ApprovalAuthority identity can be created within a project without implying authority verification. |
| C503-AC02 | Material grant content is preserved through immutable revisions. |
| C503-AC03 | Named-individual, role-based and combined holder bases are represented distinctly. |
| C503-AC04 | Combined individual-and-role basis preserves conjunctive semantics and same-individual references. |
| C503-AC05 | Alternative holder bases remain separate and are not collapsed into implicit OR semantics. |
| C503-AC06 | Grant scope is represented through typed, versioned dimensions with explicit comparison semantics. |
| C503-AC07 | Every scope-bearing revision and scope dimension resolves to its exact immutable ScopeSchemaVersion. |
| C503-AC08 | Missing or unsupported scope schemas produce an UNRESOLVED interpretation without silent substitution. |
| C503-AC09 | Each grant revision preserves its exact source instrument, version and location, or explicitly identified external provenance. |
| C503-AC10 | Grant validity preserves source precision, timezone and boundary interpretation; ambiguous boundaries remain unresolved. |
| C503-AC11 | Grant lifecycle changes are append-only, attributable and historically reconstructible. |
| C503-AC12 | Grant revision lineage is linear and acyclic, with at most one direct predecessor and successor per revision. |
| C503-AC13 | Grant-level supersession supports explicitly sourced one-to-many and many-to-one relationships without cycles or implied inheritance. |
| C503-AC14 | Per-grant As Known Then and As Now Understood reconstruction produces explainable historical states. |
| C503-AC15 | Reconstruction quality states COMPLETE, INCOMPLETE, UNRESOLVED and CONTRADICTORY follow the defined semantics and precedence. |
| C503-AC16 | Cross-project references and invalid identity/role relationships are rejected at appropriate application and database boundaries. |
| C503-AC17 | Existing identity, membership, role and evidence history regression tests continue to pass; existing decisions and snapshots remain unchanged. |
| C503-AC18 | No authority-verification, delegation, AuthorityExercise, decision integration, project-wide reconstruction, export verification or multi-party approval capability is introduced. |

Acceptance requires the complete pass condition and supporting evidence for each criterion. Partial implementation is not a pass.

# 15. Acceptance-test boundary and traceability

This section incorporates TR-03-04 and AD-13.

C5-IMPL-03 tests grant representation and historical persistence.

It does not implement or claim authority evaluation.

## 15.1 C5-IMPL-03 test responsibilities

| Existing design test | C5-IMPL-03 responsibility |
|---|---|
| C5-AT-01 | Persist and retrieve the exact role-based holder reference; no decision-specific holder verification. |
| C5-AT-02 | Demonstrate that a current profile label cannot replace a historical RoleOccupancy reference. |
| C5-AT-03 | Preserve source-required named-designation conditions and missing-source status. |
| C5-AT-04 | Preserve both components of a combined basis and reject incomplete structural representation. |
| C5-AT-05 | Preserve alternative grants/bases as distinct records. |
| C5-AT-08 | Preserve date-only source precision and established validity-boundary interpretation. |
| C5-AT-09 | Preserve ambiguous validity wording as unresolved. |
| C5-AT-10 | Preserve multiple overlapping grant identities and their independent source-supported content without selecting a winner. |
| C5-AT-11 | Preserve contradictory source-supported grant assertions and unresolved precedence information without performing authority-conflict evaluation. |

These tests assess representation, persistence and historical reconstruction only.

They must not be reported as passing the full authority-evaluation scenarios.

## 15.2 Additional required C5-IMPL-03 tests

### Grant identity and revision

- Stable grant identity.
- Immutable revision content.
- Linear revision lineage.
- Self-reference and cycle rejection.
- Cross-project predecessor rejection.
- Correction reason and provenance.
- No silent inheritance of material content.

### Grant-level supersession

- One predecessor to multiple source-supported successors.
- Multiple source-supported predecessors to one successor.
- Missing source support rejected or preserved as unresolved.
- Duplicate relationship rejection.
- Cycle rejection.
- Concurrent relationship creation.
- No implied inheritance of grant terms.

### Scope schema

- Mandatory ScopeSchemaVersion reference.
- Immutable schema definition.
- New schema version for material semantic change.
- Existing revisions remain pinned to original versions.
- Missing schema handling.
- Unsupported schema handling.
- No implicit latest-version substitution.
- Explicit unrestricted-scope representation.

### Validity and provenance

- Date-only precision.
- Timezone preservation.
- Inclusive/exclusive boundary representation.
- Ambiguous wording.
- Exact source version and location.
- External provenance without false registered-document claims.

### Historical reconstruction

- As Known Then.
- As Now Understood.
- Inclusive boundary handling.
- Offset-aware timestamp normalisation.
- Back-entered events.
- Unknown occurrence times.
- Deterministic event ordering.
- COMPLETE, INCOMPLETE, UNRESOLVED and CONTRADICTORY outcomes.
- Primary-state precedence.
- Preservation of secondary conditions.

### Regression and database safeguards

- Project isolation.
- Identity and role-reference consistency.
- Immutable history protections.
- PostgreSQL constraint/trigger behaviour.
- Fresh migrations.
- Upgrade migrations.
- Existing accepted test-suite regression.
- No changes to existing ReviewDecision and DecisionBasisSnapshot records.

## 15.3 Tests deferred to C5-IMPL-05 and later increments

C5-IMPL-03 shall not claim these tests as passed:

| Test | Deferred responsibility |
|---|---|
| C5-AT-06 | Membership prerequisite evaluation; C5-IMPL-05 |
| C5-AT-07 | Explicit membership prerequisite assessment; C5-IMPL-05 |
| C5-AT-12 | Delegation-chain validation; C5-IMPL-04 |
| C5-AT-13 | Parent/child delegation lifecycle effects; C5-IMPL-04 |
| C5-AT-14 | Authority requirement and approval-pattern evaluation; C5-IMPL-05 |
| C5-AT-15 | Single-step approval assessment boundary; C5-IMPL-05/06 |
| C5-AT-16–18 | Integrated decision and historical reconstruction; later C5 stages |
| C5-AT-19–20 | Permission/authority and decision integration; later C5 stages |
| C5-AT-21–28 | Identity-binding regression obligations; retain as regression coverage |

AD3-SCOPE-01 remains a governing boundary. It does not authorise multi-party approval.

## 15.4 Test evidence requirements

For each executed test, retain:

- Test ID.
- Exact accepted expected result.
- Test implementation location.
- Fixture identity and synthetic/illustrative status.
- Setup and action.
- Expected and actual results.
- Tested commit SHA.
- CI run ID.
- Database environment.
- Failure evidence and reviewer disposition.

Synthetic authority instruments and identities must be marked ILLUSTRATIVE.

They cannot establish real project authority or the identity of a real person.

# 16. Technical verification and review gates

The following gates remain separate:

1. Definition review and Project Owner approval.
2. Separate implementation authorisation.
3. Implementation branch creation.
4. Application-code and migration implementation.
5. Technical code review.
6. PostgreSQL-backed CI verification.
7. Project Owner implementation acceptance.
8. Separate merge authorisation.
9. Merge and post-merge verification.

The technical review must examine:

- Model relationships and immutability.
- Revision and supersession cardinality.
- Scope schema version enforcement.
- Source provenance.
- Historical event sequencing.
- Time semantics.
- Project isolation.
- Concurrency safeguards.
- Reconstruction state determinism.
- Existing regression tests.
- Migration upgrade and recovery behaviour.

CI success does not itself constitute technical acceptance, independent professional review or HIS-01 acceptance.

No prior review waiver is extended to this increment.

# 17. Traceability matrix

| Definition requirement | Controlling source |
|---|---|
| Stable grant identity and immutable content | Data Model Specification §6; Design Acceptance Matrix C5-M05 |
| Holder-basis representation | Data Model Specification §§3–4; C5-M06 |
| Typed scope and schema version | Data Model Specification §6; C5-M07 |
| Validity and lifecycle | Event and Validation Specification §§2–4; C5-M08 |
| Grant supersession and revision history | Data Model Specification §§6 and 9; C5-M05 |
| Overlapping and contradictory grant representation | Event and Validation Specification §9; C5-M09 |
| Two historical views | Event and Validation Specification §3; C5-M15 |
| Reconstruction-quality states | Event and Validation Specification §§3 and 7, adapted only for per-grant reconstruction quality |
| Migration boundary | Migration and Test Plan §9, C5-MIG-04 |
| Test mapping | Design Acceptance Matrix v0.2; Test Traceability Matrix v0.1 |
| Single-step boundary | AD-3 |
| Identity-binding separation | AD-4 |
| Supersession clarification | TR-03-01 and TR-03-05; AD-13 |
| Mandatory scope-schema versioning | TR-03-02; AD-13 |
| Reconstruction states | TR-03-03; AD-13 |
| Acceptance-test boundary | TR-03-04; AD-13 |
| Per-grant reconstruction boundary | TR-03-06; AD-13 |

# 18. Definition review findings

| Finding | Description | v0.2 disposition |
|---|---|---|
| TR-03-01 | Supersession successor cardinality | Incorporated |
| TR-03-02 | Mandatory scope-schema versioning | Incorporated |
| TR-03-03 | Reconstruction output-state definitions | Incorporated |
| TR-03-04 | Acceptance-test boundary clarification | Incorporated |
| TR-03-05 | Revision lineage versus grant-level supersession | Incorporated |
| TR-03-06 | Per-grant reconstruction boundary | Incorporated |

AD-13 accepts TR-03-01, TR-03-02, TR-03-03, TR-03-05 and TR-03-06 as resolved.

TR-03-04 is addressed through the revised test allocation and explicit separation of grant representation from authority evaluation.

This definition does not claim that implementation-level test execution has occurred.

# 19. Readiness assessment

**Conceptual design:** Accepted for the agreed C.5 MVP scope.

**Implementation definition v0.1:** Accepted for formal technical review under AD-12.

**Technical review:** Completed with disposition ACCEPT WITH CLARIFICATIONS.

**Implementation Definition v0.2:** ACCEPTED BY THE PROJECT OWNER FOR GOVERNANCE PURPOSES on 14 December 2026; AD-13 amendments approved.

**Implementation coding:** Not authorised.

**Migration execution:** Not authorised.

**Implementation branch creation:** Not authorised.

**Technical acceptance:** Not granted.

**Merge authorisation:** Not granted.

Project-specific approval instruments, identity policies, appointment evidence, validity interpretations and precedence rules remain source-dependent. No real project authority assertion is assumed.

# 20. Governance

Unchanged:

- HIS-01: NOT PASSED.
- HIS-02: NOT PASSED.
- P5-T01: BLOCKED.
- MVP readiness: UNESTABLISHED.

WP-02 remains frozen.

AD-3, AD-4 and the accepted implementation decisions remain in force.

No acceptance criterion is automatically upgraded by this definition.

# 21. Submission for Project Owner consideration

**Submitted document:** C5-IMPL-03 Implementation Definition v0.2.

**Project Owner determination:** APPROVED on 14 December 2026. The four determinations and their exact qualifications are recorded in `docs/decisions/DEC-C5-IMPL-03-OWNER-ACCEPTANCE-2026-12-14.md`.

1. AD-13 amendments incorporated — APPROVED, YES.
2. C5-MIG-04 scope preserved — APPROVED, YES, with explicit inventory identification of `UnresolvedScopeAssertion`, `UnresolvedScopeAssertionResolution` and `ApprovalAuthorityScopeSourceMapping`, including associated integrity, traceability and history requirements.
3. Revised acceptance criteria and test boundary suitable — APPROVED, YES.
4. Proceed to a separate implementation-authorisation decision — APPROVED, CONDITIONALLY YES.

This decision accepts Definition v0.2 for governance purposes and permits progression to a separate WP03 implementation-authorisation consideration. It does not authorise implementation or permit coding, migrations or implementation-test activity.

**Definition conclusion**

C5-IMPL-03 v0.2 defines the controlled implementation of authority-grant identity, immutable grant content, holder basis, typed and versioned scope, source provenance, validity and append-only lifecycle history.

It preserves deterministic revision lineage, explicitly sourced grant supersession, historical reconstruction quality and the distinction between grant recording and authority verification.

It remains bounded by C5-MIG-04 and does not introduce delegation, authority verification, AuthorityExercise, decision integration, multi-party approval, project-wide reconstruction or export verification.

**Status: ACCEPTED BY PROJECT OWNER FOR GOVERNANCE PURPOSES — SEPARATE READINESS ASSESSMENT AND IMPLEMENTATION-AUTHORISATION DECISION REQUIRED — IMPLEMENTATION NOT AUTHORISED.**

## 22. WP03 harmonisation clarification — DEC-01 and TECH-01

### 22.1 Scope-schema pin and unresolved assertions (superseding §§4.2 and 7.1–7.3 to the extent of inconsistency)

Operative typed ApprovalAuthorityScope records require the exact immutable ScopeSchemaVersion. Each typed scope record must reference that version directly or inherit it only through a strictly enforced, unambiguous parent-revision relationship.

A revision containing only separately represented UnresolvedScopeAssertion records may have scope_schema_version = NULL because it contains no operative typed scope. A mixed revision containing typed scope and unresolved assertions must carry the exact schema pin for its typed records. The unresolved assertions do not inherit typed status from the revision pin.

A null schema pin, empty typed-scope collection or empty source JSON object must never be interpreted as unrestricted scope or absence of conditions. Express unrestricted scope must be represented explicitly under the applicable immutable schema.

UnresolvedScopeAssertion is not ApprovalAuthorityScope. It cannot establish or extend authority, satisfy a required typed dimension, produce a positive scope-match result or evidence unrestricted scope. It must not be silently converted to typed scope. Preserve original wording, source instrument/version/location, grant/revision, reason, provenance/evidence, actor/attribution quality, occurrence/recording times and correction/resolution history. A later resolution creates a separately attributable typed-scope record under the exact immutable schema; the original unresolved assertion remains unchanged and retrievable.

Structurally invalid typed records are not made acceptable by labelling them unresolved. Cross-project, wrong-parent, missing-schema-for-typed-scope and schema-mismatch conditions are structural integrity failures. Do not silently repair or substitute a newer schema.

### 22.2 WP02 source assertions and source mapping (supplementing §8)

The four existing WP02 JSON fields — permitted_action, matter_conditions, subject_conditions and limits_conditions — remain immutable grant-revision content assertions. WP03 typed scope is a separately traceable interpretation; it does not overwrite, delete, backfill or silently reinterpret those fields.

Source-to-typed-scope mapping is an explicit ApprovalAuthorityScopeSourceMapping relationship. Each mapping row represents one edge from one exact source location to one exact ApprovalAuthorityScope record. One-to-many and many-to-one mapping are permitted only where source meaning supports them. Enforce edge uniqueness on (grant_revision_id, source_field_name, source_json_pointer, target_scope_id); this rejects duplicate edges without prohibiting supported cardinalities. Each edge must be project- and exact-revision-consistent, attributable, provenance-backed and historically traceable. Corrections/supersessions must not silently reassign or erase the original edge.

A source location is identified by source_field_name and a field-relative RFC 6901 source_json_pointer. The empty pointer "" identifies the root value of the named source field; it is not a missing pointer. A missing pointer is not root. For non-empty pointers, require valid RFC 6901 syntax and reject malformed pointer syntax and escape tokens other than ~0 and ~1. Reject invalid or out-of-range array indexes, including non-canonical leading-zero indexes; structural pointer errors must not be reclassified as unresolved source meaning or silently resolved as root. Resolve against the exact immutable grant revision and named source field. The original JSON remains unchanged.

Material discrepancies between WP02 source assertions and WP03 typed scope remain explicit, attributable and unresolved until authorised disposition. They block positive scope interpretation wherever material. The evaluator must not choose whichever representation produces a positive result.

### 22.3 TECH-01 immutable schema interpretation

Preserve the WP01 canonical_sha256 calculation over canonicalised ScopeSchemaVersion.definition unchanged. Preserve comparison_semantics_version as a separate mandatory field and exact ScopeSchemaVersion.version_id as authoritative schema identity. Retain application-level and PostgreSQL whole-row immutability controls. T31-A–T31-G remain required direct-PostgreSQL verification cases. No composite fingerprint, external signing, privileged-operator tamper-resistance or runtime semantics-version support is claimed.

### 22.4 WP03-specific readiness gate

Programme-level AD-20 does not close the separate WP03-specific readiness gate. WP03 implementation remains NOT AUTHORISED until the Project Owner separately accepts the completed WP03 readiness assessment and issues explicit WP03 implementation authorisation. No coding, migration, model, implementation-test or implementation-branch activity is authorised by this definition.

### 22.5 Source completeness qualification

WP03-AC13–AC18, WP03-T18–T40, OQ-WP03-01–10, the original C1–C12 checklist, four-part workflow_5.docx and the separate authoritative WP03 v0.2 source/review package remain UNRECOVERED. They are not reconstructed by this definition. C503-AC01–AC18 are not substitutes for missing WP03 acceptance criteria. The Project Owner approved the source-governance disposition on 11 December 2026: the identified materials are formally recorded as UNRECOVERED source limitations, and BR-02 is CLOSED for that disposition only. No missing requirement, test, open-question record, review-package content or checklist item is reconstructed or inferred. This does not close OQ-WP03-11, freeze the WP03 definition, establish readiness or authorise implementation.


### 22.6 Subsequent Project Owner closure of OQ-WP03-11 — 14 December 2026

The Project Owner subsequently accepted closure of OQ-WP03-11 on 14 December 2026. The question is CLOSED as recorded in the Design Resolution Register v0.3 §18.3. This later decision supersedes the earlier pre-closure statement in §22.5 that OQ-WP03-11 was not closed.

The closure is limited to the harmonised semantic direction, source-preservation requirements, mapping requirements, unresolved-assertion handling and documented closure conditions. It does not recover the listed source materials, accept the complete C5-IMPL-03 Definition v0.2, freeze the WP03 definition, establish WP03 readiness or authorise WP03 implementation.

The Definition v0.2 Project Owner consideration recorded in §§19 and 21 was subsequently determined by the Project Owner on 14 December 2026, as recorded in §23 and the dedicated decision record. The definition is accepted for governance purposes and may proceed to a separate WP03 implementation-authorisation consideration. The separate WP03 readiness and implementation-authorisation gate in §22.4 remains in force. WP03-HARM-01–12 and TECH-01 T31-A–T31-G remain planned and unexecuted.


# 23. Project Owner decision — Definition v0.2 governance acceptance — 14 December 2026

The Project Owner approved all four determinations in the decision record at `docs/decisions/DEC-C5-IMPL-03-OWNER-ACCEPTANCE-2026-12-14.md`:

1. AD-13 amendments incorporated — APPROVED, YES.
2. C5-MIG-04 scope preserved — APPROVED, YES. The implementation inventory must explicitly identify `UnresolvedScopeAssertion`, `UnresolvedScopeAssertionResolution` and `ApprovalAuthorityScopeSourceMapping`, together with their integrity, traceability and history requirements.
3. Revised acceptance criteria and test boundary suitable — APPROVED, YES.
4. Proceed to a separate implementation-authorisation decision — APPROVED, CONDITIONALLY YES.

Definition v0.2 is accepted for governance purposes and may proceed to a separate WP03 implementation-authorisation consideration. This is not implementation authorisation. It does not start coding or migrations and does not execute WP03-HARM-01–12 or TECH-01 T31-A–T31-G. A separate readiness assessment and separate explicit Project Owner implementation-authorisation decision remain required.

**WP03 implementation status: NOT AUTHORISED.**
