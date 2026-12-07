# AD-16 — IA-03 Precondition Closure Authorisation

**Decision ID:** AD-16  
**Title:** IA-03 Precondition Closure Authorisation  
**Status:** Approved  
**Decision date:** 7 December 2026  
**Repository:** `Seek-Techs/aec-workflow-engine`

## Assessment position

The Project Owner accepted the IA-03 precondition assessment and the conclusion:

**CONDITIONALLY READY FOR IMPLEMENTATION AUTHORISATION**

The issues identified are governance and implementation-control matters rather than defects in the approved C5-IMPL-03 architecture. The C5-IMPL-03 implementation gate remains closed pending completion and verification of IA-03-01 through IA-03-05.

## Accepted preconditions

- **IA-03-01:** Record AD-14 and the complete approved C5-IMPL-03 Definition v0.2 in repository-controlled records.
- **IA-03-02:** Publish an increment-specific test allocation distinguishing Grant Representation from Authority Evaluation and aligning C5-IMPL-03 tests with Definition v0.2.
- **IA-03-03:** Align supporting implementation documents and establish Definition v0.2 as the controlling increment-specific baseline.
- **IA-03-04:** Protect `main`, enforce required successful CI checks and pull-request integration, and disable force pushes and branch deletion.
- **IA-03-05:** Record the baseline commit SHA, migration state, verification evidence and implementation-branch starting point.

## Authorised activity

Only closure of IA-03-01 through IA-03-05 and preparation of supporting evidence are authorised.

## Explicit restrictions

AD-16 does not authorise:
- C5-IMPL-03 implementation branch creation;
- application coding or model implementation;
- database migration implementation;
- implementation-test development;
- technical acceptance;
- merge authorisation for C5-IMPL-03.

These activities remain blocked until all IA-03 conditions are demonstrated complete and a final implementation-authorisation decision is made.

## Repository control requirement

IA-03-04 is mandatory. The implementation gate cannot be satisfied until the required protection settings are independently verified, including required CI checks, pull-request integration, disabled force pushes and disabled branch deletion.

## Acceptance and governance boundary

AD-16 does not grant technical acceptance, Project Owner implementation acceptance, C5-IMPL-03 merge authorisation, HIS-01 acceptance or HIS-02 acceptance. It does not unblock P5-T01 or establish MVP readiness.

## Governance status

- HIS-01: NOT PASSED.
- HIS-02: NOT PASSED.
- P5-T01: BLOCKED.
- MVP readiness: UNESTABLISHED.

## Current milestone

Close and verify IA-03-01 through IA-03-05 with repository evidence, then return for a final implementation-authorisation decision.
