# HIS-01.C.3 — Contractor Submission, Review Comment and Response History

**Work package:** HIS-01.C.3  
**Pull request:** [#9](https://github.com/Seek-Techs/aec-workflow-engine/pull/9)  
**Branch:** `implementation/his-01-c3-submission-review-response-history`  
**Status:** Final PR-head CI passed; pending technical review and owner acceptance  
**Baseline:** AEC-MVIS-001 v0.1; WP-02 frozen

## 1. Implemented records

- `ContractorSubmission`: stable project-scoped identity for a continuing submission subject.
- `SubmissionVersion`: immutable formal submission/resubmission version, with contractor attribution, asserted submission occurrence time, record time, content metadata/file reference and predecessor linkage.
- `SubmissionVersionEvent`: immutable project-side lifecycle event, including receipt by project, return for revision, acceptance for review and withdrawal. Receipt occurrence time and record time are separate from contractor submission time.
- `ReviewComment`: stable identity pinned to the exact SubmissionVersion reviewed.
- `ReviewCommentRevision`: immutable comment wording and subject/location reference, with correction lineage.
- `ReviewCommentStatusEvent`: append-only disposition history. Receipt of a contractor response does not automatically close or accept a comment.
- `ContractorResponse`: immutable response occurrence. Multiple responses are distinct records; correction/supersession links preserve earlier responses.

## 2. Integrity and historical controls

- All domain relationships are project-scoped and validated at model level.
- Submission versions can supersede only versions of the same submission.
- A version must preserve non-empty content metadata or reference a registered EvidenceAsset; file references are checked for existence and same-project scope.
- Review comments are pinned to the exact submitted version.
- Comment revisions can supersede only revisions of the same comment.
- Responses can relate only to the same project and the submission identity examined by the comment.
- Response correction/supersession is limited to the same comment and requires a reason.
- Immutable revisions/events preserve actor snapshots, `occurred_at`, server `recorded_at`, time quality and source reference.
- Unknown occurrence times remain explicitly unknown.
- Application-level append-only protections are not database-level tamper resistance.

## 3. Verification history

Initial PR head `57db6b22c64066495ec5c5457023aff0ca8a2a08` passed GitHub Actions run [46727974688](https://github.com/Seek-Techs/aec-workflow-engine/actions/runs/46727974688):
- Django system check passed.
- Migration consistency check passed.
- PostgreSQL migrations passed, including C.3 migration `0003_submission_review_response_history`.
- Django/database health smoke test passed.
- 82 tests passed in 10.05 seconds.

A further technical review identified that contractor submission time, project receipt time and system record time must be represented separately. C.3 was extended with `SubmissionVersionEvent`, explicit receipt/return/review-acceptance/withdrawal events, a separate migration, and regression tests for all three timestamps. The corrected PR head `074fae5649184f08c631159a3e3748d36148a5d8` passed GitHub Actions run [46728307924](https://github.com/Seek-Techs/aec-workflow-engine/actions/runs/46728307924): Django check, migration consistency, PostgreSQL migrations (including migration 0004), application/database health and 84/84 tests in 13.18 seconds. A further integrity review added validation that any submission file UUID resolves to a registered same-project EvidenceAsset, with regression tests. That latest change requires another PR-head CI run; the 84-test result does not cover it. Full prior evidence is recorded in `docs/validation/HIS-01-C3-CI-VERIFICATION.md`.

## 4. Scope exclusions

Not implemented by C.3:
- dedicated `VerificationAttempt` records;
- `ProjectMembership` and `ApprovalAuthority` validity/delegation history;
- project-wide HIS-01.D query and dual-view reconstruction;
- ten-question oracle execution;
- HIS-01.E independent project-history export and offline verifier;
- production authorisation, contractor identity federation, workflow automation or database-level tamper resistance.

A contractor response is not a verification attempt, approval, or closure decision.

## 5. Governance

- WP-02 remains frozen.
- HIS-01 and HIS-02 remain NOT PASSED.
- P5-T01 remains BLOCKED.
- Acceptance criteria unchanged.
- MVP readiness unestablished.

Do not merge until the updated PR head has passed CI, technical review is complete and the owner explicitly accepts the increment.
