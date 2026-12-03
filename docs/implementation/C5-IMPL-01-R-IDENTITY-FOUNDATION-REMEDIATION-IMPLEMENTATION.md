# C5-IMPL-01.R — Identity Foundation Remediation Implementation Record

**Status:** Implementation candidate prepared; CI verification pending.  
**Parent PR:** #13 — Implement C5-IMPL-01 Identity Foundation.  
**Baseline commit:** daeb57397a21a3bc724cd8d44492901039ad6a83.  
**Scope authority:** Owner-approved C5-IMPL-01.R remediation baseline.  
**Design authority:** WP-02, C.5 Design Acceptance Matrix v0.2, AD-3 and AD-4.

## 1. Scope

This increment addresses the five owner-approved remediation findings:

1. Verifier identity/account verification chain.
2. Identity-policy provenance and registration control.
3. Race-safe account-binding enforcement.
4. Explicit lifecycle actor-attribution semantics.
5. Deterministic lifecycle-event ordering.

It does not implement ProjectMembership, RoleOccupancy, ApprovalAuthority, Delegation, AuthorityExercise, decision integration, multi-party approval, project-wide reconstruction or export verification.

## 2. Implementation changes

### C5R-01 — Verifier identity/account chain

A positive binding verification now requires the verifier to match an independently Verified account binding in the same project. The policy-designated verifier entry must identify the immutable account provider and account subject, the individual identity, and the authenticated account association. The verifier binding must be in Verified status and applicable at the verification occurrence time.

A missing, mismatched, Pending, Disputed, Revoked or out-of-period verifier binding fails closed.

### C5R-02 — Policy provenance and registration control

Identity policy revisions now preserve:
- canonical SHA-256 digest of structured policy content;
- registration status;
- policy-registration authority reference;
- approval reference and provenance-backed evidence references;
- approving account and individual identity;
- approval time.

An approved registration requires a distinct approving account, an attributable approving identity and an applicable Verified project account binding.

Append-only policy registration events preserve later approval, dispute and withdrawal decisions with event sequence, actor, reason, source references, evidence and timestamps. A disputed or withdrawn policy cannot support new positive identity verification.

The system records and checks the supplied authority and approval references; it does not independently authenticate external documents or adjudicate project-specific policy authority. That remains a project-governance input and must be supported by authoritative instruments.

### C5R-03 — Account-binding concurrency

Account-binding creation now runs interval validation under a PostgreSQL SHARE ROW EXCLUSIVE table lock within the creation transaction. This serialises application model-save paths so concurrent overlapping or touching intervals cannot both pass the check-then-insert sequence.

This is a database transaction lock, not a declarative exclusion constraint. Direct SQL and bulk operations that bypass model save are outside this control and must not be used to create bindings. The PostgreSQL concurrency regression test is required before this control can be accepted.

### C5R-04 — Actor attribution

Identity-binding status events now distinguish:
- verified_individual;
- account_only_unverified;
- unknown;
- system;
- imported_source.

An actor cannot assert a verified individual attribution without an applicable Verified account binding. Initial Pending events explicitly preserve account-only/unverified attribution and do not claim that the human account holder has been established.

### C5R-05 — Deterministic event ordering

Identity-binding status events now carry a per-binding monotonic sequence. The event writer locks the binding, allocates the next sequence and enforces uniqueness of the binding/sequence pair. Lifecycle status is derived using this sequence rather than timestamp/UUID ordering.

A migration assigns deterministic sequence numbers to existing events ordered by recorded time and event identifier. This is a technical ordering for legacy rows; it does not claim to prove the original chronological order where historical evidence is insufficient.

Policy registration events use the same per-policy sequence principle.

## 3. Migration

- 0008_identity_trust_chain_remediation: policy registration provenance/digest fields, actor-attribution field, binding-event sequence and unique constraint, legacy event sequence population.
- 0009_identity_policy_registration_lifecycle: append-only policy registration lifecycle events and unique per-policy sequence.

No historical identity binding is backfilled as Verified.

## 4. Targeted regression coverage added

The candidate adds tests for:
- refusal when the verifier has no independently Verified binding;
- refusal when policy registration is not approved;
- policy registration self-approval refusal;
- policy content digest presence and immutable revision behaviour;
- immutable provider/subject verifier matching;
- monotonic event sequence and same-timestamp ordering;
- refusal to assert an unverified actor identity;
- policy dispute/withdrawal blocking new verification;
- append-only policy registration event sequencing;
- policy approval requiring a verified approver and provenance;
- concurrent overlapping account-binding creation.

The tests are authored but NOT YET VERIFIED. Their presence must not be reported as passed until CI executes against the exact candidate commit.

## 5. Bootstrap and governance dependency

A project must establish its initial trusted verifier and policy-approver identities using authoritative external evidence and an approved bootstrap procedure. The application must not treat an arbitrary administrator or account holder as a trusted verifier merely to bootstrap the system.

The test suite uses clearly labelled illustrative fixtures to represent an externally established trusted identity. Those fixtures are not production bootstrap evidence.

## 6. Known limitations

- Policy authority and source authenticity are recorded through references and evidence; external source authenticity is not cryptographically or institutionally adjudicated by this increment.
- Binding interval serialisation applies to model-save creation paths; direct SQL and bulk operations can bypass it.
- Database-level tamper resistance is not implemented.
- Effective status-period reconstruction, source-time precision and timezone interpretation remain deferred to reconstruction-focused work.
- No production identity-provider federation, public identity API, ProjectMembership, ApprovalAuthority, delegation or decision integration is included.
- No end-to-end HIS-01.D or HIS-01.E capability is claimed.

## 7. Verification status

**Latest verified candidate:** eaf083419872249bb31f8179027bfd6ff9ffc192.

### Push workflow — exact branch head

- Workflow run: 47057945343
- Job: 144085937656
- Checked-out source SHA: eaf083419872249bb31f8179027bfd6ff9ffc192
- Django system check: passed; no issues.
- Migration consistency: passed; no changes detected.
- PostgreSQL 17 migration: passed, including 0008 and 0009.
- Database health: passed; status ok and database connected.
- Pytest: 181 collected, 181 passed.

### Pull-request workflow — merge candidate

- Workflow run: 47057951052
- Job: 144085958695
- Tested merge candidate: 61fbd7a (eaf083419872249bb31f8179027bfd6ff9ffc192 merged into base 259ed8202bef0e7783b6d4f6f461e9177dc787cf).
- Django system check: passed; no issues.
- Migration consistency: passed; no changes detected.
- PostgreSQL 17 migration: passed, including 0008 and 0009.
- Database health: passed; status ok and database connected.
- Pytest: 181 collected, 181 passed.

An earlier remediation candidate had three failures in the inherited account-subject immutability assertion after the test fixture's target subject was renamed. The fixture assertion was corrected; the later exact-head push and PR workflows above passed. A subsequent regression also verifies that a verifier's Verified status event cannot post-date the verification it is used to support.

### Acceptance status

Execution verification: SATISFIED for the identified candidate.  
Targeted regression tests: Executed as part of the full suite; 181 passed.  
Django checks: Passed.  
Migration consistency: Passed.  
PostgreSQL migration: Passed.  
Database health: Passed.  
Full CI: Passed on exact branch head and PR merge candidate.  
Independent technical reassessment: Pending.  
Owner acceptance: Not granted.

Successful CI does not itself establish implementation acceptance or close project-governance limitations.

## 8. Governance

WP-02 remains frozen. HIS-01 and HIS-02 remain NOT PASSED. P5-T01 remains BLOCKED. Acceptance criteria remain unchanged and MVP readiness remains unestablished. This implementation record does not authorise merge or deployment.


## 9. Owner-approved one-time trust bootstrap

**Owner approval:** 3 December 2026.  
**Scope:** Narrow corrective extension to C5R-01 and C5R-02.  
**Purpose:** Establish one externally evidenced initial project trust root without creating a general administrator verification route.

### 9.1 Immutable bootstrap record

The new `IdentityTrustBootstrap` record preserves:
- project scope;
- bootstrap IndividualIdentity;
- exact account binding;
- immutable account provider and subject;
- bootstrap actor's authenticated account;
- bootstrap actor's immutable provider and account subject;
- optional bootstrap actor IndividualIdentity only where independently Verified at bootstrap occurrence;
- external authority-basis reference;
- bootstrap provenance reference;
- structured evidence basis;
- occurred_at, server-assigned recorded_at and effective interval.

The bootstrap record is immutable and protected from deletion. A database uniqueness constraint permits only one bootstrap record per project. Bootstrap is refused if the project already has a Verified account binding.

### 9.2 Controlled bootstrap sequence

The service `bootstrap_project_trust_root` performs the following in one transaction:

1. Requires distinct authenticated bootstrap-actor and target accounts.
2. Creates the stable IndividualIdentity.
3. Creates the target account binding and its initial Pending event.
4. Validates the external authority basis and evidence basis.
5. Creates the immutable, project-scoped IdentityTrustBootstrap record.
6. Appends the linked Pending-to-Verified event.
7. Rolls back all records if any step fails.

The evidence basis must contain provenance-backed references for:
- target identity evidence;
- target account-control evidence;
- the authority instrument;
- bootstrap actor account evidence;
- bootstrap actor authorisation.

The bootstrap event preserves the actual bootstrap actor account. Unless the actor's own identity is independently established, attribution remains account-only/unverified. The target is the individual established by the external authority and evidence basis.

### 9.3 Boundary with normal controls

The bootstrap is a dedicated initial-root establishment path, not a reusable verifier override.

- It cannot be invoked for a second root in the same project.
- It cannot be used after another project binding is Verified.
- It cannot attest the bootstrap actor's own account as the root account.
- It cannot approve, create or register an identity policy.
- The bootstrap event is linked one-to-one to its immutable bootstrap record and exact initial binding.
- The bootstrap event cannot be used for a later binding or a non-initial status transition.
- Every subsequent identity verification must use the ordinary approved-policy, verifier-binding, immutable account-subject and evidence checks.
- Identity-policy registration remains a separate normal lifecycle operation. The initial root must approve a Pending policy through the existing policy-registration event controls, with authority and provenance references and a Verified binding.

There is no public bootstrap API or general administrator bypass in this increment. In addition, the service fails closed unless a project-specific deployment manifest has been provisioned out of band through the `AEC_TRUST_BOOTSTRAP_MANIFESTS` environment setting. The JSON object is keyed by project UUID and pins the exact bootstrap actor account ID, actor provider/subject, target account ID, target provider/subject, target identity-source reference, authority-basis reference and bootstrap-provenance reference. The supplied bootstrap record must match every configured value. The setting is empty by default, so no project can bootstrap until an external project authority has been reviewed and the deployment operator has provisioned the exact approved manifest. The manifest is a deployment control, not an application administrator permission. Production invocation must also follow the approved project bootstrap procedure and independently checked source instruments.

### 9.4 External authority limitation

The deployment manifest provides an out-of-band allow-list gate for the exact project, operator account, target account and cited authority/provenance references. The application also preserves the supplied authority, actor, source and evidence references. It does not cryptographically authenticate external documents or independently adjudicate the legal/contractual authority of the issuer or bootstrap operator. That remains a project-governance and source-validation responsibility. Missing, mismatched or disputed external evidence must prevent bootstrap. The deployment manifest must be provisioned through a controlled deployment process and removed after successful bootstrap.

### 9.5 Historical preservation

Creation-time manifest and root-eligibility checks are not re-applied as current-state requirements when the immutable record is later read or validated. A later dispute, revocation, removal of the deployment manifest or subsequent policy change does not invalidate or rewrite the original bootstrap assertion.

The bootstrap record and linked status event preserve the answer basis for:

> Why was this individual trusted as the initial verifier?

The preserved record is independent of current usernames, current administrator status or mutable application state. It includes project, identity, account subject, evidence basis, authority basis, bootstrap actor, occurrence time, record time and provenance. A later HIS-01 reconstruction increment may expose this record through its project history query/export; no project-wide reconstruction endpoint is added here.

### 9.6 Bootstrap regression tests

The dedicated test group covers:
- successful one-time root establishment and Pending-to-Verified event linkage;
- one bootstrap per project and refusal where a project already has a Verified binding;
- all required evidence categories;
- prohibition on self-attestation of the target account by the bootstrap actor;
- fail-closed behaviour when the deployment manifest is absent or any pinned value differs;
- immutable historical record preservation after later dispute and removal of the deployment manifest;
- normal policy registration and subsequent identity verification after bootstrap;
- no policy approval or ordinary verification bypass.

Test evidence uses explicitly ILLUSTRATIVE records and does not constitute real project authority.

## 10. Verification status for bootstrap increment

**Implementation status:** Committed candidate pending CI.  
**Migration:** Pending execution.  
**Bootstrap regression tests:** Authored; execution pending.  
**Full regression suite:** Pending.  
**Independent technical reassessment:** Pending.  
**Owner acceptance:** Not granted.

The earlier 181/181 CI result verifies the pre-bootstrap C5-IMPL-01.R candidate only. It does not verify this bootstrap increment.

## 11. Governance

WP-02 remains frozen. HIS-01 and HIS-02 remain NOT PASSED. P5-T01 remains BLOCKED. Acceptance criteria remain unchanged and MVP readiness remains unestablished. PR #13 remains open and unmerged.


## 12. Deployment configuration safeguard

The bootstrap path now requires `AEC_TRUST_BOOTSTRAP_MANIFESTS`, parsed as a JSON object in Django settings. Example shape (illustrative only):

```json
{
  "PROJECT-UUID": {
    "bootstrap_actor_account_id": "deployment-account-id",
    "target_account_user_id": "initial-root-account-id",
    "bootstrap_actor_provider": "configured-identity-provider",
    "bootstrap_actor_subject": "immutable-operator-subject",
    "account_provider": "configured-identity-provider",
    "account_subject": "immutable-initial-root-subject",
    "authority_basis_reference": "approved project authority instrument reference",
    "bootstrap_provenance_reference": "controlled bootstrap approval reference",
    "identity_source_reference": "initial identity evidence register reference"
  }
}
```

The setting defaults to an empty object. An absent project entry or any mismatch fails closed. The project-specific manifest is provisioned out of band by the deployment operator after reviewing the external authority and evidence. The manifest is not a general permission grant and cannot be changed through the application. The one-time database uniqueness constraint remains effective after the deployment manifest is removed.

## 13. Verification status for deployment-manifest hardening

**Latest verified code candidate:** a11d8723e1d9a0006b60d3ea9cf2ef77ddfbabe1.

### Push workflow — exact branch head

- Workflow run: 47097829631
- Job: 144223406775
- Checked-out source SHA: a11d8723e1d9a0006b60d3ea9cf2ef77ddfbabe1
- Django system check: passed; no issues.
- Migration consistency: passed; no changes detected.
- PostgreSQL 17 migration: passed, including `history.0010_identity_trust_bootstrap`.
- Database health: passed; status ok and database connected.
- Pytest: 191 collected, 191 passed in 19.07 seconds.
- No test-database teardown warning was reported after worker-thread connection cleanup.

### Pull-request workflow — merge candidate

- Workflow run: 47097837760
- Job: 144223434424
- Tested merge candidate: `e4c1aae` (a11d8723e1d9a0006b60d3ea9cf2ef77ddfbabe1 merged into base 259ed8202bef0e7783b6d4f6f461e9177dc787cf).
- Django system check: passed; no issues.
- Migration consistency: passed; no changes detected.
- PostgreSQL 17 migration: passed, including `history.0010_identity_trust_bootstrap`.
- Database health: passed; status ok and database connected.
- Pytest: 191 collected, 191 passed in 19.89 seconds.

A further regression has since been added to explicitly simulate a project with a pre-existing Verified binding and confirm bootstrap refusal. The current PR head has therefore moved beyond the code SHA above; that additional test is pending execution on the next candidate.

### Acceptance status

Execution verification: SATISFIED for code candidate a11d8723e1d9a0006b60d3ea9cf2ef77ddfbabe1.  
Deployment-manifest hardening: verified.  
Historical record validity independent of current status/manifest: verified.  
Pre-existing Verified binding refusal test: authored; execution pending.  
Independent technical reassessment: completed at implementation-review level; external project-authority/source validation remains a deployment responsibility.  
Owner acceptance: Not granted.

## 14. Governance

WP-02 remains frozen. HIS-01 and HIS-02 remain NOT PASSED. P5-T01 remains BLOCKED. Acceptance criteria remain unchanged and MVP readiness remains unestablished. PR #13 remains open and unmerged.
