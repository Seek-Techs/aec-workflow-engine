# C503-WP03 — Technical Acceptance Assessment

**Assessment:** WP03-TA-01  
**Date:** 15 December 2026  
**Evidence package:** [WP03 Technical Acceptance Evidence Package](WP03-TECHNICAL-ACCEPTANCE-EVIDENCE-PACKAGE-2026-12-15.md)  
**Implementation head assessed:** `9ee0c1c431413ef35fa267e499409350e80b676a`  
**Merged implementation commit:** `ecb9e0ed02cb676154c49ef96aff34d3915c4d38`  
**Assessment status:** COMPLETED — NOT ACCEPTED  
**Decision authority:** Technical assessment only; Project Owner acceptance remains separate.

---

## 1. Decision

**WP03 TECHNICAL ACCEPTANCE: NOT GRANTED.**

The implementation is delivered and merged, Gatty1 approved the exact implementation head, and CI run #428 passed with 352 tests on PostgreSQL 17.12. These are positive implementation and quality-control signals.

They are not sufficient for technical acceptance because the frozen WP03 verification matrix requires specific evidence that is not present in the current execution record. In particular:

1. WP03-HARM-03 has no dedicated unrestricted-scope negative/positive semantic fixture.
2. WP03-HARM-09 has no demonstrated repeatable source resolution against an earlier immutable revision after later revisions/schema versions exist.
3. WP03-HARM-12 is not met because T31-A–T31-G are not individually evidenced against their exact direct-PostgreSQL oracles.
4. Migration MIG-04 populated-database upgrade and complete MIG-08 rollback/recovery cases are not demonstrated.
5. Recovered WP03-T01–T17 lack a filed per-ID execution register, and the negative scope-boundary inventory is incomplete.

The conclusion is a verification-evidence failure, not a finding that the merged implementation is necessarily defective. The identified gaps must be tested and dispositioned before acceptance can be reconsidered.

## 2. Assessment basis

The assessment uses:
- Frozen WP03 design v0.2 and verification matrix v0.2.
- Merged implementation PR #33 and exact reviewed head.
- CI run #428 and its successful PostgreSQL-backed job steps.
- Focused WP03 test source and WP01/WP02 regression test source.
- Migration 0017 and its reverse guard.
- The submitted evidence package WP03-TAEP-01.

No unrecovered WP03-AC13–18, WP03-T18–40 or OQ-WP03-01–10 has been inferred or reconstructed.

## 3. Gate assessment

| Gate | Assessment | Reason |
|---|---|---|
| Implementation delivered and merged | **PASS** | PR #33 merged; exact merge and head SHAs recorded. |
| Independent implementation review | **PASS** | Gatty1 approved exact implementation head; no inline review threads. |
| CI and fresh PostgreSQL migration | **PASS** | CI #428 success; Django check, migration check, migration execution, health smoke test and 352 tests passed. |
| WP03-HARM-01–12 | **PARTIAL / NOT ACCEPTED** | HARM-06 and HARM-11 pass; HARM-03 and HARM-09 not tested; remaining obligations are partial; HARM-12 blocked by T31 evidence. |
| TECH-01 T31-A–T31-G | **NOT ACCEPTED** | Relevant foundation protections exist, but the exact seven direct-PostgreSQL cases are not separately demonstrated. |
| Migration MIG-01–08 | **PARTIAL / NOT ACCEPTED** | Fresh migration and graph checks pass; populated upgrade, complete preservation comparison and all reverse-guard scenarios remain outstanding. |
| WP01/WP02 regression | **PASS WITH EVIDENCE LIMITS** | Relevant regression tests pass; no complete populated-database preservation report. |
| WP03 exclusions / boundary | **PARTIAL** | Exclusions are in design; a bounded negative model/API/service inventory has not been filed. |
| Recovered WP03-T01–T17 | **PARTIAL** | Tests cover several allocated behaviours, but no complete per-ID execution register is filed. |
| Technical acceptance evidence completeness | **FAIL** | Mandatory frozen obligations remain without full evidence. |

## 4. Blocking findings

### TA-B01 — HARM-03 unrestricted-scope semantics

**Severity:** BLOCKING  
**Finding:** The current tests do not explicitly prove that a NULL schema pin, empty typed-scope collection or empty WP02 source JSON cannot be interpreted as unrestricted scope.  
**Required action:** Add and execute the negative semantic fixtures and, only if the accepted schema expressly supports it, a positive explicit unrestricted-scope fixture.  
**Closure evidence:** Test IDs, expected/actual results, exact commit and PostgreSQL-backed CI output.

### TA-B02 — HARM-09 exact historical source resolution

**Severity:** BLOCKING  
**Finding:** Existing pointer tests establish pointer parsing and revision association but do not demonstrate that a pointer remains bound to the exact original revision after a later grant revision or newer schema is registered.  
**Required action:** Add a test with an original revision/source JSON value, a later revision and a newer schema. Resolve the original revision/field/pointer before and after the later records exist and assert the original value and identity are unchanged.  
**Closure evidence:** Exact revision IDs, field, pointer, values, repeat retrieval and CI output.

### TA-B03 — TECH-01 T31-A–T31-G direct PostgreSQL evidence

**Severity:** BLOCKING  
**Finding:** The frozen matrix requires seven specific direct PostgreSQL operations. Current tests demonstrate related whole-row triggers and digest checks but do not separately exercise every required operation and oracle.  
**Required action:** Implement and execute T31-A through T31-G individually:
- A: direct update of `comparison_semantics_version`;
- B: direct update of `definition`;
- C: direct delete of a registered schema version;
- D: independent digest recomputation over canonicalised `definition` only and confirmation that semantics version remains separate;
- E: newer schema version with earlier grant/scope rows remaining pinned to the exact earlier version;
- F: complete retrieval of version ID, definition, semantics version and digest;
- G: direct update of the grant revision's schema pin.

For rejected mutations, capture SQLSTATE/error and prove the stored value/row remains unchanged. Preserve the approved WP01 digest algorithm; do not introduce a composite fingerprint.  
**Closure evidence:** Seven separately identified test records, PostgreSQL version, tested commit, direct SQL, expected/actual result and CI run.

### TA-B04 — Populated migration upgrade and recovery

**Severity:** BLOCKING  
**Finding:** CI proves fresh PostgreSQL migration. Current test evidence does not prove a representative populated upgrade or all reverse-guard branches.  
**Required action:**
1. Run an upgrade from the accepted predecessor schema with representative WP01/WP02, identity, membership, role, decision and snapshot data.
2. Record before/after row counts and exact key-field comparisons.
3. Exercise empty-table rollback using the migration executor.
4. Separately insert only a WP03 EvidenceLink and prove the reverse guard raises before reverse DDL.
5. Retain the existing populated-WP03-row guard test and document forward recovery.
**Closure evidence:** Reproducible migration test report, PostgreSQL version, migration state and row-preservation comparison.

### TA-B05 — Complete test-ID and boundary traceability

**Severity:** BLOCKING  
**Finding:** The test source contains substantial coverage, but the evidence package does not establish a complete one-to-one execution record for every recovered WP03-T01–T17 obligation. Nor does it contain the full negative inventory for excluded capabilities.  
**Required action:** File a per-ID register mapping each recovered WP03-T01–T17 ID to exact test function(s), fixture, tested commit and CI result. Add a bounded source/API/service inventory confirming WP03 has not introduced excluded evaluator, delegation, lifecycle, decision/snapshot, reconstruction/export or multi-party approval behaviour. Keep unrecovered IDs visibly unrecovered.  
**Closure evidence:** Completed traceability register and reviewer disposition.

## 5. Non-blocking / partial findings requiring closure

The following areas have positive evidence but need the exact additional evidence specified in WP03-TAEP-01:
- HARM-01 and HARM-02: direct missing-pin and explicit mixed-revision cases.
- HARM-04 and HARM-10: clarify and test the non-operative unresolved boundary without claiming an evaluator that WP03 does not implement.
- HARM-05: explicit before/after comparison of original assertion source/provenance/attribution/time fields.
- HARM-07: complete per-relationship valid and invalid project/revision/schema/missing-target matrix.
- HARM-08 and DD-07: complete shared RFC 6901 vector parity corpus.
- DD-01: full materiality outcome and latest-resolution transition matrix.
- MIG-03 and MIG-07: populated upgrade and preservation comparison.
- WP03-T15 and WP03-T17: migration and boundary evidence.

These may be closed alongside the blocking findings, but must not be marked passed by inference from neighbouring tests.

## 6. Acceptance criteria disposition

The implementation is acceptable as a merged implementation candidate for continued verification. It is **not technically accepted** under the frozen WP03 evidence requirements.

The following statuses remain distinct:

- **Implementation delivered:** YES.
- **Implementation PR merged:** YES.
- **Independent review approved:** YES.
- **CI run #428 passed:** YES.
- **WP03 technical acceptance:** NO.
- **WP03 production acceptance:** NO.
- **Complete C5-MIG-04 acceptance:** NO.
- **Wider MVP v3 Phase 4 acceptance:** NO.

This assessment does not authorise production deployment, data migration into a production environment, or closure of the wider HIS-01 workstream.

## 7. Required next action

Create a focused verification-remediation increment against the merged implementation. It should add only the missing tests and evidence records identified in TA-B01–TA-B05 and the partial findings above. Preserve the frozen design unless a genuine defect is discovered; any design change must go through controlled change review rather than being silently introduced as a test fix.

After remediation:
1. Run the full relevant PostgreSQL test suite.
2. Update WP03-TAEP-01 with exact execution evidence.
3. Obtain independent technical review of the remediation head.
4. Re-run this technical acceptance assessment against the new exact head.
5. Submit the resulting recommendation to the Project Owner for a separate acceptance decision.

---

**Final assessment:** **NOT ACCEPTED — VERIFICATION GAPS REMAIN.**  
The result is deliberately limited to technical acceptance of C503-WP03. It neither reverses the successful implementation delivery nor implies a conclusion about the broader MVP v3 Phase 4 baseline.
