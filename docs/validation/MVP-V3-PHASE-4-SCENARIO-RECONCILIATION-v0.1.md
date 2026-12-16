# MVP v3 — Phase 4 Scenario Reconciliation v0.1

**Baseline:** `main` commit `9ea7cd0cc5aa56d00a85e1e3ab5987d69c81e365`  
**Source basis:** 27 November 2026 `VALIDATION_REPORT.md` §3 and `MVP_V3_ACCEPTANCE_CRITERIA.md` v0.1  
**Assessment date:** 16 December 2026  
**Status:** Preliminary current-implementation reconciliation; **not** a completed Stage 1 walkthrough or acceptance result.

## 1. Control and limitations

The 27 November Validation Report contains paper assessments of:
- Drainage: D-01–D-09.
- Earthworks: E-01–E-08.
- Reinforced concrete: C-01–C-08.

The report states that these workflows were assessed on paper but were not successful end-to-end.

The acceptance criteria refer to the separate `SC` source, `PHASE4_VALIDATION_SCOPE.md`, for the full 20-step drainage, 18-step earthworks and 18-step concrete scenario sequences and SC §22. That exact source was not available in the current conversation uploads, Library search results or inspected repository tree.

Therefore:
- This document maps the report's available illustrative threads to the current implementation.
- It does not invent or reconstruct the missing SC step lists.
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

### 2.3 Drainage conclusion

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

### 3.3 Earthworks conclusion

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

### 4.3 Concrete conclusion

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
