# C5-IMPL-03 — Implementation Baseline and IA-03-05 Record v0.2

**Work package:** HIS-01.C.5 / C5-IMPL-03  
**Status:** Post-documentation-integration baseline refreshed; implementation gate remains closed  
**Baseline branch:** `main`  
**Baseline commit:** `3104773b3fecbb3a24bda2d8c04e2109250de0c9`  
**Recorded:** 8 December 2026

## 1. Baseline identity

Following integration of documentation-only PR #19, the repository `main` branch was verified at:

`3104773b3fecbb3a24bda2d8c04e2109250de0c9`

Commit message: “Refresh C5-IMPL-03 IA-03 baseline evidence”.

Repository: https://github.com/Seek-Techs/aec-workflow-engine

The complete approved C5-IMPL-03 Definition v0.2 and its governance supporting documents are present on this main commit. The proposed implementation starting point is this commit, subject to a later effective implementation-authorisation decision and any subsequent baseline refresh required if main advances.

## 2. Migration state

The latest committed migration in `backend/apps/history/migrations/` is:

`0014_c5_impl_02r_membership_role_remediation.py`

Blob SHA: `e1715fc99643383bde9c65ced7fa253277048c6a`

The migration sequence remains through 0014. No C5-MIG-04 migration has been created or executed.

This records the repository migration head. It does not assert that a persistent production or shared database has been migrated to this state.

## 3. Post-merge CI verification

Latest post-merge main CI run:

- Workflow: Django foundation CI
- Run ID: `47813414265`
- Run URL: https://github.com/Seek-Techs/aec-workflow-engine/actions/runs/47813414265
- Head SHA: `3104773b3fecbb3a24bda2d8c04e2109250de0c9`
- Event: push to `main`
- Conclusion: success
- Job: `test`
- Job conclusion: success

The retrieved GitHub job metadata confirms successful completion of:
1. Dependency installation.
2. `python manage.py check`.
3. `python manage.py makemigrations --check --dry-run`.
4. `python manage.py migrate --noinput` against the CI PostgreSQL service.
5. Django startup and database health smoke test.
6. `pytest`.

The exact pytest count was not extracted and is therefore not stated.

The post-merge run above is the authoritative CI evidence for the integrated main commit. The `test` job completed successfully, including Django checks, migration consistency, PostgreSQL migrations, database health smoke test and pytest.

## 4. Implementation starting point

If and only if a later final implementation-authorisation decision becomes effective, the proposed C5-IMPL-03 implementation starting point is:

`3104773b3fecbb3a24bda2d8c04e2109250de0c9`

No C5-IMPL-03 implementation branch has been created. No application code, model implementation, implementation test or C5-MIG-04 migration has been added.

## 5. IA-03-05 disposition

**Refreshed evidence captured:**
- exact post-PR #18 main commit SHA;
- current repository migration head and migration blob SHA;
- successful post-merge CI run on the exact main SHA;
- explicit proposed implementation starting point.

This record is prepared on the documentation-only final-baseline-refresh branch. The intended implementation starting point is the exact tested code baseline above; this documentation-only refresh does not alter application code. IA-03-05 remains PARTIAL until this record is integrated into `main` and verified there.

If `main` advances before final implementation authorisation becomes effective, refresh the baseline and CI evidence again.

## 6. IA-03 status at this baseline refresh

- IA-03-01: complete repository integration verified for the definition and AD-14 record.
- IA-03-02: complete repository integration verified for the test allocation.
- IA-03-03: complete repository integration verified for the supporting-document crosswalk.
- IA-03-04: ADMINISTRATOR-CONFIRMED — the Project Owner reports that the `main` rule has PR-before-merge and one approval enabled, required status checks enabled with `test` selected, and Allow force pushes and Allow deletions unchecked; settings were saved. The connected GitHub integration cannot independently retrieve the detailed protection endpoint (HTTP 403), so this is recorded as administrator attestation rather than API-verified configuration.
- IA-03-05: PARTIAL pending integration and verification of this refreshed baseline record on `main` and final owner assessment.

## 7. Limitations

- This is a repository and CI baseline, not a persistent deployment database state.
- The exact pytest count was not extracted.
- Branch-protection details are assessed separately under IA-03-04.
- The implementation branch has not been created.
- No C5-IMPL-03 coding, model implementation, test implementation or migration development is authorised.

## 8. Governance

This record does not authorise implementation. HIS-01 and HIS-02 remain NOT PASSED, P5-T01 remains BLOCKED and MVP readiness remains UNESTABLISHED.
