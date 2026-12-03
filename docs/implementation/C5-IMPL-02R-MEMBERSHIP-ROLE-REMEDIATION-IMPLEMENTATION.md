# C5-IMPL-02.R — Membership and Role History Remediation Implementation

**Decision:** AD-8 — Approval of C5-IMPL-02.R Membership and Role History Remediation Definition  
**Decision status:** Approved by Project Owner, 3 December 2026  
**Parent implementation:** C5-IMPL-02  
**Parent pull request:** [#17 — Implement C5-IMPL-02 membership and role history](https://github.com/Seek-Techs/aec-workflow-engine/pull/17)  
**Implementation branch:** `implementation/c5-impl-02-membership-role-history`  
**Current candidate head at this record revision:** `1e6fce24201af9d23cddaee0aeaf0e670f277981`  
**Status:** Corrective implementation and CI verification complete; follow-up technical review recommends Project Owner acceptance assessment  
**Technical acceptance:** Not granted  
**Merge authorisation:** Not granted

## 1. Controlling scope

AD-8 authorises implementation strictly for:

- C5-TR-01 — Historical time attribution.
- C5-TR-02 — Historical actor attribution.
- C5-TR-03 — Explicit supersession relationships.
- C5-TR-04 — Lifecycle source provenance.
- C5-TR-05 — Concurrency evidence.
- C5-TR-06 — Project-isolation integrity boundaries.

The approved acceptance-criteria ranges are the controlling verification baseline:

| Finding | Accepted criteria |
|---|---|
| C5-TR-01 | TR01-AC01 to TR01-AC10 |
| C5-TR-02 | TR02-AC01 to TR02-AC10 |
| C5-TR-03 | TR03-AC01 to TR03-AC12 |
| C5-TR-04 | TR04-AC01 to TR04-AC06 |
| C5-TR-05 | TR05-AC01 to TR05-AC08 |
| C5-TR-06 | TR06-AC01 to TR06-AC08 |

Combined scenarios C5R-X01 through C5R-X08 are mandatory. This remediation does not authorise ApprovalAuthority, Delegation, AuthorityExercise, multi-party approval, HIS-01.D, project-wide reconstruction, export verification or broader HIS-01 implementation.

## 2. Corrective controls implemented in the candidate

### 2.1 C5-TR-01 — Historical time attribution

The membership/role event model now distinguishes exact, approximate, date-only and unknown occurrence time. Exact instants are stored in `occurred_at`; approximate/date-only values are not stored there as exact instants. They require source-time bounds in `source_time_context`, including explicit timezone-bearing ISO timestamps and lower/upper inclusive semantics.

Effective time has a separate `effective_time_quality`. Approximate/date-only effective times use their own bounded source context. Unknown time remains unknown.

Record reconstruction classifies a bounded time only where the entire interval is definitely before or after the query boundary. An interval crossing the boundary is unresolved. An unresolved predecessor chronology blocks later events from being presented as a definite state. The As Known Then and As Now Understood views remain separate.

### 2.2 C5-TR-02 — Historical actor attribution

Membership/role events preserve:

- authenticated account reference;
- actor display-name snapshot and actor kind;
- stable `IndividualIdentity` reference where positively supported;
- `IndividualAccountBinding` reference where relevant;
- explicit actor attribution status.

Positive `verified_individual` attribution requires the account, stable identity and matching project account binding, and the existing identity foundation must establish Verified status at the exact event occurrence time. Account possession, username or display name alone cannot establish a person. Pending/disputed/unverified context can be preserved without asserting an individual identity. A positive verified-actor test establishes that the binding was Verified at the exact event time; a later revocation does not rewrite the event's stored attribution status.

### 2.3 C5-TR-03 — Explicit supersession relationships

Two immutable relationship records are introduced:

- `ProjectMembershipSupersession`
- `RoleOccupancySupersession`

Each relationship identifies its predecessor, established successor, project, reason, source/provenance, actor context and occurrence/record times. Predecessor and successor are separate one-to-one relationships, allowing a linear chain while preventing duplicate predecessor/successor branches. Self-reference, cross-project, cross-individual and circular relationships are rejected. A lifecycle event cannot move to Superseded without its exact matching relationship. A relationship cannot be treated as evidence for a replacement that has not been established.

### 2.4 C5-TR-04 — Lifecycle source provenance

Lifecycle transition services no longer copy the stable membership/role appointment source into later lifecycle events. Each event records one of:

- `event_specific_source`;
- `explicit_source_reuse`;
- `missing`.

An explicit source-reuse declaration is retained separately from an event-specific source reference. Missing provenance remains visible as missing; it is not silently inherited. Initial commencement/appointment events retain the source that established the original record.

### 2.5 C5-TR-05 — Concurrency evidence

Membership and role transition services now acquire a transaction-scoped parent-row lock before reading the latest lifecycle event and allocating the next sequence. Event creation remains atomic, revalidates the transition against the locked latest state and is protected by the existing per-parent unique sequence constraint. The PostgreSQL test suite includes concurrent membership and role transition exercises.

### 2.6 C5-TR-06 — Project-isolation integrity boundaries

Migration `history.0014_c5_impl_02r_membership_role_remediation` adds PostgreSQL triggers for:

- RoleOccupancy to optional ProjectMembership project/individual consistency;
- ProjectMembershipEvent and RoleOccupancyEvent parent/project consistency;
- event actor account-binding project/account/identity consistency;
- membership and role supersession project/individual consistency;
- superseded lifecycle event to its exact supersession predecessor relationship;
- immutability of ProjectMembership and RoleOccupancy project/individual identity fields and RoleOccupancy membership context;
- immutability of IndividualAccountBinding project, individual and immutable account-subject identity fields.

These checks complement model validation. They are relational integrity controls, not a claim of database-administrator-proof tamper resistance.

## 3. Verification coverage map

The following map links the accepted criteria groups to implemented controls and test evidence. Individual criteria remain subject to the full pass conditions in the approved remediation definition; a passing CI run alone does not grant technical acceptance.

| Criteria | Implementation evidence | Verification evidence |
|---|---|---|
| TR01-AC01–AC10 | Event time-quality fields, original source representation, timezone context, explicit bounds/inclusivity, separate effective-time quality and conservative reconstruction including occurrence-order conflicts | Date-only, approximate-effective, missing-bound, inclusive/exclusive boundary, late-recording, back-entered occurrence conflict and unresolved-predecessor tests; existing historical reconstruction regressions |
| TR02-AC01–AC10 | Stable actor identity/account-binding references and explicit attribution status; exact-time verified-binding check; no identity inference from account possession | Account-only, unsupported verified assertion, disputed binding and later binding-status change tests |
| TR03-AC01–AC12 | Separate immutable membership/role supersession relationships, one-to-one predecessor/successor and event relationship, cycle/project/individual validation and reconstruction output | Membership and role replacement tests; linear chain, missing replacement, different-individual rejection, cycle and direct PostgreSQL cross-project rejection tests |
| TR04-AC01–AC06 | No lifecycle source inheritance; event-specific source, explicit source-reuse declaration or missing state | Missing-source and explicit-reuse tests; reconstructed provenance output |
| TR05-AC01–AC08 | Transactional parent locks, locked latest-state read, atomic append and unique event sequence | Concurrent membership and role transition tests; invalid transition rollback without sequence consumption and sequence-chain checks |
| TR06-AC01–AC08 | PostgreSQL triggers and foreign-key/unique constraints for project-scoped relations and actor bindings | Direct SQL bypass tests against PostgreSQL for project, individual, membership, supersession and account-subject integrity |

## 4. Mandatory combined scenarios

| Scenario | Required demonstration | Test coverage |
|---|---|---|
| C5R-X01 | Approximate/date-only membership event and account-only actor preserve uncertainty | Date-only suspension and account-only actor test |
| C5R-X02 | Role appointment supersession preserves both identities and explicit replacement relationship | Role supersession test |
| C5R-X03 | Reinstatement with separately declared source reuse does not inherit source silently | Lifecycle provenance test |
| C5R-X04 | Concurrent membership and role transitions do not create duplicate sequence or invalid lifecycle chains | PostgreSQL concurrency tests |
| C5R-X05 | Cross-project role supersession is rejected by database integrity controls | Direct PostgreSQL role-supersession test |
| C5R-X06 | Later account-binding dispute/revocation does not rewrite the actor attribution snapshot | Disputed binding and later revocation test; separate positive verified-binding snapshot test |
| C5R-X07 | As Now Understood includes a reliably earlier event recorded after the query time, while As Known Then does not | Two-view late-recording test |
| C5R-X08 | Uncertain predecessor chronology prevents a later event from producing an unsupported definite status | Unresolved predecessor chronology test |

## 5. Changed application and test files

- `backend/apps/history/membership.py`
- `backend/apps/history/migrations/0014_c5_impl_02r_membership_role_remediation.py`
- `tests/test_c5_impl_02r_remediation.py`

Existing C5-IMPL-02 membership/role tests remain in the full regression suite.

## 6. Verification protocol and current result

The latest candidate head recorded above has completed both push and pull-request CI. Both runs tested the same exact head and completed all required workflow stages:

1. Django system check.
2. Migration consistency check (`makemigrations --check --dry-run`).
3. PostgreSQL 17 migration application.
4. Django HTTP/database health smoke test.
5. Full pytest regression suite, including the C5R-specific tests.
6. Review of the resulting run and test logs.

**Latest-head evidence**

- Push workflow run **47171376584** (run #299): success.
- Pull-request workflow run **47171385870** (run #300): success.
- Tested head: `1e6fce24201af9d23cddaee0aeaf0e670f277981`.
- Each run: **287 passed, 0 failed, 0 skipped**.
- Django system check: passed.
- Migration consistency check: `No changes detected`.
- PostgreSQL 17 migrations, including `history.0014_c5_impl_02r_membership_role_remediation`: passed.
- Django/database health smoke test: passed.

Earlier failed candidate runs were retained and corrected before this final verification. These included migration SQL dollar-quoting, imprecise-time fixture provenance, and reconstruction UUID serialization assertions. They are not represented as passing runs. The latest-head result above supersedes those candidate runs for current verification.

## 7. Explicit limitations

- The membership/role records still have no public administration API.
- This increment does not implement project-wide HIS-01.D reconstruction or HIS-01.E export verification.
- PostgreSQL triggers enforce the stated relational integrity boundaries; they do not prevent a privileged database administrator from disabling triggers or altering database objects.
- Application-level immutable-history guards remain bypassable by privileged direct database operations where no specific database guard is stated.
- No project-specific approval matrix, authority grant or delegation instrument is created by this work.
- No stable human identity is inferred from a login account, mutable username or display name.
- No uncertain time or replacement is promoted to an assumed historical fact.

## 8. Governance

- C5-IMPL-02.R definition: **Approved under AD-8**.
- C5-IMPL-02.R implementation: **implemented and CI-verified at the stated head**.
- C5-IMPL-02 technical acceptance: **not granted**.
- C5-IMPL-02.R technical acceptance: **not granted**.
- Follow-up technical review: **completed; recommendation to proceed to Project Owner acceptance assessment**.
- Project Owner acceptance assessment: **pending**.
- PR #17: **open, draft and unmerged**.
- Merge authorisation: **not granted**.
- HIS-01: **NOT PASSED**.
- HIS-02: **NOT PASSED**.
- P5-T01: **BLOCKED**.
- MVP acceptance criteria: **unchanged**.
- MVP readiness: **UNESTABLISHED**.

AD-5's independent-review waiver was limited to C5-IMPL-01.R and does not extend to C5-IMPL-02.R. No approval, acceptance or merge status is inferred from implementation or CI completion.
