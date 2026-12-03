# C5-IMPL-02 — CI Verification Record

**Work package:** HIS-01.C.5 / C5-IMPL-02 — Membership and Role History  
**Repository:** `Seek-Techs/aec-workflow-engine`  
**PR:** [#17 — Implement C5-IMPL-02 membership and role history](https://github.com/Seek-Techs/aec-workflow-engine/pull/17)  
**Branch:** `implementation/c5-impl-02-membership-role-history`  
**Exact tested PR head:** `32ed1d7f03d42c481f98ca63ec64b532cb7e70d5`  
**Base `main`:** `4c1e8728d76a2ae6ad69f634e4de4072202d783b`  
**Verification status:** PASS for the recorded CI checks and test suite; technical review and owner acceptance remain pending.

## 1. Exact candidate and workflows

| Item | Push workflow | Pull-request workflow |
|---|---|---|
| Workflow | Django foundation CI | Django foundation CI |
| Run ID | [47146840614](https://github.com/Seek-Techs/aec-workflow-engine/actions/runs/47146840614) | [47146853466](https://github.com/Seek-Techs/aec-workflow-engine/actions/runs/47146853466) |
| Run number | 187 | 188 |
| Event | `push` | `pull_request` |
| Head SHA | `32ed1d7f03d42c481f98ca63ec64b532cb7e70d5` | `32ed1d7f03d42c481f98ca63ec64b532cb7e70d5` |
| Conclusion | **success** | **success** |
| Tests collected | 259 | 259 |
| Tests passed | **259** | **259** |
| Failed | 0 | 0 |
| Skipped | 0 | 0 |

Both workflows ran against the final PR head recorded above. These are the verification results for the final candidate; earlier runs against earlier commits are not substituted for them.

## 2. Completed checks

Both workflows completed all of the following steps successfully:

1. PostgreSQL container initialisation.
2. Repository checkout and Python environment setup.
3. Dependency installation.
4. Django system check — passed.
5. Migration consistency check using `makemigrations --check --dry-run` — passed; no changes detected.
6. PostgreSQL migration execution, including `history.0013_c5_membership_role_history` — passed.
7. Django startup and database health smoke test — passed.
8. Full pytest regression suite — **259 passed, 0 failed, 0 skipped**.
9. Workflow cleanup and container stop — completed.

The CI workflow uses PostgreSQL 17.

## 3. Test coverage in this increment

The 16 focused tests in `tests/test_c5_membership_role_history.py` cover:

- stable membership identity and immutable lifecycle events;
- membership commencement, suspension, reinstatement and terminal-state handling;
- invalid and cross-project membership events;
- role occupancy without assuming a membership prerequisite;
- optional membership consistency by project and individual;
- role appointment lifecycle and immutable event history;
- cross-project role event rejection;
- As Known Then versus As Now Understood for a late-recorded event;
- unknown occurrence time and explicit incomplete/unresolved history;
- future effective time;
- an event recorded before T but occurring after T not changing the state at T;
- imported-source attribution and source-time context;
- atomic rollback when initial event creation fails;
- offset-aware query-time and explicit-view requirements.

The remaining tests are the existing repository regression suite. All fixtures are synthetic and labelled ILLUSTRATIVE.

## 4. Initial failed run and correction

The first candidate run, `47145893340`, collected 256 tests and reported 1 failed / 255 passed. The failure was in the new test's assertion: an event with unknown occurrence time was correctly returned as unresolved rather than as a chronologically included event. The reconstruction response was made explicit through `unresolved_events` and `unresolved_event_count`, and the test was corrected to assert that contract.

The subsequent PR and push workflows on the then-current head `d1e7d713d7e7d89caee342511873b382772ee1a8` passed 257/257. A further boundary correction ensured an event recorded before T but occurring after T cannot change the reconstructed state at T. The intermediate head `91df5c7257c60aeb7739c39e33350a1439d2a9a7` passed 258/258. The final exact head `32ed1d7f03d42c481f98ca63ec64b532cb7e70d5`, which added RoleOccupancy identity immutability, terminal-transition protection and late-recorded role reconstruction coverage, was verified by both workflows above with 259/259 passing.

The initial failed run is retained in this record and is not represented as a passing result.

## 5. Verification conclusion and limitations

**Conclusion:** the exact C5-IMPL-02 candidate passed the recorded Django checks, migration consistency, PostgreSQL 17 migration execution, database health smoke test and full automated regression suite in both push and pull-request workflows.

This is implementation execution/CI evidence only. It is not a technical review conclusion, independent review, Project Owner technical acceptance, merge authorisation or HIS-01 acceptance.

Known limitations remain those documented in `docs/implementation/C5-IMPL-02-MEMBERSHIP-ROLE-HISTORY-IMPLEMENTATION.md`, including model-level rather than database-level immutability/project-consistency enforcement; no public membership/role API; opaque organisation UUID references; no stable IndividualIdentity attribution for event actors beyond the existing actor-account/display snapshot; and record-level rather than project-wide historical reconstruction.

## 6. Governance status

- C5-IMPL-02 implementation candidate: **implemented and CI-verified for the stated scope**.
- Technical review: **pending**.
- Independent review: **not recorded**.
- Project Owner technical acceptance: **not granted**.
- PR #17: **open, draft, unmerged**.
- Merge authorisation: **not issued**.
- C5-IMPL-01 and C5-IMPL-01.R acceptance: unchanged and limited to those increments.
- HIS-01: **NOT PASSED**.
- HIS-02: **NOT PASSED**.
- P5-T01: **BLOCKED**.
- Acceptance criteria: **unchanged**.
- Overall MVP readiness: **unestablished**.
