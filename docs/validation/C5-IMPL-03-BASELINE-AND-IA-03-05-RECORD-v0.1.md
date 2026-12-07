# C5-IMPL-03 — Implementation Baseline and IA-03-05 Record v0.1

**Work package:** HIS-01.C.5 / C5-IMPL-03  
**Status:** Baseline evidence recorded; implementation gate remains closed  
**Baseline branch:** `main`  
**Baseline commit:** `3a7faf7a8b418d8ac02781a3fb5d14c236fee53c`  
**Recorded:** 7 December 2026

## 1. Baseline identity

The repository main branch was observed at:

`3a7faf7a8b418d8ac02781a3fb5d14c236fee53c`

The commit message is “Correct AD-10 decision record formatting”. The baseline is the main-branch state inspected for AD-15/AD-16 precondition closure.

Repository:
https://github.com/Seek-Techs/aec-workflow-engine

## 2. Migration state

The latest committed migration in `backend/apps/history/migrations/` is:

`0014_c5_impl_02r_membership_role_remediation.py`

Blob SHA:
`e1715fc99643383bde9c65ced7fa253277048c6a`

The migrations directory contains the history sequence through 0014. This records the repository migration head. It does not assert that a persistent production or shared database has been migrated to this state.

The latest main CI run executed `python manage.py migrate --noinput` against the CI PostgreSQL service and completed successfully.

## 3. Verification evidence

Latest observed main CI run:

- Workflow: Django foundation CI
- Run ID: `47781048816`
- Run URL: https://github.com/Seek-Techs/aec-workflow-engine/actions/runs/47781048816
- Head SHA: `3a7faf7a8b418d8ac02781a3fb5d14c236fee53c`
- Event: push to `main`
- Conclusion: success
- Job: `test`
- Job conclusion: success

Successful job steps included:
1. Dependency installation.
2. `python manage.py check`.
3. `python manage.py makemigrations --check --dry-run`.
4. `python manage.py migrate --noinput`.
5. Django startup and database health smoke test.
6. `pytest`.

The retrieved job metadata confirms successful completion of these steps. The exact pytest count was not extracted and is therefore not stated here.

## 4. Implementation starting point

The proposed implementation starting point, if and only if a later final implementation-authorisation decision becomes effective, is the verified main commit above.

No C5-IMPL-03 implementation branch is created by this record. No application code or migration has been changed for C5-IMPL-03.

## 5. IA-03-05 disposition

**Evidence captured:** main commit SHA, repository migration head and successful CI verification on the exact main SHA.

**Remaining control:** this baseline record must be committed to the protected repository and checked against the final main SHA at the time implementation authorisation is reconsidered. If main advances before that decision, the baseline and CI evidence must be refreshed.

## 6. Limitations

- This is a repository and CI baseline, not a persistent deployment database state.
- The latest run's exact pytest count is not stated.
- Branch-protection details are assessed separately under IA-03-04.
- The C5-IMPL-03 implementation branch starting point is specified but the branch has not been created.

## 7. Governance

This record does not authorise branch creation or implementation. HIS-01 and HIS-02 remain NOT PASSED, P5-T01 remains BLOCKED and MVP readiness remains UNESTABLISHED.
