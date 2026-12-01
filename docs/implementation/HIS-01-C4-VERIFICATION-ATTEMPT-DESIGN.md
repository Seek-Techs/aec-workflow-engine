# HIS-01.C.4 — VerificationAttempt History Design

**Work package:** HIS-01.C.4  
**Baseline:** AEC-MVIS-001 v0.1; WP-02 remains frozen  
**Status:** Implementation candidate; pending CI and owner review

## Objective

Preserve each verification attempt as a distinct historical fact. An unsuccessful attempt must remain visible when a later attempt succeeds. Contractor response, corrective-action status, verification outcome and closure decision remain separate records.

## Record model

`VerificationAttempt` is an immutable, project-scoped historical event associated with one `CorrectiveAction` and optionally the exact `CorrectiveActionRevision` examined.

Each attempt records:
- stable event UUID and project scope;
- corrective-action identity and optional exact action revision;
- sequential attempt number unique within the action;
- outcome: verified, not verified, partially verified, inconclusive or cancelled;
- verifier actor/account where available, actor-kind and display-name snapshot;
- occurred-at and server recorded-at, with explicit time-quality;
- findings and reason;
- frozen evidence-basis references and dispositions.

## Historical rules

1. A new verification activity creates a new attempt; no prior attempt is updated.
2. Failed, partial, inconclusive and cancelled attempts remain preserved.
3. A later successful attempt does not overwrite or automatically close an earlier attempt.
4. VerificationAttempt does not itself change CorrectiveActionStatusEvent, ObservationStatusEvent or create a ReviewDecision.
5. Attempt time and system record time remain distinct. Unknown occurrence time must be marked `unknown`; no timestamp is inferred.
6. Project/action/revision relationships are validated. An action revision must belong to the same action and project.
7. Evidence basis is a frozen snapshot, not a live query of current EvidenceLink state.

## Evidence-basis limitation

The current increment stores evidence-link and asset identifiers with a disposition in a structured immutable-at-model-level JSON snapshot. It does not yet enforce foreign-key existence for each referenced link/asset, nor does it establish the underlying asset bytes or a cryptographic signature over the attempt. These remain explicit limitations for later integration and independent reconstruction.

## Non-goals

- No project-wide HIS-01.D query.
- No ProjectMembership or ApprovalAuthority implementation.
- No automatic action closure or approval.
- No database-level tamper-proofing.
- No HIS-01/HIS-02 acceptance or readiness change.

## Exit evidence required

CI must verify Django checks, migration consistency, PostgreSQL migration, application/database health and the complete test suite. Owner acceptance remains separate from CI success.
