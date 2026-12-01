# HIS-01.C.2 — Observation and Corrective-Action History

**Work package:** HIS-01.C.2  
**Baseline:** AEC-MVIS-001 v0.1; WP-02 frozen  
**Depends on:** accepted HIS-01.B design; merged HIS-01.C.1  
**Scope:** Observation identity/revisions/status events and corrective-action identity/revisions/status events  
**Status:** CI-verified on PR head; pending technical review and owner acceptance

## 1. Objective

Provide authoritative, project-scoped records from which the historical observation and corrective-action status required by Question 4 of the HIS-01 ten-question oracle can later be reconstructed.

This increment adds typed domain records. It does not implement the project-wide historical query, the ten-question oracle runner, contractor submissions/responses, verification-attempt records, or final closure authority.

## 2. Domain separation

The implementation distinguishes:

- **Observation identity:** stable project-scoped identity and observation code.
- **ObservationRevision:** immutable description and supporting descriptive context at a particular revision.
- **ObservationStatusEvent:** immutable status transition with actor, occurrence time, server record time and reason.
- **CorrectiveAction identity:** stable project-scoped identity linked to one observation.
- **CorrectiveActionRevision:** immutable action description, responsible-party snapshot and due date where known.
- **CorrectiveActionStatusEvent:** immutable action status transition, optionally tied to the exact action revision considered.

Neither Observation nor CorrectiveAction stores a mutable current-status field. Status is derived from the ordered domain events. The event rows remain the authoritative lifecycle history.

## 3. Status event semantics

Observation transitions use the following controlled status vocabulary:
- open
- under_review
- confirmed
- disputed
- closed
- reopened
- withdrawn

Corrective-action transitions use:
- proposed
- accepted
- in_progress
- submitted_for_verification
- verified
- not_verified
- closed
- cancelled
- reopened

Each event records from_status and to_status. The first event may have an empty from_status because no prior status is asserted. A transition with identical non-empty source and destination statuses is rejected. Closure/withdrawal/cancellation requires a reason where applicable.

The model validates the status vocabulary and project/parent/revision relationships. It does not enforce a universal business transition graph or reject an event solely because its occurrence time is earlier than a previously recorded event. Back-entered facts must remain representable. A future reconstruction service must order events deterministically and explicitly flag inconsistent transition chains for review rather than silently repairing them.

These status vocabularies are implementation-level controlled values for this increment; project-specific approval/closure authority and any stricter transition rules remain outside scope.

## 4. Timestamp and attribution contract

All revisions and events reuse the accepted HIS-01.B mixins:
- actor identity and display-name snapshot;
- actor kind and optional organisation UUID;
- occurred_at and server-assigned recorded_at;
- time-quality indicator;
- source reference;
- explicit project UUID scope.

No event time is inferred from the time a record is entered. Unknown occurrence time remains explicitly unknown. The models provide application-level append-only guards only; they are not database-level tamper proofing.

## 5. Integrity controls

- Observation and corrective-action identities are stable and application-level immutable.
- Revisions are immutable and use the shared predecessor checks.
- A revision may supersede only a revision belonging to the same parent observation/action.
- Observation, corrective action, revisions and status events must share one project.
- A corrective action must refer to an observation in the same project.
- A status event's optional revision must belong to the exact observation/action referenced by that event.
- Foreign-key deletion is protected.
- No generic history event table is introduced.

Cross-project checks and append-only protections are model-level. Direct SQL, bulk operations bypassing model methods, or privileged database changes remain outside this increment's protections.

## 6. Tests

The candidate test suite covers:
- stable identity and immutable content revisions;
- parent/project consistency;
- same-parent revision supersession;
- append-only observation status transitions;
- append-only corrective-action status transitions;
- preservation of both occurrence and record timestamps;
- retention of not-verified and verified action states as separate events;
- rejection of mismatched action/revision relationships.

The exact PR head `79749f8d0518744f3a22dfd71c2b613cf032adb9` passed GitHub Actions run [46723409827](https://github.com/Seek-Techs/aec-workflow-engine/actions/runs/46723409827): Django system check, migration consistency, PostgreSQL migrations, application/database health and 69/69 tests. The initial run failed four tests due to duplicate `project_id` keyword arguments in test constructors; these were corrected and the subsequent PR-head run passed. Full evidence is recorded in `docs/validation/HIS-01-C2-CI-VERIFICATION.md`.

## 7. Explicit exclusions and remaining work

Not implemented by C.2:
- contractor submission, submission version, review comment and response history;
- VerificationAttempt as a separate immutable record (a corrective-action status event is not a substitute);
- ProjectMembership and ApprovalAuthority validity/delegation history;
- project-wide reconstruction endpoint and both historical views;
- ten-question oracle execution;
- independent project-history export and verifier;
- database-level tamper resistance;
- production authorisation policy.

HIS-01 and HIS-02 remain NOT PASSED. P5-T01 remains BLOCKED. Acceptance criteria and MVP readiness status are unchanged.
