# Milestone 1 EvidenceLink CI verification

**Build:** AEC-WE-M1-0.3.0  
**Scope:** EvidenceLink model, migration, API and automated tests  
**Source baseline:** the head commit of the verification pull request  
**Workflow result:** Pending — do not treat as passed until the pull-request workflow completes.

## Required checks

- PostgreSQL 17 service starts and becomes healthy.
- Django system check passes.
- Migration consistency check passes.
- PostgreSQL migrations apply, including EvidenceLink.
- Django HTTP startup and database health smoke test pass.
- pytest passes, including EvidenceAsset and EvidenceLink tests.

## EvidenceLink behaviour under test

- One registered asset is reused by multiple links to distinct target revisions.
- Link purpose, target identity/revision, creator and creation timestamp are preserved.
- Withdrawal requires an actor, timestamp and reason.
- A withdrawn link remains queryable.
- Withdrawing one link leaves the asset, its stored bytes and other links intact.
- Repeated withdrawal and target mutation/deletion are refused.

## Interpretation

A successful workflow demonstrates only the behaviour exercised by the tests. It does not establish target-record existence or cross-project membership validation, asset replacement/supersession, decision-basis snapshots, historical reconstruction/export, production deployment, or P5-T01 completion. Acceptance criteria remain unchanged.
