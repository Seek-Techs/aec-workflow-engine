# HIS-01.C.4 — VerificationAttempt History Implementation

**Status:** CI verified on source commit `8f7597642112c76b706447845631939371dbb40b`; owner acceptance pending

## Implemented candidate scope

- Immutable `VerificationAttempt` historical event model.
- Stable attempt identity, project scope and corrective-action relationship.
- Optional exact CorrectiveActionRevision relationship with same-action and same-project validation.
- Unique attempt number per corrective action.
- Distinct outcomes: verified, not verified, partially verified, inconclusive and cancelled.
- Verifier attribution snapshot and occurred-at/recorded-at/time-quality fields.
- Findings and reason.
- Relational `VerificationAttemptEvidence` rows with PROTECT foreign keys to registered EvidenceLink and EvidenceAsset.
- Validation of reference existence, project consistency and exact EvidenceLink-to-EvidenceAsset pairing.
- Frozen link target/purpose, withdrawal state and withdrawal-event identity/timestamps, plus asset metadata/hash snapshots.
- Frozen supersession event/replacement snapshot where supersession already exists at capture time.
- Regression coverage for nonexistent references, cross-project references, link/asset mismatch, later link withdrawal and later asset supersession.
- Model-level immutability for attempt and evidence snapshot records.

## Important behaviour

The model does not update corrective-action status or create a closure decision. A later successful attempt is an additional record; earlier unsuccessful attempts remain queryable. Later evidence lifecycle events do not mutate the evidence state captured by an earlier attempt.

## Limitations

- No verification-attempt API or project-wide HIS-01.D query.
- No ProjectMembership/ApprovalAuthority checks.
- ORM/model guards and foreign keys are not database-level tamper-proofing against privileged direct database modification.
- No HIS-01 oracle execution or independent project-wide export.
- Evidence file bytes are not embedded in the verification snapshot; the captured asset hash identifies the registered file version, while file integrity remains subject to the existing EvidenceAsset verification mechanism.

## Governance

WP-02 remains frozen. HIS-01 and HIS-02 remain NOT PASSED. P5-T01 remains BLOCKED. Acceptance criteria are unchanged and MVP readiness is unestablished.
