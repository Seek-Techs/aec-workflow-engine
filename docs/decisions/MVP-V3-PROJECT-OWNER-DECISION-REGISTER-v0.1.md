# MVP v3 — Project Owner Decision and Open Question Register v0.1

**Project:** AEC Workflow Intelligence Engine  
**Source baseline:** `DECISION_REGISTER.md` v0.2; `PHASE4_VALIDATION_SCOPE.md` v1.0; `MVP_V2_REVIEW.md` v0.2; `OPEN_QUESTIONS_AND_RISKS.md` v1.0; 27 November Phase 4 validation documents  
**Register date:** 17 December 2026  
**Repository comparison baseline:** `main` `9ea7cd0cc5aa56d00a85e1e3ab5987d69c81e365`  
**Status:** Reconciliation register. It does not create or silently supersede Project Owner decisions.

## 1. How to read this register

The recovered original `DECISION_REGISTER.md` v0.2 is dated 25 November 2026 and is labelled **Draft — Proposed Working Governance Baseline**. It records 16 decisions as **Agreed**, zero as Validated, zero as Proposed and zero as Open.

The original register defines:
- **Agreed:** accepted as a project direction or principle.
- **Validated:** supported by documented evidence, acceptance criteria, testing and project review.

Therefore, an original decision marked Agreed is not automatically a validated technical outcome, approved schema, API contract or implementation specification.

This document separates:
1. The original 16 agreed strategic/product decisions.
2. Later Owner directions that provisionally modify the working interpretation of DEC-007 and DEC-010.
3. The seven Owner decision questions in Validation Report §15.
4. The AD-1–AD-9 architecture decisions.
5. The OQ-001–OQ-015 technical/product questions in the Open Questions and Risk Register.

An Open Question is not automatically a Project Owner decision. Some questions require technical investigation and review; others require explicit Owner policy or scope direction.

Assistant recommendations, code existence and earlier PR approvals do not create Owner decisions.

## 2. Original DECISION_REGISTER v0.2 — 16 agreed decisions

| ID | Original decision title | Original status | Current reconciliation |
|---|---|---|---|
| DEC-001 | Product Identity | Agreed | Preserve the vendor-neutral AEC Workflow Intelligence Engine product identity. |
| DEC-002 | Vendor Independence | Agreed | Preserve provider independence and replaceable dependencies; current code choices do not constitute a formal technology decision. |
| DEC-003 | Source and Evidence Traceability | Agreed | Product principle remains; current implementation provides partial document, evidence and decision-basis foundations, not the full end-to-end chain. |
| DEC-004 | Human Professional Review and Approval | Agreed | Product principle remains; authority evaluation and complete professional approval workflows are not implemented. |
| DEC-005 | Evidence-Centred Engineering Workflows | Agreed | Product principle remains; scenario evidence chains are incomplete. |
| DEC-006 | Explicit Uncertainty and No Fabricated Engineering Information | Agreed | Product principle remains; requirement determinations and unresolved assertions provide foundations, but comparison and extraction reliability remain open. |
| DEC-007 | Structured Requirement Comparison | Agreed; controlled Owner clarification approved 17 December 2026 | Final comparison classifications are Matched, Missing, Conflicting and Unassessable. Requires Professional Review is a separate review requirement/disposition, not a fifth classification. Partially Matched is excluded until objective rules, measurable acceptance criteria and verification evidence are established. See §3.1 and the controlled decision record. |
| DEC-008 | Distinct Assumption, Risk and Constraint Concepts | Agreed | Conceptual distinction remains; final entity structures and workflow use remain subject to validation. |
| DEC-009 | Deliverable and DeliverableVersion | Agreed | Deliverables and versioning are accepted as conceptual requirements; first-release deliverable selection and implementation model remain open. |
| DEC-010 | Lightweight ExecutionRecord | Agreed | Original lightweight conceptual direction remains, but later provisional Owner direction proposes three distinct concepts; see §3. |
| DEC-011 | Multi-Stakeholder Web Application | Agreed | Multi-stakeholder product direction remains; record-level organisation visibility and permissions are not yet validated. |
| DEC-012 | Phase 4 Validation Before Architecture Freeze | Agreed | Continue to honour. Phase 4 is a validation/readiness gate, not automatic permission to freeze all product schema or APIs. |
| DEC-013 | Optional and Replaceable External Integrations | Agreed | Preserve provider-independent, optional integrations; no mandatory external provider integration is established. |
| DEC-014 | OpenProject Reuse Position | Agreed | Preserve the recorded reuse position; implementation/integration scope must follow validated requirements. |
| DEC-015 | Deferred Enterprise and Specialist Capabilities | Agreed | Keep deferred capabilities out of MVP unless validation and Owner change control justify inclusion. |
| DEC-016 | Mission, Local Relevance, Economic Accessibility and Technology Sovereignty | Agreed | Four-part strategic mission is agreed; target users, affordability, market, skills, data control and sustainability outcomes remain to be validated. |

The original register itself states that the conceptual data model is not an approved implementation schema, no database schema or API contract is frozen, no technology stack is formally approved by that register, and architecture readiness has not been established.

## 3. Later Owner directions requiring formal reconciliation

### 3.1 DEC-007 — comparison classifications

**Original DR position:** Matched, Partially Matched, Missing, Conflicting and Unassessable. Original status: Agreed as a working approach, not a frozen rules engine.

**MVP_V2_REVIEW position:** §4.3 lists Matched, Missing, Conflicting, Not assessable and Requires professional review; it omits Partially Matched. §5.3 says the working classifications are accepted conceptually but rules remain to be tested.

**Project Owner decision:** APPROVED on 17 December 2026. The final four comparison classifications are **Matched**, **Missing**, **Conflicting** and **Unassessable**, with the meanings recorded in `docs/decisions/DEC-007-PROJECT-OWNER-APPROVAL-2026-12-17.md`. **Requires Professional Review** is a separate review requirement/disposition, not a fifth classification, and cannot automatically convert a result to Matched. **Partially Matched** remains excluded until objective classification rules, measurable acceptance criteria and appropriate verification evidence are established.

**Safeguards:** preserve the original requirement and source evidence; classification and rationale; missing, conflicting or unassessable information; professional-review requirements and later dispositions; and historical traceability without silently upgrading uncertain results.

**Decision boundary:** this approval establishes the comparison-classification baseline only. It does not authorise implementation beyond scope, grant WP03 technical acceptance, close TA-B01–TA-B05, establish Phase 4 completion, grant HIS-01/HIS-02 acceptance or establish overall MVP readiness.

**Status:** OWNER APPROVED — CLASSIFICATION BASELINE ESTABLISHED; implementation and acceptance evidence remain subject to Phase 4 validation.

**Required next action:** update controlled Phase 4 decision/acceptance materials and apply the vocabulary in the 56-step scenario walkthrough. Do not infer that comparison functionality is implemented or accepted.

### 3.2 DEC-010 — Three distinct execution concepts

**Original DR position:** a lightweight `ExecutionRecord` was a conceptual refinement for Phase 4 validation, not a final entity design.

**Project Owner decision:** APPROVED on 17 December 2026 — **Option B: Three Distinct Execution Concepts**, replacing the generic `ExecutionRecord` as the working conceptual basis for MVP v3 Phase 4 conceptual validation.

**Approved concepts:**
- **`PlannedActivity`:** intended construction activities, planned dates, work packages, locations, responsible parties and applicable construction requirements.
- **`WorkExecution`:** actual physical construction work, dates, locations, completed quantities, responsible parties, supporting evidence and recorded outcomes.
- **`ProcessingRun`:** software-side requirement extraction, document comparison and automated analysis, with exact input versions, processing versions, outputs and subsequent human-review dispositions.

**Approved principles:** distinguish what was planned, what physically happened, what software processed and what was subsequently reviewed or decided by an authorised person. Concepts must remain independently identifiable and historically traceable.

**Conditions:** avoid unnecessary duplication; define explicit relationships to inspections, test results and processing records; preserve provenance/history; automated processing is not engineering approval; validate against drainage, earthworks and concrete scenarios.

**Decision boundary:** conceptual refinement only. No additional development, final schema approval, WP03 acceptance, TA-B01–TA-B05 closure, Phase 4 completion, HIS-01/HIS-02 acceptance or MVP readiness is granted.

**Status:** OWNER APPROVED — CONCEPTUAL REFINEMENT ONLY.

**Required next action:** reconcile the concepts and their relationships against the source-defined scenarios before any implementation request.

### 3.3 Approval-authority holder basis — Option C

The Project Owner provisionally accepted Option C: authority may attach to a named individual, an organisational role, or both. The current `ApprovalAuthorityHolderBasis` supports named-individual, role and combined individual-and-role basis types.

**Status:** PROVISIONAL OWNER DIRECTION — formal reconciliation with the controlling C5 design remains required. It does not settle grant validity, holder occupancy at decision time, delegation, conflicts or evaluation.

### 3.4 Approval sequence — AD-3

The Project Owner explicitly approved **Single-Step Approval** on 2 December 2026. Multi-party, sequential, concurrent and joint-signature approval are deferred. See `docs/decisions/HIS-01-C5-OWNER-DECISION-AD3-SINGLE-STEP-APPROVAL.md`.

**Status:** RESOLVED — OWNER APPROVED.

This decision does not establish project-specific approval matrices or implement grant evaluation.

## 4. Validation Report §15 — explicit Owner decisions required

The 27 November Validation Report identifies the following seven matters. Their exact source conditions are retained below.

| ID | Owner question | Source condition / issue | Status | Required next action |
|---|---|---|---|---|
| DEC-007 | Is Partially Matched a classification? | Project Owner approved the four classifications and separate professional-review disposition on 17 December 2026. | RESOLVED — OWNER APPROVED; implementation validation remains open | Apply the approved baseline in controlled comparison specifications, acceptance materials and scenario walkthroughs. |
| DEC-010 | What is the intended meaning of ExecutionRecord? | Original agreed lightweight concept conflicts with the later provisional three-concept direction. | PROVISIONAL — FORMAL DECISION REQUIRED | Confirm the conceptual split and minimum boundaries. |
| XG-01 | Hold point / release-to-proceed decision. | Applies if a project ITP or contract makes pouring, covering or backfilling subject to release. | PENDING OWNER APPLICABILITY DECISION | Confirm whether this applies to first target users/scenarios. |
| XG-02 | Lot or pour identity linking delivery tickets, specimens and element. | Applies if concrete acceptance is assessed per pour or batch; may be represented by ProjectLocation plus TestRecord attributes. | PENDING OWNER APPLICABILITY DECISION | Confirm concrete-work and first-release applicability. |
| XG-03 | Provisional acceptance pending later results. | Applies if elements are accepted before later-age tests report. | PENDING OWNER APPLICABILITY DECISION | Confirm whether this workflow is required in the first release. |
| XG-04 | Concession, deviation or “accept as built” disposition. | Applies if the contract permits non-conforming work to be accepted by a named authority. | PENDING OWNER APPLICABILITY DECISION | Confirm contractual applicability and authority boundary. |
| XG-05 | Record-level visibility between organisations. | Applies if more than one contractor participates or consultant-private drafts are required. | PENDING OWNER APPLICABILITY DECISION | Decide the first-release cross-organisation visibility model. |
| XG-06 | Offline capture and sync-conflict behaviour. | Applies if field users lack reliable connectivity; linked to DEC-016 local operating conditions. | PENDING OWNER APPLICABILITY DECISION | Confirm whether offline capture is in first-release scope. |
| XG-07 | External approvals recorded second-hand. | Applies if a client or regulator approves outside the platform. | PENDING OWNER APPLICABILITY DECISION | Confirm whether external approval provenance is required in first release. |
| XG-08 | Precedence between conflicting sources. | Applies if the contract defines document precedence; the system must record it, not infer it. | PENDING OWNER APPLICABILITY DECISION | Decide whether project-specific precedence rules are recorded in MVP or deferred. |
| AD-4 | May an unconfirmed requirement participate in a comparison? | Must not be presented as confirmed; the system needs a rule for confirmed, pending, disputed and preliminary sets. | PENDING OWNER DECISION | Decide whether unconfirmed requirements are excluded from confirmed comparisons or shown in a separate preliminary mode. |
| AD-3 | Single-step or multi-party approval? | Owner-approved Single-Step Approval decision dated 2 December 2026. | RESOLVED | Retain single-step MVP scope; multi-party approval remains deferred. |
| OQ-015 / AD-6 | Retention, deletion and visibility policy. | The OQR expands this to data ownership, project termination, user departure, organisation separation, retention, export formats, audit-history retention, deletion authority, backup/recovery and legal/contractual requirements. | PENDING OWNER POLICY DECISION | Prepare and approve a data-governance policy before production deployment. |
| First-release deliverables | Which deliverables are included in the first release? | DEC-009 accepts the concept of deliverables and versions, but does not select the first-release outputs. | PENDING OWNER SCOPE DECISION | Present a bounded deliverable shortlist with dependencies and acceptance criteria. |

## 5. Logical Architecture §15 — AD-1 to AD-9

| ID | Architecture decision | Current repository reconciliation | Status |
|---|---|---|---|
| AD-1 | Which records need full revisions versus status events? | Current code uses immutable revisions for document/requirement/observation/action/comment content and append-only events for lifecycle changes. The global rule has not been formally accepted across all proposed entities. | IMPLEMENTED PATTERN — FORMAL ARCHITECTURE DISPOSITION OUTSTANDING |
| AD-2 | Basis snapshot: references to immutable revisions or copies. | DecisionBasisSnapshot stores a JSON snapshot and explicit evidence-basis items; tests demonstrate bounded reconstruction. A global Owner decision resolving the original architecture choice was not located. | IMPLEMENTED CHOICE — FORMAL OWNER DISPOSITION OUTSTANDING |
| AD-3 | Single-step or sequenced multi-party approval. | Owner-approved Single-Step Approval dated 2 December 2026. | RESOLVED |
| AD-4 | Whether unconfirmed requirements may take part in comparisons. | No explicit final Owner decision located. | PENDING |
| AD-5 | Offline scope for field capture. | No explicit Owner decision located; XG-06 also requires applicability confirmation. | PENDING |
| AD-6 | Retention, deletion, residency and export policy. | No complete Owner policy decision located; linked to OQ-015. | PENDING |
| AD-7 | Visibility between organisations on a project. | No explicit Owner decision located; linked to XG-05 and OQ-015. | PENDING |
| AD-8 | Reconciliation of DEC-007 and DEC-010. | DEC-007 has a controlled Project Owner approval dated 17 December 2026; DEC-010 remains provisional and unresolved. | PARTIALLY RESOLVED — DEC-007 RECORDED; DEC-010 OPEN |
| AD-9 | Granularity of source positions on drawings. | `RequirementRevision.source_position` is JSON, but no approved source-position granularity rule was located. | PENDING |

## 6. Open Questions and Risk Register — OQ-001 to OQ-015

The recovered `OPEN_QUESTIONS_AND_RISKS.md` v1.0 marks all 15 questions OPEN as at 25 November 2026. Their current repository status is summarised below. A current implementation foundation does not automatically close an OQ.

| ID | Open question | Current repository evidence | Current disposition |
|---|---|---|---|
| OQ-001 | Final entity model | Several history/evidence/decision/authority foundations exist; Project, Organisation, comparison, inspection, test, location, work package, revision impact and deliverable domains remain absent. | OPEN — PARTIALLY IMPLEMENTED; full scenario validation required. |
| OQ-002 | Contractor submission lifecycle | ContractorSubmission, SubmissionVersion, ReviewComment, ContractorResponse and events exist with model tests; no complete API/assignment/two-cycle workflow. | OPEN — PARTIALLY IMPLEMENTED. |
| OQ-003 | Structured engineering test records | No TestRecord/result-line model identified. | OPEN — NOT IMPLEMENTED. |
| OQ-004 | Inspection checklist versioning | No Inspection, InspectionItem or versioned checklist model identified. | OPEN — NOT IMPLEMENTED. |
| OQ-005 | Project location and work package traceability | No ProjectLocation or WorkPackage domain model identified; some records use free-text references. | OPEN — NOT IMPLEMENTED. |
| OQ-006 | Document revision impact and reassessment | No RevisionImpactAssessment or per-item disposition model identified. | OPEN — NOT IMPLEMENTED. |
| OQ-007 | Approval authority and role-based governance | Identity, membership, role occupancy and authority-grant foundations exist; no decision-specific evaluator or complete permission matrix. | OPEN — PARTIALLY IMPLEMENTED. |
| OQ-008 | Requirement identity and version behaviour | Requirement/RequirementRevision/RequirementDetermination exist; no complete supersession, comparison and downstream reassessment workflow. | OPEN — PARTIALLY IMPLEMENTED. |
| OQ-009 | Evidence asset integrity and reuse | EvidenceAsset, EvidenceLink, supersession, withdrawal and tests exist; retention/deletion/access policy remains open. | OPEN — PARTIALLY IMPLEMENTED. |
| OQ-010 | Deliverable regeneration and versioning | No Deliverable or DeliverableVersion model identified; decision-basis export is not a deliverable lifecycle. | OPEN — NOT IMPLEMENTED. |
| OQ-011 | AI extraction and comparison reliability | No complete extraction/comparison service or reliability measurement framework identified. | OPEN — NOT IMPLEMENTED / NOT MEASURED. |
| OQ-012 | Logical service boundaries | Repository apps provide implementation boundaries, but the logical architecture remains a draft and requires Phase 4 review. | OPEN — NOT VALIDATED. |
| OQ-013 | Technology stack | Current code uses Python/Django/PostgreSQL, but the original decision register states no technology stack is formally approved; SC §24 says do not freeze it during Phase 4. | OPEN — IMPLEMENTATION CHOICE EXISTS; FORMAL DECISION DEFERRED. |
| OQ-014 | External integration strategy | Optional/replaceable integration principle is agreed; no mandatory provider integration is established. | OPEN — PRIORITISATION DEFERRED UNTIL VALUE IS VALIDATED. |
| OQ-015 | Data ownership, retention and portability | No complete ownership, retention, deletion, export, backup/recovery, legal-hold or organisation-separation policy identified. | OPEN — OWNER POLICY DECISION REQUIRED BEFORE PRODUCTION. |

The Validation Report explicitly states that OQ-011, OQ-013, OQ-014, usability, cost and market questions under DEC-016 were not addressed by its November validation. They remain open and must not be silently treated as resolved by this matrix.

## 7. Required Owner decision papers and technical investigations

### Owner decisions requiring explicit direction

1. DEC-010 ExecutionRecord versus PlannedActivity/WorkExecution/ProcessingRun (DEC-007 is Owner-approved and must now be recorded/applied in controlled materials).
2. DEC-010 ExecutionRecord versus PlannedActivity/WorkExecution/ProcessingRun.
3. XG-01–XG-08 applicability to first target users and scenarios.
4. AD-4 treatment of unconfirmed requirements in comparisons.
5. AD-5 / XG-06 offline scope.
6. AD-6 / OQ-015 data ownership, retention, deletion, residency, export, backup and portability policy.
7. AD-7 / XG-05 cross-organisation visibility.
8. AD-9 drawing source-position granularity.
9. First-release deliverable scope.
10. Formal disposition of AD-1 and AD-2 implementation patterns.
11. Formal confirmation of the provisional authority-holder Option C direction.

### Technical investigations and review

- OQ-001–OQ-014 must be investigated against the three scenarios and current implementation.
- OQ-013 technology and OQ-014 integration decisions must remain deferred until the architecture readiness gate permits them.
- OQ-011 AI extraction reliability requires measurable test data and independent professional review, not a verbal confidence claim.
- OQ-015 requires an Owner-approved policy before production use.

Do not implement new features whose meaning or scope depends on unresolved Owner decisions. Independent verification and source-to-code reconciliation may continue.

## 8. Acceptance implication

The original 16 decisions remain **Agreed**, not **Validated**. DEC-007 and DEC-010 have later provisional Owner directions that require formal change-control reconciliation. The explicit 2 December AD-3 single-step decision is resolved. The OQ register remains open until evidence or explicit decisions close each item.

A provisional direction is not a controlled superseding decision. An implementation choice is not an Owner decision. A closed OQ does not automatically pass a product acceptance criterion.

