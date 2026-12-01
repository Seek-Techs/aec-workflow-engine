# HIS-01.C.4 — VerificationAttempt History Implementation

**Status:** Candidate implementation; CI and owner acceptance pending

## Implemented candidate scope

- Immutable `VerificationAttempt` historical event model.
- Stable attempt event identity, project scope and corrective-action relationship.
- Optional exact CorrectiveActionRevision relationship with same-action and same-project validation.
- Unique sequential attempt number per corrective action.
- Distinct outcomes: verified, not verified, partially verified, inconclusive and cancelled.
- Verifier attribution snapshot and occurred-at/recorded-at/time-quality fields inherited from HistoricalEventMixin.
- Findings, reason and frozen evidence-basis references/dispositions.
- Application-level refusal of update and delete through the model save/delete methods.
- Regression tests for failed-then-successful attempts, immutability, relationship validation, duplicate attempt number, mandatory reasons/findings, unknown event time and evidence-basis structure.

## Important behaviour

The model does not update corrective-action status or create a closure decision. A later successful attempt is an additional record; earlier unsuccessful attempts remain queryable.

## Limitations

- Evidence-basis identifiers are frozen JSON references and are not yet enforced as foreign keys to EvidenceLink/EvidenceAsset.
- No verification-attempt API or project-wide historical query is included.
- No ProjectMembership/ApprovalAuthority checks.
- ORM/model guards are not database-level tamper-proofing.
- No HIS-01 oracle execution or independent project-wide export.

## Governance

WP-02 remains frozen. HIS-01 and HIS-02 remain NOT PASSED. P5-T01 remains BLOCKED. Acceptance criteria are unchanged and MVP readiness is unestablished.
