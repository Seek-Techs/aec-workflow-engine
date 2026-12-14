# PIG-WP03-01 / WP03 — BR-01 to BR-06 Closure Package

**Prepared:** 11 December 2026  
**Repository baseline:** 00d97d2ffdb205ecf5d633c6acf1b2b24c2099ee  
**Purpose:** Documentation and governance remediation only.  
**Implementation status:** WP03 NOT AUTHORISED.

## 1. Scope and authority

This package implements the Project Owner's instruction to address BR-01 through BR-06 in the specified priority order. It contains documentation, decision-record, resolution-register and planned acceptance/test-traceability changes only. It contains no application code, model changes, migrations, implementation-test code or implementation authorisation.

PIG-WP03-01 remains PASS — accepted by the Project Owner. Gatty1's R-03 observation is carried forward as a specific mapping uniqueness/integrity test obligation.

## 2. Repository changes

| Priority | Blocker | Controlled change | State on this documentation branch |
|---|---|---|---|
| 1 | BR-05 | File approved WP03-§5-DEC-01 as standalone decision record | Filed; PR review/merge pending |
| 2 | BR-01 | Harmonise five parent specifications | Amendments staged; merge and post-merge consistency verification pending |
| 3 | BR-06 | Add OQ-WP03-11 and closure conditions | Register entry staged; OQ remains OPEN |
| 4 | BR-03 | Correct WP03 acceptance/test traceability | Planned traceability staged; no test execution claimed |
| 5 | BR-04 | Incorporate mapping integrity, uniqueness and JSON Pointer | Requirements and planned tests staged; no implementation enforcement claimed |
| 6 | BR-02 | Formally disposition unrecovered source materials | CLOSED — Project Owner approved source-governance disposition on 11 December 2026 |

## 3. BR-02 — approved source-governance disposition

### 3.1 Unrecovered source materials

The following remain explicitly UNRECOVERED:

- WP03-AC13–AC18.
- WP03-T18–T40, including original wording and numbering gaps.
- OQ-WP03-01–10.
- Separate authoritative WP03 v0.2 source/review package.
- Original C1–C12 checklist.
- Four-part workflow_5.docx.
- Original review allocation/disposition records associated with the missing v0.2 package.

These materials remain UNRECOVERED. No text, numbering, test intent or disposition has been reconstructed by inference. C503-AC01–AC18 are not substitutes for WP03-AC13–AC18.

### 3.2 Project Owner decision — APPROVED

On 11 December 2026, the Project Owner formally approved the BR-02 disposition proposal:

> The identified WP03 source materials shall be formally recorded as unrecovered source limitations.
>
> The WP03 baseline may rely upon:
> - recovered authoritative WP03 v0.1 material;
> - approved Project Owner decisions, including DEC-01 and TECH-01;
> - accepted harmonisation outcomes; and
> - explicitly approved subsequent requirements.
>
> The unrecovered source items shall remain explicitly marked as unrecovered.
>
> No acceptance criterion, test definition, open-question record, review package content or checklist requirement shall be reconstructed, inferred or treated as recovered evidence without an independently verifiable source.

**Disposition: APPROVED. BR-02 is CLOSED as a source-governance disposition.**

This closure is limited to the formal treatment of unrecovered source materials. It does not establish that the missing materials have been recovered, does not establish complete historical source coverage, and does not close any other readiness blocker or gate.

If any missing source material is later recovered, it must be independently verified and processed as a controlled delta. It must not silently overwrite or be treated as part of the accepted baseline.

### 3.3 Explicit limits of the decision

The Project Owner expressly confirmed that BR-02 closure does not:

- close OQ-WP03-11;
- freeze the WP03 definition;
- establish WP03 readiness;
- authorise WP03 implementation; or
- grant WP03 implementation authority.

## 4. Test and evidence status

WP03-HARM-01–12 are planned traceability cases only. No code, migrations or automated test execution is included. T31-A–T31-G remain required future direct-PostgreSQL verification cases under TECH-01. The R-03 uniqueness observation is included as WP03-HARM-11.

## 5. Governance status

- PIG-WP03-01: PASS — Project Owner accepted.
- BR-02: CLOSED — approved source-governance disposition; unrecovered items remain explicitly unrecovered.
- OQ-WP03-11: OPEN — semantic direction approved; closure evidence and separate Owner closure decision pending.
- BR-01: amendments staged; merge and post-merge verification pending.
- BR-03: traceability staged; validation and merge pending.
- BR-04: integrity and pointer requirements incorporated into planned baseline; implementation enforcement not tested or claimed.
- BR-05: DEC-01 record staged; merge pending.
- BR-06: OQ-WP03-11 entry staged; OQ remains OPEN pending closure conditions.
- WP03 definition: NOT FROZEN.
- WP03 readiness: NOT READY.
- WP03 implementation: NOT AUTHORISED.

This report does not authorise coding, migrations, model changes, implementation-test code or implementation activity. Merge remains subject to normal review and branch-protection controls.


## 6. REV-01–REV-06 documentation remediation and re-review

Following the Project Owner's instruction of 11 December 2026, the six findings from the PR #26 content review were corrected on the existing documentation-only branch.

- REV-01: Definition §22.5 now records the approved BR-02 disposition; unrecovered source items remain UNRECOVERED.
- REV-02: the logical records table now defines UnresolvedScopeAssertion, UnresolvedScopeAssertionResolution and ApprovalAuthorityScopeSourceMapping and their relationships.
- REV-03: the traceability matrix now references Definition §§22.1–22.3 as applicable.
- REV-04: HARM-06 is cardinality, HARM-07 is project/revision integrity and HARM-11 is duplicate-edge uniqueness.
- REV-05: pointer tests now include malformed syntax/escapes and invalid array-index forms; structural errors are rejected rather than reclassified as unresolved meaning.
- REV-06: the Design Resolution Register records the BR-02 disposition condition as SATISFIED.

The five parent specifications were re-read for consistency. The exact mapping-edge uniqueness key is (grant_revision_id, source_field_name, source_json_pointer, target_scope_id). It permits source-supported one-to-many and many-to-one mappings while rejecting duplicate edges. The same-project/exact-revision rule and field-relative RFC 6901 semantics are aligned across the parent specifications.

**Content re-review: REV-01–REV-06 RESOLVED on the PR branch; no additional blocking inconsistency identified within the review scope.** This is a content assessment, not a separately authenticated external reviewer sign-off or a GitHub review event. PR merge and post-merge verification remain pending.

OQ-WP03-11 remains OPEN. WP03 remains NOT READY and NOT AUTHORISED. All WP03-HARM cases remain PLANNED, NOT EXECUTED. No implementation code, models, migrations, application logic, implementation-test code or WP03 development activity is included or authorised.


## 7. Post-merge verification and OQ-WP03-11 reassessment — 14 December 2026

This addendum supersedes the pre-merge status statements in §§2 and 5 and the 11 December 2026 PR-branch review status above. Those statements remain a record of the position at their stated date; they are not the current repository status.

### 7.1 PR #26 merge and repository verification

- Gatty1's independent GitHub review: APPROVED, submitted 14 December 2026.
- PR #26: MERGED on 14 December 2026 at 12:05:09 UTC.
- Merge commit: `32fdd93d7441ae49d50e210e115a5d95a5103863`.
- `main` points to the merge commit.
- All ten files changed by PR #26 were fetched successfully from `main`.
- The five parent specifications and supporting decision, allocation, traceability, closure and readiness records are present on the merged branch.
- The merge commit has a valid GitHub signature.
- The required post-merge `test` check, Django foundation CI run #390, completed SUCCESS on merge commit `32fdd93d7441ae49d50e210e115a5d95a5103863` at 12:06:24 UTC on 14 December 2026.

### 7.2 Updated blocker disposition

- BR-01: parent-specification harmonisation merged; post-merge content presence and cross-document consistency checked.
- BR-02: CLOSED — source-governance disposition only; listed source materials remain UNRECOVERED.
- BR-03: WP03-HARM-01–12 traceability merged; cases remain PLANNED, NOT EXECUTED.
- BR-04: mapping integrity and JSON Pointer requirements merged; no implementation enforcement or test execution is claimed.
- BR-05: approved DEC-01 repository record merged.
- BR-06: OQ-WP03-11 and its closure conditions merged; the question itself remains OPEN pending Project Owner closure acceptance.

### 7.3 OQ-WP03-11 closure-condition reassessment

Eight evidence-based closure conditions are supported by the merged repository state: the five parent specifications are aligned; typed scope, unresolved assertions and immutable WP02 source assertions are distinguished; mapping cardinality, uniqueness, project/revision integrity, provenance and correction history are specified; JSON Pointer semantics are controlled; acceptance/test traceability is present; Gatty1's R-03 observation is carried into WP03-HARM-11; BR-02 is formally dispositioned; and cross-document review is recorded with Gatty1's GitHub APPROVED review.

The remaining condition is explicit Project Owner acceptance of OQ-WP03-11 closure. That acceptance has not been given by this post-merge reassessment instruction and is not inferred from the PR approval or merge.

**OQ-WP03-11: OPEN — ready for explicit Project Owner closure decision; not closed.**

### 7.4 Continuing governance boundary

WP03 definition: NOT FROZEN. WP03 readiness: NOT READY. WP03 implementation: NOT AUTHORISED. All WP03-HARM cases remain PLANNED, NOT EXECUTED. No application code, models, migrations, application logic, implementation-test code or WP03 development activity is authorised.


## 7.5 Project Owner decision closing OQ-WP03-11 — 14 December 2026

The Project Owner formally reviewed the merged PR #26 harmonisation updates, post-merge verification evidence, approved DEC-01 and TECH-01, the updated Design Resolution Register, WP03 Readiness Assessment v0.3 and the independent review evidence.

**Decision: ACCEPT OQ-WP03-11 CLOSURE.**

The Project Owner accepted that the approved semantic direction, source-preservation requirements, mapping requirements, unresolved-assertion handling and closure conditions are satisfactorily documented at the current baseline.

**OQ-WP03-11: CLOSED**, effective 14 December 2026, by explicit Project Owner acceptance.

This decision does not:
- authorise WP03 implementation;
- freeze the WP03 definition;
- establish WP03 readiness; or
- grant implementation authority.

The current governance position is:
- PIG-WP03-01: PASS — ACCEPTED.
- BR-02: CLOSED — source-governance disposition only; unrecovered source materials remain UNRECOVERED.
- OQ-WP03-11: CLOSED — Project Owner acceptance recorded 14 December 2026.
- WP03 definition: NOT FROZEN.
- WP03 readiness: NOT READY — separate fresh readiness assessment required.
- WP03 implementation: NOT AUTHORISED.
- WP03-HARM-01–12: PLANNED, NOT EXECUTED.

This addendum records a governance decision only. It does not evidence implementation, database enforcement, test execution or implementation acceptance. No WP03 application code, models, migrations, application logic, implementation-test code or WP03 development activity is authorised. Separate explicit Project Owner implementation authorisation remains mandatory after the fresh readiness assessment.


## 7.6 Superseding current-status clarification — 14 December 2026

This section supersedes the pre-acceptance OQ status in §7.2 (BR-06) and §7.3. Those statements accurately record the assessment before the Project Owner's decision; they are not the current status.

The Project Owner expressly accepted OQ-WP03-11 closure on 14 December 2026. **OQ-WP03-11 is CLOSED.** BR-02 remains CLOSED as a source-governance disposition only, and the identified source materials remain UNRECOVERED.

PR #27 was merged on 14 December 2026 (merge commit `0349dfe559b43a3b65a26e2b0f2fee747693295f`). Gatty1's GitHub review was APPROVED. Django foundation CI run #392 completed SUCCESS; its steps included Django checks, migration consistency, migration execution, database smoke test and pytest. This is foundation CI evidence, not WP03-HARM or T31 test execution.

The fresh WP03 Readiness Assessment v0.4 concludes **NOT READY**. The complete C5-IMPL-03 Definition v0.2 remains submitted for Project Owner consideration under §§19 and 21; the OQ closure decision does not accept that complete definition, freeze WP03, establish readiness or authorise implementation.

Current governance status:
- OQ-WP03-11: CLOSED.
- C5-IMPL-03 Definition v0.2: Project Owner consideration pending.
- WP03 definition: NOT FROZEN.
- WP03 readiness: NOT READY.
- WP03 implementation: NOT AUTHORISED.
- WP03-HARM-01–12 and TECH-01 T31-A–T31-G: PLANNED, NOT EXECUTED.
