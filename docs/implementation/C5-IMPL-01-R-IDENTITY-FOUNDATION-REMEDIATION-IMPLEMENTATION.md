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
