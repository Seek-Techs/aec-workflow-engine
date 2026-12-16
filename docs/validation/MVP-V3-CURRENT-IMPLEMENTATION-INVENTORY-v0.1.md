# MVP v3 — Current Implementation Inventory v0.1

**Project:** AEC Workflow Intelligence Engine  
**Baseline:** `main` at `9ea7cd0cc5aa56d00a85e1e3ab5987d69c81e365`  
**Inventory date:** 16 December 2026  
**Purpose:** Reconcile the 27 November 2026 conceptual review documents against the actual repository baseline.  
**Status:** Initial source-verified inventory; not an acceptance decision.

## 1. Scope and evidence rules

This inventory was prepared against the four Project Owner-provided documents dated 27 November 2026:

- `MVP_V3_ACCEPTANCE_CRITERIA.md` v0.1 — Draft/Proposed.
- `MVP_V3_ENTITY_REVIEW.md` v0.1 — Draft for project review.
- `LOGICAL_ARCHITECTURE.md` v0.1 — Draft/Proposed.
- `VALIDATION_REPORT.md` v0.1 — Draft for project review.

The repository is inspected at the exact `main` commit above. A model class, migration or test name is evidence of a represented or tested data-layer capability only. It does not, by itself, establish a complete user workflow, API, scenario, operational control or product acceptance.

The November acceptance criteria define two separate stages:
- **Stage 1:** conceptual Phase 4 walkthroughs against the revised model with recorded scenario data.
- **Stage 2:** implementation evidence from executed tests.

No criterion is promoted to PASS by this inventory. Stage 1 and Stage 2 must be assessed separately.

## 1A. Recovered source baseline and document control

The original Phase 4 source archive was recovered from the Project Library. The later archive copy is `aec_workflow(1).zip` (67,891 bytes; SHA-256 `7ac7299432c09a445e32cbed75644ead4dfaced33bc30f2526e4d4da8ae880a1`). The earlier `aec_workflow.zip` (61,722 bytes; SHA-256 `e882ab94a866fb9b37ca7f3a393d9252f52f3d49634652bce194299961d10ef0`) contains identical content for the core decision/scope/model documents, with two filenames subsequently normalised in the later copy.

The recovered sources are:

| Source | Version / date | Source status | Use in this reconciliation |
|---|---|---|---|
| `PHASE4_VALIDATION_SCOPE.md` | v1.0, 25 Nov 2026 | AGREED VALIDATION SCOPE | Controlling Phase 4 scenarios, 20/18/18 workflow steps, cross-scenario requirements and exit gates. |
| `DECISION_REGISTER.md` | v0.2, 25 Nov 2026 | Draft — Proposed Working Governance Baseline | Indexed strategic/product decisions; 16 marked Agreed, 0 Validated. Agreed is not equivalent to technically validated. |
| `MASTER_PROJECT_CONTEXT.md` | v0.1, 25 Nov 2026 | Draft | Product vision, project context and four-part mission. |
| `MVP_V2_REVIEW.md` | v0.2, 25 Nov 2026 | Draft | Accepted and partially accepted conceptual refinements from the MVP v2 prototype review. |
| `OPEN_QUESTIONS_AND_RISKS.md` | v1.0, 25 Nov 2026 | Working Register | OQ-001–OQ-015 and product/technical risks; all OQs begin OPEN. |
| `MVP_DATA_AND_EVIDENCE_MODEL.md` | v0.2, 25 Nov 2026 | Revised working design baseline — subject to review | Conceptual data/evidence model; not an approved implementation schema. |
| `MVP_V2_README.md` | 25 Nov 2026 | Prototype README | Describes the MVP v2 demonstration and its limitations. |

The later archive's `OPEN_QUESTIONS_AND_RISKS.md` content is byte-identical to `OPENPROJECT_ASSESSMENT.md` in the earlier archive (SHA-256 `04738446d8b5a9f203429bfb949834db5f382425521b7f4832baf3843d039d8d`). Likewise, the model document renamed from `MVP_DATA_AND_EVIDENCE_MODEL (2).md` is byte-identical (SHA-256 `369b90a6dcf59a02378a0ee6ba705cbcf24965d8bc2e187a0e5b027ce6cf1e0f`). The later names are used in this reconciliation.

The four 27 November documents uploaded directly in this conversation are the substantive current copies:
- `MVP_V3_ACCEPTANCE_CRITERIA.md` v0.1 — Draft/Proposed.
- `MVP_V3_ENTITY_REVIEW.md` v0.1 — Draft.
- `LOGICAL_ARCHITECTURE.md` v0.1 — Draft/Proposed.
- `VALIDATION_REPORT.md` v0.1 — Draft.

The authoritative inventory CSV notes that the same four filenames in the earlier archive were zero-byte placeholders. The current uploaded documents, not those empty archive placeholders, are used here.

The separate `aec_workflow_mvp_v2_prototype.html` exists in the Library outside the ZIP. It uses illustrative records and local browser interactions. Its README states that it does not provide live upload/OCR/AI extraction, engineering calculations, a database, server persistence, authentication, multi-user role enforcement, formal approval or actual report issuance.

The prototype is useful as a historical design artefact and source of illustrative examples. It is **not** current repository implementation evidence and must not be used to pass Stage 2 criteria.

**Source status conclusion:** the original scenario, decision, project-context, MVP v2 review and open-question sources are now available and have been inspected. The source-recovery blocker is resolved. Their original statuses remain unchanged; no draft or agreed conceptual document is thereby promoted to a validated implementation specification.

## 1B. MVP v2 review dispositions

The recovered `MVP_V2_REVIEW.md` v0.2 records:

**Accepted findings**
1. The prototype establishes a useful traceability foundation.
2. Requirement Intelligence needs greater visibility.
3. Technical Comparison requires a dedicated capability.
4. Deliverable Generation requires greater visibility.
5. The Traceability Explorer requires expansion.
6. Deliverable provenance and approval controls are necessary.
7. Assumptions, Risks and Constraints must remain distinct.

**Partially accepted findings**
1. Deliverable and DeliverableVersion — concept accepted for Phase 4 validation; entity structures, relationships, metadata and lifecycle states not validated.
2. Lightweight ExecutionRecord — concept accepted; detailed structure and responsibilities require validation.
3. RequirementComparison and ComparisonFinding — concept accepted; classification rules, evidence thresholds, exception handling and professional review require testing.
4. Traceability and Evidence Relationships — principle accepted; final relationship model, evidence metadata, version handling and historical reconstruction remain open.

**Rejected findings:** none recorded.

The review's resulting conceptual refinements are expressly **agreed for Phase 4 validation**, not approved implementation specifications. The review also states that partially accepted findings remain subject to validation and project review. This is consistent with the original DR and does not authorise freezing the final entity model or APIs.

## 2. Repository structure inspected

The repository contains the following principal application areas:

- `backend/apps/history/`
- `backend/apps/evidence/`
- `backend/apps/decisions/`
- `backend/apps/health/`
- `tests/`
- `docs/implementation/`
- `docs/decisions/`
- `docs/validation/`

The inspected migration history includes history migrations 0001–0017, evidence migrations 0001–0004 and decisions migration 0001. The WP03 migration is `0017_c503_wp03_typed_scope_assertions_mapping.py`.

The main baseline was validated by Django Foundation CI run #434 against the same main commit:
https://github.com/Seek-Techs/aec-workflow-engine/actions/runs/49633742778

That run is general repository CI, not a product-level Phase 4 acceptance run.

## 3. Implemented model and service foundations

### 3.1 Documents and requirements

Present in `backend/apps/history/models.py`:

- `SourceDocument`
- `DocumentVersion`
- `DocumentVersionEvent`
- `Requirement`
- `RequirementRevision`
- `RequirementDetermination`

The current model supports immutable document versions, requirement identity/revision records, exact source-document-version references, source-position data and manual-basis text. Requirement confirmation/applicability determinations are separate records.

Relevant tests:
- `tests/test_history_primitives.py`
  - `test_document_identity_is_stable_and_version_is_immutable`
  - `test_document_version_must_share_project_with_document_identity`
  - `test_requirement_revision_requires_source_or_manual_basis`
  - `test_requirement_confirmation_and_applicability_are_separate_determinations`

Limitations:
- No standalone `SourceReference` model was identified.
- No requirement comparison or comparison-finding model/service was identified.
- No complete forward/backward requirement-to-deliverable traceability service was identified.
- No extraction-coverage record or unread-page/sheet reporting model was identified.

### 3.2 Observations and corrective actions

Present in `backend/apps/history/models.py`:

- `Observation`
- `ObservationRevision`
- `ObservationStatusEvent`
- `CorrectiveAction`
- `CorrectiveActionRevision`
- `CorrectiveActionStatusEvent`

These provide immutable content revisions and append-only status-event foundations.

Relevant tests:
- `tests/test_observation_action_history.py`
  - identity and content revision separation;
  - immutable observation revisions;
  - append-only observation status history;
  - project and parent integrity;
  - corrective-action revisions and status events.

Limitations:
- The reviewed repository does not contain a complete inspection origin model.
- No `Inspection`, `InspectionItem`, versioned checklist template or test-origin finding model was identified.
- Corrective actions are linked to observations; a broader finding-origin model for inspection, test and document review was not identified.

### 3.3 Submission, review-comment and contractor-response history

Present in `backend/apps/history/models.py`:

- `ContractorSubmission`
- `SubmissionVersion`
- `ReviewComment`
- `ReviewCommentRevision`
- `ReviewCommentStatusEvent`
- `ContractorResponse`
- `SubmissionVersionEvent`

Relevant tests:
- `tests/test_submission_review_response_history.py`
  - stable submission identity and immutable versions;
  - resubmission predecessor preservation;
  - exact-version review-comment linkage;
  - immutable comment revisions and status events;
  - distinct contractor responses;
  - response correction/supersession;
  - project and submission integrity.

Limitations:
- These are model/history foundations. No submission, assignment, comment, response or disposition API endpoints were identified in `backend/config/urls.py`.
- The full two-cycle end-to-end submission workflow and its role/permission matrix have not been demonstrated by the inspected tests.
- The candidate entity named `Submission` is represented by `ContractorSubmission`; the naming and conceptual-model mapping still need formal reconciliation.

### 3.4 Verification attempts

Present:
- `VerificationAttempt` in `backend/apps/history/models.py`.
- `VerificationAttemptEvidence` in `backend/apps/history/verification.py`.

Relevant tests:
- `tests/test_verification_attempt_history.py`
  - failed and successful attempts remain distinct;
  - attempts are immutable and cannot be deleted;
  - attempt numbers are unique per action;
  - unsuccessful/verified outcome requirements;
  - evidence-basis and project integrity;
  - post-capture evidence-link withdrawal and asset supersession do not rewrite the captured state.

This is substantive Stage 2 model-level evidence for VER-01 and parts of VER-02. It does not demonstrate the complete inspection, corrective-action and authorised-closure workflow required by the wider scenarios.

### 3.5 Evidence integrity and decision basis

Present in `backend/apps/evidence/models.py`:

- `EvidenceAsset`
- `EvidenceLink`
- `EvidenceSupersession`
- `EvidenceLinkWithdrawal`

Present in `backend/apps/decisions/models.py`:

- `ReviewDecision`
- `DecisionBasisSnapshot`
- `DecisionBasisItem`

Relevant tests:
- `tests/test_evidence.py`
- `tests/test_evidence_links.py`
- `tests/test_evidence_supersession.py`
- `tests/test_decision_basis.py`

The evidence and decision tests cover file hashes, altered-file detection, multiple links to one asset, link withdrawal, asset supersession, immutable decision-basis snapshots and independent reconstruction export.

API routes in `backend/config/urls.py` include evidence registration, retrieval, download, link creation/listing/withdrawal, replacement and evidence-asset history, plus decision creation, detail and decision-reconstruction export.

Limitations:
- The decision snapshot/export is not a complete project-wide deliverable manifest or project evidence-chain export.
- Evidence-link withdrawal and evidence-asset supersession do not, by themselves, prove the full project-wide as-at query required by HIS-01.
- The broader retention, deletion, residency and visibility policy remains a separate Owner decision.

### 3.6 Identity, membership, role and approval-authority foundations

Present in:
- `backend/apps/history/identity.py`
- `backend/apps/history/identity_services.py`
- `backend/apps/history/membership.py`
- `backend/apps/history/grants.py`

Identified records include:
- `IndividualIdentity`
- `IndividualAccountBinding`
- identity policy registration and binding status events;
- `ProjectMembership`
- `RoleOccupancy`
- membership/role supersession and event records;
- `ApprovalAuthority`
- `ApprovalAuthorityRevision`
- `ApprovalAuthorityHolderBasis`
- `ScopeSchemaVersion`
- WP03 typed scope, unresolved assertion, resolution, source mapping and mapping-correction records.

Relevant tests include:
- `tests/test_c5_identity_foundation.py`
- `tests/test_c5_impl_02r_remediation.py`
- `tests/test_c5_membership_role_history.py`
- `tests/test_c503_wp01_wp02_grant_foundation.py`
- `tests/test_c503_wp03_typed_scope.py`

Limitations:
- No `Project` or `Organisation` domain model was identified in the inspected application model inventory; several records use project UUIDs and organisation UUIDs as references.
- No project-wide historical query service was identified.
- No authority evaluator, `AuthorityExercise`, delegation workflow or decision-to-grant verification service was identified in the current bounded WP03 implementation.
- The existence of authority grant records does not establish GOV-01: a decision must be checked against a valid grant for matter, scope and date.
- Single-step approval is an Owner-approved MVP scope decision; this does not mean the approval evaluation capability is complete.

### 3.7 API surface

The inspected root URL configuration exposes:
- health endpoint;
- evidence registration/detail/download/link/history/replacement endpoints;
- decision creation/detail/reconstruction endpoints.

No corresponding API routes were identified for:
- projects and organisations;
- documents and requirements;
- comparisons and comparison findings;
- submissions and review cycles;
- inspections, checklist items or test records;
- observations and corrective actions;
- verification attempts;
- project membership and role occupancy;
- approval-authority evaluation;
- revision-impact assessment;
- deliverables and manifests;
- project-wide historical reconstruction.

This is a material distinction between implemented persistence foundations and a complete product workflow.

## 4. Candidate entities not identified as implemented

The following proposed entities/capabilities from the November Entity Review were not found as model classes in the inspected repository baseline:

| Candidate | Repository finding |
|---|---|
| `TestRecord` and result lines | Not identified |
| `Inspection` | Not identified |
| `InspectionItem` | Not identified |
| Versioned checklist template | Not identified |
| `ProjectLocation` | Not identified |
| `WorkPackage` | Not identified as a domain model; some records use free-text work-package references |
| `RevisionImpactAssessment` and per-item dispositions | Not identified |
| `RequirementComparison` | Not identified |
| `ComparisonFinding` | Not identified |
| `Deliverable` / `DeliverableVersion` | Not identified |
| `ExtractionRecord` | Not identified |
| `ExecutionRecord` / resolved execution concepts | Not identified |
| `AuditEvent` as a general project-domain audit record | Not identified |

This inventory does not imply that every candidate must be implemented. The Project Owner decisions, accepted MVP scope and scenario evidence must determine what is required.

## 5. Stage 1 and Stage 2 status

### Stage 1 — Conceptual Phase 4 gate

The recovered SC v1.0 provides the exact 20-step drainage, 18-step earthworks and 18-step concrete workflows and the cross-scenario tests. The 27 November Validation Report §3 contains a prior paper assessment of all three scenario threads and records D-01–D-09, E-01–E-08 and C-01–C-08 findings. Its own conclusion is that the workflows were assessed on paper but were not successful end-to-end. It assessed the earlier DM v0.2 model, not a revised model after later implementation and Owner-decision changes. The 14 December repository review records that no new scenario execution or practising-engineer validation was performed.

**Stage 1 conclusion: NOT COMPLETE.** Prior paper assessment exists and failed; the exact scenario source is now recovered, so the next step is a revised-model walkthrough using the 56 specified workflow steps, followed by independent practising-engineer review.

### Stage 2 — Implementation evidence

There is meaningful implementation and CI-backed test evidence for document/requirement history, observation/action history, submission/response history, verification attempts, evidence integrity, decision-basis snapshots, identity, membership/role and authority-grant foundations.

However, the complete product workflows and several critical acceptance domains remain unimplemented or unverified, including comparisons, inspection/checklist, structured test records, revision impact, deliverable reconstruction and project-wide historical reconstruction.

**Stage 2 conclusion: PARTIAL — NOT ACCEPTED.**

## 6. Product-level conclusion

This repository is not merely a conceptual model: it contains substantial implemented and tested data-layer foundations. It is also not yet a complete MVP v3 product that satisfies the November acceptance criteria.

The following remain distinct:
- implementation present;
- model-level tests passed;
- API/workflow present;
- scenario walkthrough complete;
- product-level criterion passed;
- Project Owner accepted;
- independent reviewer approved.

No broader MVP v3 Phase 4 or product acceptance is granted by this inventory.

## 7. Next evidence work

1. Complete the 54-row product acceptance matrix with separate Stage 1 and Stage 2 statuses.
2. Map each criterion to exact model, migration, API/service and executed test evidence.
3. Identify criteria for which only a model/test foundation exists.
4. Complete the three Stage 1 scenario walkthroughs against an agreed revised conceptual model.
5. Resolve and record the Project Owner decisions in the accompanying decision register.
6. Obtain independent practising-engineer review of at least one scenario as required by the source acceptance criteria.
