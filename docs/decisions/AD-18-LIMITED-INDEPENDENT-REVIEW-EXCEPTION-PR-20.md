# AD-18 — Limited Independent-Review Exception for PR #20

**Project:** AEC Workflow Intelligence Engine  
**Repository:** `Seek-Techs/aec-workflow-engine`  
**Pull request:** [#20 — Finalize C5-IMPL-03 IA-03 baseline and closure evidence](https://github.com/Seek-Techs/aec-workflow-engine/pull/20)  
**Decision:** ACCEPTED BY PROJECT OWNER  
**Decision date:** 8 December 2026  
**Decision status:** ACCEPTED — APPLICATION SUBJECT TO THE CONDITIONS BELOW  
**Related decisions:** AD-14, AD-15, AD-16 and AD-17

## 1. Decision

The Project Owner accepts a one-time, narrowly scoped waiver of the independent collaborator approval requirement for PR #20, solely to permit integration of the documentation-only IA-03 governance closure package.

The reason recorded by the Project Owner is that no second authorised collaborator is currently available. The exception is granted only to complete IA-03 closure activities without permanently weakening repository governance.

This waiver is **not an independent review**, must not be represented as an independent approval, and does not constitute technical acceptance or implementation authorisation.

## 2. Exact scope

The exception:
- applies only to PR #20;
- applies only to the IA-03 governance closure package;
- applies only to the final PR head resulting from the specifically authorised correction of section 3.2 of `docs/validation/C5-IMPL-03-IA-03-PRECONDITION-CLOSURE-REGISTER-v0.1.md` and the recording of this AD-18 decision;
- does not extend to unrelated or substantive changes; and
- expires upon integration or closure of PR #20.

The exact final PR head SHA must be recorded in the PR conversation as part of the exception-application record immediately before integration. If the PR head contains any other substantive change, this decision does not authorise bypass for that head and fresh Project Owner authorisation is required.

## 3. Conditions precedent to application

The exception may be applied only after all of the following are evidenced:

1. The section 3.2 inconsistency is corrected. The initial metadata observation must be distinguished from the subsequent Project Owner administrator attestation.
2. The corrected file is present on the final PR head.
3. Required CI checks, including the `test` job, have completed successfully on that exact final PR head.
4. The documented technical-review record and identified correction are preserved.
5. The accepted AD-18 decision and its application are recorded.
6. The integration mechanism is limited to this PR and the one-time exception.
7. Normal branch-protection controls are retained or restored immediately following integration, with evidence of the resulting configuration or administrator attestation.

If any condition is not met, the exception must not be applied and PR #20 must not be merged under AD-18.

## 4. Branch protection

This decision does not authorise permanent weakening of branch protection.

The Project Owner previously attested that `main` is configured to require pull requests, one approval and the GitHub Actions `test` check, with force pushes and branch deletion disabled. The connected GitHub integration could not independently retrieve the detailed protection configuration (HTTP 403). Accordingly, the configuration remains recorded as administrator-attested, not independently API-verified.

Any temporary administrative adjustment required for this one-time integration must be recorded and restored immediately afterwards. The exception must not create a continuing bypass or entitlement for future pull requests.

## 5. Explicit exclusions

This decision does not authorise:
- C5-IMPL-03 implementation;
- creation of a C5-IMPL-03 implementation branch;
- application model development;
- migration development;
- C5-MIG-04 creation or execution;
- technical acceptance of C5-IMPL-03;
- implementation acceptance;
- merge authorisation for future implementation increments;
- waiver of future independent-review or approval requirements; or
- any change to the frozen WP-02 conceptual baseline.

All existing IA-03 controls and AD-15 implementation-authorisation controls remain in force.

## 6. Implementation-authorisation status

C5-IMPL-03 Implementation Authorisation remains **NOT EFFECTIVE** pending completion of the final implementation-authorisation effectiveness assessment and explicit Project Owner acceptance.

Integration of PR #20 under this exception does not automatically close any IA-03 control or make implementation authorisation effective.

HIS-01 remains NOT PASSED. HIS-02 remains NOT PASSED. P5-T01 remains BLOCKED. MVP readiness remains UNESTABLISHED.

## 7. Application record

The following fields must be completed in the PR conversation or a linked execution record immediately before integration:

- Final PR head SHA: to be recorded after the authorised documentation correction and AD-18 filing.
- Final required CI run and `test` job: to be recorded after verification on that exact SHA.
- Exception application mechanism: to be recorded.
- Integrating actor and timestamp: to be recorded.
- Resulting merge commit SHA: to be recorded after integration.
- Branch-protection restoration/retention evidence: to be recorded after integration.

**Decision authority:** Project Owner  
**Decision:** ACCEPTED  
**Reason:** No second authorised collaborator is currently available; the waiver is limited to a documentation-only governance package and completion of IA-03 closure activities.

---

**Governance statement:** AD-18 is a one-time exception to the independent collaborator approval requirement for PR #20 only. It is not independent review, technical acceptance, implementation acceptance or implementation authorisation.
