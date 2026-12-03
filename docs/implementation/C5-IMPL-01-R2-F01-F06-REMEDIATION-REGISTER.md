# C5-IMPL-01.R2 — Focused Remediation Register (F-01 to F-06)

**Status:** Approved scope; implementation in progress  
**Parent work:** PR #13 — C5-IMPL-01 Identity Foundation  
**Remediation branch:** `remediation/c5-impl-01r-f01-f06`  
**Baseline:** PR #13 head `8bf4ce7bf94cdeb0c7d1f6ad3494121e0c03ea83`  
**Scope:** Correct only the six accepted independent-review findings. This register does not grant technical acceptance or merge authority.

## Governing constraints

- Preserve WP-02 and the accepted C.5 design baseline.
- Keep PR #13 open and unmerged until remediation, CI, independent review and owner acceptance are complete.
- Do not add ProjectMembership, ApprovalAuthority, Delegation, AuthorityExercise, decision integration, multi-party approval or wider HIS-01 reconstruction.
- Do not infer a human identity from account use, username or display name.
- Preserve event time and record time separately. Do not rewrite prior records.
- Application controls must fail closed when required policy, identity or provenance is unknown.
- Existing prototype limitations concerning direct database/bulk-operation bypass and database tamper resistance remain explicit; do not imply they are solved.

## F-01 — Policy-approval separation of duties

**Finding:** The policy-registration event approval path did not consistently prohibit the policy creator from approving the same policy. The initial-record validation alone is insufficient.

**Required control**
1. Apply the creator/approver separation check inside the authoritative policy approval-event validation/service path.
2. Compare stable account identity for the creator and approving account; do not rely on display names.
3. Reject the approval before any event is committed.
4. Preserve the policy and prior history unchanged on rejection.

**Acceptance tests**
- F01-T01: creator with a valid Verified project binding attempts to approve their own policy; reject.
- F01-T02: a different, validly Verified approver can approve with required authority, approval and evidence references.
- F01-T03: rejected self-approval creates no registration event and does not change the current policy status.

**Closure evidence:** PostgreSQL-backed regression results; service/model path inspection showing the rule cannot be bypassed through the normal application approval path.

## F-02 — Shared concurrency control for bootstrap and normal verification

**Finding:** Bootstrap and ordinary verification did not share a project-level serialisation mechanism. Their separate checks could race and establish competing trust roots.

**Required control**
1. Introduce one project-scoped transaction lock used by both bootstrap and normal transition to Verified.
2. Acquire the lock before checking existing Verified bindings or bootstrap records.
3. Keep the lock until the binding/event/bootstrap transaction commits or rolls back.
4. Preserve existing one-bootstrap-per-project and normal policy-verification controls.
5. Do not treat a process-local mutex as sufficient.

**Acceptance tests**
- F02-T01: concurrent bootstrap attempts for one project cannot both commit.
- F02-T02: concurrent normal verification attempts for one project are serialised and follow the approved one-root rule.
- F02-T03: bootstrap racing normal verification cannot result in two competing Verified roots.
- F02-T04: failed contender leaves no orphan identity, binding, Pending event or bootstrap record.

**Closure evidence:** PostgreSQL TransactionTestCase/concurrency results and inspection of the common lock acquisition order. SQLite-only tests are insufficient.

## F-03 — Exact bootstrap actor attribution

**Finding:** When an optional bootstrap actor identity was recorded, the validation did not bind it to the exact immutable provider/subject pair preserved in the bootstrap record.

**Required control**
1. Preserve bootstrap actor account, immutable provider and subject as distinct fields.
2. If a stable individual identity is asserted, require an independently defensible identity-to-account binding that matches the exact provider and subject and is valid at bootstrap occurrence time.
3. Do not infer identity from the Django account, username or display label.
4. If the individual attribution cannot be established, retain account-only attribution and leave the individual identity unset.
5. Preserve the source/evidence basis used for any positive individual attribution.

**Acceptance tests**
- F03-T01: exact provider/subject and valid identity binding are accepted where the governing bootstrap model permits such a binding.
- F03-T02: a different subject for the same Django account is rejected.
- F03-T03: a different provider is rejected.
- F03-T04: missing, pending, disputed, revoked, future-dated or expired identity binding cannot support positive individual attribution.
- F03-T05: account-only attribution remains available without claiming a person identity.

**Closure evidence:** Focused mismatch and temporal tests plus inspection of the exact matching predicate. If the one-time bootstrap design makes a pre-existing project Verified binding impossible, the bootstrap actor must remain account-only unless separately evidenced under an expressly defined and approved mechanism.

## F-04 — Policy lifecycle actor attribution timing

**Finding:** Policy dispute/withdrawal actor attribution did not apply the same occurrence-time and effective-period checks as approval attribution.

**Required control**
1. For every policy lifecycle event that asserts an individual actor, require a matching project-scoped Verified binding for the exact account and individual.
2. Require the Verified event to have occurred no later than the policy event occurrence time.
3. Require the binding's effective interval to include the event occurrence time.
4. Reject missing/unknown event occurrence time when positive individual attribution is asserted.
5. For account-only attribution, preserve that classification without upgrading it to a person identity.
6. Do not use current status alone as evidence of historical status at event time.

**Acceptance tests**
- F04-T01: future-dated verification cannot attribute an earlier dispute.
- F04-T02: future-dated verification cannot attribute an earlier withdrawal.
- F04-T03: expired/not-yet-effective binding cannot attribute the event.
- F04-T04: valid historical binding and event times are accepted.
- F04-T05: account-only event remains explicitly account-only.

**Closure evidence:** Regression tests for approval, dispute and withdrawal, with occurred_at/effective-period assertions.

## F-05 — Concurrent lifecycle event sequencing

**Finding:** Sequential tests demonstrated monotonic event numbering, but concurrent lifecycle event and policy registration sequencing were not directly demonstrated.

**Required control**
1. Preserve transaction-scoped row locking and database uniqueness constraints.
2. Ensure event sequence is assigned while holding the lock on the parent binding or policy.
3. Ensure the event's from_status is checked against the latest committed event while the same lock is held.
4. Ensure failed or conflicting transitions leave no sequence gaps caused by partially committed events and no duplicate sequence values.
5. Apply equivalent guarantees to identity-binding events and policy-registration events.

**Acceptance tests**
- F05-T01: two concurrent valid identity-binding transitions produce unique, ordered sequence values and a coherent state chain.
- F05-T02: two concurrent valid policy lifecycle transitions produce unique, ordered sequence values and a coherent state chain.
- F05-T03: concurrent conflicting transitions cannot both commit from the same stale from_status.
- F05-T04: a rejected transition leaves no event or sequence corruption.

**Closure evidence:** PostgreSQL TransactionTestCase tests using separate connections/transactions, plus database uniqueness constraints and service-path inspection.

## F-06 — Explicit imported historical policy approvals

**Owner decision:** Initial approved policies are permitted only when explicitly treated as imported historical facts. Otherwise approval must occur through the controlled registration-event path.

**Required control**
1. Distinguish a policy approved through the application's controlled event path from an imported historical approval.
2. An imported historical approval must be explicitly marked as such; it must not be indistinguishable from a newly approved policy.
3. Preserve at minimum:
   - policy source and source provenance;
   - approving actor and the account/identity attribution quality;
   - approval occurrence time;
   - system record time;
   - authority basis;
   - approval reference;
   - supporting evidence and provenance;
   - import actor and import provenance/time.
4. Do not fabricate missing historical times or identity attribution. An imported record may be retained as incomplete; its effective registration status must not be Approved and it must not support positive verification until the missing facts are established through a new governed revision/record.
5. Do not create a synthetic application approval event that misrepresents a historical approval as an event that occurred in this application.
6. A controlled imported record must be immutable; corrections require a separately attributable event/revision.
7. New approvals continue through the controlled registration-event path.

**Acceptance tests**
- F06-T01: direct creation of an approved policy without explicit imported-historical designation is rejected.
- F06-T02: a complete, explicitly imported historical approval is accepted and preserves all required fields.
- F06-T03: imported approval with missing actor, occurrence time, authority basis, source provenance or evidence is retained as incomplete and cannot support positive verification.
- F06-T04: imported record's original occurrence time and later record/import time remain distinct.
- F06-T05: imported policy history is immutable.
- F06-T06: ordinary new policy approval still requires the controlled registration-event path.
- F06-T07: a later dispute/withdrawal is appended without rewriting imported approval facts.

**Closure evidence:** Model/service tests, migration review, fixture demonstrating both complete and incomplete imports, and reconstruction of the imported approval metadata from stored records.

## Cross-cutting verification and closure

- Run focused tests for F-01–F-06.
- Run full Django checks and migration consistency.
- Run PostgreSQL migrations from the current parent branch.
- Run the complete regression suite.
- Confirm no unrelated domain models, APIs or workflows were introduced.
- Review migration reversibility and preservation of existing records.
- Inspect final PR diff and CI against the exact remediation head and merge candidate.

## Acceptance state

All six findings remain **OPEN** until their acceptance tests pass and evidence is reviewed. Passing CI is execution evidence, not owner acceptance. This register does not change the status of HIS-01, HIS-02, P5-T01, MVP acceptance criteria or overall MVP readiness.
