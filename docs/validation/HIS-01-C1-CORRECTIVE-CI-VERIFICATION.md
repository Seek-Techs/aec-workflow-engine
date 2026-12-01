# HIS-01.C.1 — Corrective CI verification

**Repository:** `Seek-Techs/aec-workflow-engine`  
**Pull request:** [#7 — Implement HIS-01.C.1 historical primitives and document/requirement records](https://github.com/Seek-Techs/aec-workflow-engine/pull/7)  
**Branch:** `implementation/his-01-c-history-primitives`  
**Tested head commit:** `b84f06d8458db3a8d8514db926765a29a12fc2d8`  
**GitHub Actions run:** [46719280671](https://github.com/Seek-Techs/aec-workflow-engine/actions/runs/46719280671)  
**Result:** SUCCESS  
**Date:** 1 December 2026

## 1. Corrective changes covered

The tested increment includes:

1. EvidenceLinkWithdrawal now inherits the shared HistoricalEventMixin.
2. Withdrawal events preserve the acting individual, actor kind, actor display-name snapshot, optional organisation UUID, source reference, occurred-at and server-assigned recorded-at.
3. Withdrawal events carry explicit project scope and model validation checks it against the project of the linked evidence asset.
4. Legacy `withdrawn_by` accessors remain available for compatibility with existing API/test expectations.
5. Historical revision predecessor references must resolve to an existing revision in the same concrete domain table and project. Dangling, self-referential and cross-project references are rejected by model validation.
6. The duplicate `DocumentVersion.issued_at` field has been removed. The issue lifecycle event's `occurred_at` is the authoritative issue-time record. Project receipt remains a separate event.
7. Regression tests cover predecessor integrity, withdrawal actor snapshots, withdrawal project scope and issue-time semantics.

## 2. CI verification

All workflow steps completed successfully:

- Dependency installation.
- Django system check.
- Migration consistency check: `makemigrations --check --dry-run` — no changes detected.
- PostgreSQL migrations, including `history.0001_initial` and `evidence.0004_evidencelinkwithdrawal`.
- Django startup and database-health smoke test.
- Pytest: **60 passed in 10.19 seconds**.
- Container shutdown and job completion.

The workflow job concluded SUCCESS.

## 3. Migration impact

The corrective increment changes only migrations introduced by this unmerged PR:

- `history.0001_initial` no longer creates the redundant `DocumentVersion.issued_at` column.
- `evidence.0004_evidencelinkwithdrawal` creates the withdrawal event using the shared historical event fields and identity.
- Both migrations apply successfully to the CI PostgreSQL test database.
- No migration backfills legacy EvidenceLink withdrawal events or invents historical record timestamps.
- No destructive data migration is included.

Because PR #7 has not been merged, these migration definitions remain part of the candidate branch and are not an applied production schema change.

## 4. Verification limits

CI proves that the current automated checks and tests pass for the tested source commit. It does not establish database-level tamper-proofing or production readiness.

The predecessor and cross-project consistency checks are application/model validation. Direct SQL or bulk operations that bypass model validation remain outside this increment's protection. The optional organisation attribution field is preserved, but project membership and organisation relationships are not yet implemented; where no reliable organisation context is supplied, it remains unknown rather than inferred.

The full project-wide reconstruction service, ten-question oracle execution, historical export and independent professional review remain outstanding.

## 5. Governance

- WP-02 remains frozen.
- HIS-01 remains NOT PASSED.
- HIS-02 remains NOT PASSED.
- P5-T01 remains BLOCKED.
- Acceptance criteria remain unchanged.
- MVP readiness remains unestablished.

**Disposition:** CI verification passed. Return PR #7 for technical review; do not merge automatically.


## 6. Final rerun on the latest PR head

After the verification record and implementation status documents were updated, CI was rerun against the latest PR head:

- **Latest PR head:** `f2bce435893586779e75c07080d7fa72b4b3a830`
- **GitHub Actions run:** [46719663032](https://github.com/Seek-Techs/aec-workflow-engine/actions/runs/46719663032)
- **Workflow result:** SUCCESS
- **Pytest:** **60 passed in 12.84 seconds**
- Django system check: passed.
- Migration consistency: passed; no changes detected.
- PostgreSQL migrations: passed, including `history.0001_initial` and `evidence.0004_evidencelinkwithdrawal`.
- Django startup/database health smoke test: passed.
- Container shutdown and job completion: passed.

This rerun verifies the complete current PR head, including the corrective implementation and its documentation updates. The source-code corrections themselves are contained in the earlier tested source commit `b84f06d8458db3a8d8514db926765a29a12fc2d8`; the later head adds documentation/PR review material.
