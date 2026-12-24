# OQ-015 Consolidated Conceptual Specification v0.1

**Project:** AEC Workflow Intelligence Engine  
**Date:** 22 December 2026  
**Status:** Draft for independent conceptual review  
**Authority:** Project Owner / Gatty1  
**Decision basis:** OQ-015-A through OQ-015-F, each approved for conceptual drafting only  
**Document class:** Controlled conceptual drafting artefact

---

## Document control and status

| Item | Position |
|---|---|
| Version | 0.1 |
| Status | Draft; not accepted as baseline |
| Scope | Consolidation of six approved OQ-015 conceptual directions |
| Source decisions | OQ-015-A, B, C, D, E and F |
| Permitted use | Conceptual review and evidence reconciliation |
| Implementation status | Not authorised |
| OQ-015 status | OPEN |

### Governance statement

This specification records and reconciles Project Owner-approved conceptual directions. It does not approve entity structures, attributes, cardinalities, database tables, APIs, technology, deployment, detailed security controls or implementation requirements.

The source logical architecture expressly states that its domains are logical rather than deployable services or tables, and that it is not a validated architecture. The entity review similarly states that no entity structure, attribute set or relationship is approved or validated. This document preserves those restrictions.

No source gap, proposed control or recommendation is upgraded to an approved technical design merely by inclusion here.

## 1. Purpose

Provide one coherent conceptual account of access, external AI processing, retention, export, offline capture and departure management, while preserving:

- historical integrity and reconstructability;
- separation of permission, responsibility and professional authority;
- traceability of records, evidence, decisions and processing;
- explicit uncertainty, incompleteness and deferred matters;
- consistency across the six approved decisions.

## 2. Source and decision hierarchy

### 2.1 Project Owner decisions

| Decision | Approved direction | Approval scope |
|---|---|---|
| OQ-015-A | A3 — Project-scoped access with least privilege and controlled sharing | Conceptual drafting only |
| OQ-015-B | B2 — External AI Processing by Explicit Opt-in with Safeguards | Conceptual drafting only |
| OQ-015-C | C4 — Hybrid Controlled-Retention Model | Conceptual drafting only |
| OQ-015-D | D4 — Hybrid Controlled Export with Reconstruction Support | Conceptual drafting only |
| OQ-015-E | E4 — Hybrid Controlled Offline Capture with Explicit Conflict Resolution | Conceptual drafting only |
| OQ-015-F | F4 — Hybrid Controlled Departure with Historical Attribution Preservation | Conceptual drafting only |

The individual decision statements and conditions are controlling for this specification. If a summary conflicts with an individual decision, the individual Project Owner decision governs.

### 2.2 Technical source artefacts consulted

- `MVP_V3_ACCEPTANCE_CRITERIA.md` v0.1, draft/proposed, 27 November 2026.
- `MVP_V3_ENTITY_REVIEW.md` v0.1, draft for project review, 27 November 2026.
- `LOGICAL_ARCHITECTURE.md` v0.1, draft/proposed, 27 November 2026.
- `VALIDATION_REPORT.md` v0.1, draft for project review, 27 November 2026.

These source artefacts are not themselves evidence of acceptance. In particular:

- Acceptance criteria state that no criterion has passed because acceptance evidence has not yet been produced.
- Entity review states that all proposed metadata, recommendations and dependencies are logical needs, not a schema.
- Logical architecture states that it is not validated and that proposed changes have not been re-run through scenarios.
- Validation report concludes NOT READY and records failed traceability, governance, revision-integrity and acceptance-criteria gates.

### 2.3 Interpretation labels used in this document

- **Owner-approved principle:** expressly approved in one of OQ-015-A–F.
- **Existing source principle:** stated in the supplied logical architecture or related source artefacts, but not thereby technically validated.
- **Proposed conceptual control:** a drafting-level interpretation needed to make approved principles coherent; requires review and, where material, Project Owner confirmation.
- **Open question:** insufficiently determined.
- **Deferred capability:** explicitly outside the present conceptual scope or retained for later decision.
- **Production/operational gate:** must be addressed before relevant production use, but is not automatically a blocker to conceptual drafting or conceptual baseline review.

## 3. Conceptual scope and exclusions

### 3.1 In scope

1. Project-scoped access, least privilege and controlled sharing.
2. Explicitly authorised external AI processing and human review.
3. Retention, restriction, deletion, historical integrity and legal-hold compatibility.
4. Selective exports and separately authorised project archives.
5. Historical reconstruction and completeness declarations.
6. Limited offline capture candidates and explicit conflict management.
7. Departure, access revocation, historical attribution and handover.
8. Cross-cutting identity, authority, time, lifecycle and provenance concepts.

### 3.2 Explicitly not approved

This specification does not approve:

- database schema, tables, columns, keys, cardinalities or entity relationships;
- API contracts, event formats, file formats or export technology;
- identity provider, authentication protocol or authorisation product;
- encryption algorithm, key-management design or device-management product;
- AI provider, model, hosting location or integration;
- synchronisation algorithm or automatic conflict-resolution implementation;
- specific retention periods, deletion schedules or legal conclusions;
- production deployment, coding, prototype changes or scenario execution.

### 3.3 Relationship to existing architecture

The logical domains in `LOGICAL_ARCHITECTURE.md` remain conceptual domains, not services or physical data structures. This specification adds OQ-015 governance concerns across those domains without creating new entities or prescribing how they must be represented.

## 4. Core conceptual rules

The following rules reconcile the six Owner decisions with the supplied logical architecture. Their conceptual meaning is suitable for review; their technical realisation remains unapproved.

### 4.1 Identity and attribution

1. A person’s historical contribution remains attributable to that person after account deactivation, renaming, transfer or departure.
2. Account state and historical identity are distinct concepts.
3. A record’s identity is distinct from the identity of the person or organisation that created, changed, reviewed or decided upon it.
4. Where an action is performed on behalf of an organisation or under delegated authority, the historical record must preserve enough context to interpret the actor and authority basis.
5. Reassignment of a task does not rewrite authorship or transfer the authority under which an earlier decision was made.
6. Stable identity and historical account-binding evidence must remain available for authorised reconstruction, subject to applicable lawful restrictions.

**Open design question:** What minimum identity evidence is necessary to preserve attribution while avoiding unnecessary retention of personal information? This requires privacy, legal and security review before production policy is set.

### 4.2 Permission, responsibility and authority

These are separate concepts:

- **Permission:** whether a user may perform an operation within a project and organisation scope.
- **Responsibility:** who is currently assigned to perform or coordinate a task.
- **Professional/decision authority:** whether a person is authorised to make a particular decision for a defined matter, scope and period.

Consequences:

1. Permission to view or edit does not confer approval authority.
2. Responsibility reassignment does not automatically transfer approval authority.
3. An administrator’s ability to manage access does not confer engineering authority.
4. A pending approval remains pending after departure or reassignment until a properly authorised decision is made.
5. Contractor, consultant, client and administrator labels do not independently establish authority.
6. Any decision must remain attributable to the person and authority basis applicable when it was made.

This is consistent with the logical architecture’s distinction between permission and authority and with OQ-015-A and OQ-015-F.

### 4.3 Time and historical knowledge

The conceptual model must distinguish at least:

- **Event/effective time:** when an activity occurred or a state took effect.
- **Recorded time:** when the information entered the system.
- **Processing time:** when a system or external provider processed information.
- **Decision time:** when a human decision was made.
- **Synchronisation time:** when an offline record was transferred or reconciled.

The terms are conceptual distinctions, not a prescribed timestamp schema.

Historical reconstruction must offer two clearly labelled views:

1. **As known then:** information recorded and available by the selected historical time.
2. **As now understood to have occurred:** later-recorded information interpreted by its event/effective time, with back-entry and later knowledge visibly distinguished.

An export, AI run, offline synchronisation or departure process must not collapse these distinctions.

### 4.4 Record lifecycle and historical integrity

1. Material engineering content and decision bases must not be silently overwritten.
2. Material revisions remain distinguishable from lifecycle/status events.
3. Corrections and superseding records preserve the earlier record and the reason or basis for change.
4. A later record does not retrospectively rewrite what was known or decided earlier.
5. A record may be pending, disputed, restricted, superseded or otherwise limited without being represented as approved.
6. An audit event supports the business record; it is not a substitute for preserving the actual material history and decision basis.

The source logical architecture proposes immutable material revisions and status derived from events. The exact division between revisions and events remains subject to conceptual review and is not a technical schema decision.

### 4.5 Evidence and provenance

Evidence must remain distinguishable by:

- identity and project context;
- origin and capture provenance;
- creator/uploader or originating actor, where known;
- event/capture time and recorded time, where known;
- relationship to the record or decision it supports, contradicts or contextualises;
- integrity information where available;
- restriction, withdrawal, supersession or retention status.

A hash may support file-integrity checking but does not by itself prove who captured a file, when or where. The trust level of capture metadata must not be overstated.

### 4.6 Professional decision versus automated processing

1. AI and automated processing outputs are proposals or processing results, not professional decisions.
2. An AI extraction, comparison or recommendation remains unconfirmed until the required human review occurs.
3. A processing run must remain distinguishable from physical work execution and planned activity.
4. Exporting a record or processing output does not validate the underlying engineering decision.
5. Synchronising offline data does not approve it.
6. Resolving a synchronisation conflict does not itself constitute engineering acceptance or release.

## 5. OQ-015-A — Access, visibility and information sharing

**Approved direction:** A3 — Project-scoped access with least privilege and controlled sharing.

### 5.1 Approved principles

1. Access is project-scoped.
2. Permissions follow least privilege.
3. Private drafts remain restricted until explicitly authorised for sharing or release.
4. Cross-organisation sharing is explicit, controlled and auditable.
5. Changes to access, ownership and sharing remain historically traceable.
6. View/edit permission is not engineering approval authority.

### 5.2 Proposed conceptual controls

For review, access decisions should be interpretable against:

- project and organisation scope;
- the user’s membership or participation context;
- the permitted operation and record/file scope;
- the authorising actor or policy basis;
- the effective period and subsequent changes;
- whether a record is private, shared or released.

These are conceptual information needs, not approved fields or an access-control implementation.

### 5.3 Open matters

- Project/organisation role matrix.
- Record-level visibility between multiple contractors or consultants on one project.
- Project data ownership and controller/processor responsibilities.
- Contractual information-sharing restrictions.
- Access to historical records after membership ends.
- Emergency access and exception authority.

### 5.4 Production gate

Before production use, the organisation must validate project contracts, information-access requirements, security controls, access revocation and the role/organisation matrix.

## 6. OQ-015-B — External AI processing

**Approved direction:** B2 — External AI Processing by Explicit Opt-in with Safeguards.

### 6.1 Approved principles

1. External AI processing is disabled by default.
2. Processing requires explicit authorisation.
3. Information is classified before transmission.
4. Providers, purposes and permitted data categories require approval.
5. Confidential or restricted information is not transmitted without assessment and authorisation.
6. AI findings, extractions and recommendations remain unconfirmed until professionally reviewed.
7. Provider, input-version, processing-configuration, output and human-review information remains traceable.
8. Core workflows remain usable when an external AI service is unavailable.

### 6.2 Proposed conceptual controls

An external processing activity should be interpretable by reference to:

- the authorisation for processing;
- the approved provider and purpose;
- the information category permitted;
- the exact input record/document revisions;
- processing configuration or model/service identification where available;
- output and processing outcome;
- human review, correction or rejection disposition;
- failure or unavailability where relevant.

This does not prescribe a `ProcessingRun` schema or provider integration. The existing architecture’s distinction between machine output and human action is retained.

### 6.3 Open matters

- Provider selection and contractual terms.
- Processing and storage locations.
- Cross-border transfer requirements.
- Provider retention, deletion and training-use terms.
- Security assessment and incident handling.
- Human-review competence and correction procedures.
- Cost, reliability, outage and exit arrangements.

### 6.4 Production gate

No actual external transmission is authorised by this conceptual approval. Provider, legal, privacy, contractual and security assessments must precede production use.

## 7. OQ-015-C — Retention, deletion and historical integrity

**Approved direction:** C4 — Hybrid Controlled-Retention Model.

### 7.1 Approved principles

1. Preserve material engineering records, revisions, decisions and audit history according to applicable obligations.
2. Do not silently overwrite, alter or retrospectively rewrite historical records.
3. Restriction or deletion requires a documented legal, contractual or otherwise authorised basis.
4. Where legally permitted, retain a non-sensitive event identifying action, authority, reason and date.
5. Assess dependencies on decisions, evidence, reports, deliverables and historical reconstruction before restriction or deletion.
6. Distinguish material records, temporary processing data, drafts, uploads and generated outputs in retention treatment.
7. Retention periods derive from applicable legal, contractual, organisational and project requirements.
8. Address backup retention, restoration and eventual expiry.
9. Authorised legal holds prevent premature deletion until properly released.
10. Retention controls remain compatible with export and traceability.

### 7.2 Proposed conceptual controls

Retention treatment should be determined by record category and applicable obligation, not by one universal period. The conceptual specification should distinguish:

- material engineering records and decisions;
- revisions, evidence links and audit history;
- temporary processing artefacts;
- draft and working information;
- external AI inputs and outputs;
- offline local copies and synchronisation remnants;
- export packages and archives;
- backups and disaster-recovery copies.

No specific retention duration is approved here.

### 7.3 Open matters

- Record-class schedule and retention periods.
- Legal and contractual basis for restriction/deletion.
- Who may authorise restriction or deletion.
- Backup and disaster-recovery expiry.
- Legal-hold initiation and release authority.
- Lawful treatment where deletion conflicts with historical reconstruction.
- Data subject or confidentiality requests and their effect on records.

### 7.4 Production gate

Legal, contractual, privacy and records-management review is required before operational retention or deletion rules are activated. The conceptual direction can be reviewed before exact periods are known, provided the open policy dependencies are explicit.

## 8. OQ-015-D — Export and historical reconstruction

**Approved direction:** D4 — Hybrid Controlled Export with Reconstruction Support.

### 8.1 Approved principles

1. Authorised selective exports support legitimate project activities.
2. A separately authorised project archive supports handover, independent review and historical preservation.
3. Exported records use documented, independently interpretable formats.
4. Record identities, revisions, relationships, evidence, authority and decision history are preserved sufficiently for independent reconstruction.
5. Historical export distinguishes information known at a past date from later-recorded or later-understood information.
6. Files, references and integrity information remain traceable.
7. Each export declares scope, exclusions, missing dependencies and limitations.
8. Export permissions apply to records, attachments, evidence and sensitive information.
9. Export remains compatible with the OQ-015-C retention direction.
10. Complete historical reconstruction is independently verified before acceptance.

### 8.2 Additional approved safeguards

- Export does not imply validity of the underlying engineering decision.
- An incomplete archive must not be labelled complete.
- Historical records are not silently modified during export.
- Export activity is attributable and auditable.
- Restricted or deleted information follows authorised policy.
- Professional decisions remain distinct from automated processing outputs.

### 8.3 Proposed conceptual export classes

For conceptual review only:

- **Selective export:** an authorised subset for a stated legitimate purpose.
- **Controlled project archive:** a separately authorised package intended to preserve a declared project scope and support independent interpretation/reconstruction.

The labels do not define formats, APIs, package layouts or permissions.

### 8.4 Completeness and reconstruction

An export must declare:

- project and scope covered;
- export purpose and authorisation;
- point-in-time or as-at basis, where applicable;
- included records and revisions;
- included evidence and integrity information;
- relationships and decision/authority context included;
- exclusions and restricted items;
- missing dependencies or unavailable files;
- known limitations and reconstruction coverage;
- export actor and relevant times.

A completeness declaration must be evidence-based. It cannot claim complete reconstruction where required source records or dependencies are missing.

### 8.5 Production gate

A documented export specification, security assessment, integrity checks and independent reconstruction exercise are required before export capability is accepted for production. No actual confidential project export is authorised by this decision.

## 9. OQ-015-E — Offline capture, synchronisation and conflict handling

**Approved direction:** E4 — Hybrid Controlled Offline Capture with Explicit Conflict Resolution.

### 9.1 Approved principles

1. Offline operation is limited to explicitly approved record types and workflows.
2. Initial candidate scope: inspection observations, photographs, field measurements and draft site notes, subject to professional validation.
3. Preserve original record identity, project and location, originating user, capture and recording times, evidence/source references and synchronisation history.
4. Material conflicts remain visible and are not silently overwritten.
5. Human conflict resolution preserves responsible person, decision basis, affected records and outcome.
6. Offline capture does not authorise engineering acceptance, formal approval/release, corrective-action closure or contractual decisions.
7. Users can distinguish locally captured, pending synchronisation, synchronised, conflicted and pending-review records.
8. Future design addresses device loss, access revocation, local protection, failed/interrupted synchronisation, duplicates, recovery/retry, retention and deletion.
9. Full offline workflow execution and automatic resolution of material engineering conflicts remain deferred.
10. The MVP may remain connected-only if validation shows offline capability cannot be delivered safely within approved MVP scope.

### 9.2 Proposed conceptual controls

- Offline capture is a limited continuity mechanism, not an alternate approval channel.
- A synchronisation event must not erase the original local capture or make it appear to have been recorded earlier than it was.
- Duplicate detection and retry must preserve the distinction between repeated transfer attempts and distinct engineering records.
- A conflict remains unresolved until the required authorised human disposition is recorded.
- Where the correct disposition cannot be established, the conflict remains pending rather than being silently resolved.
- The system must distinguish transfer success from review, acceptance or closure.

These are conceptual safeguards, not an approved synchronisation algorithm.

### 9.3 Open matters

- Exact approved record types and workflows.
- Whether offline capture is in MVP scope at all.
- Local storage and device security policy.
- Device ownership, loss and remote access revocation.
- Clock reliability and time-source treatment.
- Duplicate and partial transfer policy.
- Conflict categories and escalation authority.
- Recovery, retry and support arrangements.

### 9.4 Production gate

Offline capability is not a mandatory MVP commitment. A connected-only MVP remains permissible. Any future offline implementation requires separate scope authorisation, security assessment and controlled validation.

## 10. OQ-015-F — Departure, termination and continuing record attribution

**Approved direction:** F4 — Hybrid Controlled Departure with Historical Attribution Preservation.

### 10.1 Approved principles

1. Departure triggers authorised review and appropriate revocation or adjustment of access.
2. Records, revisions, evidence and decisions remain attributable to original contributors.
3. Departure does not silently alter, overwrite or remove historical engineering records.
4. Outstanding tasks and responsibilities may be reassigned through an authorised, attributable process.
5. Reassignment does not automatically transfer engineering approval authority or retrospectively change prior decisions.
6. Authorised project personnel retain appropriate access to continuing project records and outstanding matters.
7. Historical attribution remains interpretable when accounts are disabled, renamed or transferred.
8. Access termination, reassignment and administrative changes preserve basis, responsible actor and relevant times.
9. Departure does not automatically extinguish applicable contractual, confidentiality, retention or professional obligations.
10. Restriction or deletion follows OQ-015-C and applicable authorised policies.
11. Departure does not independently validate, invalidate or change historical decision status.
12. Handover supports traceable transfer without obscuring original authorship.

### 10.2 Additional approved safeguards

- Pending approvals do not automatically transfer to a replacement engineer as approved decisions.
- Unresolved observations and corrective actions remain open until properly reviewed and resolved.
- Account deactivation must not destroy stable individual identity and historical account-binding evidence required for reconstruction.

### 10.3 Proposed conceptual controls

A departure/handover review should make visible:

- access termination or adjustment;
- outstanding assignments and their new responsible persons;
- pending approvals and unresolved findings;
- records and decisions historically attributable to the departing person;
- any continuing access needed by authorised project personnel;
- the authority and time of reassignment;
- unresolved handover items and their status.

This is a conceptual checklist, not a prescribed workflow engine.

### 10.4 Production gate

Organisational HR, contractual, legal, privacy and project-governance procedures must determine the operational trigger, timing, authority and scope of access termination and handover.

## 11. Cross-cutting reconciliation

### 11.1 Identity

The same historical identity concept must be interpretable across:

- access and project membership;
- record creation and revision;
- AI authorisation and human review;
- offline capture and synchronisation;
- conflict resolution;
- export activity;
- departure and handover;
- approval authority and audit history.

Account deactivation changes access status; it does not erase historical identity or authorship. Stable identity must be balanced against lawful data minimisation and retention obligations.

### 11.2 Authority

A single coherent distinction is required between:

- access permission;
- assigned responsibility;
- review role;
- professional competence or review status;
- formal decision authority.

A person may have permission to enter a record without authority to approve it. A replacement may inherit a task without inheriting a previous person’s authority. A system-generated status or AI output cannot substitute for a human decision.

### 11.3 Time

The conceptual model must preserve event/effective time and recorded time, with processing, synchronisation and decision times distinguishable where applicable. As-at reconstruction must not use a current mutable state to imply what was known historically.

### 11.4 Lifecycle

The conceptual lifecycle must distinguish, where relevant:

- draft/private;
- locally captured;
- pending synchronisation;
- synchronised;
- submitted;
- pending review;
- conflicted;
- reviewed;
- approved or released by an authorised decision;
- superseded;
- restricted;
- deleted under authorised policy.

This list is a vocabulary for conceptual reconciliation, not an approved universal state machine. Not every record type uses every state.

### 11.5 Evidence

Evidence provenance and links must remain interpretable across AI processing, offline capture, revisions, export and retention. A missing or restricted evidence item must be declared; it must not be silently omitted from a package represented as complete.

### 11.6 Historical reconstruction

The reconstruction chain must be capable of showing:

1. what records and revisions existed;
2. what information was recorded by the selected date;
3. what occurred by that date, including later back-entry;
4. which evidence and links were available;
5. who held relevant membership and authority;
6. what decision was made, by whom and on what basis;
7. which automated processing outputs existed and how they were reviewed;
8. what later changes, restrictions, corrections or superseding decisions occurred.

The supplied validation report currently records HIS-01 and HIS-02 as Fail. This specification defines the conceptual target only; it does not claim those tests have passed.

## 12. Cross-decision consistency matrix

| Topic | A Access | B AI | C Retention | D Export | E Offline | F Departure | Consolidated rule |
|---|---|---|---|---|---|---|---|
| Identity | Membership and access actor | Authorising/reviewing actor | Historical actor retention | Export actor and attribution | Originating offline user | Stable identity after deactivation | Preserve interpretable identity and account history |
| Permission | Least privilege | Explicit processing opt-in | Authorised restriction/deletion | Export scope permissions | Device/local access controls | Revoke/adjust access | Permission is scoped and auditable |
| Authority | Edit ≠ approval | AI ≠ professional decision | Deletion requires authority | Export ≠ decision validity | Sync ≠ approval | Reassignment ≠ authority transfer | Decision authority is separately evidenced |
| Time | Access effective period | Processing and review times | Retention/hold periods | As-at export basis | Capture/record/sync times | Departure and reassignment times | Event and recorded times remain distinct |
| Lifecycle | Private/shared/released | Proposed/reviewed output | Retained/restricted/deleted | Included/excluded/limited | Local/pending/synced/conflicted | Active/departed/handed over | Status changes do not rewrite material history |
| Evidence | Access-controlled | Inputs and outputs traceable | Retained per policy | Files, links, integrity and gaps declared | Original capture and sync history | Historical authorship retained | Evidence provenance and links persist |
| Reconstruction | Access and authority at T | AI output and human disposition at T | lawful restrictions visible | independent archive reconstruction | late/duplicate/conflicted capture visible | prior contributor remains attributable | “As known then” and “as now understood” remain distinct |

**Consistency conclusion:** No direct conceptual contradiction has been identified among the six approved directions. Several shared definitions and operational rules remain open and must be reviewed before baseline acceptance.

## 13. Proposed technical controls — explicitly not approved

The following are candidate control concepts for independent review. They are not approved structures or implementation requirements.

| Control concept | Purpose | Status |
|---|---|---|
| Dated project membership history | Interpret project access and participation at a historical date | Proposed |
| Separate authority grant evidence | Distinguish operational permission from approval authority | Existing architecture proposal; unvalidated |
| Material revision plus lifecycle event distinction | Preserve content and status history | Existing architecture proposal; unvalidated |
| Decision basis references to exact revisions/evidence | Reconstruct what a decision relied on | Existing architecture proposal; unvalidated |
| Processing provenance | Distinguish AI processing from human decision | Conceptual control; design open |
| Export manifest and completeness declaration | State package scope and limitations | Owner-approved principle; representation open |
| Evidence integrity information | Support integrity checking and provenance | Owner-approved principle; technical method open |
| Offline synchronisation history | Preserve local capture and transfer events | Owner-approved principle; design open |
| Explicit conflict disposition | Prevent silent material conflict resolution | Owner-approved principle; authority/detail open |
| Stable historical identity binding | Preserve attribution after departure | Owner-approved principle; privacy treatment open |
| Handover review | Keep assignments and pending matters visible | Conceptual control; process open |

No new entity is created or approved by this table.

## 14. Outstanding conceptual questions

The following questions should be resolved or explicitly bounded before conceptual baseline acceptance:

1. What minimum stable identity information is required for historical attribution, and what may lawfully be retained?
2. What record-level sharing boundaries apply where several organisations participate in one project?
3. Which project roles may authorise external AI processing and for which information classes?
4. How are processing providers and input/output provenance identified without provider lock-in?
5. What record classes require immutable material revisions versus lifecycle events?
6. What is the authorised basis and exception route for restricting or deleting material records?
7. How are legal holds represented and released?
8. What is the minimum content needed for an export to qualify as a complete archive for a declared scope?
9. Who may authorise a controlled project archive export?
10. What exact offline record types and workflows, if any, are in the initial MVP?
11. What event-time and recorded-time rules apply when device clocks are unreliable?
12. Which conflicts require human review and who has authority to resolve them?
13. What happens to pending approvals and unresolved actions during departure?
14. What stable identity/account-binding evidence is appropriate after deactivation?
15. How are the six OQ-015 controls reconciled with existing DEC-007/DEC-010, AD-1–AD-9 and XG-01–XG-08 decisions without changing their scope?

## 15. Deferred capabilities and exclusions

| ID | Capability or matter | Present disposition | Re-entry condition |
|---|---|---|---|
| DEF-01 | Full offline workflow execution | Deferred | Separate Owner scope decision and validation |
| DEF-02 | Automatic resolution of material engineering conflicts | Deferred | Separate risk, authority and validation decision; no silent resolution |
| DEF-03 | Mandatory offline capability in initial MVP | Not required; connected-only MVP permitted | Evidence that safe delivery is feasible and separately authorised |
| DEF-04 | Specific AI provider or model | Not selected | Provider, legal, security and cost assessment |
| DEF-05 | Unrestricted external AI processing | Not permitted | Cannot proceed without explicit opt-in and safeguards |
| DEF-06 | Specific export technology or file format | Not selected | Independent interpretability and security assessment |
| DEF-07 | Automatic “complete archive” certification | Not approved | Defined completeness rules and independent verification |
| DEF-08 | Specific retention periods | Not set | Legal, contractual and organisational schedule |
| DEF-09 | Automatic deletion of historical engineering records on departure | Not approved | Authorised policy and dependency/legal review |
| DEF-10 | Automatic transfer of pending approvals | Prohibited as an approval outcome | New authorised decision required |
| DEF-11 | Automatic closure of unresolved findings on handover | Prohibited | Proper review and resolution required |
| DEF-12 | Database schema, APIs and deployment architecture | Deferred | Separate architecture and implementation authorisation |
| DEF-13 | Cross-border processing and production data residency choices | Open production matter | Legal, contractual and security assessment |
| DEF-14 | Advanced GIS/BIM and external integrations | Outside this OQ-015 specification | Separate product/architecture decision |

## 16. Relationship to the Phase 4 acceptance baseline

This specification does not resolve the existing Phase 4 validation failures.

The source acceptance criteria state that no criterion has passed because acceptance evidence has not been produced. The validation report records:

- scenario workflows assessed on paper but not successfully completed end to end;
- traceability: Fail;
- governance: Fail;
- revision integrity: Fail;
- acceptance criteria: Not passed;
- architecture review: pending human review;
- overall readiness: NOT READY.

OQ-015 conceptual drafting does not change those findings.

The following remain separate workstreams:

- PC-11 formal change control and evidence-based reassessment;
- revised conceptual model and entity review;
- Owner decisions on remaining model-affecting matters;
- controlled scenario packs and separately authorised walkthroughs;
- independent practising-engineer review;
- human architecture review;
- acceptance-criteria reassessment against filed evidence.

No scenario execution or Track B activity is authorised by this document.

## 17. Review and acceptance conditions

Independent conceptual review should assess:

1. Faithful preservation of all six Project Owner decisions and conditions.
2. Coherence of identity, authority, time, lifecycle and evidence concepts.
3. Consistency between access, AI, retention, export, offline and departure.
4. Separation of approved principles from proposed controls.
5. No unapproved schema, API, technology or implementation commitments.
6. Traceability from each conceptual rule to its Owner decision.
7. Adequacy of open questions, deferred capabilities and production gates.
8. Compatibility with the existing logical architecture without treating it as validated.
9. Whether any conflict or omission requires a further Project Owner decision.

The reviewer should record scope, independence, competence, findings, dispositions and conclusion. Review comments do not constitute Project Owner approval unless the reviewer holds the relevant formal authority.

## 18. Recommendation

**Recommended status: READY FOR INDEPENDENT CONCEPTUAL REVIEW — NOT READY FOR CONCEPTUAL BASELINE ACCEPTANCE.**

The six Owner decisions provide a sufficiently defined direction to conduct an independent review of this consolidated draft. The unresolved matters are visible and can be reviewed without prematurely fixing technology, schema or implementation.

Before baseline acceptance, the Project Owner should receive:

- independent review findings and their dispositions;
- resolution or explicit Owner-approved bounding of baseline-critical conceptual questions;
- evidence/risk register with named owners and review triggers;
- reconciled conceptual architecture and entity-review documents;
- confirmation that no proposed technical control has been treated as approved without authority.

## 19. Governance status

| Item | Status |
|---|---|
| OQ-015-A–F decisions | Approved for conceptual drafting |
| Consolidated specification v0.1 | Draft prepared; review pending |
| Evidence and risk reconciliation | Separate register; pending closure evidence |
| Independent conceptual review | Recommended next |
| OQ-015 | OPEN |
| Conceptual baseline freeze | Not authorised |
| Phase 4 acceptance | Not granted |
| WP03 technical acceptance | Pending |
| MVP readiness | Not established |
| Implementation/deployment | Not authorised |
| Scenario execution | Not authorised |
| Track B | Not authorised |

**End of specification.**
