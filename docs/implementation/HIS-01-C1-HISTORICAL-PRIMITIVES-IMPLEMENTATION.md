# HIS-01.C.1 — Historical primitives and initial domain records

**Work package:** HIS-01.C implementation, increment 1  
**Baseline:** AEC-MVIS-001 v0.1; accepted HIS-01.B design; WP-02 frozen  
**Status:** Corrective increment under CI verification; not merged or accepted  
**Branch:** `implementation/his-01-c-history-primitives`

## 1. Scope delivered in this increment

This increment establishes the first reusable historical structures and the first two domain areas in the agreed dependency order:

- Abstract `HistoricalAttributionMixin`, `HistoricalRevisionMixin` and `HistoricalEventMixin`.
- Stable `SourceDocument` and `Requirement` identities.
- Immutable `DocumentVersion` and `RequirementRevision` content records.
- Typed `DocumentVersionEvent` records for issue, project receipt, construction authorisation, revocation and withdrawal.
- Typed `RequirementDetermination` records separating confirmation from applicability.
- Immutable `EvidenceLinkWithdrawal` events using the shared historical event mixin, with explicit project scope, actor identity/display snapshot, provenance, `occurred_at` and server-assigned `recorded_at`.
- Additive migrations; no backfill of historical EvidenceLink withdrawal events.

The shared mixins provide common attribution, timestamp, provenance and append-only conventions. They do not create a generic history/event table. Concrete domain tables remain authoritative for their own facts.

## 2. Timestamp and attribution behaviour

- `recorded_at` is server-assigned with `auto_now_add`.
- `occurred_at` may be null only when `time_quality="unknown"`; no current-time substitution is made.
- Individual actors require an authenticated user reference. System/imported actors require a preserved display/source label.
- Actor display name and organisation UUID are captured independently of later account state.
- Document issue and project receipt are separate `DocumentVersionEvent` rows. The issue event's `occurred_at` is the single authoritative issue-time representation; `DocumentVersion` has no parallel `issued_at` field. The revision-level `occurred_at` describes the source revision's own authoring/effective time where known and must not be substituted for the issue event.
- Construction authorisation is a separate event; existence of a document revision does not imply authorisation.
- Requirement confirmation and applicability are separate `RequirementDetermination` records.
- Cross-project revision/event relationships are rejected by model validation.
- A predecessor UUID must resolve to an existing revision in the same concrete domain table and project; dangling, self-referential and cross-project references are rejected by application/model validation.

## 3. EvidenceLink withdrawal migration

New withdrawals now create an immutable `EvidenceLinkWithdrawal` row using `HistoricalEventMixin`, including explicit project scope and an actor display-name snapshot, and update the existing `EvidenceLink` withdrawal fields in the same transaction for API compatibility. The linked evidence asset's project is checked against the event's project scope.

The domain event is authoritative for historical reconstruction. Existing withdrawn links are not backfilled because their prior record time cannot be reliably inferred. They remain legacy rows with no withdrawal event; their historical withdrawal record-time coverage is unknown.

## 4. Tests added

- Stable identity and immutable revision/event guards.
- Document/version project-scope consistency.
- Distinct document issue and receipt events.
- Explicit unknown occurrence time.
- Requirement source/manual-basis requirement.
- Separate confirmation and applicability determinations.
- New EvidenceLink withdrawal event with shared actor attribution, explicit project scope and distinct record timestamp.
- Withdrawal event rejects project-scope mismatches and missing actor snapshots.
- Revision predecessor references reject missing and cross-project targets.
- Document issue time is represented only by the issue lifecycle event.
- Legacy withdrawal rows remain without invented domain record times.

GitHub Actions run [46719280671](https://github.com/Seek-Techs/aec-workflow-engine/actions/runs/46719280671) passed on source commit `b84f06d8458db3a8d8514db926765a29a12fc2d8`: Django checks, migration consistency, PostgreSQL migrations, application/database health and 60/60 tests. See `docs/validation/HIS-01-C1-CORRECTIVE-CI-VERIFICATION.md`.

The predecessor and project-scope checks are model-level protections and can be bypassed by direct SQL or bulk operations that bypass model validation. The optional actor organisation UUID is preserved, but organisation membership is not implemented in this increment; missing organisation context remains unknown and is not inferred. CI success does not demonstrate the ten-question project-wide reconstruction.

## 5. Not included yet

The following HIS-01.C domain groups remain outstanding:

1. Observation and CorrectiveAction lifecycle histories.
2. Contractor Submission, versioned comments and ContractorResponse records.
3. VerificationAttempt records.
4. ProjectMembership and ApprovalAuthority validity/delegation histories.
5. Integration of all domain records into a project-wide reconstruction service and endpoint (HIS-01.D).
6. Independent historical export and offline verification (HIS-01.E).

No claim is made that the ten-question oracle can yet be answered end-to-end.

## 6. Governance

- WP-02 remains frozen.
- HIS-01 remains NOT PASSED.
- HIS-02 remains NOT PASSED.
- P5-T01 remains BLOCKED.
- Acceptance criteria remain unchanged.
- MVP readiness remains unestablished.
- All fixture data remain ILLUSTRATIVE.
