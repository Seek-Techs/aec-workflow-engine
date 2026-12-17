# MVP v3 — Phase 4 Scenario Reconciliation v0.1

**Baseline:** `main` commit `9ea7cd0cc5aa56d00a85e1e3ab5987d69c81e365`  
**Source basis:** `PHASE4_VALIDATION_SCOPE.md` v1.0 §§5–7, 22; 27 November 2026 `VALIDATION_REPORT.md` §3; `MVP_V3_ACCEPTANCE_CRITERIA.md` v0.1  
**Assessment date:** 17 December 2026  
**Status:** Preliminary reconciliation; DEC-007 and DEC-010 are Owner-approved conceptual decisions; **not** a completed Stage 1 walkthrough or acceptance result.

## 1. Control and limitations\n\nDEC-010 establishes PlannedActivity, WorkExecution and ProcessingRun as the conceptual basis. Walkthroughs must demonstrate their distinct responsibilities and explicit relationships to inspections, test results and processing records. No implementation is authorised by this decision.

The 27 November Validation Report contains paper assessments of:
- Drainage: D-01–D-09.
- Earthworks: E-01–E-08.
- Reinforced concrete: C-01–C-08.

The report states that these workflows were assessed on paper but were not successful end-to-end.

The separate `SC` source, `PHASE4_VALIDATION_SCOPE.md` v1.0, has now been recovered from the Project Library archive. It provides the full 20-step drainage, 18-step earthworks and 18-step concrete workflows and SC §22. This document reproduces those step identifiers and maps each to the current implementation.
- It does not claim the revised conceptual model has been walked through.
- It does not claim any scenario is passed.
- Scenario values and identifiers from the 27 November report remain ILLUSTRATIVE and must not be used as project specifications.

The separate MVP v2 HTML prototype is a static illustrative artefact. It is not a replacement for SC and is not Stage 2 implementation evidence.

## 2. Drainage scenario — preliminary reconciliation

### 2.1 Prior paper thread

The 27 November Validation Report describes this illustrative sequence:

`DRG-004 Rev 02` → requirement → `MS-DRN-007` → comparison → inspection → observation → corrective action → verification → compliance report.

Subsequent events: method statement Rev 02 is returned; drawing `DRG-004 Rev 03` is issued.

The report notes that the 150 mm / 135 mm values are illustrative baseline sample values, not independently validated project requirements.

### 2.2 Current implementation mapping

| Scenario element | Current repository representation | Existing evidence | Current result / gap |
|---|---|---|---|
| Source drawing identity and version | `SourceDocument`, `DocumentVersion`, `DocumentVersionEvent` | `tests/test_history_primitives.py` | PARTIAL: immutable source versions exist; no complete drawing-source navigation scenario. |
| Requirement and source reference | `Requirement`, `RequirementRevision`, `RequirementDetermination` | `test_requirement_revision_requires_source_or_manual_basis`; `test_requirement_confirmation_and_applicability_are_separate_determinations` | PARTIAL: document version/manual basis supported; exact source position is not mandatory when a document version is supplied. |
| Contractor method statement submission | `ContractorSubmission`, `SubmissionVersion` | `tests/test_submission_review_response_history.py` | PARTIAL: identities and versions exist; no submission API, reviewer assignment or complete outcome workflow. |
| Requirement-to-submission comparison | No `RequirementComparison` or `ComparisonFinding` model/service | None identified | NOT IMPLEMENTED. |
| Inspection and checklist items | No `Inspection`, `InspectionItem` or versioned checklist model | None identified | NOT IMPLEMENTED. |
| Observation | `Observation`, `ObservationRevision`, `ObservationStatusEvent` | `tests/test_observation_action_history.py` | MODEL FOUNDATION PRESENT; no inspection-origin scenario. |
| Corrective action and response | `CorrectiveAction`, `CorrectiveActionRevision`, `CorrectiveActionStatusEvent`, `ContractorResponse` | Observation/action and submission/response test suites | MODEL FOUNDATION PRESENT; no complete workflow/API chain. |
| Verification attempts | `VerificationAttempt`, `VerificationAttemptEvidence` | `tests/test_verification_attempt_history.py` | STRONG MODEL-LEVEL EVIDENCE; separate immutable attempts and evidence basis. |
| Compliance report / deliverable | No `Deliverable` or `DeliverableVersion` model | Decision-basis export is not a deliverable manifest | NOT IMPLEMENTED. |
| Drawing revision impact | No `RevisionImpactAssessment` or per-item disposition model | None identified | NOT IMPLEMENTED. |

### 2.3 Full SC §5.3 — 20-step current-implementation mapping

| Step | Required workflow step (SC wording) | Current implementation mapping | Result |
|---:|---|---|---|
| 1 | Register the drainage project and work package. | No Project or WorkPackage domain model. | NOT IMPLEMENTED |
| 2 | Register the relevant project location. | No ProjectLocation domain model. | NOT IMPLEMENTED |
| 3 | Upload the source drawings and specifications. | EvidenceAsset has file storage/upload and integrity metadata; SourceDocument/DocumentVersion have identity/version records, and DocumentVersion.file_asset_id can carry an asset ID, but it is not a relational FK or complete source-document ingestion workflow. | PARTIAL |
| 4 | Register document versions and source references. | DocumentVersion and RequirementRevision.source_document_version/source_position exist. | PARTIAL |
| 5 | Extract relevant engineering requirements. | Requirement/RequirementRevision exist; no ExtractionRecord or extraction service. | NOT IMPLEMENTED |
| 6 | Review and confirm extracted requirements. | RequirementDetermination separates confirmation and applicability; no complete extraction-review workflow/API. | PARTIAL |
| 7 | Register the contractor's method statement as a submission. | ContractorSubmission and SubmissionVersion exist with history tests; no complete submission API/assignment workflow. | PARTIAL |
| 8 | Compare the submission against relevant requirements. | No RequirementComparison model/service. | NOT IMPLEMENTED |
| 9 | Record comparison findings. | No ComparisonFinding model/classification service. | NOT IMPLEMENTED |
| 10 | Plan and conduct an inspection. | No Inspection model/workflow. | NOT IMPLEMENTED |
| 11 | Record item-level checklist outcomes. | No versioned checklist/InspectionItem model. | NOT IMPLEMENTED |
| 12 | Link findings to applicable requirements. | ObservationRevision.requirement_revision exists; location is a text reference and no inspection-origin finding workflow exists. | PARTIAL |
| 13 | Attach supporting photographs and other evidence. | EvidenceAsset upload and EvidenceLink target exact revisions; multi-target evidence-link tests exist. No Inspection target exists. | PASS FOR EVIDENCE ASSET/LINK CAPABILITY; INSPECTION INTEGRATION ABSENT |
| 14 | Raise observations. | Observation/ObservationRevision/ObservationStatusEvent exist; no complete observation API/workflow. | PARTIAL |
| 15 | Create corrective actions. | CorrectiveAction, revisions and status events link to Observation; model/history tests exist. | PARTIAL |
| 16 | Record contractor responses where applicable. | ContractorResponse is immutable and linked to a ReviewComment and SubmissionVersion; no direct CorrectiveAction-response relation or complete workflow. | PARTIAL |
| 17 | Conduct follow-up verification. | VerificationAttempt and VerificationAttemptEvidence exist with immutable attempt tests. | PARTIAL |
| 18 | Record verification outcomes. | Separate verification outcomes/attempts are modelled and tested. | PARTIAL |
| 19 | Submit records for professional review. | ReviewDecision and DecisionBasisSnapshot exist; no complete assignment/authority enforcement or inspection record workflow. | PARTIAL |
| 20 | Generate a traceable compliance report. | No Deliverable/DeliverableVersion manifest or compliance-report generation workflow. | NOT IMPLEMENTED |

### 2.4 Drainage conclusion

The current repository has materially improved the history foundations for source documents, requirements, submissions, observations, corrective actions, responses, verification attempts and evidence. The end-to-end drainage chain still breaks at comparison, inspection/checklist and deliverable reconstruction. Revision impact is also absent.

**Scenario result: NOT PASSED.** A revised-model walkthrough remains outstanding.

## 3. Earthworks scenario — preliminary reconciliation

### 3.1 Prior paper thread

The 27 November Validation Report describes this illustrative sequence:

Material submission → requirements R-E1 (material property, criterion X) and R-E2 (compaction, criterion Y by method M) → field density test fails → non-conformance → rework → retest → report.

Subsequent events: the laboratory reissues a corrected report and the specification is revised.

### 3.2 Current implementation mapping

| Scenario element | Current repository representation | Existing evidence | Current result / gap |
|---|---|---|---|
| Material source/specification versions | `SourceDocument`, `DocumentVersion`, `RequirementRevision` | History primitive tests | PARTIAL: versioned source and requirements exist. |
| Material submission | `ContractorSubmission`, `SubmissionVersion` | `tests/test_submission_review_response_history.py` | PARTIAL: submission version history exists; no material approval/disposition workflow. |
| Structured material/compaction test | No `TestRecord` or result-line model | None identified | NOT IMPLEMENTED. |
| Acceptance criterion, method, measured value and unit | No structured test criterion/result model | None identified | NOT IMPLEMENTED; no pass/fail without sourced criterion rule demonstrated. |
| Failed test / non-conformance | `Observation` can represent a finding, but no test-origin finding or non-conformance classification/reference model | Observation/action tests | PARTIAL: a generic observation is not a structured failed test or NCR disposition. |
| Rework / corrective action | `CorrectiveAction` and revisions/events | `tests/test_observation_action_history.py` | MODEL FOUNDATION PRESENT; no direct link to a failed TestRecord because TestRecord is absent. |
| Retest | `VerificationAttempt` applies to corrective action | `tests/test_verification_attempt_history.py` | PARTIAL: verification attempts exist, but a laboratory retest is not the same domain record as corrective-action verification. |
| Corrected laboratory report | `EvidenceAsset`, `EvidenceSupersession` | Evidence supersession tests | PARTIAL: file supersession can preserve a corrected asset; it does not preserve structured result values or their test identity. |
| Specification revision and impact | `DocumentVersion`, `RequirementRevision`; no impact assessment | History tests | PARTIAL: versions exist; affected test/requirement/work-package items and dispositions are not assessed. |
| Report / deliverable | No `Deliverable` or `DeliverableVersion` | Decision-basis export only | NOT IMPLEMENTED. |

### 3.3 Full SC §6.3 — 18-step current-implementation mapping

| Step | Required workflow step (SC wording) | Current implementation mapping | Result |
|---:|---|---|---|
| 1 | Register the earthworks work package. | No WorkPackage domain model. | NOT IMPLEMENTED |
| 2 | Register relevant locations and work sections. | No ProjectLocation or structured work-section model. | NOT IMPLEMENTED |
| 3 | Upload source documents. | EvidenceAsset supports file upload and integrity metadata; SourceDocument/DocumentVersion identity and version records exist, but DocumentVersion.file_asset_id is not an enforced FK or complete ingestion workflow. | PARTIAL |
| 4 | Extract material and compaction requirements. | Requirement/RequirementRevision exist; no extraction record/service. | NOT IMPLEMENTED |
| 5 | Review extracted requirements and source references. | RequirementDetermination and source-version/position references exist; no complete extraction-review workflow. | PARTIAL |
| 6 | Register contractor material submissions. | ContractorSubmission and SubmissionVersion exist with model/history tests. | PARTIAL |
| 7 | Compare submitted material information with applicable requirements. | No RequirementComparison model/service. | NOT IMPLEMENTED |
| 8 | Record missing, conflicting or unassessable information. | No ComparisonFinding model or classification rules/service. | NOT IMPLEMENTED |
| 9 | Record structured test results. | No TestRecord or test-result-line model. | NOT IMPLEMENTED |
| 10 | Link test records to samples, locations and relevant requirements. | No TestRecord, sample identity, ProjectLocation or WorkPackage model. | NOT IMPLEMENTED |
| 11 | Conduct inspections. | No Inspection model/workflow. | NOT IMPLEMENTED |
| 12 | Record inspection outcomes. | No InspectionItem/checklist outcome model. | NOT IMPLEMENTED |
| 13 | Identify non-conformance findings. | Observation/ObservationRevision can record a finding and requirement revision, but no structured NCR type or link to a TestRecord/InspectionItem. | PARTIAL |
| 14 | Raise corrective actions. | CorrectiveAction and revision/status history exist and link to Observation. | PARTIAL |
| 15 | Record corrective work and supporting evidence. | CorrectiveActionRevision and EvidenceLink provide record/evidence foundations; no WorkExecution record or structured corrective-work activity. | PARTIAL |
| 16 | Conduct follow-up verification. | VerificationAttempt exists for corrective actions; it is not a structured laboratory retest and cannot link to an absent TestRecord. | PARTIAL |
| 17 | Review the results. | ReviewDecision and evidence-basis snapshots exist; no complete quality-review workflow or authority evaluator. | PARTIAL |
| 18 | Generate a traceable earthworks quality report. | No Deliverable/DeliverableVersion manifest or report-generation workflow. | NOT IMPLEMENTED |

### 3.4 Earthworks conclusion

Submission and corrective-action history are now represented. The core earthworks technical test domain remains absent: structured test records, acceptance criteria, sample/method metadata, corrected result supersession, test-origin non-conformance and test-to-work-package/location traceability are not demonstrated.

**Scenario result: NOT PASSED.** A revised-model walkthrough remains outstanding.

## 4. Reinforced-concrete scenario — preliminary reconciliation

### 4.1 Prior paper thread

The 27 November Validation Report describes this illustrative sequence:

Structural drawing and specification → reinforcement inspection → pre-pour inspection → release to pour → delivery and sampling → early-age and later-age strength results → final quality record.

Subsequent events: a later-age result arrives after the pour has been accepted, and the drawing is revised.

### 4.2 Current implementation mapping

| Scenario element | Current repository representation | Existing evidence | Current result / gap |
|---|---|---|---|
| Structural drawing/specification versions | `SourceDocument`, `DocumentVersion`, `RequirementRevision` | History primitive tests | PARTIAL: source versions and requirement revisions exist; no element/pour applicability model. |
| Reinforcement inspection | No `Inspection`, `InspectionItem` or checklist version | None identified | NOT IMPLEMENTED. |
| Pre-pour inspection | No inspection/hold-point record | None identified | NOT IMPLEMENTED. XG-01 applies only if the target contract/ITP requires a release-to-proceed decision; Owner applicability remains pending. |
| Pour/lot identity, delivery and specimen linkage | No `Pour`, `Lot` or structured `TestRecord` domain | None identified | NOT IMPLEMENTED. XG-02 requires Owner applicability confirmation. |
| Early-age/later-age concrete test results | No structured test record/result lines | None identified | NOT IMPLEMENTED. |
| Later result after acceptance | EvidenceAsset may store a later file; no provisional-acceptance/result-state workflow | Evidence history tests | NOT IMPLEMENTED as a technical test/acceptance process. XG-03 requires Owner applicability confirmation. |
| Review and approval | `ReviewDecision`, `DecisionBasisSnapshot`, `DecisionBasisItem` | `tests/test_decision_basis.py` | PARTIAL: evidence-backed decisions exist; API explicitly states formal authority/membership checks are not implemented. |
| Final quality record | No `Deliverable` or `DeliverableVersion` | Decision reconstruction export | NOT IMPLEMENTED as a controlled deliverable. |
| Revised drawing impact on cast elements | No `RevisionImpactAssessment`, `ProjectLocation` or `WorkPackage` model | None identified | NOT IMPLEMENTED. |

### 4.3 Full SC §7.3 — 18-step current-implementation mapping

| Step | Required workflow step (SC wording) | Current implementation mapping | Result |
|---:|---|---|---|
| 1 | Register the reinforced-concrete work package. | No WorkPackage domain model. | NOT IMPLEMENTED |
| 2 | Register the relevant structure and location. | No structured ProjectLocation/Structure/Element domain model. | NOT IMPLEMENTED |
| 3 | Upload structural drawings and specifications. | EvidenceAsset supports file upload and integrity metadata; SourceDocument/DocumentVersion identity and version records exist, but DocumentVersion.file_asset_id is not an enforced FK or complete ingestion workflow. | PARTIAL |
| 4 | Extract relevant structural and construction requirements. | Requirement/RequirementRevision exist; no extraction service. | NOT IMPLEMENTED |
| 5 | Preserve source references and document versions. | RequirementRevision can pin a DocumentVersion and source position. | PARTIAL |
| 6 | Register contractor submissions. | ContractorSubmission and SubmissionVersion exist with model/history tests. | PARTIAL |
| 7 | Compare submissions against applicable requirements. | No RequirementComparison model/service. | NOT IMPLEMENTED |
| 8 | Conduct reinforcement inspection. | No Inspection model/workflow. | NOT IMPLEMENTED |
| 9 | Record item-level inspection outcomes. | No versioned checklist/InspectionItem model. | NOT IMPLEMENTED |
| 10 | Record observations and supporting evidence. | Observation/ObservationRevision and EvidenceAsset/EvidenceLink exist; no inspection-origin workflow. | PARTIAL |
| 11 | Conduct pre-pour inspection. | No Inspection/hold-point/release-to-proceed record. XG-01 requires Owner applicability confirmation. | NOT IMPLEMENTED |
| 12 | Record relevant concrete delivery and test information. | No structured TestRecord, concrete delivery or specimen model. XG-02/XG-03 require Owner applicability confirmation. | NOT IMPLEMENTED |
| 13 | Link test records to the relevant concrete work and location. | No TestRecord, WorkPackage, ProjectLocation, pour/lot or specimen relationship. | NOT IMPLEMENTED |
| 14 | Record corrective actions where required. | CorrectiveAction and revision/status history exist and link to Observation. | PARTIAL |
| 15 | Conduct follow-up verification. | VerificationAttempt and evidence-basis records exist; no concrete test-result retest workflow. | PARTIAL |
| 16 | Submit quality records for review. | ReviewDecision/DecisionBasisSnapshot exist; no complete quality-record submission/assignment workflow. | PARTIAL |
| 17 | Record authorised review and approval decisions. | ReviewDecision is immutable, but authority_verification_status is fixed to `not_implemented`; the decision API explicitly states formal ApprovalAuthority and ProjectMembership checks are not implemented. | NOT IMPLEMENTED |
| 18 | Generate a traceable quality and completion deliverable. | No Deliverable/DeliverableVersion manifest or quality/completion report workflow. | NOT IMPLEMENTED |

### 4.4 Concrete conclusion

The repository supports source-document history and evidence-backed decision snapshots, but does not implement inspection/checklist, pre-pour hold-point, pour/specimen identity, structured concrete test results, later-result handling or deliverable/revision-impact reconstruction.

**Scenario result: NOT PASSED.** A revised-model walkthrough remains outstanding.

## 5. Cross-scenario implementation summary

| Capability | Drainage | Earthworks | Concrete | Current repository state |
|---|---|---|---|---|
| Immutable source document versions | Required | Required | Required | Implemented and tested |
| Requirement revisions/determinations | Required | Required | Required | Implemented and tested in part |
| Submission/version history | Required | Required | Material submission | Implemented as model/history foundation |
| Requirement comparison/findings | Required | Required | Required | Not implemented |
| Inspection/checklist | Required | Not applicable to test alone | Required | Not implemented |
| Structured test records | May apply | Critical | Critical | Not implemented |
| Observation/corrective action | Required | Required | Required | Implemented as model/history foundation |
| Verification attempts | Required | Retest distinction required | Required | Implemented and tested as corrective-action verification |
| Evidence integrity and reuse | Required | Required | Required | Implemented and tested |
| Evidence-backed decision snapshot | Required | Required | Required | Implemented and tested |
| Authority evaluation | Required | Required | Required | Not implemented |
| Work package / physical location | Required | Required | Required | No domain models identified |
| Revision impact | Required | Required | Required | Not implemented |
| Deliverable/version manifest | Required | Required | Required | Not implemented |
| Project-wide as-at reconstruction | Required | Required | Required | Not implemented |

## 6. Stage 1 and Stage 2 status

- **Prior Stage 1 paper assessment:** completed in the 27 November Validation Report, but its scenario findings show incomplete or failed chains against DM v0.2.
- **Current revised-model Stage 1 walkthrough:** not completed. Exact SC source and a revised, Owner-dispositioned conceptual model are outstanding.
- **Stage 2 implementation:** partial. Existing model/test foundations have improved several earlier gaps, but critical domains remain absent.
- **Independent practising-engineer review:** not evidenced for the current scenario baseline.

No scenario is passed.

## 7. Required inputs before formal walkthrough

1. The exact `PHASE4_VALIDATION_SCOPE.md` (SC), including all step definitions and SC §22.
2. The original `MVP_DATA_AND_EVIDENCE_MODEL.md` v0.2 (available in the Library) and any later revised conceptual model proposed for Stage 1.
3. The original `DECISION_REGISTER.md` and the controlled Project Owner decisions needed to resolve DEC-007, DEC-010, AD-4 and conditional gaps.
4. Project Owner agreement on which scenario data is sourced versus ILLUSTRATIVE.
5. A practising engineer independent of the scenario preparer to review at least one scenario, with expected comparison outcomes set before the walkthrough.

Until these inputs are available and the walkthroughs are recorded, keep Stage 1 **NOT COMPLETE**.


## 8. Controlled comparison-classification baseline — DEC-007 (17 December 2026)

The Project Owner approved four comparison classifications: **Matched**, **Missing**, **Conflicting** and **Unassessable**. **Requires Professional Review** is a separate review requirement/disposition and must not automatically convert a comparison result to Matched. **Partially Matched** remains excluded until objective classification rules, measurable acceptance criteria and appropriate verification evidence are established.

Apply this vocabulary when preparing expected results for the drainage, earthworks and reinforced-concrete scenario walkthroughs. Each expected result must be set before execution and supported by identified source evidence or explicitly labelled illustrative inputs. Preserve the examined scope, rationale, uncertainty and any professional-review requirement/disposition.

This Owner decision changes the controlled comparison-classification baseline; it does not demonstrate a working comparison service or pass CMP-01–CMP-05. All three scenario walkthroughs remain outstanding and not passed.

**Decision record:** `docs/decisions/DEC-007-PROJECT-OWNER-APPROVAL-2026-12-17.md`.
