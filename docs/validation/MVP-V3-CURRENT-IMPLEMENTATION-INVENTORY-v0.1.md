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

## 1A. Additional conceptual sources and source gaps

Additional Library material relevant to the November baseline was located and inspected:

- `MVP_DATA_AND_EVIDENCE_MODEL.md`, v0.2, dated 25 November 2026. It is labelled **Revised working design baseline — subject to review**, not a formally accepted or implementation-ready specification. It describes the conceptual entities later assessed by the 27 November validation documents.
- `MVP_V2_README.md`, dated 25 November 2026, describes the MVP v2 demonstration and explicitly identifies it as a static concept prototype.
- `aec_workflow_mvp_v2_prototype.html` exists separately in the Library. It uses illustrative records and local browser interactions. Its own README states that it does not provide live upload/OCR/AI extraction, engineering calculations, a database, server persistence, authentication, multi-user role enforcement, formal approval or actual report issuance.

The prototype is useful as a historical design artefact and source of illustrative examples. It is **not** current repository implementation evidence and must not be used to pass Stage 2 criteria.

The 27 November Validation Report abbreviations also reference these controlling/supporting sources:
- `SC` — `PHASE4_VALIDATION_SCOPE.md`;
- `DR` — `DECISION_REGISTER.md`;
- `MC` — `MASTER_PROJECT_CONTEXT.md`;
- `V2R` — `MVP_V2_REVIEW.md`;
- `OQR` — `OPEN_QUESTIONS_AND_RISKS.md`.

The exact contents of those five source documents were not available in the current conversation uploads, Library search results or the inspected GitHub main tree. The Library's `REPOSITORY_RECONCILIATION_REPORT.md` confirms that `PHASE4_VALIDATION_SCOPE.md`, `DECISION_REGISTER.md`, `MASTER_PROJECT_CONTEXT.md`, `MVP_V2_REVIEW.md` and `OPEN_QUESTIONS_AND_RISKS.md` were present in an earlier uploaded ZIP; it describes `PHASE4_VALIDATION_SCOPE.md` as an agreed validation scope and `DECISION_REGISTER.md` as the sole authoritative project decision register. The report is secondary evidence of their existence and status, not a substitute for their exact contents.

**Material consequence:** the exact SC §5.3, §6.3 and §7.3 step definitions and SC §22 conditions cannot be reconstructed from the 27 November acceptance criteria alone. Do not invent the 20 drainage steps or 18 earthworks/concrete steps. Recover the original `PHASE4_VALIDATION_SCOPE.md` (or obtain an explicit Project Owner-approved replacement) before completing formal Stage 1 walkthroughs. Recover the original `DECISION_REGISTER.md` and other controlling sources before claiming the complete original decision baseline has been reconciled.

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

The 27 November Validation Report §3 contains a paper assessment of all three scenario threads and records D-01–D-09, E-01–E-08 and C-01–C-08 findings. Its own conclusion is that the workflows were assessed on paper but were not successful end-to-end. It is an assessment of the earlier DM v0.2 model, not a completed walkthrough of a revised model after the later implementation and Owner-decision changes.

The exact SC §5.3, §6.3 and §7.3 step lists were not available in the current uploads, Library search results or inspected repository tree. The report's illustrative threads are not substitutes for the full 20-step drainage, 18-step earthworks and 18-step concrete scenario catalogues. The 14 December repository review also records that no new scenario execution or practising-engineer validation was performed.

**Stage 1 conclusion: NOT COMPLETE.** Prior paper assessment exists and failed; revised-model walkthrough and independent practising-engineer review remain outstanding.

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
