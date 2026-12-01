# HIS-01.C.3 — CI Verification Record

**Work package:** HIS-01.C.3 — Contractor Submission, Review Comment and Response History  
**Pull request:** [#9](https://github.com/Seek-Techs/aec-workflow-engine/pull/9)  
**Tested PR head:** `4e4dfc7d8ee837eb0a5cc8de0d7c1f7a1a0a59ee`  
**Workflow:** [GitHub Actions run 46728932459](https://github.com/Seek-Techs/aec-workflow-engine/actions/runs/46728932459)  
**Status:** completed successfully  
**Verification date:** 1 December 2026

## Results

- Django system check: passed.
- Migration consistency check: passed; no changes detected.
- PostgreSQL migrations: passed, including:
  - `history.0003_submission_review_response_history`;
  - `history.0004_submission_version_events`.
- Django startup/database health smoke test: passed.
- Pytest: **85 passed in 10.26 seconds**.
- Container shutdown and job completion: passed.

The workflow tested PR head `9893d7100416a430f99e8e1272f7f034d3c85300`, including the explicit SubmissionVersionEvent model/migration and registered same-project EvidenceAsset reference validation. The squash merge commit, if later created, will be a separate commit and is not covered by this PR-head run.

## Earlier verification and technical correction

The initial C.3 PR head `57db6b22c64066495ec5c5457023aff0ca8a2a08` passed run [46727974688](https://github.com/Seek-Techs/aec-workflow-engine/actions/runs/46727974688), with 82 tests.

Technical review then identified the need to distinguish:
1. contractor's asserted submission occurrence time (`SubmissionVersion.occurred_at`);
2. project receipt occurrence time (`SubmissionVersionEvent.occurred_at`, event type `received_by_project`);
3. server record time (`recorded_at`) for each domain record.

The implementation was extended with immutable SubmissionVersionEvent lifecycle records, a separate migration and regression tests. The final run 46728307924 verifies the corrected latest PR head and all four migrations.

## Verification boundary

CI establishes that the current automated test suite and repository checks pass for the tested PR head. It does not establish:
- full ten-question oracle execution;
- project-wide As Known Then / As Now Understood reconstruction;
- a dedicated VerificationAttempt model;
- ProjectMembership or ApprovalAuthority history;
- independent project-history export or offline verification;
- database-level tamper resistance;
- HIS-01 or HIS-02 acceptance, or MVP readiness.

PR #9 remains open pending technical review and explicit owner acceptance.
