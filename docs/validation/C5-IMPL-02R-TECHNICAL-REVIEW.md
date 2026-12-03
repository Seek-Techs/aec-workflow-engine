# C5-IMPL-02.R — Follow-up Technical Review

**Review date:** 3 December 2026  
**Parent PR:** [#17 — Implement C5-IMPL-02 membership and role history](https://github.com/Seek-Techs/aec-workflow-engine/pull/17)  
**Reviewed implementation source head:** `1e6fce24201af9d23cddaee0aeaf0e670f277981`  
**Review scope:** C5-IMPL-02.R only; C5-TR-01 through C5-TR-06  
**Review type:** AI-assisted, code-based technical review; not an independent professional review  
**Disposition:** No unresolved blocking code-level finding identified within the approved remediation scope  
**Recommendation:** Proceed to Project Owner acceptance assessment

## 1. Review basis

The review examined the remediation source and its PostgreSQL migration, the new C5-IMPL-02.R regression tests, the existing membership/role and identity-foundation tests, the implementation record and the latest-head CI evidence.

The same reviewed source head passed both required CI workflows:

- Push run [47171376584](https://github.com/Seek-Techs/aec-workflow-engine/actions/runs/47171376584): 287 passed, 0 failed, 0 skipped.
- Pull-request run [47171385870](https://github.com/Seek-Techs/aec-workflow-engine/actions/runs/47171385870): 287 passed, 0 failed, 0 skipped.

Both runs passed Django system checks, migration consistency, PostgreSQL 17 migrations and the Django/database health smoke test.

## 2. Review against the six accepted findings

| Finding | Review observations | Disposition |
|---|---|---|
| C5-TR-01 — Historical time attribution | Exact, approximate, date-only and unknown values are distinguished. Imprecise values require source representation, offset-aware bounds and inclusive/exclusive semantics. Effective time is separate. Reconstruction preserves both views, marks unresolved intervals, detects back-entered occurrence-order conflicts and blocks unsupported later status application. | Resolved within reviewed scope |
| C5-TR-02 — Historical actor attribution | Event records preserve account, actor kind/display snapshot, stable identity where supported, account-binding reference and explicit attribution status. Verified attribution requires a matching project/account/identity binding Verified at exact event time. Account-only and disputed contexts do not assert a person. Later binding revocation does not rewrite the event snapshot. | Resolved within reviewed scope |
| C5-TR-03 — Explicit supersession relationships | Membership and role supersession are separate explicit records. Predecessor/successor cardinality, project/individual consistency, cycle prevention and event-to-relationship linkage are enforced. Record reconstruction returns the established successor identity and relationship provenance. | Resolved within reviewed scope |
| C5-TR-04 — Lifecycle source provenance | Later transitions do not inherit the original appointment source. Event-specific source, explicit source reuse and missing provenance remain distinguishable in the event record and reconstruction output. | Resolved within reviewed scope |
| C5-TR-05 — Concurrency evidence | Transition services lock the parent before reading the latest state and allocating the next sequence. Creation is transactional; PostgreSQL tests exercise concurrent membership and role transitions, sequence uniqueness and rollback after invalid transitions. | Resolved within reviewed scope |
| C5-TR-06 — Project-isolation integrity boundaries | PostgreSQL triggers protect parent/event project consistency, role-to-membership project/individual consistency, supersession project/individual consistency, actor-binding context and stable parent/account identity fields. Direct-SQL regression tests exercise bypass attempts. | Resolved within reviewed scope |

## 3. Combined scenario review

C5R-X01 through C5R-X08 are represented in the remediation test module:

- X01 — date-only suspension and account-only actor uncertainty.
- X02 — role supersession and replacement identity.
- X03 — reinstatement with explicit source reuse.
- X04 — concurrent membership and role lifecycle transitions.
- X05 — PostgreSQL rejection of cross-project role supersession.
- X06 — disputed binding and later revocation without identity inference.
- X07 — As Now Understood treatment of an earlier-occurring, later-recorded event.
- X08 — unresolved predecessor chronology preventing a later definite state.

Additional tests cover positive verified actor attribution, missing source-time information, explicit time-boundary semantics, linear membership replacement chains, cross-individual supersession rejection, back-entered occurrence-order conflicts and failed-transition rollback.

## 4. Remaining limitations and boundaries

The following are known and do not constitute new blockers against the six approved findings:

1. PostgreSQL triggers enforce the stated relational boundaries but do not provide protection against a privileged database administrator disabling triggers or changing database objects.
2. Not every immutable-history property is enforced against arbitrary direct SQL. This increment is not a general database tamper-proofing programme.
3. Public membership and role administration APIs are not included.
4. Project-wide HIS-01.D reconstruction and HIS-01.E export verification are not included.
5. ApprovalAuthority, Delegation, AuthorityExercise and multi-party approval are expressly outside AD-8 scope.
6. Project-specific authority and identity policy inputs remain dependent on authoritative project instruments; no universal project rules are inferred.

These limitations are documented in the implementation record and remain subject to later authorised work packages where applicable.

## 5. Technical review conclusion

No unresolved blocking code-level finding was identified in C5-IMPL-02.R against the six accepted findings and the eight mandatory combined scenarios, on the reviewed source head and evidence listed above.

This conclusion is a technical review recommendation only. It does not itself:

- grant technical acceptance of C5-IMPL-02;
- grant Project Owner acceptance of C5-IMPL-02.R;
- constitute independent professional review;
- authorise merge of PR #17;
- change HIS-01, HIS-02, P5-T01, acceptance-criteria or MVP-readiness status.

The remediation is recommended to proceed to the Project Owner acceptance assessment.

## 6. Governance status

- AD-8 remediation definition: **Approved**.
- C5-IMPL-02.R implementation: **Implemented and CI-verified**.
- Follow-up technical review: **Completed; recommendation to proceed to Project Owner acceptance assessment**.
- Project Owner acceptance assessment: **Pending**.
- PR #17: **Open, draft and unmerged**.
- Merge authorisation: **Not granted**.
- HIS-01: **NOT PASSED**.
- HIS-02: **NOT PASSED**.
- P5-T01: **BLOCKED**.
- MVP acceptance criteria: **Unchanged**.
- MVP readiness: **UNESTABLISHED**.

No independent-review waiver is claimed. AD-5 remains limited to C5-IMPL-01.R.
