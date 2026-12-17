# MVP v3 — Project Owner Decision Papers v0.1

**Purpose:** Present the outstanding Phase 4 Owner decisions with options, consequences and recommendations.  
**Status:** FOR PROJECT OWNER REVIEW — no decision is recorded until explicitly approved.  
**Source basis:** `DECISION_REGISTER.md` v0.2, `MVP_V2_REVIEW.md` v0.2, `OPEN_QUESTIONS_AND_RISKS.md` v1.0, `PHASE4_VALIDATION_SCOPE.md` v1.0, 27 November `VALIDATION_REPORT.md` §15 and `LOGICAL_ARCHITECTURE.md` §15.

## 1. DEC-007 — requirement comparison classifications

### Source conflict

- Original DECISION_REGISTER v0.2: Matched, Partially Matched, Missing, Conflicting, Unassessable.
- MVP_V2_REVIEW v0.2 §4.3: Matched, Missing, Conflicting, Not assessable, Requires professional review.
- Validation Report §15 identifies this inconsistency.
- Later provisional Owner direction: exclude Partially Matched until unambiguous rules exist and distinguish Requires Professional Review.

### Options

**Option A — four finding classifications plus separate review disposition (recommended)**
- Finding classification: Matched, Missing, Conflicting, Unassessable.
- Separate review disposition: Requires Professional Review.
- Do not use Partially Matched until a measurable, source-backed rule is defined.
- An unassessable result must not be converted to missing or matched.

**Option B — retain Partially Matched with explicit thresholds**
- Define measurable conditions for partial satisfaction, residual gap, evidence sufficiency and reviewer override.
- Requires more complex rules and test vectors.

**Option C — use a single multi-state outcome**
- Combine classification and review state into one enum.
- Simpler initial implementation but mixes technical finding with governance disposition.

**Recommendation:** Option A. It preserves the distinction between what the comparison found and whether a professional must review it.

**Owner decision required:** Approve the final finding vocabulary and separate review disposition, or select another option.

## 2. DEC-010 — ExecutionRecord conceptual refinement

### Source position

The original DR and MVP_V2_REVIEW accept a lightweight ExecutionRecord as a Phase 4 validation concept, not as a final entity design. The later provisional Owner direction proposes PlannedActivity, WorkExecution and ProcessingRun.

### Options

**Option A — one generic ExecutionRecord**
- Records planned and actual activity with a type discriminator.
- Lowest initial entity count.
- Risks mixing physical work with system processing and planned work.

**Option B — three distinct concepts (recommended)**
- **PlannedActivity:** intended work, planned dates, responsible organisation/person, work package/location and applicable method/ITP.
- **WorkExecution:** actual physical work performed, occurred time, location, quantities/measurements, evidence and outcome.
- **ProcessingRun:** system-side extraction, comparison or automation run, with exact input versions, process/model version, outputs and human-review disposition.

**Option C — two concepts**
- PlannedActivity and WorkExecution, with ProcessingRun represented as an audit event.
- Lower model complexity, but less reproducible AI/extraction/comparison provenance.

**Recommendation:** Option B. Physical construction execution and software processing are materially different records and should not be conflated.

**Owner decision required:** Confirm whether the three concepts replace the generic ExecutionRecord and approve their minimum conceptual boundaries for Stage 1 validation.

## 3. AD-4 — unconfirmed requirements in comparison

### Options

**Option A — exclude unconfirmed requirements from confirmed comparisons (recommended)**
- They appear in a separate pending/unconfirmed panel.
- No matched/missing/conflicting result is generated until confirmed.
- The system records why they remain unconfirmed.

**Option B — include with a conspicuous preliminary flag**
- Comparison can be exploratory, but the result cannot be represented as a confirmed finding.
- Requires distinct preliminary and confirmed comparison states.

**Option C — include in ordinary comparisons with a reviewer override**
- Highest flexibility but greatest risk of unconfirmed information being presented as confirmed.

**Recommendation:** Option A for the first release. It best protects source integrity and avoids false confirmation.

**Owner decision required:** Select the treatment and whether a separate preliminary comparison mode is required.

## 4. XG-01–XG-08 — conditional capability applicability

The Phase 4 scope identifies these as conditional gaps. They should not all be implemented automatically. Applicability must be tied to the first target users, contracts and scenarios.

| ID | Capability | Recommended first-release treatment | Owner confirmation required |
|---|---|---|---|
| XG-01 | Hold point / release-to-proceed | Support only when the project ITP/contract requires a formal release before covering, pouring or backfilling. Do not impose a universal hold point. | Confirm whether the first concrete/drainage/earthworks scenarios require formal release decisions. |
| XG-02 | Lot/pour identity linking delivery tickets, specimens and element | Include a minimal lot/pour identity if acceptance is assessed per pour or batch; link delivery tickets and specimens to the relevant element/location. | Confirm concrete acceptance basis for the first target use case. |
| XG-03 | Provisional acceptance pending later results | Include an explicit provisional/awaiting-result state only where contract/ITP permits work to be accepted before later-age results. Preserve the later result and subsequent disposition. | Confirm whether the concrete scenario requires provisional acceptance. |
| XG-04 | Concession/deviation/accept-as-built | Defer from generic first-release workflow unless the target contract permits non-conforming work to be accepted by a named authority. | Confirm contractual applicability and whether it belongs in MVP or a later increment. |
| XG-05 | Record-level cross-organisation visibility | Use least-privilege access: contractor drafts private to the submitting organisation; submitted records visible to assigned reviewers; issued records visible to authorised project participants. | Confirm the first-release visibility matrix and whether consultant-private drafts are required. |
| XG-06 | Offline capture and sync conflicts | Defer full offline synchronisation until field pilot evidence supports it. Consider a later limited offline draft/evidence queue with explicit conflict review. | Confirm whether offline capture is mandatory for the first target users. |
| XG-07 | External approvals recorded second-hand | Support provenance for an external approval record (who approved, when, source document/evidence, who recorded it); do not imply the platform performed the external approval. | Confirm whether external client/regulator approvals must be recorded in MVP. |
| XG-08 | Precedence between conflicting sources | Store project-specific precedence rules and the source of that rule. Never infer precedence globally; unresolved conflicts remain unassessed/blocking. | Confirm whether a project-level source-precedence register is required in MVP. |

**Recommendation:** Confirm applicability against the first three scenarios and initial target users; defer capabilities that have no scenario or contractual evidence.

## 5. AD-6 / OQ-015 — data ownership, retention, deletion and portability

### Decision required

The original OQR covers project termination, user departure, organisation separation, retention periods, export formats, audit-history retention, deletion authority, backup/recovery and legal/contractual requirements.

### Options

**Option A — immutable audit/evidence history with controlled retention (recommended)**
- No ordinary user hard-delete of evidence, decisions, approvals or audit events.
- Retention periods configurable by project/contract/data class.
- Legal hold and authorised disposal process.
- Export of project records and evidence in documented formats.
- Personal data correction/de-identification handled through controlled, attributable processes without rewriting engineering history.
- Backup/recovery and termination/export procedures documented.

**Option B — fixed global retention policy**
- Simpler to administer, but may conflict with different contract and statutory requirements.

**Option C — project-owner-defined retention without platform controls**
- Flexible but weakens consistent auditability and deletion governance.

**Recommendation:** Option A. Do not choose specific retention durations without legal/contractual review.

**Owner decision required:** Approve the policy principles, data classes, export expectations and decision authority. Specific durations may require separate legal/contractual review.

## 6. AD-7 / XG-05 — cross-organisation visibility

### Options

**Option A — least-privilege, record-level visibility (recommended)**
- Contractor draft records remain private to the contractor organisation.
- Submitted records become visible to assigned consultant/client reviewers.
- Review comments and contractor responses are visible to the relevant participants.
- Approved/issued project records are visible to project participants according to role and contract.
- Evidence links inherit target-record permissions; no global project access by default.

**Option B — all project participants see all records**
- Easier to implement but risks exposing commercial, personal or draft information.

**Option C — organisation-wide visibility with project-level exceptions**
- Flexible but requires more complex policy configuration and testing.

**Recommendation:** Option A for the first release.

**Owner decision required:** Approve the visibility principle and the first-release participant matrix.

## 7. AD-9 — source-position granularity

### Options

**Option A — structured common source-position object (recommended)**
- Common fields: document version, page, section/clause, sheet/drawing number, detail/grid/chainage/level where relevant, and source excerpt.
- Domain-specific fields are optional; do not require drawing coordinates for a text specification.
- Preserve the exact source pointer where structured source data is used.

**Option B — free-text source location**
- Simple, but weak for validation, search and reconstruction.

**Option C — fully specialised drawing/GIS locator model**
- High precision but adds complexity before use cases are validated.

**Recommendation:** Option A. Keep the model generic and allow discipline-specific optional location fields.

**Owner decision required:** Approve the minimum source-position vocabulary for the first release.

## 8. AD-1 — full revisions versus status events

### Recommendation

- Use immutable content revisions for records whose substantive content may be corrected or superseded (documents, requirements, observations, corrective actions, review comments and submissions).
- Use append-only events for state transitions (submission status, observation status, corrective-action status, withdrawals and verification attempts).
- Do not duplicate the same change as both a new content revision and an event unless each has a distinct purpose.

The current repository already uses this pattern in several domains. Formal Owner/architecture disposition is still required across the full proposed model.

**Owner decision required:** Approve this as the global conceptual rule, with explicit exceptions where justified.

## 9. AD-2 — decision-basis snapshots

### Recommendation

Use a hybrid:
- retain references to exact immutable source/document/record revisions;
- capture the values and evidence-link state relied upon at decision time;
- preserve hashes and provenance needed for reconstruction;
- do not duplicate entire source files unnecessarily.

The current DecisionBasisSnapshot implementation is a bounded instance of this pattern; it is not yet a product-wide reconstruction solution.

**Owner decision required:** Confirm the hybrid snapshot principle for the broader product.

## 10. First-release deliverables

DEC-009 accepts Deliverable and DeliverableVersion conceptually, but the first-release outputs remain unselected.

### Options

**Option A — quality/compliance evidence pack (recommended)**
- Inspection and checklist record.
- Test-result register where applicable.
- Observation/corrective-action/verification history.
- Evidence and decision references.
- Explicit open items, assumptions and exclusions.

**Option B — formal project compliance report**
- A traceable report generated from the approved record set, with source/version manifest and review/approval status.

**Option C — both A and B as one bounded deliverable workflow**
- A structured evidence pack plus a human-readable report generated from the same immutable record set.

**Recommendation:** Option C if the implementation scope can support it without compromising the core inspection/test/traceability domains. Otherwise deliver A first and defer B until the manifest and approval controls pass.

**Owner decision required:** Select the first-release outputs and the minimum content/approval requirements.

## 11. Authority-holder basis — Option C

### Recommendation

Retain the provisional Option C conceptual basis:
- named individual;
- organisational role;
- individual-and-role combination.

Do not infer that an operational account or project membership confers approval authority. Any future evaluator must verify the exact grant, scope, date and holder basis at the decision time. Delegation remains a separately governed capability.

**Owner decision required:** Confirm the provisional Option C direction and its boundaries before the broader authority model is finalised.

## 12. Decision recording

No decision in this paper is approved by publication of the paper itself.

For each item the Project Owner must explicitly:
- approve the recommendation;
- select an alternative;
- request a revision; or
- defer the decision with an owner and review condition.

The selected outcome must then be recorded in a controlled decision record and reconciled across the source register, conceptual model, architecture, acceptance criteria and implementation plan.
