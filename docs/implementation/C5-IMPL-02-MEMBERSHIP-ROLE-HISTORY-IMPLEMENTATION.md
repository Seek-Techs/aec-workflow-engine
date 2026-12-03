# C5-IMPL-02 — Membership and Role History Implementation Record

**Work package:** HIS-01.C.5 / C5-IMPL-02  
**Repository:** Seek-Techs/aec-workflow-engine  
**Base:** `main` at `4c1e8728d76a2ae6ad69f634e4de4072202d783b`  
**Branch:** `implementation/c5-impl-02-membership-role-history`  
**Status:** Implemented and CI-verified for stated scope; technical review and owner acceptance pending  
**Controlling scope:** HIS-01-C5-IMPLEMENTATION-PLAN-v0.1 §13, C5-IMPL-02

## 1. Scope delivered in this increment

This increment implements only:

- stable `ProjectMembership` identities;
- append-only membership lifecycle events;
- stable `RoleOccupancy` identities;
- append-only role-occupancy lifecycle events;
- optional organisation context;
- optional, project/individual-consistent membership association on a role occupancy;
- explicit source references and source-time context;
- per-parent deterministic lifecycle event sequencing;
- individual-record reconstruction under `as_known_then` and `as_now_understood`;
- project-scope, immutable-history and unknown-time tests.

It does not implement authority grants, grant scope, delegation, authority verification, AuthorityExercise, decision integration, project-wide HIS-01.D, export verification or multi-party approval.

## 2. Domain separation and safe behaviour

- ProjectMembership is dated project participation, not application permission or approval authority.
- RoleOccupancy is a sourced role fact, not an approval grant.
- A role occupancy may exist without a ProjectMembership record. The design does not impose a universal membership prerequisite.
- Where a membership is supplied as role context, project and individual identity must match.
- Organisation identifiers are opaque project/source references; this increment does not create an Organisation directory or infer organisation membership.
- Role code and role label are stored as sourced appointment facts. Current account profile labels are not used to infer historical role occupancy.
- Stable identity records and lifecycle events cannot be updated or deleted through ordinary model methods.
- Lifecycle transitions are appended with actor-account snapshot, actor kind, source reference, occurrence/record times and effective time.
- Unknown occurrence/effective time is not substituted with record time; reconstruction reports incomplete coverage.
- The two historical views are implemented for one membership or one role occupancy only. This is not a project-wide historical query.

## 3. Implemented records

| Record | Responsibility |
|---|---|
| `ProjectMembership` | Stable project/individual participation identity, optional organisation and source reference. |
| `ProjectMembershipEvent` | Commencement, suspension, reinstatement, ending or supersession event with per-membership sequence. |
| `RoleOccupancy` | Stable project/individual/role appointment identity, optional organisation, optional consistent membership link and source reference. |
| `RoleOccupancyEvent` | Appointment, suspension, reinstatement, ending or supersession event with per-role sequence. |

The event models reuse `HistoricalEventMixin` and preserve `occurred_at`, server-assigned `recorded_at`, `time_quality`, actor account/display snapshot, source reference and project scope. Additional fields preserve effective time, event payload and source-time context.

## 4. Services and reconstruction

- `start_project_membership` creates the membership and initial commencement event atomically.
- `record_project_membership_transition` appends a validated membership lifecycle event.
- `start_role_occupancy` creates the role appointment and initial appointment event atomically.
- `record_role_occupancy_transition` appends a validated role lifecycle event.
- `reconstruct_project_membership` reconstructs one membership's state at an offset-aware instant.
- `reconstruct_role_occupancy` reconstructs one role occupancy's state at an offset-aware instant.

For As Known Then, event record time is the inclusion boundary. For As Now Understood, reliable occurrence time is the inclusion boundary and later record time is displayed. Effective time is evaluated separately. Both boundaries are inclusive. Unknown chronology produces incomplete coverage rather than an inferred state.

## 5. Migration and tests

Migration: `history.0013_c5_membership_role_history`.

The focused test module is `tests/test_c5_membership_role_history.py`. It covers immutable identities/events, lifecycle sequencing and invalid transitions, project-scope checks, optional membership association, historical two-view back-entry behaviour, unknown occurrence time, future effective time, source-time context, atomic initial creation and offset-aware query validation.

All identities, appointments, sources and event records in tests are synthetic and labelled ILLUSTRATIVE. They do not establish real project membership, role appointment or authority.

## 6. Known limitations

- Model-level immutability and project-consistency checks are not database-tamper-proof and do not yet use composite foreign keys/triggers.
- No project-wide membership/role query endpoint is implemented.
- No public membership/role administration API or production access policy is included.
- Organisation identifiers are opaque UUID references; organisation records and directory verification are outside this increment.
- Actor attribution follows the existing historical mixin's account, actor-kind and display-name snapshot. This increment does not establish a stable actor IndividualIdentity from account possession.
- Source-time context is preserved as supplied; this increment does not define a universal source timezone/date-only interpretation policy.
- Effective status reconstruction is bounded to the individual record and the implemented lifecycle events. It is not the full HIS-01 historical engine.

## 7. Verification and governance

The exact PR head `91df5c7257c60aeb7739c39e33350a1439d2a9a7` passed both push workflow 47146340796 and pull-request workflow 47146351110. Each completed Django checks, migration consistency, PostgreSQL 17 migrations, database health smoke test and the full regression suite: 258 passed, 0 failed, 0 skipped. Full evidence is recorded in `docs/validation/C5-IMPL-02-CI-VERIFICATION.md`.

Technical review and Project Owner acceptance remain pending. No merge or acceptance is claimed.

The following remain unchanged:

- WP-02 conceptual baseline remains frozen.
- HIS-01 and HIS-02 remain NOT PASSED.
- P5-T01 remains BLOCKED.
- Acceptance criteria remain unchanged.
- MVP readiness remains unestablished.
- C5-IMPL-01 and C5-IMPL-01.R acceptance does not extend to C5-IMPL-02.
- Technical acceptance and merge authorisation for C5-IMPL-02 remain separate owner decisions.
