# Milestone 1 EvidenceLink CI verification

**Build:** AEC-WE-M1-0.3.0  
**Source commit tested:** 0c5aa59eb4ea555c4852ddfa5794b0e930ff20d7  
**Verification PR head:** 907219e75ae114b3a3392dd8a3bdca9ce5e85745  
**GitHub Actions run:** [46620097185](https://github.com/Seek-Techs/aec-workflow-engine/actions/runs/46620097185)  
**Result:** Success  
**Execution date:** 1 December 2026

## Executed checks

1. PostgreSQL 17 service initialised successfully.
2. Python 3.12 environment and dependencies installed.
3. Django system check passed.
4. Migration consistency check passed.
5. PostgreSQL migrations applied, including EvidenceLink.
6. Django HTTP server started successfully.
7. `/health/` returned `{"status": "ok", "database": "connected"}`.
8. pytest collected 19 tests and completed with **19 passed in 3.83 seconds**.

## Test distribution

- Existing EvidenceAsset and health tests: 12.
- EvidenceLink tests: 7.
- Total: 19 passed, 0 failed.

## EvidenceLink behaviours exercised

- One registered asset is reused by multiple links to distinct target revisions.
- Purpose, exact target identifiers, creator and creation timestamp are preserved.
- Withdrawal requires a reason and records the withdrawing actor and timestamp.
- Withdrawn links remain queryable.
- Withdrawing one link leaves the asset, stored bytes and other links intact.
- Repeated withdrawal is refused without rewriting the original withdrawal event.
- Target mutation and application-level deletion are refused.
- Invalid purpose and missing target identifiers are rejected.

## Interpretation and limits

This is executed implementation evidence for the behaviours covered by the tests. It does not establish target-record existence or cross-project membership validation, asset replacement/supersession, decision-basis snapshots, historical reconstruction/export, production deployment, or P5-T01 completion.

The CI result is not an acceptance decision for EVD-01, EVD-02 or EVD-03. Acceptance criteria remain unchanged. P5-T01 remains BLOCKED.
