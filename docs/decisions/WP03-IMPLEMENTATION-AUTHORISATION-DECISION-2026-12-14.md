# WP03 Implementation Authorisation Decision — Project Owner Consideration

**Decision date:** 14 December 2026  
**Repository:** `Seek-Techs/aec-workflow-engine`  
**Related readiness assessment:** WP03 Readiness Assessment v0.5  
**Readiness baseline:** `main` at `e307f2bc123cbbce253ec36e687dde5efdf39b33`  
**Decision status:** AUTHORISED BY THE PROJECT OWNER — 14 DECEMBER 2026

## 1. Purpose

This is a decision item separate from the WP03 Readiness Assessment v0.5.

The v0.5 assessment determines that WP03 is **READY FOR IMPLEMENTATION AUTHORISATION**. It does not authorise implementation. Definition v0.2 §22.4 and the Project Owner's 14 December 2026 decision require a separate, explicit implementation-authorisation decision.

## 2. Readiness basis

The readiness assessment records:

- PR #26 harmonisation merged and accepted at documentation level.
- OQ-WP03-11 CLOSED by explicit Project Owner acceptance.
- BR-02 CLOSED as a source-governance disposition; source limitations remain unrecovered.
- PIG-WP03-01 PASS — ACCEPTED.
- Definition v0.2 accepted by the Project Owner for governance purposes.
- C5-MIG-04 inventory clarification merged through PR #29.
- PR #29 reviewed by Gatty1, merged into `main`, and post-merge verified.
- Required post-merge foundation CI run #398 completed SUCCESS.
- WP03-HARM-01–12 and TECH-01 T31-A–T31-G remain PLANNED, NOT EXECUTED.

The readiness outcome permits this separate decision to be considered. It does not predetermine the Project Owner's decision.

## 3. Recommendation

**RECOMMENDATION: AUTHORISE WP03 IMPLEMENTATION, subject to the exact boundaries and controls below.**

The recommended authorisation is limited to implementation of C5-IMPL-03 as defined by the Project Owner-accepted Definition v0.2 and the C5-MIG-04 migration boundary.

The recommendation is not itself an authorisation.

## 4. Proposed authorisation scope

If the Project Owner approves, the authorised work may include only:

1. WP03 implementation branch creation.
2. Application models and domain records within C5-IMPL-03 Definition v0.2.
3. C5-MIG-04 migration implementation.
4. Application and database integrity controls required by the accepted definition.
5. Source provenance, immutable source assertions, unresolved assertion handling and source mapping within the accepted semantics.
6. Per-grant historical reconstruction and reconstruction-quality states within the defined boundary.
7. Focused application, migration, PostgreSQL and regression tests.
8. Execution and evidence recording for WP03-HARM-01–12 and TECH-01 T31-A–T31-G.
9. Technical review, CI verification and preparation for a separate implementation-acceptance decision.

The three entities expressly required in the C5-MIG-04 inventory are:

- `UnresolvedScopeAssertion`;
- `UnresolvedScopeAssertionResolution`; and
- `ApprovalAuthorityScopeSourceMapping`.

Their integrity, traceability, provenance, cardinality, uniqueness and history requirements must be preserved.

## 5. Mandatory exclusions

The proposed authorisation does not include:

- delegation or sub-delegation;
- delegation child-grant validation;
- authority-verification service;
- AuthorityExercise;
- decision integration or ReviewDecision modification;
- decision-basis snapshot integration;
- project-wide historical reconstruction;
- HIS-01.D implementation;
- export verification;
- multi-party, sequential, concurrent or joint-signature approval;
- C5-MIG-05 or C5-MIG-06; or
- any unrelated wider MVP v3 Phase 4 work.

No scope expansion may be inferred from this recommendation. A change to the accepted boundary requires a separate controlled decision.

## 6. Mandatory implementation controls

If authorised, the implementation must:

1. Preserve the accepted WP03/DEC-01/TECH-01 semantics and exact immutable schema identity rules.
2. Preserve the four WP02 JSON fields as immutable source assertions; do not backfill, overwrite, delete or silently reinterpret them.
3. Keep unresolved source assertions distinct from operative typed scope; preserve the original assertion when a later resolution is recorded.
4. Enforce the approved mapping-edge uniqueness key and exact project/grant-revision integrity without prohibiting source-supported one-to-many or many-to-one mapping.
5. Apply RFC 6901 pointer validation and resolve pointers against the exact immutable source revision.
6. Preserve material discrepancies and prevent positive scope interpretation where a material unresolved assertion or discrepancy blocks it.
7. Retain application-level and PostgreSQL whole-row immutability safeguards and execute the required direct-PostgreSQL verification.
8. Preserve source limitations as UNRECOVERED; do not reconstruct missing WP03 source requirements or tests.
9. Record each test's exact oracle, fixture status, setup, expected and actual result, tested commit, CI run, database environment and reviewer disposition.
10. Keep implementation review, technical acceptance, Project Owner implementation acceptance and merge authorisation as separate gates.

The implementation must not claim privileged-database-operator tamper resistance, composite fingerprinting, external signing or runtime comparison-semantics-version support unless separately specified, implemented and verified.

## 7. Separate acceptance and merge gates

Implementation authorisation, if granted, permits the defined implementation work to begin. It does not automatically:

- pass any acceptance criterion;
- pass HIS-01 or HIS-02;
- unblock P5-T01;
- establish MVP readiness;
- accept the implementation technically;
- approve a pull request; or
- authorise a merge.

The definition's technical review, PostgreSQL-backed CI verification, Project Owner implementation acceptance and separate merge authorisation remain mandatory.

## 8. Project Owner decision

<escape>**Decision: AUTHORISED.**</escape>

The Project Owner issued the following explicit decision on 14 December 2026:

> WP03 IMPLEMENTATION AUTHORISATION DECISION
>
> Decision: AUTHORISED
>
> Scope: C503-WP03 within the approved C5-IMPL-03 Definition v0.2 and C5-MIG-04 boundaries.
>
> Conditions:
> - Maintain all approved exclusions.
> - Implement the migration inventory including:
>   - `UnresolvedScopeAssertion`
>   - `UnresolvedScopeAssertionResolution`
>   - `ApprovalAuthorityScopeSourceMapping`
> - Preserve integrity, traceability and history requirements.
> - Execute WP03-HARM-01–12.
> - Execute TECH-01 T31-A–T31-G.
> - Complete technical review and acceptance gates before final acceptance.
>
> This decision authorises implementation activity only.
> It does not constitute technical acceptance or production acceptance.

### 8.1 Authorisation effect and limits

WP03 implementation is **AUTHORISED** within the scope and conditions stated above and the detailed controls and exclusions in this decision document.

This authorisation permits implementation activity to commence. It does not:
- constitute technical acceptance or production acceptance;
- pass any implementation acceptance criterion;
- establish that WP03-HARM-01–12 or TECH-01 T31-A–T31-G have been executed or passed;
- authorise work outside C5-IMPL-03 Definition v0.2 and C5-MIG-04;
- remove or relax any approved exclusion;
- establish HIS-01, HIS-02, P5-T01 or wider MVP v3 readiness; or
- waive technical review, CI verification, implementation acceptance or any required merge gate.

The three named migration entities and their associated integrity, traceability, provenance and history requirements are mandatory implementation inventory.

**Controlled status:** WP03 IMPLEMENTATION — **AUTHORISED**.  
**Technical acceptance:** NOT YET ESTABLISHED.  
**Production acceptance:** NOT ESTABLISHED.  
**WP03-HARM-01–12:** REQUIRED — EXECUTION NOT YET EVIDENCED.  
**TECH-01 T31-A–T31-G:** REQUIRED — EXECUTION NOT YET EVIDENCED.
