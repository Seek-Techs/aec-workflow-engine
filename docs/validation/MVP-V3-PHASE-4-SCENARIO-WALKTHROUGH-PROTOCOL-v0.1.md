# MVP v3 — Phase 4 Revised-Model Scenario Walkthrough Protocol v0.1

**Status:** Prepared protocol — NOT EXECUTED  
**Assessment baseline:** Repository `main` `9ea7cd0cc5aa56d00a85e1e3ab5987d69c81e365`  
**Source workflow:** `PHASE4_VALIDATION_SCOPE.md` v1.0  
**Purpose:** Define repeatable evidence capture for Stage 1 conceptual validation and distinguish a desk mapping from a successful revised-model walkthrough.

## 1. Gate before execution

Do not record a scenario as passed until all applicable prerequisites are evidenced:

- [ ] Project Owner has approved the conceptual model revision used in the walkthrough.
- [ ] Project Owner has recorded DEC-007 and DEC-010. AD-4, XG-01–XG-08 and other scenario-critical questions remain open or require applicability assessment.
- [ ] Scenario inputs are identified as sourced, project-provided or explicitly illustrative.
- [ ] Source document versions, requirements, scenario facts and expected outcomes are frozen for this walkthrough run.
- [ ] Expected comparison outcomes and critical-path results were authored before execution.
- [ ] Walkthrough operator and independent reviewer are named; reviewer is not the scenario preparer.
- [ ] Exact model/document baseline and test-run identifier are recorded.
- [ ] Acceptance criteria and pass/fail rules are mapped to the walkthrough steps.
- [ ] Any data protection, access and cross-organisation visibility assumptions are recorded.

If any prerequisite is missing, record the run as **BLOCKED / NOT EXECUTED**. Do not silently substitute assumptions.

## 2. Evidence classifications

Use one status per step and criterion:

- **PASS:** Required behaviour was demonstrated against frozen inputs and expected outcome; evidence is attached and independently reproducible.
- **FAIL:** Demonstrated behaviour contradicts the required outcome or a required capability is absent.
- **PARTIAL:** Some behaviour exists, but one or more required subconditions or evidence are missing.
- **NOT TESTED:** No execution evidence exists.
- **BLOCKED:** A prerequisite prevents execution.
- **N/A — OWNER APPROVED:** Owner explicitly determined the requirement is not applicable; attach the decision record. Never use N/A by operator discretion.

Use evidence provenance labels:
- SOURCE — taken from a controlled source document.
- PROJECT-PROVIDED — supplied by project personnel, not independently verified.
- ILLUSTRATIVE — fabricated solely for a test; not a real project fact.
- OBSERVED — directly observed during the run.
- MEASURED — instrument/survey/test measurement with method and units.
- REPORTED — stated by a named person or source.
- INFERRED — derived by a stated method; never represent as observed.
- PENDING / NOT ESTABLISHED — not yet verified.

## 3. Run record — mandatory header

| Field | Required value |
|---|---|
| Walkthrough ID | Unique controlled identifier |
| Scenario | Drainage / Earthworks / Reinforced Concrete |
| SC source version/hash | Exact source identity |
| Conceptual model version/hash | Owner-approved version |
| Acceptance criteria version/hash | Exact criteria source |
| Scenario data pack version/hash | Frozen test input identity |
| Repository commit | Exact current code baseline if implementation is referenced |
| Operator | Name/role/date |
| Independent reviewer | Name/role/date |
| Project Owner decision references | Exact DEC/AD/XG records |
| Start/end | Timestamp and timezone |
| Run status | PASS / FAIL / PARTIAL / NOT TESTED / BLOCKED |
| Evidence location | Controlled links/IDs |

## 4. Per-step evidence record

Repeat for every one of the 56 SC workflow steps.

| Field | Required capture |
|---|---|
| SC step ID | Exact SC §5.3, §6.3 or §7.3 step identifier |
| Acceptance criterion ID | One or more exact criterion IDs |
| Intended user action | What the operator must do |
| Expected system/model response | Predefined expected result |
| Input records | IDs, versions, source labels and links |
| Preconditions | Decision, status, role and source conditions |
| Actual result | Exact observed response or resulting record |
| Result status | PASS / FAIL / PARTIAL / NOT TESTED / BLOCKED / N/A-OWNER-APPROVED |
| Evidence | Screenshot/log/record ID/export/hash; avoid screenshots alone where structured records are available |
| Defect or gap | Exact criterion and behaviour not met |
| Reviewer finding | Independent assessment and rationale |
| Owner decision needed | Decision ID, if any |
| Retest reference | Original run and new run IDs; never overwrite failed run |

## 5. Scenario coverage

### Drainage — SC §5.3, 20 steps
- [ ] All 20 steps executed in sequence or controlled branching documented.
- [ ] Source drawing/specification and version traceability demonstrated.
- [ ] Requirement extraction/confirmation and submission comparison demonstrated.
- [ ] Inspection and item-level checklist outcomes demonstrated.
- [ ] Observations, evidence, corrective action and contractor response traceable.
- [ ] Verification outcome and review decision distinguish technical evidence from authority.
- [ ] Final deliverable reconstructs source versions, decisions, evidence, open items and history.
- [ ] Scenario result recorded; no step inferred from another step's success.

### Earthworks — SC §6.3, 18 steps
- [ ] All 18 steps executed.
- [ ] Material/compaction requirements and source locations traceable.
- [ ] Material submission comparison and unassessable/missing/conflicting outcomes tested.
- [ ] Structured test result, sample, location and requirement links demonstrated.
- [ ] Inspection, NCR/observation, corrective work and verification linked.
- [ ] Retest is distinguished from inspection verification.
- [ ] Final report reconstructs test records, revisions, evidence and unresolved items.

### Reinforced concrete — SC §7.3, 18 steps
- [ ] All 18 steps executed.
- [ ] Structural drawing/source version and element/location identity demonstrated.
- [ ] Reinforcement and pre-pour inspection records demonstrated.
- [ ] Hold point/release tested only if Owner confirms applicable.
- [ ] Delivery, lot/pour, specimen and later-age test linkage demonstrated where Owner confirms applicable.
- [ ] Provisional acceptance and later-result disposition tested only if contract/Owner confirms applicable.
- [ ] Authorised review is not inferred from account/project membership.
- [ ] Final quality/completion deliverable reconstructs source, inspection, tests, decisions and history.

## 6. Cross-scenario tests

Record one separate evidence record for each:

1. Same source requirement is used in multiple work packages without losing exact source version/location.
2. A new source document version does not silently rewrite earlier determinations or decisions.
3. A changed requirement records impact on affected work packages, inspections, submissions and decisions.
4. Conflicting or unassessable source requirements remain visible and cannot be silently resolved by a positive comparison.
5. Evidence can be linked to multiple records while access and provenance remain attributable.
6. Contractor response, consultant review and client decision remain distinct actors/actions.
7. A historical as-at date reconstructs exact revisions, evidence, statuses and decision basis known at that time.
8. A generated deliverable identifies its source record set/version, creation run, review/approval status and open limitations.
9. An authority decision is checked against exact authority, scope, holder basis and decision time; unsupported approval remains blocked.
10. Revisions and status events preserve the prior record and permit auditable reconstruction.

## 7. Independent review

Reviewer must record:
- exact walkthrough ID and baseline hashes;
- whether inputs and expected outcomes were fixed before execution;
- steps independently witnessed or reproduced;
- evidence gaps, defects and unsupported assumptions;
- criterion-by-criterion disposition;
- scenario-level conclusion and reasons;
- whether any finding requires Project Owner decision;
- explicit approval, conditional approval, rejection or review incomplete.

A reviewer approval of a document or PR is not equivalent to approval of a scenario run unless the review explicitly identifies the run and evidence package.

## 8. Completion rule

A scenario is **PASS** only when:
- every required step is PASS or N/A — OWNER APPROVED;
- every critical criterion is demonstrated;
- no unresolved blocking finding remains;
- the independent reviewer explicitly accepts the evidence.

The Phase 4 Stage 1 gate is **READY** only when all three scenario walkthroughs and required cross-scenario tests pass, all critical criteria pass, exceptions are Owner-approved, and the Project Owner records the readiness decision.

**Current status: PROTOCOL PREPARED — WALKTHROUGHS NOT EXECUTED — PHASE 4 NOT COMPLETE.**
