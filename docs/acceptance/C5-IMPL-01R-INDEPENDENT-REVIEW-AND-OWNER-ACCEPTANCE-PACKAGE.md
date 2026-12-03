# C5-IMPL-01.R Independent Review and Owner Acceptance Assessment Package

**Project:** AEC Workflow Intelligence Engine  
**Work package:** C5-IMPL-01.R — Identity Foundation focused remediation F-01 to F-06  
**Document status:** Prepared for independent review; not an acceptance record  
**Prepared:** 3 December 2026  
**Controlled implementation scope:** Identity Foundation only

---

## 1. Purpose and decision sought

This package gives an independent reviewer a fixed, traceable evidence set for assessing the approved C5-IMPL-01.R remediation. It then provides a separate owner decision record.

The review must assess the exact tested implementation candidate identified below. A later branch revision, a different merge candidate, or the current contents of a moving branch must not be substituted without a new identity and verification assessment.

**Decision sought from the independent reviewer:** whether the implementation and evidence demonstrate the approved F-01 to F-06 controls, identify any residual defects or limitations, and state whether the candidate is technically suitable for owner acceptance.

**Decision sought from the Project Owner:** whether to grant technical acceptance after considering the independent review. This document does not grant acceptance, recommend merge automatically, or authorise a merge.

## 2. Exact candidate identity and evidence boundary

| Item | Recorded identity |
|---|---|
| Repository | `Seek-Techs/aec-workflow-engine` |
| PR #13 | `implementation/c5-impl-01-identity-foundation`; PR remains open and unmerged at last recorded project status |
| PR #14 | `remediation/c5-impl-01r-f01-f06`; remediation PR, draft and unmerged at last recorded project status |
| PR #14 branch head | `bee9d5b62839ee8b13576695a838dcb7f030fb22` |
| Exact CI synthetic merge candidate | `51978243d3276f91bbaeb4bd3ca81c818578c66d` |
| Base `main` SHA used for candidate | `259ed8202bef0e7783b6d4f6f461e9177dc787cf` |
| CI workflow run | [47120445535](https://github.com/Seek-Techs/aec-workflow-engine/actions/runs/47120445535) |
| CI run number | 164 |
| CI event | `pull_request` |
| CI conclusion | `success` |
| Test result | **243 passed, 0 failed, 0 skipped** |

The runner checked out the synthetic merge candidate `51978243...`, described as the merge of PR #14 head `bee9d5b...` into base `259ed820...`. It did not test a standalone checkout of the PR #14 branch head.

The six files changed by PR #14 were fetched at both the branch head and the synthetic merge candidate. Their Git blob SHAs matched exactly:

| Changed file | Blob SHA |
|---|---|
| `backend/apps/history/identity.py` | `57c610d3568fa9a178cfeea28ff75ceeaf97c312` |
| `backend/apps/history/identity_services.py` | `0f98964eab6b25e60f1ba90ee61c8ee1853be933` |
| `backend/apps/history/migrations/0011_policy_approval_origin.py` | `1f2fb94341c6e39433b9cdfef0e985096d1127ba` |
| `backend/apps/history/migrations/0012_policy_import_completeness.py` | `48d919292b0eb402ea02d66810a5b349b0259c2b` |
| `docs/implementation/C5-IMPL-01-R2-F01-F06-REMEDIATION-REGISTER.md` | `872a934bd64d4c4e586f02af317feff2a9b0a939` |
| `tests/test_c5_identity_foundation.py` | `3f4d9508eec1cda1df85f38f4425f566c43e5ab5` |

These matching blob identities establish that the tested synthetic candidate contains the same contents for the six PR #14 changed files as the stated PR #14 branch head. They do not mean that the branch head itself was directly checked out by that run.

## 3. Approved remediation scope

The approved remediation is limited to the Identity Foundation and findings F-01 to F-06:

1. **F-01 — Policy creator/approver separation:** a policy creator must not approve their own policy through the controlled registration path.
2. **F-02 — Bootstrap and verification concurrency controls:** bootstrap and normal verification operations use a shared project-scoped PostgreSQL transaction lock to serialise trust-root checks and relevant verified transitions.
3. **F-03 — Exact bootstrap actor attribution:** the bootstrap actor is recorded as an account-level actor using immutable provider/account-subject identifiers; unsupported person attribution is not asserted.
4. **F-04 — Policy lifecycle actor attribution timing:** actor verification is evaluated against the immutable status-event history at the policy event time, with uncertain or inconsistent chronology failing closed.
5. **F-05 — Demonstrated concurrent event sequencing:** concurrent lifecycle operations are tested to ensure per-parent event sequence allocation remains coherent.
6. **F-06 — Initially approved policies:** an initial approval is accepted only as an explicitly marked imported historical fact with provenance and completeness controls, or through the controlled registration-event route.

The implementation must remain within the authorised Identity Foundation boundary. It does not implement ProjectMembership, RoleOccupancy, ApprovalAuthority, Delegation, AuthorityExercise, decision integration, multi-party approval, or project-wide HIS-01 reconstruction.

## 4. Executed evidence

The final recorded verification run reported:

- PostgreSQL 17 initialisation and database readiness passed.
- Django system check passed.
- `makemigrations --check --dry-run` passed with no model changes detected.
- PostgreSQL migrations completed, including migrations 0011 and 0012.
- Django/database health smoke test passed.
- Full automated test suite: **243 passed, 0 failed, 0 skipped**.

The final run supersedes the earlier 242-test result. The earlier result must not be used as the final test count.

### 4.1 F-02 concurrency evidence and its boundary

The PostgreSQL-backed tests demonstrated shared project-lock contention and the expected race outcomes. In the bootstrap-versus-normal-verification scenario, the project already had a Verified verifier binding. Under the approved one-time trust-root rule, that made a new bootstrap ineligible. The test therefore demonstrated that bootstrap was refused while normal verification proceeded, without partial bootstrap records.

A valid bootstrap and a valid normal verification cannot both be eligible at the same time under the current MVP rules: bootstrap refuses a project that already has a Verified binding, while ordinary positive verification requires a Verified project verifier. The evidence must not be described as proving that both operations can successfully complete concurrently. The separate advisory-lock contention test and the transaction-level race tests should be examined directly by the reviewer.

## 5. Review findings and proposed evidence disposition

The table below is a review guide, not a declaration that the findings have been formally closed. The independent reviewer must record their own conclusion and supporting evidence.

| Finding | Implementation control to examine | Evidence currently recorded | Independent reviewer disposition |
|---|---|---|---|
| F-01 | Creator cannot approve own policy; imported completed approval also separates importer and approver | Source change and regression coverage included in final 243-test run | **Pending** |
| F-02 | Shared PostgreSQL project lock across bootstrap and positive verification paths; transaction rollback and race outcomes | PostgreSQL transaction tests and full CI; see concurrency boundary in §4.1 | **Pending** |
| F-03 | Bootstrap actor remains account-attributed unless an independently supported identity attribution exists | Manifest-pinned actor account/provider/immutable subject; unsupported actor identity is rejected | **Pending** |
| F-04 | Verified status is evaluated at the relevant event time from ordered immutable status events; uncertain history fails closed | Historical timing regression tests, including later dispute/revocation, post-event verification, expiry and inconsistent event chain | **Pending** |
| F-05 | Concurrent lifecycle event sequence allocation is coherent and unique | PostgreSQL concurrency tests for identity and policy lifecycle events | **Pending** |
| F-06 | Imported historical approvals are explicitly marked, provenance-backed and complete before they can support positive verification | Migration and tests for unmarked approval, complete/incomplete import, missing provenance and legacy fail-closed handling | **Pending** |

### 5.1 Cross-cutting acceptance checklist

The independent reviewer should mark each item **Pass**, **Fail**, **Partial**, or **Not examined**, and cite the exact source/test/log or explain why evidence is unavailable.

- [ ] Candidate identity in §2 matches the candidate actually reviewed.
- [ ] F-01 creator/approver separation is enforced by the service/model path and covered by a negative test.
- [ ] F-02 shared PostgreSQL lock is used consistently by bootstrap and positive-verification paths.
- [ ] F-02 transaction tests establish the stated race outcomes without overstating mutual eligibility.
- [ ] F-03 bootstrap actor attribution does not imply a verified human identity without supporting evidence.
- [ ] F-04 historical status is evaluated at the relevant event time, not from current/latest status alone.
- [ ] F-04 unknown, missing, non-exact or inconsistent event chronology fails closed.
- [ ] F-05 concurrent lifecycle operations preserve deterministic event sequencing.
- [ ] F-06 controlled new approvals and imported historical approvals are distinguishable.
- [ ] F-06 incomplete or unverified legacy/imported approvals cannot silently support positive verification.
- [ ] Migrations 0011 and 0012 apply cleanly to PostgreSQL 17.
- [ ] Django system check and migration consistency check pass.
- [ ] Full automated regression suite result is verified as 243/243 on the exact candidate.
- [ ] No unauthorised scope expansion is present.
- [ ] Documented limitations are accurate and adequate for the intended acceptance decision.

## 6. Known limitations and exclusions

The reviewer must consider, at minimum, the following recorded limitations:

1. **No database-level tamper resistance:** the prototype relies substantially on application/model controls. Direct SQL or privileged database operations may bypass application-level protections.
2. **External trust is not authenticated by the application:** the application preserves external authority and evidence references, but does not itself establish the legal or institutional authenticity of those sources.
3. **Bootstrap manifest provisioning is external:** bootstrap remains unavailable unless a project-specific deployment manifest is provisioned. The default configuration is empty.
4. **No full historical reconstruction engine:** the event-time helper is a bounded identity-binding evaluation, not the full As Known Then / As Now Understood project-wide history service.
5. **Time precision and timezone policy remain bounded:** ambiguous or non-exact chronology is rejected conservatively; the broader project time-semantics policy is not implemented by this increment.
6. **No wider authority model:** membership, role occupancy, approval grants, delegation and authority exercise are outside this implementation scope.
7. **No multi-party approval:** the approved MVP decision pattern remains single-step approval.
8. **No project-wide HIS-01 or HIS-02 acceptance:** passing this remediation does not demonstrate either historical reconstruction criterion.

A limitation is not automatically a defect if it is explicitly outside the approved scope and accepted as a prototype constraint. The reviewer must nevertheless assess whether any limitation undermines a specific F-01 to F-06 control or makes the implementation unsafe for the stated intended use.

## 7. Independence and reviewer eligibility

A separate independent review record is required by the acceptance-governance position for this work package. The prior source-level review was performed in the same assistant session that carried out the code changes. It is useful technical evidence but is **not** the required independent review record.

The reviewer must:

- Be a person other than the implementation author(s) whose work is being reviewed.
- Not have authored or materially changed the F-01 to F-06 implementation under review.
- Declare any material conflict of interest or prior involvement.
- Have demonstrable competence relevant to the review performed. The review should cover the Django/Python implementation, PostgreSQL transaction and concurrency behaviour, historical event integrity, identity/policy provenance and the stated engineering-governance requirements.
- Inspect the exact candidate and supporting evidence, rather than relying solely on this package's summaries.
- Record findings, evidence references, limitations, unresolved issues and a clear conclusion.
- Identify any files or commits examined and confirm that the candidate identity has not changed during review.

This package does not invent a named reviewer, professional registration, employer, review date or review outcome. Those fields must be completed by the actual reviewer.

## 8. Independent reviewer record — to be completed

| Field | Reviewer entry |
|---|---|
| Reviewer full name | **Pending** |
| Organisation / professional affiliation | **Pending** |
| Relevant qualifications and competence | **Pending** |
| Role in this implementation | Must be independent of implementation; confirmation pending |
| Conflict-of-interest declaration | **Pending** |
| Review date(s) | **Pending** |
| Exact candidate reviewed | Must be `51978243d3276f91bbaeb4bd3ca81c818578c66d`, or a separately re-authorised and reverified candidate |
| PR #14 branch head checked | `bee9d5b62839ee8b13576695a838dcb7f030fb22` |
| CI run examined | [47120445535](https://github.com/Seek-Techs/aec-workflow-engine/actions/runs/47120445535) |
| Files / tests / logs examined | **Pending** |
| Checklist result | **Pending** |
| Findings raised | **Pending** |
| Finding severity and required action | **Pending** |
| Residual risks accepted or not accepted | **Pending** |
| Overall independent review conclusion | **Pending — no conclusion recorded** |
| Reviewer signature / durable approval reference | **Pending** |

### 8.1 Required reviewer conclusion

The reviewer should select one:

- **Satisfactory:** the defined remediation controls are demonstrated; no unresolved issue prevents owner consideration.
- **Satisfactory with conditions:** the controls are substantially demonstrated, but specified actions or restrictions are required before acceptance.
- **Not satisfactory:** one or more material controls are not demonstrated or a blocking defect remains.
- **Unable to conclude:** evidence or access is insufficient to make a defensible determination.

The reviewer must explain the selected conclusion and identify each condition or blocking issue. A GitHub review approval alone should not replace this written record unless it contains the required scope, evidence, findings, independence declaration and conclusion.

## 9. Owner acceptance record — to be completed after independent review

**Current owner decision:** Not yet made.

| Field | Owner entry |
|---|---|
| Independent review record reference | **Pending** |
| Independent reviewer conclusion | **Pending** |
| Reviewer conditions / findings | **Pending** |
| Owner disposition of each condition / finding | **Pending** |
| Technical acceptance | **Not granted** |
| Accepted candidate SHA | **Pending** |
| Merge authorisation | **Not issued** |
| Owner name / role | **Pending** |
| Decision date | **Pending** |
| Durable decision reference | **Pending** |

The owner may accept, accept with explicitly bounded conditions where governance permits, or reject/defer acceptance. Any exception must identify its authority, rationale, scope, owner and closure action. Owner acceptance must refer to the exact reviewed candidate.

**Technical acceptance and merge authorisation are separate decisions.** A positive independent review does not itself merge PR #13 or PR #14. Merge requires a subsequent explicit owner authorisation and a fresh status/head/CI check.

## 10. Current governance status

This package does not alter implementation or project acceptance status.

| Item | Status at package preparation |
|---|---|
| PR #13 | Open; unmerged |
| PR #14 | Draft; unmerged |
| PR #15 | Verification-only; unmerged |
| C5-IMPL-01.R execution | Execution and CI verification reported successful for the defined scope |
| Independent review record | Outstanding |
| Technical acceptance | Not granted |
| Merge authorisation | Not issued |
| HIS-01 | Not passed |
| HIS-02 | Not passed |
| P5-T01 | Blocked |
| Overall MVP readiness | Unestablished |

The PR states above are the last recorded project governance position at preparation. Confirm live GitHub status before making any subsequent acceptance or merge decision.

## 11. Acceptance recommendation and next gate

The current evidence package is sufficient to **submit the exact candidate for independent review**. It is not sufficient, under the stated acceptance-governance requirement, to bypass the separate independent review record.

The next gate is therefore:

1. Appoint an eligible independent reviewer.
2. Give the reviewer this package and read access to the exact candidate, test suite and CI evidence.
3. Obtain a completed, signed or otherwise durably attributable independent review record.
4. Resolve or explicitly disposition every reviewer finding.
5. Present the completed package to the Project Owner for an explicit technical acceptance decision.
6. Only after acceptance, seek separate merge authorisation and refresh the PR heads and CI status before merging.

**Prepared conclusion:** C5-IMPL-01.R has recorded execution and remediation verification success for its defined scope. Independent review remains a mandatory open acceptance item under the current governance position. Technical acceptance and merge authorisation remain outstanding.


---

## 12. Project Owner Decision AD-5 — approved 3 December 2026

**AD-5 — Independent Review Waiver for C5-IMPL-01.R**

The Project Owner has approved a waiver of the separate independent-review requirement for **C5-IMPL-01.R only**. The Project Owner expressly accepts the limitation that this increment has not received a separate reviewer assessment independent of the implementation effort.

On the basis of the implementation and verification evidence recorded in this package, the Project Owner grants technical acceptance to:

> **C5-IMPL-01.R — Identity Foundation Remediation**

as satisfactorily implemented and verified for its approved F-01 to F-06 scope and the exact evidence boundary in §2.

The waiver is increment-specific. It does not establish a general waiver for future work packages.

### 12.1 Owner merge position

The Project Owner authorises progression to merge assessment for PR #14 and the dependent Identity Foundation integration represented by PR #13.

This is **not** a merge execution instruction. Merge execution remains a separate repository action subject to normal repository controls, dependency-aware integration, current head/status checks and required CI. PR #15 remains verification-only and is not authorised for merge.

### 12.2 Supersession of earlier package status

AD-5 supersedes the earlier statements in §§1, 7–11 that independent review remains mandatory for this increment, that owner acceptance is pending, or that technical acceptance has not been granted. Those statements accurately describe the package when first prepared but are no longer the current owner decision.

The reviewer identity, reviewer checklist and reviewer conclusion fields in §§7–8 are not completed. They remain uncompleted because the Project Owner has waived that review for this increment; they must not be represented as a completed independent review.

### 12.3 Governance positions expressly unchanged

- HIS-01: **Not passed**.
- HIS-02: **Not passed**.
- P5-T01: **Blocked**.
- Acceptance criteria: **unchanged**.
- Overall MVP readiness: **unestablished**.

### 12.4 Controlled decision record

The durable decision record is:

`docs/decisions/AD-5-INDEPENDENT-REVIEW-WAIVER-C5-IMPL-01R.md`

Decision ID: **AD-5**  
Status: **Approved**  
Scope: **C5-IMPL-01.R only**  
Decision date: **3 December 2026**

