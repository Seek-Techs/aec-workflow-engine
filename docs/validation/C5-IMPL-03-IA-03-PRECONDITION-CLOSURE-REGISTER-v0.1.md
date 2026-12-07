# AD-16 — IA-03 Precondition Closure Register v0.1

**Work package:** C5-IMPL-03  
**Assessment authority:** AD-15  
**Closure authority:** AD-16  
**Repository:** `Seek-Techs/aec-workflow-engine`  
**Status:** POST-MERGE BASELINE REFRESHED — IA-03-04 OPEN; implementation gate remains CLOSED  
**Assessment date:** 7 December 2026

## 1. Summary

AD-16 authorises closure of IA-03-01 through IA-03-05 and preparation of supporting evidence only. This register records work completed on a governance/documentation branch and the controls that remain outstanding.

No C5-IMPL-03 implementation branch has been created. No application code, model implementation, migration or implementation test has been added.

## 2. Precondition status

| ID | Required control | Current disposition | Evidence / outstanding action |
|---|---|---|---|
| IA-03-01 | Record AD-14 and the complete approved Definition v0.2 | COMPLETE — repository integration verified | PR #18 merged at `d10b9a1ef7e154a6d646c448aa63dcf7578bd197`. Definition v0.2 is present on `main` at `docs/implementation/C5-IMPL-03-IMPLEMENTATION-DEFINITION-v0.2.md`; AD-14 decision record is also integrated. |
| IA-03-02 | Publish increment-specific Grant Representation vs Authority Evaluation test allocation | COMPLETE — repository integration verified | Test allocation v0.1 is integrated on `main` and maps C5-AT-01–28 and C503-AC01–18 against Definition v0.2 §§14–15. It preserves representation-only tests and defers authority evaluation, delegation and decision integration. |
| IA-03-03 | Align supporting documents and establish controlling baseline | COMPLETE — repository integration verified | Crosswalk v0.1 is integrated on `main`, identifies the controlling Definition v0.2 path and aligns supporting documents to §§3–18. Broader programme specifications remain subordinate for this increment. |
| IA-03-04 | Protect main and enforce required checks, PR integration, no force push and no deletion | NOT SATISFIED | Live branch API reports `protected: true`; however required check contexts/checks are empty. Rulesets endpoint returns an empty list. Administrative protection endpoint returns 403 to the connected integration, so PR-review, force-push and deletion controls cannot be verified. |
| IA-03-05 | Record baseline commit, migration state, verification and starting point | PARTIAL — post-merge refresh prepared; integration pending | Baseline record v0.2 records main SHA `d10b9a1ef7e154a6d646c448aa63dcf7578bd197`, migration head 0014 (`e1715fc99643383bde9c65ced7fa253277048c6a`), and successful post-merge CI run `47812749049` on that exact SHA. It is prepared on `governance/ia03-postmerge-baseline`; integrate and verify before closure. |

## 3. Repository evidence

### 3.1 Main baseline before PR #18 integration (historical record)

- Branch: `main`
- Commit: `3a7faf7a8b418d8ac02781a3fb5d14c236fee53c`
- Latest history migration: `0014_c5_impl_02r_membership_role_remediation.py`
- Migration blob: `e1715fc99643383bde9c65ced7fa253277048c6a`
- CI run: [47781048816](https://github.com/Seek-Techs/aec-workflow-engine/actions/runs/47781048816)
- CI head SHA: `3a7faf7a8b418d8ac02781a3fb5d14c236fee53c`
- CI conclusion: success
- Successful job steps included Django system checks, migration consistency, PostgreSQL migrations, database health smoke test and pytest.
- Exact pytest count was not extracted.

### 3.2 Branch-protection observations (current reassessment)

Live GitHub branch metadata returned:

- `protected: true`
- `protection.enabled: true`
- Required status-check enforcement: `non_admins`
- Required status-check contexts: empty
- Required status-check checks: empty

The repository rulesets endpoint returned an empty list.

The dedicated branch-protection and required-status-checks endpoints returned HTTP 403 (resource not accessible by integration). Therefore this register does not assert that PR review requirements, force-push restrictions or branch-deletion restrictions are configured. Administrator-verifiable evidence is still required for those controls.

**Disposition:** the fact that `main` is marked protected is positive evidence, but an empty required-check list means the required CI check is not demonstrated as mandatory. IA-03-04 remains open.

## 4. Governance closure branch

The documentation-only closure branch is:

`governance/ad16-ia03-closure`

It was created from main commit:

`3a7faf7a8b418d8ac02781a3fb5d14c236fee53c`

This is not the C5-IMPL-03 implementation branch. Its purpose is limited to preparing AD-14/AD-16 records and IA-03 supporting documents.

## 5. Documents prepared on the closure branch

1. `docs/decisions/AD-14-APPROVAL-C5-IMPL-03-DEFINITION-v0.2.md`
2. `docs/decisions/AD-16-IA-03-PRECONDITION-CLOSURE-AUTHORISATION.md`
3. `docs/validation/C5-IMPL-03-INCREMENT-TEST-ALLOCATION-v0.1.md`
4. `docs/implementation/C5-IMPL-03-IA-03-CROSSWALK-AND-DOCUMENT-CONTROL-v0.1.md`
5. `docs/validation/C5-IMPL-03-BASELINE-AND-IA-03-05-RECORD-v0.1.md`

The complete approved Definition v0.2 is now filed verbatim on the governance branch. The increment-specific allocation and crosswalk have been checked against it and updated; all three remain pending integration into `main`. The AD-14 decision record remains a decision summary, not a substitute for the complete definition.

## 6. Outstanding actions

1. Integrate the refreshed post-merge baseline record through the documentation-only baseline-refresh PR.
2. Obtain administrator-verifiable evidence for required CI check `test`, PR integration/review enforcement, disabled force pushes and disabled branch deletion on `main`.
3. Verify the refreshed baseline record on `main`; if main advances, refresh its commit and CI evidence again.
4. Reassess all five preconditions and return to the Project Owner for a final implementation-authorisation effectiveness decision.

## 7. Prohibitions pending final decision

Until a final implementation-authorisation decision is made:
- do not create a C5-IMPL-03 implementation branch;
- do not add application code or models;
- do not create C5-MIG-04;
- do not implement tests for the increment;
- do not claim technical or Project Owner implementation acceptance;
- do not merge C5-IMPL-03 application work.

## 8. Programme governance

- C5-IMPL-01 and C5-IMPL-01.R: closed, accepted and integrated.
- C5-IMPL-02 and C5-IMPL-02.R: closed, accepted and integrated.
- C5-IMPL-03 Definition v0.2: approved under AD-14.
- C5-IMPL-03 implementation authorisation: conditional; final decision pending.
- HIS-01: NOT PASSED.
- HIS-02: NOT PASSED.
- P5-T01: BLOCKED.
- MVP readiness: UNESTABLISHED.
- WP-02 remains frozen for the current validation scope.
