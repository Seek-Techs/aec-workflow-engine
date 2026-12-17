# MVP v3 — Product-Level Acceptance Matrix v0.1

**Baseline:** `main` commit `9ea7cd0cc5aa56d00a85e1e3ab5987d69c81e365`  
**Assessment date:** 17 December 2026
**Controlled Owner decision:** DEC-007 approved 17 December 2026; see `docs/decisions/DEC-007-PROJECT-OWNER-APPROVAL-2026-12-17.md`.  
**Source:** Project Owner-provided `MVP_V3_ACCEPTANCE_CRITERIA.md` v0.1, 27 November 2026  
**Status:** Initial implementation evidence assessment; not a formal acceptance decision.

## 1. Assessment rules

The source defines two separate stages:

- **Stage 1 — conceptual Phase 4 gate:** documented walkthrough of the revised conceptual model with recorded scenario data.
- **Stage 2 — implementation:** executed tests against the actual implementation.

A criterion passes only when its entire pass condition is met and evidence is filed. Partial is not PASS.

For all 54 criteria below, the current Stage 1 status is **NOT DEMONSTRATED AGAINST A REVISED MODEL**. The 27 November report contains a prior paper assessment of the three scenario threads, but it reports end-to-end failure and predates the later implementation and decision reconciliation. Stage 2 is assessed against the inspected repository baseline and its existing tests. The original 27 November status is retained for comparison; it is not treated as current evidence.

Status meanings:
- **PASS:** the complete criterion is supported by identified executed implementation evidence within its stated scope.
- **PARTIAL:** a relevant model/test foundation exists, but the complete pass condition is not demonstrated.
- **FAIL / NOT IMPLEMENTED:** required capability is absent or directly contradicted by the inspected implementation.
- **NOT TESTED:** evidence is insufficient to determine the complete condition.

## 1A. Recovered scenario source and Stage 1 position

The exact `PHASE4_VALIDATION_SCOPE.md` v1.0 has now been recovered from the Project Library archive and inspected. It defines the 20-step drainage, 18-step earthworks and 18-step reinforced-concrete workflows, the D/E/C specific tests, cross-scenario validation, the end-to-end traceability chain and the Phase 4 readiness gates.

The 27 November Validation Report §3 contains a prior paper assessment of all three scenario threads and records D-01–D-09, E-01–E-08 and C-01–C-08 findings. Its conclusion is that the workflows were assessed on paper but were not successful end-to-end. This is not a completed walkthrough of a revised model after later implementation and Owner-decision changes.

The complete SC step lists are mapped to the current repository in `MVP-V3-PHASE-4-SCENARIO-RECONCILIATION-v0.1.md`. That reconciliation is a current-implementation assessment, not yet a successful conceptual Stage 1 walkthrough.

The MVP v2 HTML prototype remains a static illustrative artefact, not current Stage 2 implementation evidence.

## 2. Critical criteria

The source marks the following as critical: SCN-01–03, ENT-02, SRC-02, SRC-03, SUB-02, VER-01, REV-04, GOV-01, EVD-04, DLV-01 and HIS-01.

| ID | Criterion and complete pass condition | 27 Nov | Stage 1 | Stage 2 | Implementation evidence and remaining gap |
|---|---|---:|---|---|---|
| SCN-01 | Drainage chain, SC §5.3 steps 1–20, completed for one work package and location; all 20 steps recorded and linked, with none held only in free text/outside the system. | Fail | NOT DEMONSTRATED | FAIL | No complete drainage workflow, Inspection, InspectionItem, TestRecord, WorkPackage, ProjectLocation or deliverable manifest identified. No scenario walkthrough/export. |
| SCN-02 | Earthworks chain, SC §6.3 steps 1–18, completed including failed test, rework and retest; failed and passing tests both retrievable and related. | Fail | NOT DEMONSTRATED | FAIL | No structured TestRecord/result-line model or earthworks scenario workflow identified. VerificationAttempt is not a substitute for a material test record. |
| SCN-03 | Concrete chain, SC §7.3 steps 1–18, completed including pre-pour inspection and later-arriving result; inspection completion, technical review and approval are three distinct records. | Fail | NOT DEMONSTRATED | FAIL | No Inspection/checklist/TestRecord concrete workflow or concrete scenario walkthrough identified. Single-step approval scope does not establish the concrete approval workflow. |
| ENT-02 | Each material record preserves revisions or status events; prior content and status retrievable after change. | Fail | NOT DEMONSTRATED | PARTIAL | DocumentVersion/DocumentVersionEvent, RequirementRevision/Determination, ObservationRevision/StatusEvent, CorrectiveActionRevision/StatusEvent, SubmissionVersion, ReviewCommentRevision/StatusEvent and VerificationAttempt exist with tests. No complete coverage across all material records, especially comparisons, inspections, tests and deliverables. |
| SRC-02 | Forward navigation from a requirement reaches comparisons, items, tests, findings, actions, verifications, decisions and deliverables; all seeded relations returned with none missing. | Fail | NOT DEMONSTRATED | FAIL | Requirement revisions, observations/actions, verification, decisions and evidence exist, but comparison/finding, inspection item, TestRecord and deliverable domains are absent. No complete seeded-set forward traversal test identified. |
| SRC-03 | Backward navigation from a deliverable reaches every originating requirement and source; all seeded relations returned with none missing. | Fail | NOT DEMONSTRATED | FAIL | Deliverable and DeliverableVersion models/manifests are absent. No backward traversal from a deliverable is possible in the inspected baseline. |
| SUB-02 | Resubmission never replaces an earlier version or its review; version 1 files, comments and outcome remain unchanged after version 2. | Fail | NOT DEMONSTRATED | PARTIAL | ContractorSubmission/SubmissionVersion and version-pinned ReviewComment/ContractorResponse records exist. Tests cover immutable versions, predecessor links and exact-version comments, but not the complete two-cycle before/after file/comment/outcome oracle. |
| VER-01 | Every attempt is a separate immutable record with a subject; failed then successful attempts both shown, numbered 01 and 02. | Partial | NOT DEMONSTRATED | PASS | `VerificationAttempt` is immutable, references a CorrectiveAction and optional exact revision, has unique positive attempt numbers and separate outcomes. Tests include `test_failed_and_successful_attempts_remain_distinct`, `test_attempt_is_immutable_and_cannot_be_deleted` and `test_attempt_number_must_be_unique_per_action`. |
| REV-04 | Historical findings, decisions and issued deliverables remain unchanged after revision; identical content before/after, affected flag only. | Fail | NOT DEMONSTRATED | FAIL | No RevisionImpactAssessment/per-item disposition model or DeliverableVersion domain identified. Existing immutable records do not prove the complete revision-impact workflow. |
| GOV-01 | A decision requires a grant valid for matter, scope and date, and records it; decision without grant is refused. | Fail | NOT DEMONSTRATED | FAIL | ApprovalAuthority grant/scope foundations exist, but no authority evaluator or decision-to-grant check. Decision API explicitly states that formal ApprovalAuthority and ProjectMembership checks are not implemented. |
| EVD-04 | Each decision identifies the evidence relied on; the list remains unchanged when evidence is added later. | Fail | NOT DEMONSTRATED | PASS | `record_decision_with_basis` requires a non-empty evidence item list and creates immutable DecisionBasisSnapshot/Items. Tests include `test_later_link_withdrawal_and_asset_replacement_do_not_change_snapshot`, `test_snapshot_captures_withdrawn_link_and_excluded_item_reason` and snapshot integrity checks. |
| DLV-01 | Manifest lists exact revisions of all documents, records and evidence used; reassembled content matches issued version facts. | Fail | NOT DEMONSTRATED | FAIL | No Deliverable/DeliverableVersion manifest model or reconstruction test identified. Decision-basis export is not a deliverable manifest. |
| HIS-01 | State at date T is returned per Logical Architecture §11; all ten questions in Validation Report §5 answered correctly. | Fail | NOT DEMONSTRATED | FAIL | No project-wide history query. `HIS-01-PROJECT-WIDE-HISTORICAL-RECONSTRUCTION-PLAN.md` explicitly records HIS-01 as not implemented/not passed and identifies missing domain coverage. |

## 3. Full criterion matrix

### B. Entities and relationships

| ID | Criterion and complete pass condition | 27 Nov | Stage 1 | Stage 2 | Evidence and gap |
|---|---|---:|---|---|---|
| ENT-01 | Every project record has a stable identity and one project scope; no record without both and cross-project link refused. | Met on paper | NOT DEMONSTRATED | PARTIAL | Many records use stable UUID identity and project_id; cross-project checks exist in tests across history, evidence, identity and grants. No Project/Organisation domain model or universal all-record coverage query identified. |
| ENT-03 | Each relationship in Entity Review §6 is represented once; no two mechanisms store the same relationship. | Fail | NOT DEMONSTRATED | NOT TESTED | No complete reconciled relationship inventory/model review against all §6 relationships. EvidenceLink and specialised frozen decision/verification basis records need explicit relationship-by-relationship disposition. |
| ENT-04 | DEC-007 classifications and DEC-010 meaning are stated consistently in all baseline documents; Owner decision recorded and documents agree. | Fail | NOT DEMONSTRATED | PARTIAL | Provisional Owner directions exist for DEC-007 and DEC-010, but formal repository decision records and cross-document harmonisation remain outstanding. See Project Owner Decision Register. |

### C. Source traceability

| ID | Criterion and complete pass condition | 27 Nov | Stage 1 | Stage 2 | Evidence and gap |
|---|---|---:|---|---|---|
| SRC-01 | Every requirement revision cites an exact document version and position, or a recorded manual basis; zero requirements without one. | Partial | NOT DEMONSTRATED | PARTIAL | RequirementRevision requires a source DocumentVersion or manual_basis; `test_requirement_revision_requires_source_or_manual_basis`. Current clean() does not require source_position when a document version is supplied; no zero-unreferenced-record query identified. |
| SRC-04 | A new document version does not move any existing reference; earlier references still open the earlier version. | Met on paper | NOT DEMONSTRATED | PARTIAL | DocumentVersion is immutable and RequirementRevision references a specific version. Tests cover stable document identity/version immutability, but no complete before/after reference-navigation oracle was identified. |
| SRC-05 | Extraction coverage is shown, including unread pages/sheets; a deliberately unreadable page is reported, not silently skipped. | Fail | NOT DEMONSTRATED | FAIL | No ExtractionRecord or extraction-coverage/unreadable-page model/service/test identified. |

### D. Requirement comparison

| ID | Criterion and complete pass condition | 27 Nov | Stage 1 | Stage 2 | Evidence and gap |
|---|---|---:|---|---|---|
| CMP-01 | A comparison fixes exact requirement revisions and a SubmissionVersion; rerun after edits leaves original inputs/findings unchanged. | Fail | NOT DEMONSTRATED | FAIL | No RequirementComparison or ComparisonFinding model/service identified. |
| CMP-02 | Each finding uses one agreed classification and states examined scope; no “Missing” without examined sections. | Fail | NOT DEMONSTRATED | FAIL | DEC-007 vocabulary is now Owner-approved: Matched, Missing, Conflicting and Unassessable; Requires Professional Review is separate and cannot auto-upgrade a result; Partially Matched is excluded pending objective rules/evidence. However, no comparison/finding classification service, examined-scope implementation or execution evidence is identified. The criterion remains FAIL until its full pass condition is demonstrated. |
| CMP-03 | Absent source criterion gives “Not assessable”; no value is generated; seeded gap yields no invented number. | Partial | NOT DEMONSTRATED | FAIL | DEC-007 establishes Unassessable for insufficient/unsuitable evidence; this criterion still requires the source-defined absent-criterion behaviour and a comparison execution path/negative test, neither identified. |
| CMP-04 | Reviewer outcome is stored apart from system classification; override preserves both. | Partial | NOT DEMONSTRATED | FAIL | ReviewDecision exists for decisions generally, but no comparison classification/reviewer override domain was identified. |
| CMP-05 | Unconfirmed requirements are excluded or conspicuously flagged per AD-4 and never presented as confirmed. | Fail | NOT DEMONSTRATED | FAIL | RequirementDetermination records confirmation/unresolved states, but no comparison service enforces AD-4. The Owner decision remains pending. |

### E. Submission lifecycle

| ID | Criterion and complete pass condition | 27 Nov | Stage 1 | Stage 2 | Evidence and gap |
|---|---|---:|---|---|---|
| SUB-01 | Submission, assignment, comments, outcome, resubmission and final disposition are recorded; two full cycles retrievable. | Fail | NOT DEMONSTRATED | PARTIAL | ContractorSubmission, SubmissionVersion, ReviewComment, status events, ContractorResponse and SubmissionVersionEvent exist. Tests cover versions/comments/responses; no complete assignment/outcome/final-disposition API workflow or two full end-to-end cycles identified. |
| SUB-03 | Corrective-action responses are preserved versions; two responses with different content both retrievable. | Fail | NOT DEMONSTRATED | PARTIAL | ContractorResponse records and correction/supersession relationships exist. Tests include multiple responses and response correction preservation. Full end-to-end corrective-action response lifecycle is not demonstrated. |

### F. Structured test records

| ID | Criterion and complete pass condition | 27 Nov | Stage 1 | Stage 2 | Evidence and gap |
|---|---|---:|---|---|---|
| TST-01 | A test record holds SC §9 minimum metadata, with unknowns marked unknown; soil compaction and concrete strength both represented without new structure. | Fail | NOT DEMONSTRATED | FAIL | No TestRecord/result-line model identified. |
| TST-02 | Pass/fail appears only where a sourced criterion exists; no criterion yields “not assessed”. | Fail | NOT DEMONSTRATED | FAIL | No structured test criterion/result model or negative test identified. |
| TST-03 | Corrected result supersedes and preserves original; both visible with reason. | Fail | NOT DEMONSTRATED | FAIL | No structured test-result correction/supersession model identified. |
| TST-04 | Result links to requirement revision, location, work package and source report; all four navigable. | Fail | NOT DEMONSTRATED | FAIL | No TestRecord, ProjectLocation or WorkPackage domain models identified. |

### G. Inspection checklist

| ID | Criterion and complete pass condition | 27 Nov | Stage 1 | Stage 2 | Evidence and gap |
|---|---|---:|---|---|---|
| CHK-01 | Each inspection pins one checklist version; editing template does not change past inspections. | Fail | NOT DEMONSTRATED | FAIL | No Inspection or versioned checklist template model identified. |
| CHK-02 | Every item has an explicit outcome including “not inspected”; blank is never read as conforming. | Fail | NOT DEMONSTRATED | FAIL | No InspectionItem outcome model identified. |
| CHK-03 | Items link to requirement revision and evidence; non-conforming items link to findings. | Fail | NOT DEMONSTRATED | FAIL | No InspectionItem/checklist/finding relationship implementation identified. |

### H. Corrective action

| ID | Criterion and complete pass condition | 27 Nov | Stage 1 | Stage 2 | Evidence and gap |
|---|---|---:|---|---|---|
| CA-01 | Every action has an originating finding or recorded justification; orphan creation refused. | Met on paper | NOT DEMONSTRATED | PARTIAL | CorrectiveAction has a required Observation FK and project-integrity tests. No explicit alternative recorded-justification path or dedicated orphan-creation negative test identified. |
| CA-02 | All status changes are retained with actor, time and reason; full sequence including reopen retrievable. | Fail | NOT DEMONSTRATED | PARTIAL | CorrectiveActionStatusEvent is append-only and has actor/time/reason fields; tests cover failed/successful attempt states and event integrity. Full reopen sequence export/query not demonstrated. |

### I. Verification

| ID | Criterion and complete pass condition | 27 Nov | Stage 1 | Stage 2 | Evidence and gap |
|---|---|---:|---|---|---|
| VER-02 | “Verified” requires findings and evidence, or a recorded reason for none; empty submission refused. | Fail | NOT DEMONSTRATED | PARTIAL | Verified attempts require findings; evidence basis must reference registered EvidenceLinks/assets when supplied. The model does not demonstrate a recorded reason-for-no-evidence path. |
| VER-03 | Verification does not itself close or approve; closure requires a separate authorised decision. | Partial | NOT DEMONSTRATED | PARTIAL | VerificationAttempt is separate from CorrectiveActionStatusEvent and ReviewDecision. No complete permission test proves verification cannot close/approve through all workflow paths. |

### J. Revision impact

| ID | Criterion and complete pass condition | 27 Nov | Stage 1 | Stage 2 | Evidence and gap |
|---|---|---:|---|---|---|
| REV-01 | Registering a revision opens an impact assessment; assessment exists and is visibly open. | Fail | NOT DEMONSTRATED | FAIL | No RevisionImpactAssessment model/service identified. |
| REV-02 | Seeded dependent records are listed as candidates; all linked seeds listed and coverage stated. | Fail | NOT DEMONSTRATED | FAIL | No candidate discovery/coverage implementation identified. |
| REV-03 | Each candidate gets a disposition and reason before closure; closure refused with undisposed items. | Fail | NOT DEMONSTRATED | FAIL | No per-item revision-impact disposition or closure guard identified. |
| REV-05 | Unaffected records are not invalidated automatically; “unaffected” disposition possible. | Fail | NOT DEMONSTRATED | FAIL | No revision-impact disposition model identified. |

### K. Role-based governance

| ID | Criterion and complete pass condition | 27 Nov | Stage 1 | Stage 2 | Evidence and gap |
|---|---|---:|---|---|---|
| GOV-02 | Delegation is dated, bounded and traceable; expired or out-of-scope delegate refused. | Fail | NOT DEMONSTRATED | FAIL | Delegation evaluation/workflow is not implemented in the inspected baseline; it is assigned to a later C5 increment. |
| GOV-03 | Configured segregation of duties is enforced; same person barred where rule says so. | Fail | NOT DEMONSTRATED | FAIL | No configured segregation-of-duties model or enforcement test identified. |
| GOV-04 | Operational permission does not confer approval authority; administrator and inspector cannot approve without a grant. | Fail | NOT DEMONSTRATED | FAIL | Identity, membership and authority foundations are separate, but decision API explicitly states formal grant/membership checks are not implemented. |
| GOV-05 | Membership and authority history is retrievable as at any date; past holder shown correctly after change. | Fail | NOT DEMONSTRATED | PARTIAL | Membership/role event histories and As Known Then/As Now Understood tests exist. No equivalent project-wide authority-grant historical query or complete combined query identified. |
| GOV-06 | Contractor, consultant and client actions of SC §16 succeed or are refused as configured; all eight actions give expected result. | Fail | NOT DEMONSTRATED | NOT TESTED | No complete participant permission matrix or all-eight-action run identified. |

### L. Evidence integrity

| ID | Criterion and complete pass condition | 27 Nov | Stage 1 | Stage 2 | Evidence and gap |
|---|---|---:|---|---|---|
| EVD-01 | File integrity is checkable after upload; altered copy detected. | Met on paper | NOT DEMONSTRATED | PASS | EvidenceAsset stores SHA-256 and provenance. `tests/test_evidence.py` includes registration hash, retrieval recheck and altered-file detection tests. |
| EVD-02 | One asset supports several records without duplication; one asset, several links. | Met on paper | NOT DEMONSTRATED | PASS | EvidenceLink supports multiple targets; `tests/test_evidence_links.py::test_one_asset_can_be_linked_to_multiple_distinct_target_revisions`. |
| EVD-03 | Link withdrawal and asset replacement keep history; as-at query shows earlier state. | Fail | NOT DEMONSTRATED | PARTIAL | EvidenceLinkWithdrawal and EvidenceSupersession exist; tests preserve captured state and distinguish some as-known/as-now views. No complete unified project-level as-at evidence-link query identified. |

### M. Deliverable reconstruction

| ID | Criterion and complete pass condition | 27 Nov | Stage 1 | Stage 2 | Evidence and gap |
|---|---|---:|---|---|---|
| DLV-02 | Approved and issued versions never change; source edits leave them identical and a new version is needed. | Partial | NOT DEMONSTRATED | FAIL | No Deliverable/DeliverableVersion model or issued-version immutability test identified. |
| DLV-03 | Draft, reviewed, approved and issued are unmistakably distinct, including in exports; status visible on every output page. | Partial | NOT DEMONSTRATED | FAIL | No deliverable lifecycle or output renderer/manifest identified. |
| DLV-04 | Open items and assumptions are carried into the output; seeded unresolved item appears. | Partial | NOT DEMONSTRATED | PARTIAL | DecisionBasisItem can preserve included/excluded disposition and reason, but no deliverable output carrying all open items and assumptions identified. |
| DLV-05 | Project evidence chain can be exported and read without platform; independent reviewer traces one decision from export alone. | Fail | NOT DEMONSTRATED | PARTIAL | Decision-basis reconstruction package and offline verifier exist and are tested. This is a bounded decision/evidence export, not the complete project evidence chain or deliverable reconstruction. |

### N. Historical reconstruction

| ID | Criterion and complete pass condition | 27 Nov | Stage 1 | Stage 2 | Evidence and gap |
|---|---|---:|---|---|---|
| HIS-02 | Back-entered records are distinguishable; “as known then” excludes them. | Fail | NOT DEMONSTRATED | PARTIAL | Membership/role history and evidence supersession have bounded two-view tests. The project-wide historical query and coverage contract remain unimplemented; see HIS-01 plan. |

## 4. Summary

| Stage 2 outcome | Count |
|---|---:|
| PASS | 4 |
| PARTIAL | 17 |
| FAIL / NOT IMPLEMENTED | 31 |
| NOT TESTED | 2 |
| **Total criteria** | **54** |

**Stage 1:** 0 of 54 criteria demonstrated by completed revised-model scenario walkthroughs.

The counts above are an initial evidence-based desk assessment. They do not replace criterion-level review of the raw test outputs or Project Owner acceptance. In particular, the 4 Stage 2 PASS entries are bounded to their exact criterion wording and do not imply that the overall MVP v3 product is accepted.

## 5. Critical-gate conclusion

The source acceptance rule states that any critical criterion not passed results in NOT READY. Critical criteria that remain failed or partial include SCN-01–03, ENT-02, SRC-02, SRC-03, SUB-02, REV-04, GOV-01 and DLV-01. HIS-01 remains not implemented. EVD-04 and VER-01 have implementation evidence, but that does not compensate for the other critical failures.

**MVP v3 Phase 4: NOT COMPLETE.**  
**Conceptual readiness: NOT READY.**  
**Implementation acceptance: NOT ESTABLISHED.**  
**Overall product acceptance: NOT GRANTED.**

## 6. Required next actions

1. Complete the revised conceptual model and Stage 1 walkthroughs for all three scenarios.
2. Obtain the Project Owner decisions identified in `MVP-V3-PROJECT-OWNER-DECISION-REGISTER-v0.1.md`.
3. Resolve the critical gaps in comparison, inspection, structured test records, revision impact, authority evaluation, deliverable reconstruction and project-wide history.
4. Execute the criterion-specific tests and preserve exact commit/CI/test evidence.
5. Obtain the required independent practising-engineer review of at least one scenario.
6. Reassess each criterion after its full pass condition is demonstrated.
7. Obtain explicit Project Owner acceptance of the criteria and Phase 4 readiness outcome.
