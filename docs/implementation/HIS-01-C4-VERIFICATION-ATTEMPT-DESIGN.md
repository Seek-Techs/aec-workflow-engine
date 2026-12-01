# HIS-01.C.4 — VerificationAttempt History Design

**Work package:** HIS-01.C.4  
**Baseline:** AEC-MVIS-001 v0.1; WP-02 remains frozen  
**Status:** Corrective implementation candidate; CI verified on source commit `8f7597642112c76b706447845631939371dbb40b`; owner review pending

## Objective

Preserve each verification attempt as a distinct historical fact. An unsuccessful attempt remains visible when a later attempt succeeds. Contractor response, corrective-action status, verification outcome and closure decision remain separate records.

## Record model

`VerificationAttempt` is an immutable, project-scoped historical event associated with one `CorrectiveAction` and optionally the exact `CorrectiveActionRevision` examined.

Each attempt preserves:
- stable event UUID and project scope;
- corrective-action identity and optional exact action revision;
- sequential attempt number unique within the action;
- outcome: verified, not verified, partially verified, inconclusive or cancelled;
- verifier actor/account where available, actor-kind and display-name snapshot;
- occurred-at and server recorded-at, with explicit time-quality;
- findings and reason;
- evidence basis through relational `VerificationAttemptEvidence` records.

## Evidence-basis integrity

Each `VerificationAttemptEvidence` row contains enforceable foreign keys to one registered `EvidenceLink` and the exact `EvidenceAsset` registered on that link. Creation validates that the attempt, link and asset share one project and that the link actually references the selected asset. Duplicate use of the same link within one attempt is rejected.

The row captures an immutable snapshot of:
- link creation time, target and purpose, withdrawal state/attribution/reason, and the withdrawal event identity/occurrence/record times where a domain withdrawal event exists;
- asset registration time, filename, media type, file size, content hash and storage key;
- any supersession event already recorded for the asset, including event identity, occurrence/record times, replacement asset identity and replacement hash.

Later withdrawal of the EvidenceLink or supersession of the EvidenceAsset does not rewrite the captured snapshot. The foreign keys also prevent ordinary relational deletion of referenced records through the database's PROTECT behaviour.

The existing `evidence_basis` JSON field remains a compact input/reference manifest. It is validated against registered rows and is not the authoritative relationship; the relational evidence rows and their snapshots are authoritative for reconstruction.

## Historical rules

1. A new verification activity creates a new attempt; no prior attempt is updated.
2. Failed, partial, inconclusive and cancelled attempts remain preserved.
3. A later successful attempt does not overwrite or automatically close an earlier attempt.
4. VerificationAttempt does not itself change CorrectiveActionStatusEvent, ObservationStatusEvent or create a ReviewDecision.
5. Attempt time and system record time remain distinct. Unknown occurrence time must be marked `unknown`; no timestamp is inferred.
6. Evidence identity, relationship and state are captured at attempt creation; subsequent lifecycle changes remain separate events.
7. Model-level immutability and FK protection are not equivalent to database-level tamper-proofing.

## Non-goals

- No project-wide HIS-01.D query.
- No ProjectMembership or ApprovalAuthority implementation.
- No automatic action closure or approval.
- No database-level tamper-proofing.
- No HIS-01/HIS-02 acceptance or readiness change.

## Exit evidence required

CI must verify Django checks, migration consistency, PostgreSQL migration, application/database health and the complete test suite. Owner acceptance remains separate from CI success.
