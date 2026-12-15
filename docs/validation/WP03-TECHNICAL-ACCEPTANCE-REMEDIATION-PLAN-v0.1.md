# C503-WP03 — Technical Acceptance Remediation Plan

**Plan ID:** WP03-TARP-01  
**Version:** 0.1  
**Date:** 15 December 2026  
**Status:** Prepared for Project Owner review  
**Baseline assessment:** WP03-TA-01 — COMPLETED / NOT ACCEPTED  
**Baseline evidence package:** WP03-TAEP-01  
**Implementation baseline:** PR #33 merge `ecb9e0ed02cb676154c49ef96aff34d3915c4d38`  
**Design baseline:** PR #31 merge `0680a93c1c729b6508e0c90c86c6a05454792f46`

---

## 1. Purpose

This plan controls the verification-remediation work required to address the five blocking findings TA-B01 through TA-B05 recorded in WP03-TA-01.

The objective is to produce complete, reproducible, independently reviewable evidence against the frozen WP03 design and verification matrix. It is not an approval to redesign WP03, expand its scope, deploy it to production, or grant technical acceptance.

**Mandatory sequencing rule:** No new WP03 technical acceptance assessment may begin until TA-B01, TA-B02, TA-B03, TA-B04 and TA-B05 have each met their stated closure conditions, the required supporting partial findings have been dispositioned, and the independent reviewer has confirmed that the remediation evidence package is complete.

A passing general CI run, implementation review, or code inspection does not by itself close any finding. Each finding requires its own evidence record and oracle.

## 2. Governing baseline and constraints

The remediation shall use:

1. Frozen WP03 design v0.2 and its accepted design decisions DD-01–DD-07.
2. Frozen WP03 verification and traceability matrix v0.2.
3. WP03-TAEP-01 and WP03-TA-01, both merged through PR #34.
4. The merged implementation baseline from PR #33.
5. The recovered WP03-T01–T17 identifiers only.

The following controls apply:

- Preserve the frozen design and implementation semantics unless testing demonstrates a genuine defect.
- A test must not be weakened, re-labelled or made vacuous to obtain a pass.
- Do not infer or reconstruct WP03-AC13–18, WP03-T18–T40 or OQ-WP03-01–10. Keep these source identifiers visibly unrecovered.
- Preserve the WP01 `canonical_sha256` calculation over canonicalised `ScopeSchemaVersion.definition`. Do not introduce a composite fingerprint or move `comparison_semantics_version` into the digest.
- Do not claim evaluator-level behaviour where WP03 contains no evaluator. Test the actual WP03 boundary and record the evaluator exclusion.
- No automatic backfill, source JSON rewrite, inferred typed scope, or destructive migration rollback.
- Any necessary design or production-code change must be identified explicitly and routed through the applicable controlled change review before implementation.
- Test fixtures representing authority instruments or approvals must be labelled ILLUSTRATIVE.
- Record the exact tested commit, PostgreSQL version, command, test identifier, expected result, actual result, outcome and CI run for each execution.

## 3. Ownership and accountability

Ownership is assigned by role because the current source record does not establish named individual allocations for every remediation activity.

| Role | Accountability |
|---|---|
| **Remediation Lead** | Coordinates the work package, maintains the blocker register, confirms scope, assembles the evidence package and proposes closure. Must not self-certify independent review. |
| **Implementation Engineer** | Adds or corrects tests and, only where a verified defect exists, proposes the minimum necessary code correction. Records exact test functions and commit references. |
| **Database / Migration Test Owner** | Owns direct PostgreSQL attack tests, migration-executor scenarios, SQLSTATE/error capture and before/after data-preservation comparisons. |
| **QA / Evidence Coordinator** | Maintains per-test execution records, CI links, raw output, expected/actual oracles, traceability and evidence-package integrity. |
| **Independent Technical Reviewer** | Reviews the exact remediation head and evidence, challenges test adequacy, verifies each closure condition and records PASS / PARTIAL / FAIL. Gatty1 is the previously nominated WP03 reviewer, subject to continued availability and explicit assignment. |
| **Project Owner** | Confirms the remediation scope and any proposed design change; decides any separate Project Owner acceptance after a fresh technical assessment. The Project Owner does not replace the independent technical reviewer. |

One person may perform more than one delivery role where appropriate, but the Implementation Engineer must not be the sole verifier of their own remediation. The independent review must be attributable to a distinct reviewer.

## 4. Blocking findings and closure requirements

### TA-B01 — HARM-03: No inferred unrestricted scope

**Finding from WP03-TA-01:** The submitted tests do not prove that a NULL schema pin, an empty typed-scope collection, or empty WP02 source JSON cannot be interpreted as unrestricted scope.

**Accountable owner:** Remediation Lead  
**Execution owners:** Implementation Engineer; QA / Evidence Coordinator  
**Independent verifier:** Independent Technical Reviewer

**Required evidence and work:**

1. Add a named negative fixture for a revision with a NULL schema pin and no typed-scope records. Demonstrate that this state does not yield or represent unrestricted scope.
2. Add a named negative fixture for an empty typed-scope collection. Demonstrate that absence of typed rows is not treated as an unrestricted grant.
3. Add a named negative fixture for empty WP02 source JSON. Demonstrate that an empty source object does not establish absence of conditions or unrestricted scope.
4. Add a positive explicit-unrestricted fixture only if the frozen schema expressly supports an unrestricted representation. The fixture must use the exact pinned schema and an explicit schema-defined representation. If no such representation exists, record the positive case as NOT APPLICABLE with the relevant schema evidence; do not invent a new representation.
5. Assert the exact result at the actual WP03 model/service boundary. Do not claim an evaluator decision or scope-match result, because an evaluator is outside WP03.
6. Preserve the original source JSON and schema-pin values during each negative case; include unchanged-state assertions where mutation is attempted.

**Minimum evidence record per case:** Test ID and function; fixture setup; revision ID; schema-pin value; source JSON value; typed-scope row count; expected result; actual result; assertion output; PostgreSQL version where database behaviour is involved; tested commit; CI run.

**Closure conditions:**

- All three required negative cases execute and pass with explicit assertions.
- The positive explicit-unrestricted case is either demonstrated under the frozen schema or formally recorded as not applicable because no such representation is defined.
- No empty or absent state is represented as unrestricted.
- The independent reviewer confirms the tests exercise the frozen semantic rule rather than merely testing a helper in isolation.
- Finding status is recorded as CLOSED — VERIFIED, with evidence references.

### TA-B02 — HARM-09: Exact historical source resolution

**Finding from WP03-TA-01:** Existing pointer tests do not prove that a source pointer remains bound to the exact original grant revision after a later revision or newer schema is registered.

**Accountable owner:** Remediation Lead  
**Execution owners:** Implementation Engineer; QA / Evidence Coordinator  
**Independent verifier:** Independent Technical Reviewer

**Required evidence and work:**

1. Create an ILLUSTRATIVE original grant revision with an identified immutable source JSON value.
2. Record the original grant revision ID, source field name, RFC 6901 pointer and resolved value.
3. Resolve the pointer against the original revision and preserve the complete result.
4. Create a later grant revision with changed source content at the corresponding field/pointer.
5. Register a newer schema version without altering the original schema version or original grant revision.
6. Resolve the original revision/field/pointer again after the later revision and newer schema exist.
7. Assert that the second resolution returns the original revision identity and original value—not the later revision's value and not a value selected by latest-schema lookup.
8. Repeat the retrieval through the supported source-resolution path and demonstrate stable results.
9. Assert that the original revision, source field, pointer and source content remain unchanged.

**Minimum evidence record:** Original and later revision IDs; original and newer schema IDs; source field; pointer; before/after resolved values; exact query/service path; expected/actual results; test function; tested commit; PostgreSQL version; CI run.

**Closure conditions:**

- The test creates the later revision and newer schema after establishing the original result.
- Repeated resolution remains bound to the exact original revision, field and pointer.
- The original value and identity are unchanged.
- No implicit latest-revision or latest-schema substitution occurs.
- The independent reviewer confirms the test would fail if resolution drifted to the later source.
- Finding status is recorded as CLOSED — VERIFIED.

### TA-B03 — TECH-01 / HARM-12: T31-A through T31-G direct PostgreSQL evidence

**Finding from WP03-TA-01:** The frozen verification matrix requires seven individually evidenced direct PostgreSQL operations. Existing generic immutability and digest tests are not substitutes for the exact operations and oracles.

**Accountable owner:** Remediation Lead  
**Execution owners:** Database / Migration Test Owner; Implementation Engineer  
**Evidence owner:** QA / Evidence Coordinator  
**Independent verifier:** Independent Technical Reviewer

**Required evidence and work:**

| ID | Direct PostgreSQL operation / required oracle | Required evidence |
|---|---|---|
| **T31-A** | Direct UPDATE of registered `comparison_semantics_version` is rejected. The persisted value remains unchanged. | SQL statement; SQLSTATE/error; before/after value; row identity; passing test output. |
| **T31-B** | Direct UPDATE of registered `definition` is rejected. The persisted definition and canonical digest remain unchanged. | SQL statement; SQLSTATE/error; before/after definition and digest; passing test output. |
| **T31-C** | Direct DELETE of a registered `ScopeSchemaVersion` is rejected. The row remains retrievable. | SQL statement; SQLSTATE/error; post-attempt row retrieval; passing test output. |
| **T31-D** | Independently recompute the existing digest over canonicalised `definition` only; prove `comparison_semantics_version` remains separate. | Independent calculation, canonical input, expected and stored digest, equality result, separate semantics-version assertion. |
| **T31-E** | Register a newer schema version and prove existing grant revisions and typed scope remain pinned to the exact earlier schema version. | Old/new schema IDs; revision and scope IDs; before/after pin retrieval; proof no pin drift occurred. |
| **T31-F** | Retrieve the complete schema identity from the exact pinned revision: version ID, definition, comparison semantics version and digest. | One explicit retrieval assertion covering all four values and their association with the pinned revision. |
| **T31-G** | Direct UPDATE of a grant revision's `scope_schema_version_id` is rejected. The original pin remains unchanged. | SQL statement; SQLSTATE/error; before/after pin; row retrieval; passing test output. |

**Execution requirements:**

- Each case must have its own stable test identifier and execution record.
- Tests must use direct SQL against PostgreSQL, not only Django model methods or application validators.
- Rejected operations must capture the database error/SQLSTATE and prove unchanged persisted state.
- T31-D must independently reproduce the approved canonicalisation and digest algorithm; do not change the algorithm or include `comparison_semantics_version` in the digest.
- Record the PostgreSQL version and exact tested commit.
- Run the complete relevant PostgreSQL-backed test suite after the individual cases are added.

**Closure conditions:**

- T31-A, T31-B, T31-C, T31-D, T31-E, T31-F and T31-G each have a distinct executed PASS record.
- Every mutation rejection has an unchanged-state oracle.
- T31-D confirms the digest covers canonicalised definition only and semantics version remains separate.
- The complete seven-case set is linked to one identified tested commit and successful CI run.
- The independent reviewer checks the SQL and oracle—not only the test names—and records acceptance of all seven.
- Finding status is recorded as CLOSED — VERIFIED. HARM-12 may then be marked PASS only to the extent that the frozen matrix's complete T31 obligation is satisfied.

### TA-B04 — MIG-04 / MIG-08: Populated migration upgrade and recovery

**Finding from WP03-TA-01:** Fresh PostgreSQL migration is demonstrated, but a representative populated predecessor-schema upgrade and all required rollback/recovery branches are not.

**Accountable owner:** Remediation Lead  
**Execution owners:** Database / Migration Test Owner; Implementation Engineer  
**Evidence owner:** QA / Evidence Coordinator  
**Independent verifier:** Independent Technical Reviewer

**Required evidence and work:**

**A. Populated predecessor-schema upgrade**

1. Establish a reproducible database at the accepted predecessor migration state, immediately before migration 0017.
2. Populate representative existing records for the relevant WP01/WP02 and dependent foundations, including schema versions, authorities, grant revisions, holder-basis records, identity, membership/role data, and relevant decision/snapshot records where present in the accepted predecessor schema.
3. Capture a pre-upgrade inventory: migration state, table row counts, stable primary keys and selected critical field values.
4. Run migration 0017 through Django's migration framework.
5. Capture the same inventory after migration.
6. Compare before/after counts, key sets and selected critical fields. Explicitly identify expected new WP03 tables and their initial state.
7. Confirm existing records were neither silently rewritten nor lost.

**B. Empty-data rollback**

1. Use Django's migration executor to migrate to 0017 and then reverse to the predecessor state while all five WP03 tables contain no rows and no EvidenceLink references a WP03 target type.
2. Assert the reverse completes only under the documented empty-state condition.
3. Record migration state and table state before and after.

**C. EvidenceLink-only rollback guard**

1. Apply migration 0017.
2. Insert a valid WP03-target EvidenceLink without inserting a row into the five WP03 entity tables, using the supported integrity-valid setup.
3. Invoke reverse through Django's migration executor.
4. Assert the guard raises the expected irreversible-migration error before reverse DDL.
5. Prove the WP03 tables, EvidenceLink and migration state remain intact after the blocked reverse.

**D. Existing populated-WP03-row guard**

Retain the existing populated-scope-row guard test and include its exact test reference and output in the remediation evidence package. Do not substitute it for the EvidenceLink-only branch.

**E. Recovery statement**

Document forward recovery as the permitted route after WP03 history exists. Do not perform destructive rollback against populated WP03 history and do not claim data-loss-safe reverse migration beyond the exact tested guard conditions.

**Minimum evidence record:** Predecessor migration identifier; database fixture description; PostgreSQL version; before/after row counts and key-field comparison; migration executor commands; reverse branch tested; SQLSTATE/error or Django exception; migration state; test IDs; tested commit; CI run.

**Closure conditions:**

- A representative populated predecessor database upgrades successfully.
- Before/after comparison demonstrates preservation of the identified pre-existing records and fields.
- Empty-state reverse is exercised through the migration executor and succeeds under the documented guard.
- EvidenceLink-only reverse is blocked before reverse DDL.
- Existing populated-WP03-row reverse guard remains tested and evidenced.
- Forward recovery and rollback limitations are stated accurately.
- MIG-03, MIG-04, MIG-07 and MIG-08 evidence statuses are updated individually; no aggregate PASS by inference.
- The independent reviewer confirms all required migration branches and preservation comparisons.
- Finding status is recorded as CLOSED — VERIFIED.

### TA-B05 — Recovered test-ID execution register and WP03 scope-boundary inventory

**Finding from WP03-TA-01:** The evidence package does not contain a complete per-ID execution register for recovered WP03-T01–T17 and does not provide a complete bounded negative inventory for excluded capabilities.

**Accountable owner:** Remediation Lead  
**Execution owners:** QA / Evidence Coordinator; Implementation Engineer  
**Independent verifier:** Independent Technical Reviewer

**Required evidence and work:**

**A. Per-ID execution register**

1. Reconcile the frozen verification matrix and recovered WP03 source material.
2. Create one register row for each recovered ID WP03-T01 through WP03-T17.
3. For each ID record: requirement/test intent exactly as stated in the recovered source; allocated implementation/test function(s); fixture; expected oracle; actual result; status; exact tested commit; CI run; evidence link; reviewer disposition.
4. Where a test ID has multiple cases, list each case separately under the same recovered ID.
5. Where no matching test exists, record NOT TESTED and the required action. Do not infer coverage from a neighbouring test.
6. Specifically provide the migration evidence for WP03-T15 and boundary evidence for WP03-T17.
7. Preserve unrecovered WP03-T18–T40 and WP03-AC13–18 as unrecovered. Do not create substitute requirements or tests.

**B. Bounded negative scope-boundary inventory**

Inspect and record the actual repository implementation at the remediation head. The inventory must cover at least:

- Authority evaluator or decision-specific scope matching.
- Delegation, sub-delegation and child-grant validation.
- Grant lifecycle event/evaluation functionality.
- AuthorityExercise.
- ReviewDecision modification or decision-basis snapshot integration.
- Per-grant or project-wide historical reconstruction.
- Export verification.
- Multi-party, sequential, concurrent or joint-signature approval.

For each boundary, record the inspected model(s), migration(s), API/view/route(s), service(s), task/command entry points and relevant tests or absence thereof. State the inspection method and exact commit. Distinguish “not found in inspected bounded surface” from a universal claim that no possible route exists.

If an excluded capability is found to have been introduced, stop and raise a scope/design finding. Do not remove or alter it silently.

**Minimum evidence record:** Frozen source/matrix reference; all 17 recovered IDs; test-function links; per-ID result; exact commit and CI; inspection paths; search/inspection method; excluded capability; finding; reviewer disposition; unrecovered-ID statement.

**Closure conditions:**

- All WP03-T01–T17 have one explicit disposition and evidence reference.
- Every PASS maps to an executed test or inspectable artefact meeting its oracle.
- Any NOT TESTED/PARTIAL result is either remediated or explicitly escalated as a blocker; none is silently counted as PASS.
- WP03-T15 and WP03-T17 receive the required migration and boundary evidence.
- The boundary inventory covers every exclusion listed above and is tied to the exact remediation head.
- Unrecovered IDs remain unrecovered.
- The independent reviewer verifies completeness and scope fidelity.
- Finding status is recorded as CLOSED — VERIFIED.

## 5. Supporting partial findings that must also be dispositioned

The five blocking findings are not the only open evidence items in WP03-TA-01. The following partial findings must be closed with evidence or explicitly retained as unresolved blockers before the next technical acceptance assessment. They must not be silently absorbed into TA-B05 or treated as passed because related tests exist.

| Finding / obligation | Required supporting evidence | Accountable owner |
|---|---|---|
| HARM-01 / HARM-02 — exact pin and mixed-revision rules | Direct PostgreSQL missing-pin typed-row rejection; explicit unresolved-only and mixed-revision cases; typed scope on NULL-pinned revision rejected. | Remediation Lead / Implementation Engineer |
| HARM-04 / HARM-10 — unresolved non-operative boundary | Test the actual WP03 blocker/disposition boundary and document that evaluator-level positive-match prevention is outside WP03 because no evaluator exists. No unsupported evaluator claim. | Remediation Lead |
| HARM-05 — original assertion preservation | Before/after full-row snapshot or equivalent stable comparison across original wording, source instrument/version/location, field/pointer, reason, provenance/evidence, actor/attribution quality and occurrence/recording times. | Implementation Engineer / QA |
| HARM-07 — relationship integrity | Complete valid and invalid project/revision/schema/missing-target matrix for each required relationship, with direct PostgreSQL evidence where required by the frozen matrix. | Database Test Owner |
| HARM-08 / DD-07 — RFC 6901 parity | Complete shared vector corpus executed against application and PostgreSQL implementations; record matching resolved values or matching rejection for every vector. | Implementation Engineer / Database Test Owner |
| DD-01 — materiality transitions | Full outcome matrix, invalid-code rejection, no-resolution state, sequential/latest-resolution behaviour and unable-to-resolve blocking behaviour. | Implementation Engineer / QA |
| MIG-03 / MIG-07 — predecessor upgrade and preservation | Close through the populated-upgrade and before/after comparison evidence under TA-B04. | Database Test Owner |
| MIG-08 — rollback/recovery | Close all reverse branches under TA-B04, including empty and EvidenceLink-only. | Database Test Owner |
| WP03-T15 / WP03-T17 | Explicit per-ID execution evidence under TA-B05. | QA / Evidence Coordinator |

Any supporting item that remains PARTIAL, NOT TESTED or BLOCKED at the end of remediation prevents the fresh assessment from being treated as a clean evidence-complete reassessment unless the independent reviewer records a justified, specification-consistent disposition and the Project Owner explicitly accepts that limitation. A blocking frozen requirement may not be waived by the remediation team.

## 6. Work sequence and dependencies

| Sequence | Work | Dependency / exit |
|---|---|---|
| 0 | Confirm remediation scope, owners and reviewer; preserve frozen design baseline. | Project Owner confirms plan scope; no design change implied. |
| 1 | Build test/evidence harness and baseline inventory. | Exact PR #33 merge baseline and frozen matrix referenced. |
| 2 | Execute TA-B01 and TA-B02 semantic/history tests. | Tests and source fixtures reviewed for fidelity. |
| 3 | Execute TA-B03 T31-A–G direct PostgreSQL suite. | Seven individual records with unchanged-state oracles. |
| 4 | Execute TA-B04 populated upgrade and rollback/recovery suite. | Reproducible database and migration-executor evidence. |
| 5 | Complete TA-B05 per-ID register and boundary inventory. | T01–T17 individually dispositioned; exclusions inspected. |
| 6 | Close supporting partial findings. | Every item in §5 has evidence or an explicitly blocking disposition. |
| 7 | Run full relevant PostgreSQL-backed CI and reconcile evidence. | One exact remediation head and successful CI run; raw outputs retained. |
| 8 | Independent review of remediation package. | Reviewer verifies each closure condition against actual evidence and records findings. |
| 9 | Close TA-B01–TA-B05. | Each finding individually CLOSED — VERIFIED; no self-certification. |
| 10 | Authorise a new technical acceptance assessment. | Only after all five blockers and supporting items are closed/dispositioned as specified. |

Workstreams 2–4 may proceed in parallel after the baseline and test harness are established. TA-B05 consolidates the complete execution record and boundary review and must include the final exact tested commit.

## 7. Required remediation evidence package

Create a versioned remediation evidence package linked to WP03-TAEP-01. It must contain:

1. Finding register with TA-B01–TA-B05, owner, status, evidence links and closure approval.
2. Test execution register for all recovered WP03-T01–T17.
3. Individual T31-A–T31-G execution records.
4. HARM-03 semantic fixture results.
5. HARM-09 historical resolution results.
6. PostgreSQL direct-SQL transcripts, SQLSTATE/errors and unchanged-state checks.
7. Populated migration before/after comparison.
8. Empty rollback and EvidenceLink-only rollback-guard results.
9. Supporting partial-finding evidence register.
10. Bounded negative model/API/service inventory.
11. Exact commit SHA, branch/PR, PostgreSQL and Python versions, CI run identifiers and test summary.
12. Independent review record with finding-by-finding disposition.

Evidence records must distinguish test source from test execution. A test function existing in the repository is not an execution result; a CI summary is not a substitute for an individual SQL oracle where the frozen matrix requires one.

## 8. Stop conditions and change control

Stop the affected workstream and raise a controlled change/defect record if:

- A frozen semantic rule cannot be implemented or tested without changing the approved design.
- A direct PostgreSQL test exposes a real integrity or immutability defect.
- Historical source resolution drifts to a later revision or schema.
- Migration upgrade or recovery causes loss or mutation of pre-existing data.
- An excluded capability is found within the WP03 implementation boundary.
- A required recovered test cannot be mapped to its original source without reconstructing missing material.

Do not fix these conditions by weakening assertions, editing the frozen matrix, inventing source requirements, or silently expanding WP03. The Project Owner must decide any proposed design change through controlled change review.

## 9. Reassessment entry gate

A new technical acceptance assessment is permitted only when all of the following are true:

- [ ] TA-B01 is CLOSED — VERIFIED.
- [ ] TA-B02 is CLOSED — VERIFIED.
- [ ] TA-B03 is CLOSED — VERIFIED, including all seven T31 records.
- [ ] TA-B04 is CLOSED — VERIFIED, including populated upgrade and all required rollback/recovery branches.
- [ ] TA-B05 is CLOSED — VERIFIED, including WP03-T01–T17 and the bounded exclusion inventory.
- [ ] All supporting partial findings in §5 have been closed or have a specification-consistent, independently reviewed disposition that does not waive a frozen blocker.
- [ ] One exact remediation commit and successful full relevant PostgreSQL-backed CI run are recorded.
- [ ] The independent reviewer has approved the evidence package and explicitly confirmed that all five blocker closure conditions are met.
- [ ] No unapproved design change or scope expansion is present.

If any item is unchecked, the next technical acceptance assessment must not be performed. The correct status remains **REMEDIATION IN PROGRESS — TECHNICAL ACCEPTANCE NOT GRANTED**.

## 10. Decision boundaries after remediation

When the entry gate is met:

1. A fresh technical acceptance assessment may be commissioned against the exact remediation head and completed evidence package.
2. The assessor must independently reassess the frozen WP03 obligations; the remediation team's closure labels are inputs, not the assessment result.
3. Technical acceptance, if recommended, remains distinct from Project Owner acceptance.
4. Production acceptance, complete C5-MIG-04 acceptance and wider MVP v3 Phase 4 acceptance remain separate decisions and are not granted by this plan or by a WP03 technical acceptance result.

---

**Plan conclusion:** WP03-TA-01 remains **NOT ACCEPTED**. TA-B01 through TA-B05 are open remediation blockers. This plan establishes the required evidence, role ownership and closure gates. It does not pre-judge their outcomes or authorise another technical acceptance assessment before the entry gate in §9 is satisfied.
