# HIS-01.B — Historical Primitives and Reconstruction Rules

**Work package:** HIS-01.B — design only  
**Baseline:** AEC-MVIS-001 v0.1; WP-02 conceptual baseline frozen  
**Depends on:** HIS-01.A accepted oracle and illustrative timeline  
**Status:** Proposed technical design for owner review — NOT approved for implementation  
**Repository baseline reviewed:** `main` at `cd4c789d333022f6b0de9df3fbdae480992371ec`  
**Scope:** Common history primitives and rules only. No application models, migrations, APIs, services or tests are implemented by this document.

---

## 1. Purpose and decision sought

HIS-01.B defines a consistent technical foundation for the project-wide historical reconstruction described in the HIS-01 plan and ten-question oracle.

The design must allow an independent reviewer to establish:
- what a project record said at a selected time;
- which lifecycle events had occurred by that time;
- when each event occurred and when the system recorded it;
- who performed or asserted the action, in what project context;
- which exact revision and source material were involved;
- what was known at the time, and what is understood now;
- where history is incomplete or cannot be established.

**Decision sought:** review and agree the primitives, timestamp contract, revision/event distinction, attribution, correction/supersession, project scoping, reconstruction and integrity rules in this document before HIS-01.C implementation begins.

This is a design proposal, not evidence that HIS-01 has been implemented or passed.

## 2. Existing implementation baseline and constraints

The current `main` branch contains:
- immutable `EvidenceAsset` registration metadata with `uploaded_at`;
- `EvidenceLink` with immutable target identity, `created_at`, and mutable-once withdrawal fields (`withdrawn_at`, `withdrawn_by`, `withdrawal_reason`);
- immutable `EvidenceSupersession` with `occurred_at` and `recorded_at`;
- immutable `ReviewDecision` with `occurred_at` and `recorded_at`;
- frozen `DecisionBasisSnapshot` and `DecisionBasisItem` for one decision;
- an asset-specific supersession history endpoint and a separate one-decision reconstruction export.

The repository does not yet contain the document, requirement, observation/action, contractor response, verification, membership or authority records needed by the ten-question oracle. The one-decision snapshot is not a project history store.

### 2.1 Confirmed gap: EvidenceLink withdrawal record time

The existing withdrawal service sets `withdrawn_at = timezone.now()` and saves the actor and reason on the existing link row. There is no separate `withdrawal_recorded_at`. Consequently, the current model cannot distinguish a withdrawal's effective/occurrence time from the time the application recorded it. Its present workflow normally makes them close, but that is not a sufficient historical contract.

Do not silently reinterpret `withdrawn_at` as both timestamps, nor add an ad hoc timestamp field without a migration and legacy-data policy. Section 11 proposes the controlled transition.

## 3. Core design principles

1. **Domain ownership:** each domain record owns the authoritative history of its own content and lifecycle.
2. **No competing generic event store:** shared history infrastructure supplies common fields, constraints and conventions; it must not become a second authoritative copy of domain facts.
3. **Immutable facts:** material content revisions and lifecycle events are append-only through ordinary application operations.
4. **Two clocks:** occurrence/effective time and system record time are distinct and both retained.
5. **Stable identity:** a continuing record has a stable identity; each material content revision and each lifecycle event has its own identity.
6. **Explicit provenance:** source, method and confidence are recorded where known; missing provenance is not invented.
7. **Project isolation:** every historical fact is attributable to one project context and cross-project references are rejected.
8. **Historical attribution:** the person/organisation context at the time remains identifiable even if an account, membership or authority grant later becomes inactive.
9. **Unknown is a valid result:** absent or unreliable history is reported as unknown/incomplete, not as proof that an event did not happen.
10. **No automatic retrospective effect:** later information does not rewrite earlier revisions, determinations, assessments or decisions.

## 4. Shared primitive pattern

The recommended pattern is **shared abstract model mixins plus domain-owned concrete records**, not a single polymorphic event table.

### 4.1 Stable domain identity

Each domain record has:
- `record_id`: stable UUID for the continuing subject (for example, one observation or one controlled document identity);
- `project_id`: immutable project scope;
- `record_type`: a stable domain identifier where a cross-domain reference needs it.

A record identity is not a content revision and is not a lifecycle event. A resubmission concerning the same continuing subject may create another revision under the same record identity; a genuinely different subject or purpose receives a new identity.

### 4.2 Immutable content revision

A reusable abstract revision mixin is proposed for records whose content changes materially. Each concrete domain revision table owns:
- `revision_id`: stable UUID;
- `record_id`: parent stable identity;
- `revision_number` or domain sequence identifier;
- immutable content fields or a controlled structured content payload;
- `created_by` / actor attribution;
- `occurred_at`: when the revision was issued, authored or otherwise became effective in the source domain, if known;
- `recorded_at`: when this system first accepted the revision record;
- optional `supersedes_revision_id` and correction/supersession reason;
- provenance/source reference and time-quality metadata.

The exact content representation remains domain-specific. A DocumentVersion, RequirementRevision, ContractorSubmissionVersion and ObservationRevision should not be forced into one universal content schema.

A revision is not a status event. For example, a document revision may exist without being authorised for construction; authorisation is a separate lifecycle/decision fact.

### 4.3 Immutable lifecycle event

Each concrete domain event table should use a shared abstract event mixin with:
- `event_id`: stable UUID;
- `project_id`;
- target `record_id` and, where meaningful, exact `revision_id`;
- domain-specific event type and domain-owned event fields;
- actor attribution (Section 7);
- `occurred_at`: event/effective time, nullable only where genuinely unknown;
- `recorded_at`: server-assigned first-recorded time;
- provenance/source reference;
- optional correction/supersession relationship and reason.

The concrete table remains authoritative. Examples include a document receipt event, construction-authorisation event, requirement confirmation determination, applicability determination, observation status transition, corrective-action response receipt, verification attempt, membership grant/revocation, authority grant/delegation/revocation and evidence-link withdrawal.

Do not store all these as arbitrary JSON rows in a universal `HistoryEvent` table. JSON may be appropriate for bounded snapshots or supplementary metadata, but must not replace typed domain fields, constraints or domain ownership.

### 4.4 Shared query projection

A read-only reconstruction service may normalise supported domain revisions/events into a common internal representation for sorting and query output. This is a projection, not a new source of truth. Every projected item must retain its originating model/table, stable ID, project, revision, actor, timestamps and source reference so a reviewer can trace it back.

## 5. Timestamp contract

### 5.1 Definitions

| Field | Meaning | Authority |
|---|---|---|
| `occurred_at` | When the action/event happened in the real or project process, or when a source fact became effective | Supplied with evidence/provenance; may be unknown |
| `recorded_at` | When this application first persisted the fact | Server assigned; not client-editable |
| `captured_at` | When an evidence asset was captured, if known | Evidence metadata only; not a substitute for event time |
| `issued_at` | When a source document/revision was issued by its originator | Document-domain fact; not proof of project receipt |
| `received_at` | When the project received a submission/document | Receipt-domain fact; distinct from issue and system record time |
| `effective_from/to` | Period during which a grant, membership, authority or other time-bounded state applies | Domain determination; not interchangeable with recorded time |

### 5.2 Rules

- All query timestamps must be offset-aware ISO-8601 values. Reject naive query timestamps.
- Store instants using timezone-aware database timestamps; normalise comparisons to UTC.
- Preserve the original supplied offset and/or named timezone context where it is material to interpreting the source. Do not discard source-time context merely because comparison uses UTC.
- `recorded_at` is assigned by the server at first persistence and is immutable. Client input cannot backdate it.
- `occurred_at` may be earlier than `recorded_at`; this is the expected representation of back-entry.
- A missing occurrence time must remain explicitly unknown. Do not silently substitute `recorded_at` or current time.
- If a time is approximate (date-only, time range, estimated), retain its precision/quality and source. Do not invent a precise instant. The query must disclose whether it can safely compare that value with T.
- A correction to a timestamp is a new attributable correction event/revision; never overwrite the original timestamp.
- Use inclusive boundaries: timestamp `<= T` is included.
- Event ordering must be deterministic: primary selected timestamp, then the other timestamp, then stable event/revision UUID. Where domain sequence is authoritative, expose it explicitly rather than relying on database insertion order.

### 5.3 Two historical views

For query instant T:

**As known then**
- Include a fact only if its `recorded_at <= T`.
- A fact recorded after T is excluded even if its occurrence/effective time is earlier.
- Display both timestamps for included facts where available.

**As now understood**
- Include a fact if its reliable `occurred_at <= T`, even if `recorded_at > T`.
- Preserve and display the later `recorded_at`; flag it as back-entered relative to T.
- Do not use this view to imply the project knew the fact at T.

For events with unknown or insufficiently precise occurrence time, the system cannot safely include them in the as-now-understood state. Return them in an uncertainty/coverage section where relevant, not as silently included or silently absent.

### 5.4 Document dates

A printed issue date, authored date or transmittal date is not proof that the project received a document. The model must preserve separate issue, receipt and application record times. At 20 March in the oracle, DRG-004 Rev 03 may be shown as issued on 15 March in the as-now-understood view, but must not be represented as received or known by the project until 2 April.

## 6. State reconstruction rules

1. Reconstruct state by selecting the immutable revisions and applicable lifecycle events whose relevant timestamps satisfy the selected view.
2. Derive historical state from those selected facts and domain rules; do not query mutable current status fields and pretend they represent past state.
3. Keep content, applicability/confirmation, compliance assessment, lifecycle status and approval/authority as separate concepts.
4. A revision does not automatically supersede a determination or decision. The domain must record the relevant transition and any reassessment.
5. A later event cannot alter the historical content of an earlier revision or the frozen basis of an earlier decision.
6. For each domain, define an explicit state reducer/transition rule and test it against the oracle. Do not create a universal reducer that assumes all domains share the same lifecycle.
7. If the source record predates the system's history coverage, return an explicit coverage boundary and unknown/incomplete state. Do not manufacture a baseline event.
8. Query results must identify the selected view, T, execution time, schema/version, included facts, excluded/uncertain facts where material, and coverage by domain.

The project-wide endpoint remains the one specified in the HIS-01 plan. HIS-01.B does not change that API contract.

## 7. Actor attribution and project scope

### 7.1 Attribution

Every material revision/event must preserve the actual acting individual where one exists, not merely a generic role label. The recommended attribution value comprises:
- stable actor subject identifier;
- nullable protected reference to the authenticated user account where applicable;
- actor display/name snapshot as represented at the time;
- organisation identity/context where applicable;
- project membership reference or historical membership identity where applicable;
- actor category (individual, organisation/system process, imported source) and attribution method;
- source/provenance reference for imported or externally asserted facts.

The exact identity/privacy implementation requires a separate detailed field-level review, but it must meet WP-02's Historical Attribution Preservation rule. Deactivation must not destroy historical attribution. Avoid hard-deleting user/organisation identities referenced by historical facts.

A system-generated or imported event must identify that process/source; it must not be falsely attributed to a human user.

### 7.2 Authority is separate

Actor identity, project membership, software permission and approval authority are separate. A role label, staff flag or project membership does not prove approval authority. A decision should reference the specific authority grant/determination relied upon where the domain requires it, while preserving the actual individual who exercised it.

Authority validity is evaluated against its effective period and recorded history. Revocation does not silently invalidate a prior decision; reassessment is a separate recorded act.

### 7.3 Project scoping

- Every revision/event has one immutable project scope.
- Every relationship between project-scoped records validates that both ends belong to the same project.
- Cross-project references are rejected at service and database-constraint levels where technically enforceable.
- Historical queries must apply project scope before returning any record or coverage metadata that could leak another project's existence.
- The current interim uploader/staff rule is not a production membership/authority design and must remain labelled as such until replaced.

## 8. Correction, supersession and withdrawal

These are distinct operations and must not be conflated.

### 8.1 Correction

A correction records that a prior fact was wrong or incomplete. It must:
- preserve the original revision/event unchanged;
- create a new correction record/event with stable identity;
- identify the exact target being corrected;
- state the correction reason, actor, occurred-at (if known) and recorded-at;
- identify corrected values or point to a corrected immutable revision;
- preserve whether the correction changes historical understanding only or also changes a current domain state.

A correction does not erase what the system previously knew. As-known-then before the correction was recorded must still return the original information.

Do not overload the correction action's own time with the time of the fact being corrected. The correction record must preserve (a) when the correction/assertion was made, (b) when the correction was recorded by this system, and (c) the corrected occurrence/effective time or corrected value asserted about the target fact, with its source and confidence. The target fact/event remains identifiable and unchanged. As-known-then excludes the correction until its correction record time. As-now-understood may use the corrected fact time to reconstruct what is now understood to have happened by T, but the result must visibly retain the later correction/assertion and record times and identify that the interpretation is retrospective. Domain-specific rules must determine whether a correction changes the historical interpretation, rather than treating every correction as an ordinary new event at the date it was entered.

### 8.2 Supersession

Supersession means a new revision/event replaces an earlier one for subsequent use. It does not delete or rewrite the earlier item. Preserve:
- prior and successor identities;
- actor, reason and both timestamps;
- scope and target;
- whether supersession is content-level or lifecycle-level.

The earlier revision remains reconstructible for any T before supersession became effective/known under the selected view.

### 8.3 Withdrawal

Withdrawal ends a relationship or withdrawable assertion; it does not delete the underlying asset or erase the fact that the relationship existed. Preserve the withdrawal actor, reason, occurred-at and recorded-at separately. A withdrawal after T must not make the link appear withdrawn at T.

## 9. Relationship to AuditEvent

AuditEvent is a security/operations trail: who attempted or performed an application operation, when the system logged it, request/correlation context and outcome where available.

Domain history answers what engineering/project fact or decision was established. Therefore:
- successful domain writes should normally produce both a domain record/event and an audit event in the same transaction where feasible;
- failed attempts may appear in AuditEvent without a domain event;
- audit logs may corroborate actor, operation and transaction time;
- domain history must remain reconstructible if an audit log is unavailable or rotated under its own retention policy;
- AuditEvent must not be used to infer that a domain fact exists merely because an endpoint was called;
- domain events must not be duplicated by copying every audit row into a generic history table.

A mismatch between audit and domain records should be surfaced for investigation; neither should be silently rewritten to make them agree.

## 10. Immutability and integrity controls

### 10.1 Application controls

- Create-only services for immutable revisions and events.
- Model-level update/delete guards as a secondary control, consistent with current EvidenceAsset/ReviewDecision patterns.
- Database transactions for related revision/event/snapshot writes.
- Unique constraints for revision sequence, event identity and domain-specific one-time transitions where required.
- Foreign keys with protective deletion behaviour for referenced historical actors and source records.
- Explicit validation for same-project relationships.
- Append-only correction/supersession rather than mutation.
- Deterministic canonical serialisation and digest for portable reconstruction packages/snapshots where integrity evidence is required.

### 10.2 Database and operational limits

Django model guards do not prevent direct SQL, privileged database edits, storage tampering or a database administrator rewriting rows and recomputing hashes. Do not describe application-level immutability or a hash as tamper-proofing or a digital signature.

Stronger assurance would require separately designed controls such as restricted database roles, immutable backups/WORM retention, externally anchored hashes or signed exports, key custody and monitored administrative access. These are not frozen by HIS-01.B and should be assessed against threat model, cost and operational capacity.

## 11. EvidenceLink withdrawal transition

The current `EvidenceLink` row stores withdrawal state directly and lacks `withdrawal_recorded_at`. Proposed migration path:

1. Introduce an immutable `EvidenceLinkWithdrawal` domain event with its own UUID, FK to the link, actor, reason, `occurred_at` and server-assigned `recorded_at`.
2. For new withdrawals, create the event and update the existing link's current convenience fields in one database transaction. The event is authoritative for historical reconstruction; convenience fields are a current projection only.
3. Preserve the existing `withdrawn_at`, `withdrawn_by` and reason fields for API compatibility during transition. Do not reinterpret old values as reliable separate occurrence and record timestamps.
4. For existing withdrawn rows, do not fabricate a historical `recorded_at`. Mark withdrawal record-time coverage as unknown/legacy unless a reliable independent record (for example, a verifiable audit record) supports a migration value. If an audit record is used, retain its provenance and confidence; do not silently treat it as equivalent to a domain event.
5. Add a migration report/test proving that every existing withdrawn row is accounted for as migrated-with-evidence or legacy-unknown.
6. Only remove or deprecate convenience fields in a later, separately reviewed compatibility change.

This is an additive transition proposal, not a migration implementation.

## 12. Proposed minimum shared interfaces

The following are conceptual interfaces, not final Django field declarations:

**Immutable revision**
- stable record identity and project scope;
- revision identity and domain sequence;
- immutable domain content;
- actor attribution;
- occurrence/effective time and server record time;
- provenance and time-quality metadata;
- optional explicit predecessor/correction relationship.

**Immutable domain event**
- event identity and project scope;
- target record and optional exact revision;
- typed domain event name and domain-owned data;
- actor attribution;
- occurrence/effective time and server record time;
- provenance and time-quality metadata;
- optional explicit correction/supersession relationship.

**Reconstruction result item**
- source domain and source model;
- source record/revision/event IDs;
- event/revision type;
- actor attribution;
- occurred/recorded timestamps and time-quality;
- selected-view inclusion/exclusion reason;
- provenance reference;
- integrity/coverage state.

No generic event table, generic lifecycle enum, universal state reducer or universal content JSON schema is approved by this proposal.

## 13. Required design-level acceptance checks

Before HIS-01.B is accepted, the reviewer should confirm that the design can explain and test:

1. Stable record identity versus immutable revision identity versus event identity.
2. A content revision that exists but is not authorised for construction.
3. An event occurring before T but recorded after T, with different results in the two views.
4. An event exactly at T under the inclusive boundary.
5. A document issue date before T but project receipt after T.
6. A later correction that preserves what was known before correction.
7. Supersession without destruction of the earlier revision.
8. Unknown or imprecise event time without false inclusion/exclusion.
9. Actor attribution after account/membership deactivation.
10. Project scoping and cross-project rejection.
11. AuditEvent corroboration without making it the domain source of truth.
12. Legacy EvidenceLink withdrawals without invented record times.
13. Application-level append-only controls clearly distinguished from database-level tamper resistance.
14. A reconstruction projection traceable to authoritative domain rows.
15. All ten HIS-01 oracle questions remaining answerable without changing the oracle.

## 14. Decisions intentionally left open

This document does not freeze:
- final Django app boundaries or exact model/table names;
- whether actor attribution is implemented through a dedicated immutable attribution table or a carefully constrained embedded snapshot;
- exact storage/retention or cryptographic anchoring architecture;
- production authorisation policy and approval workflow cardinality;
- final API response schema beyond the already agreed HIS-01 query contract;
- all domain-specific lifecycle states beyond those already governed by WP-02 and the oracle.

Resolve these in focused design decisions only when needed by a concrete implementation requirement. Do not reopen WP-02 or introduce a universal precedence rule.

## 15. Explicit exclusions and governance

- No HIS-01 application code, persistent domain models, migrations, endpoints or services are authorised by this document.
- No HIS-01.C work may begin until HIS-01.B is reviewed and explicitly accepted.
- WP-02 remains frozen.
- HIS-01 remains NOT PASSED.
- HIS-02 remains NOT PASSED.
- P5-T01 remains BLOCKED.
- Acceptance criteria remain unchanged.
- MVP readiness remains unestablished.
- The illustrative drainage timeline remains synthetic test data, not project fact.

**Proposed disposition:** submit this design for technical review. Record each requested change and its rationale. After review, issue a revised design for explicit owner acceptance; only then prepare the HIS-01.C implementation plan.
