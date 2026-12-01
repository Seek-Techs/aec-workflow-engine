# Milestone 1 EvidenceAsset supersession CI verification

**Build:** AEC-WE-M1-0.4.0  
**Source commit tested:** 6f8c955891c7d7b5bffaeecfad8741ec63858512  
**Pull request:** [#2](https://github.com/Seek-Techs/aec-workflow-engine/pull/2)  
**GitHub Actions run:** [46640950371](https://github.com/Seek-Techs/aec-workflow-engine/actions/runs/46640950371)  
**Result:** Success

## Executed checks

1. PostgreSQL 17 service started successfully.
2. Python 3.12 environment and dependencies installed.
3. Django system check passed with no issues.
4. Migration consistency check passed (`No changes detected`).
5. PostgreSQL migrations applied, including evidence.0003_evidencesupersession.
6. Django HTTP server started successfully.
7. `/health/` returned `{"status": "ok", "database": "connected"}`.
8. pytest collected 27 tests and completed with **27 passed in 5.41 seconds**.

## Test distribution

- Existing EvidenceAsset and health tests: 12.
- EvidenceLink tests: 7.
- EvidenceAsset supersession tests: 8.
- Total: **27 passed, 0 failed**.

## Supersession behaviours exercised

- Replacement creates a distinct EvidenceAsset and preserves original file bytes and SHA-256.
- Actor, reason, occurred-at and recorded-at are retained.
- Original and replacement metadata distinguish superseded and registered states.
- A linear A → B → C replacement chain remains retrievable.
- An already-superseded original cannot be replaced again.
- Missing reason and missing/empty replacement file are refused.
- Supersession events cannot be edited or deleted through application model methods.
- Cross-project supersession is refused.
- As-known-then and as-now-understood queries return different states for a back-entered event.
- Invalid history query parameters are refused.

## Interpretation and limits

This is CI evidence for the tested EvidenceAsset replacement and scoped supersession-history behaviours. It does not complete project-wide historical reconstruction, decision-basis snapshots, evidence export, formal approval authority, ProjectMembership or P5-T01.

EVD-03 and all other acceptance statuses remain unchanged. P5-T01 remains BLOCKED.
