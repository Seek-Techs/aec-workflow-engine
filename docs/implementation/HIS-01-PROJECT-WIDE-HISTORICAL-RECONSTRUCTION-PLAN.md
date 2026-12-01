# HIS-01 — Project-wide Historical Reconstruction Plan

**Work package:** HIS-01  
**Baseline:** AEC-MVIS-001 v0.1; WP-02 conceptual baseline remains frozen  
**Status:** Implementation planning baseline; not an acceptance result  
**Target acceptance:** MVP_V3_ACCEPTANCE_CRITERIA.md §N, HIS-01 and HIS-02  
**Source requirements:** LOGICAL_ARCHITECTURE.md §10–11; VALIDATION_REPORT.md §5; MVP_V3_ENTITY_REVIEW.md §§3–4 and §6

## 1. Objective

Implement a project-scoped historical query that reconstructs the state of supported project records at a requested time T and clearly distinguishes:

- **As known then:** information whose system record time is on or before T.
- **As now understood to have occurred:** information whose effective/event time is on or before T, including information recorded after T.

The response must label the selected view and expose both timestamps wherever the source record supports them. A later-recorded event must not silently appear in the *as known then* view.

HIS-01 passes only when the scripted timeline answers all ten questions in VALIDATION_REPORT.md §5 correctly. HIS-02 separately requires back-entered records to be distinguishable and excluded from *as known then* before their recorded time.

## 2. What the current implementation does — and does not — provide

The merged main branch at baseline commit `0d4b77c0e47c8d79ea6331aa675c3594b1876666` contains:

- `EvidenceAsset`: immutable registration metadata with `uploaded_at`.
- `EvidenceLink`: creation time and optional withdrawal fields. Withdrawal currently records `withdrawn_at`, actor and reason, but has no separate withdrawal-recorded timestamp.
- `EvidenceSupersession`: immutable event with `occurred_at` and `recorded_at`.
- `ReviewDecision`: immutable decision with `occurred_at` and `recorded_at`.
- `DecisionBasisSnapshot` and `DecisionBasisItem`: frozen one-decision evidence basis and independent decision export.

The current `GET /api/evidence/{id}/history/` endpoint reconstructs only the supersession state of one evidence asset. It is not a project-wide historical query.

The repository does not yet implement the project-domain entities required to answer all ten questions: controlled document revisions/status, requirement revisions and confirmation/applicability history, observations, corrective actions and status history, contractor responses, verification attempts, ProjectMembership, ApprovalAuthority or deliverable versions. The existing decision snapshot also does not contain those absent record types.

Therefore, do not label the current application as HIS-01 capable and do not attempt to satisfy HIS-01 by extending the single-decision export or by treating an audit log as a complete business history.

## 3. Historical query contract

Proposed project endpoint:

`GET /api/projects/{project_id}/history/?at={ISO-8601}&view={as_known_then|as_now_understood}`

Required behaviour:

1. Require authentication and project-scoped access. Until ProjectMembership exists, use an explicit interim test-only/staff access policy and return a coverage limitation; do not present it as production authorisation.
2. Require an offset-aware ISO-8601 timestamp. Normalise comparisons to UTC; reject malformed values.
3. Require an explicit view or apply and return a documented default. The response must always echo `project_id`, `at`, `view`, query execution time and schema/version.
4. Apply one consistent boundary rule: events with the selected timestamp less than or equal to T are included.
5. For `as_known_then`, filter by `recorded_at <= T`.
6. For `as_now_understood`, filter by `occurred_at <= T`; preserve and display the later `recorded_at` where applicable.
7. Reconstruct current-at-T state from immutable revisions and lifecycle events, not from current mutable status fields.
8. Return source record identity, revision identity, event identity, actor attribution, event time, record time, event type and provenance/source reference where applicable.
9. Distinguish `not_yet_created`, `not_yet_recorded`, `active`, `superseded`, `withdrawn`, `unknown` and `not_implemented` where those states are meaningful. Never convert missing history into a claim that an event did not happen.
10. Include explicit coverage metadata for every requested historical domain, including unsupported, incomplete or unverified categories. A partial answer must never look complete.
11. Preserve the distinction between source-document issue date and the date the project received/recorded that version. A document date alone does not prove that the project knew about it.
12. Do not infer approval authority from a user role, staff flag, project participation category or decision actor.

## 4. Ten-question acceptance matrix

The query must answer each question from VALIDATION_REPORT.md §5. The timeline below is illustrative and must be labelled as such in all fixtures and exports.

| # | Historical question at 20 March | Required record/history | Current implementation gap |
|---|---|---|---|
| 1 | Which document versions had been uploaded? | Immutable DocumentVersion plus received/recorded time and provenance | No document-control models |
| 2 | Which revision was authorised for construction? | Revision status/effective events with actor, occurred-at and recorded-at | No revision-authorisation history |
| 3 | What did the requirement say and was it confirmed? | Immutable RequirementRevision plus separate confirmation/applicability determinations | No requirement domain models |
| 4 | What was the observation and corrective-action status? | Observation identity/revision and append-only action lifecycle events | No observation/action models |
| 5 | What had the contractor responded? | Individually attributed, version-preserved ContractorResponse records | No submission/comment/response lifecycle |
| 6 | Which verification attempts existed? | Separate immutable VerificationAttempt records, including failed and successful attempts | No verification domain model in current repository |
| 7 | Which evidence was linked then? | EvidenceLink creation and withdrawal history with event and record times | Link withdrawal lacks a separate record time |
| 8 | Who held what role and authority? | Time-bounded ProjectMembership and ApprovalAuthority grants, including delegation and scope | Both models absent |
| 9 | Was information already recorded, or only later back-entered? | General event envelope with occurred-at and recorded-at for every material event | No general timestamp/history contract |
| 10 | Was DRG-004 Rev 03 knowable? | Document receipt/record time and decision-context relation; issue date alone is insufficient | No document-receipt history or project knowledge basis |

A question may return a grounded `unknown` or `not_implemented` during development. The final HIS-01 acceptance fixture must return the expected factual answer for all ten questions, not merely a list of unsupported fields.

## 5. Timeline fixture

Use the illustrative timeline in VALIDATION_REPORT.md §5:

- 02 Mar — DRG-004 Rev 02 received; requirement confirmed.
- 10 Mar — Method statement Rev 01 submitted; later returned.
- 14 Mar — Inspection performed.
- 16 Mar — Inspection entered into system (connectivity delay).
- 18 Mar — Corrective action; contractor response 1.
- 20 Mar — Verification: not verified.
- 24 Mar — Response 2; verification: verified.
- 26 Mar — Consultant accepts closure.
- 02 Apr — DRG-004 Rev 03 received, dated 15 Mar.
- 05 Apr — Requirement wording amended.

Primary query point: **20 March**. Add at least one query before and after each back-entered event to prove the boundary and view behaviour. Seed data must be labelled ILLUSTRATIVE, with stable identifiers and deterministic timestamps/time zone.

Important interpretation: the inspection occurred on 14 March and was entered on 16 March. Since the primary query is 20 March, it is included in **both** views. A separate query at 15 March demonstrates the back-entry distinction: the inspection is excluded from *as known then* but included in *as now understood*. DRG-004 Rev 03 was issued on 15 March but was not received/recorded by the project until 2 April. At 20 March, *as now understood* may report the issue event as having occurred on 15 March, but neither view may claim the project had received or knew Rev 03 by 20 March.

Other expected distinctions:
- Response 2 and successful verification on 24 March are not part of either 20 March view.
- A 05 April requirement amendment must not rewrite the 20 March requirement content or confirmation state.
- The 26 March closure decision must not appear in the 20 March state.
- EvidenceLink withdrawal/replacement must be evaluated against the appropriate event/record timestamp, not current link state.

The exact expected values for all ten rows are captured in `docs/validation/HIS-01-TEN-QUESTION-ORACLE.md` and the machine-readable fixture `test_data/his01/drainage_timeline_illustrative.json`. Both are test specifications, not implementation evidence.

## 6. Proposed implementation sequence

### HIS-01.A — Test oracle and coverage contract
- Translate the ten questions into a deterministic expected-answer matrix.
- Define timestamp boundary, timezone, missing-data and coverage semantics.
- Build the full illustrative timeline fixture before implementing the query.
- Add negative cases for late entry, future events, missing timestamps, unknown authority and document issue date versus receipt date.

**Exit:** reviewer can inspect the oracle and agree what the system must return before implementation.

### HIS-01.B — Historical event and revision primitives
- Design immutable, project-scoped business-history records with stable identity, actor, event type, occurred-at, recorded-at, source/provenance and structured payload.
- Distinguish content revisions from lifecycle events.
- Keep business history separate from AuditEvent; AuditEvent corroborates attempts and operations but is not the sole source of domain state.
- Avoid duplicate parallel history mechanisms. Domain-specific immutable records remain authoritative for their own content; generic history infrastructure must not become a competing source of truth.
- Enforce append-only behaviour at the application layer and document that ORM protection is not database-level tamper proofing.
- Define correction and supersession as new attributable events, never silent edits.

**Exit:** model-level tests prove immutability, project scope, timestamp semantics and deterministic ordering.

### HIS-01.C — Domain history coverage
Implement only the domain records needed by the ten-question oracle, in dependency order:
1. DocumentVersion receipt and construction-authorisation history.
2. RequirementRevision and separate confirmation/applicability determinations.
3. Observation and CorrectiveAction lifecycle history.
4. Contractor submission/comment/response records with preserved versions.
5. VerificationAttempt records.
6. EvidenceLink withdrawal event/record times and supersession history integration.
7. ProjectMembership and ApprovalAuthority validity/delegation history.

No role category alone grants approval authority. Historical attribution must survive account or membership deactivation.

**Exit:** each question has an authoritative source record and a tested as-at reconstruction rule.

### HIS-01.D — Project-wide historical query
- Implement the project endpoint using the frozen query contract.
- Return a structured answer for all ten questions plus event chronology and coverage.
- Reconstruct both views from event/revision records.
- Ensure later revisions, responses, verification attempts and decisions do not rewrite earlier state.
- Apply access checks consistently to records and exports.

**Exit:** the complete seeded timeline returns the exact oracle in both views.

### HIS-01.E — Independent reconstruction and acceptance evidence
- Export the historical result with query parameters, schema version, source identities/revisions/events, both timestamps, coverage and integrity metadata.
- Provide an offline verifier or documented portable format.
- Test export reconstruction without querying current application state.
- Run the HIS-01 scripted timeline and HIS-02 back-entry tests against an identifiable build.
- Record all failures and limitations; do not upgrade acceptance statuses automatically.

**Exit:** owner can review repeatable evidence for all ten questions. Formal HIS-01/HIS-02 acceptance remains a separate decision.

## 7. Minimum test set

1. Event recorded before T and occurred before T — included in both views.
2. Event occurred before T but recorded after T — excluded from *as known then*, included in *as now understood* and flagged as back-entered.
3. Event occurred after T — excluded from both views.
4. Same timestamp as T — included by the documented inclusive boundary.
5. Document issue date before T but receipt after T — not knowable to the project at T.
6. Revision received before T but construction-authorisation event after T — not authorised at T.
7. Requirement amendment after T — earlier wording and confirmation remain reconstructible.
8. Observation/action status changes after T — earlier state remains reconstructible.
9. Contractor response 2 and successful verification after T — excluded from 20 March.
10. Link withdrawn after T — active at T; withdrawn in later state.
11. Membership/authority expires or is revoked after T — valid at T if its grant was valid then; prior decisions remain attributable.
12. Account deactivation after T — historical actor identity remains resolvable.
13. Missing event history — return explicit incomplete/unknown coverage, never fabricate a state.
14. Cross-project query or cross-project relationship — refused.
15. Equal event timestamps — deterministic ordering using recorded time and stable event identity.
16. Export tampering — verifier rejects modified package.

## 8. Non-goals and governance controls

- No change to WP-02 conceptual baseline.
- No production database/API architecture freeze.
- No claim that a generic audit log alone satisfies historical reconstruction.
- No assumption that all existing records have complete history; pre-history must be labelled unknown where it cannot be reconstructed.
- No automatic backfilling of invented events.
- No automatic acceptance-criteria status changes.
- No claim of production readiness.
- No expansion into DeliverableVersion manifests (DLV-01) except where required to answer a HIS-01 question; deliverable reconstruction remains a separate work package.
- P5-T01 remains BLOCKED until the complete evidence chain and its acceptance test are demonstrated.

## 9. Current disposition

HIS-01 is **not implemented and not passed**. The test oracle and illustrative timeline fixture are now drafted. They should be reviewed before persistent historical models are implemented. This plan defines the implementation and test obligations; it does not upgrade HIS-01 or HIS-02.
