# C5-IMPL-02.R — CI Verification Record

**Parent PR:** [#17 — Implement C5-IMPL-02 membership and role history](https://github.com/Seek-Techs/aec-workflow-engine/pull/17)  
**Implementation branch:** `implementation/c5-impl-02-membership-role-history`  
**Tested source head:** `1e6fce24201af9d23cddaee0aeaf0e670f277981`  
**Verification date:** 3 December 2026  
**Scope:** C5-TR-01 through C5-TR-06 and C5R-X01 through C5R-X08  
**Result:** PASS — both required workflows passed on the same exact source head

## 1. Latest-head CI results

| Check | Push workflow | Pull-request workflow |
|---|---|---|
| Run ID | [47171376584](https://github.com/Seek-Techs/aec-workflow-engine/actions/runs/47171376584) | [47171385870](https://github.com/Seek-Techs/aec-workflow-engine/actions/runs/47171385870) |
| Run number | 299 | 300 |
| Tested source SHA | `1e6fce24201af9d23cddaee0aeaf0e670f277981` | `1e6fce24201af9d23cddaee0aeaf0e670f277981` |
| Workflow conclusion | Success | Success |
| Django system check | Passed | Passed |
| Migration consistency | `No changes detected` | `No changes detected` |
| PostgreSQL 17 migrations | Passed | Passed |
| Django/database health smoke test | Passed | Passed |
| Full pytest suite | **287 passed, 0 failed, 0 skipped** | **287 passed, 0 failed, 0 skipped** |

Both workflows applied migration `history.0014_c5_impl_02r_membership_role_remediation` successfully.

## 2. Remediation-specific verification

The full suite includes the new module `tests/test_c5_impl_02r_remediation.py`, in addition to the existing C5-IMPL-02 and identity-foundation regression suites.

Coverage includes:

- Exact, approximate, date-only and unknown event-time handling.
- Explicit source representation, timezone context, bounded intervals and inclusive/exclusive boundaries.
- Separate effective-time precision.
- As Known Then and As Now Understood reconstruction.
- Unresolved predecessor chronology and back-entered occurrence-sequence conflict handling.
- Account-only, disputed and positively verified actor attribution.
- Preservation of actor identity and binding context after later binding revocation.
- Explicit membership and role supersession, linear replacement chains, missing successor rejection, cross-individual rejection, cycle rejection and reconstructed successor identity.
- Event-specific source provenance, explicit source reuse and missing provenance.
- Concurrent membership and role transitions, unique sequence allocation and transaction rollback.
- PostgreSQL direct-write rejection for project/individual mismatches, invalid supersession, unverified identity assertion and immutable account-subject context.

The eight mandatory combined scenarios C5R-X01 through C5R-X08 are represented in the test module.

## 3. Candidate correction history

Intermediate candidate failures were retained and corrected. They are not represented as passing results:

| Candidate run | Observed issue | Correction |
|---|---|---|
| 47169006426 | PostgreSQL function dollar-quoting error in migration SQL | Corrected the PL/pgSQL function delimiters and reran migration verification |
| 47169548496 | Three imprecise-time fixture/boundary assertions failed | Corrected date-only source timezone and lower-boundary test setup |
| 47169859479 | C5R-X01 fixture omitted the required source timezone | Added the timezone to the source-time context |
| 47171136372 | One reconstruction assertion exposed UUID serialization inconsistency | Serialized actor identity and binding references consistently as strings |

The final successful runs 47171376584 and 47171385870 tested the corrected source head shown above. Earlier candidate results do not substitute for these latest-head results.

## 4. Scope and governance

CI demonstrates that the candidate code passes the recorded automated checks. It does not by itself establish:

- independent professional review;
- Project Owner technical acceptance;
- acceptance of C5-IMPL-02;
- acceptance of C5-IMPL-02.R;
- merge authorisation;
- HIS-01 or HIS-02 acceptance;
- P5-T01 completion or MVP readiness.

PR #17 remains open, draft and unmerged. No merge authorisation has been issued. AD-8 remains the controlling implementation scope and does not authorise any excluded workstream.
