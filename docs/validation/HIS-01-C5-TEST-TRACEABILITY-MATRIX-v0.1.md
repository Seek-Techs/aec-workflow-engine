# HIS-01.C.5 — Test Traceability Matrix v0.1

**Status:** Supporting planning artefact derived from the owner-approved C.5 Implementation Plan v0.1  
**Test authority:** Design Acceptance Matrix v0.2 and Design Resolution Register v0.3  
**Scope:** Map accepted C5-AT tests and product governance criteria to implementation components and required evidence.  
**Execution status:** NOT EXECUTED — this is a traceability plan, not test results.

## 1. Use and precedence

The exact test setup and expected outcome remain governed by the accepted C.5 Design Acceptance Matrix v0.2 and Design Resolution Register v0.3. This matrix maps tests to implementation areas; it does not redefine, weaken or replace those tests. All synthetic fixtures must be marked ILLUSTRATIVE. No fixture may establish real project authority.

## 2. Test traceability

| Test ID | Test concern (short label) | Primary implementation area | Required evidence | Historical/snapshot assertion |
|---|---|---|---|---|
| C5-AT-01 | Role grant with matching role occupancy | RoleOccupancy; holder evaluator | Passing role/source fixture and evaluator result | Exact role occupancy fact frozen with exercise. |
| C5-AT-02 | Current title but no historical role evidence | RoleOccupancy; holder evaluator | Refusal/unknown result | Current profile label is not used as historical evidence. |
| C5-AT-03 | Source-required named designation absent | ApprovalAuthority holder basis | Unverified result and missing-source reason | Source condition and failed check preserved. |
| C5-AT-04 | Combined individual-and-role basis partial match | Holder evaluator | Unverified result | Both conditions and individual identity captured. |
| C5-AT-05 | Separate alternative grants/bases | Candidate grant evaluator | Independent per-grant results | No implicit OR semantics within combined basis. |
| C5-AT-06 | No membership prerequisite rule | Authority requirement resolver | Unknown prerequisite result | No implicit not_required determination. |
| C5-AT-07 | Explicit membership prerequisite not met | ProjectMembership evaluator | Required-condition failure | Relevant membership interval and source preserved. |
| C5-AT-08 | Date-only “valid through” boundary | Validity evaluator | Inclusive local-date boundary test | Original precision/timezone retained. |
| C5-AT-09 | Ambiguous “expires on” boundary | Validity evaluator | Unresolved boundary result | No inferred inclusive/exclusive rule. |
| C5-AT-10 | Overlapping compatible grants | Candidate grant evaluator | Both candidates shown; explicit selection | No automatic winner; selected grant(s) frozen. |
| C5-AT-11 | Contradictory grants without precedence | Conflict evaluator | Ambiguous/unresolved result | Conflict and absent precedence source preserved. |
| C5-AT-12 | Parent suspension with express child effect | Delegation evaluator | Source-defined effect applied | Parent event, source rule and child disposition preserved. |
| C5-AT-13 | Parent suspension without child-effect rule | Delegation evaluator | Child authority unresolved | No assumed cascade. |
| C5-AT-14 | Two approvers required, one present | Single-step boundary | Incomplete/unsupported approval obligation | One decision is not misrepresented as satisfying two-person rule. |
| C5-AT-15 | Approval cardinality absent | Authority requirement resolver | Unknown cardinality | AD-3 is not treated as project approval matrix. |
| C5-AT-16 | Binding recorded after T, occurred before T | Binding events; history query | As Known Then excludes; As Now Understood includes with recorded_at | Both timestamps visible. |
| C5-AT-17 | Account reassignment without historic binding evidence | Identity binding | Unknown attribution | No transfer of earlier acts to current account holder. |
| C5-AT-18 | Later membership/role/grant/account change | AuthorityExercise; decision snapshot/export | Before/after mutation comparison | Earlier snapshot/export remains stable as specified. |
| C5-AT-19 | Valid grant but no operation permission | Permission service + authority evaluator | Operation denied | Permission and authority results remain distinct. |
| C5-AT-20 | Administrator without approval grant | Permission service + authority evaluator | Approval refused | Admin permission does not create approval authority. |
| C5-AT-21 | Authenticated account with no binding | Binding resolver | No individual attribution | Account use is not human identity. |
| C5-AT-22 | Pending binding without policy/evidence | Binding lifecycle | Remains Pending; dependent authority not positive | Pending state and missing basis preserved. |
| C5-AT-23 | Attempt to verify without policy/verifier/evidence | Binding verification service | Verification refused | Actor, policy/evidence requirements and refusal preserved. |
| C5-AT-24 | Disputed binding | Binding lifecycle and authority evaluator | Positive attribution/authority blocked | Dispute remains visible in history. |
| C5-AT-25 | Verified binding later disputed/revoked | Binding lifecycle and snapshot | New reliance blocked as applicable | Prior decision snapshot unchanged. |
| C5-AT-26 | Binding status transition history | Binding status event | Required transition metadata asserted | Previous/new state, actor, reason, evidence, policy, occurred/recorded/effective times. |
| C5-AT-27 | Binding event back-entered after T | Binding history query | Two-view difference asserted | Later recorded_at shown in As Now Understood. |
| C5-AT-28 | Account later bound to different individual | Binding correction/replacement | No historical identity transfer | Earlier supported attribution remains distinct. |
| AD3-SCOPE-01 | Single-step MVP boundary | Decision service/API | One decision-maker supported; multi-party patterns not exposed | Project rule requiring multiple approvers is not marked satisfied. |

## 3. Product acceptance mapping

| Product criterion | Related C.5 tests/components | Required evidence |
|---|---|---|
| GOV-01 — Grant valid for matter, scope and date and recorded | C5-AT-01–05, 08–11, 18; grant/holder/scope/validity evaluator; decision snapshot | Decision refused when required grant checks fail; exact grant and context frozen. |
| GOV-02 — Delegation dated, bounded and traceable | C5-AT-12–13; delegation evaluator and child grant history | Expired/out-of-scope or unsupported delegation refused; chain and sources preserved. |
| GOV-03 — Configured segregation of duties enforced | Separate integration test using an explicitly configured project segregation rule; permission/authority decision service | Rule-specific allow/refusal and preserved source/configuration; do not treat C5-AT-14/15 (approval cardinality) as segregation tests or invent a universal separation rule. |
| GOV-04 — Operational permission does not confer approval authority | C5-AT-19–20; permission and authority services | Independent permission and authority outcomes. |
| GOV-05 — Membership and authority history retrievable as at any date | C5-AT-06–07, 16–18, 27; event histories and reconstruction | Both historical views and exact membership/authority facts. |
| GOV-06 — Configured contractor, consultant and client actions | C5-AT-14, 15, 19, 20 plus configured permission matrix | Expected allow/refuse for the eight configured actions; C.5 tests alone do not complete GOV-06. |

## 4. Integration and regression coverage

In addition to the named design tests, implementation must cover a GOV-03 integration test against an explicitly configured segregation rule; atomic rollback of AuthorityExercise, ReviewDecision and DecisionBasisSnapshot; concurrency between decision recording and binding/grant lifecycle changes; project-scope and cross-project relationship rejection; immutable decision snapshot and export after later domain mutations; legacy decisions remain not_implemented/unknown; migration upgrade from latest accepted main schema and representative populated data; PostgreSQL constraints and migration consistency; offline reconstruction verifier and package digest checks.

These integration tests supplement, and do not replace, C5-AT-01–28.

## 5. Evidence recording template

For every executed test, record test ID and exact specification version; fixture identifier and ILLUSTRATIVE label; source commit SHA and build identifier; test name/result and assertion output; relevant database state or API response; snapshot/export package identity where applicable; CI run URL/ID and environment; reviewer and review date; defect or limitation reference.

A test is not passed merely because its code exists. It must have executed successfully against the identified candidate build.

## 6. Current status

All rows are PLANNED, not executed. No C.5 implementation, migration, API or CI test result is claimed. WP-02 remains frozen; HIS-01/HIS-02 remain NOT PASSED; P5-T01 remains BLOCKED; acceptance criteria and MVP readiness remain unchanged.

## 7. WP03 harmonisation traceability

The following planned acceptance cases supplement C5-AT-01–28 for the WP03 typed-scope representation boundary. They do not replace the Design Acceptance Matrix, allocate later authority evaluation to WP03, or reconstruct missing original WP03 test identifiers.

| Traceability ID | Controlled semantic requirement | Planned test allocation |
|---|---|---|
| WP03-HARM-01 | Typed scope requires exact immutable schema pin. | Definition §22.1; increment allocation §10. |
| WP03-HARM-02 | Unresolved-only revision may be unpinned; mixed revision requires pin for typed records. | Definition §22.1; increment allocation §10. |
| WP03-HARM-03 | Null pin/empty typed rows/empty source JSON do not mean unrestricted. | Definition §22.1; increment allocation §10. |
| WP03-HARM-04 | Unresolved assertions cannot establish authority, satisfy typed dimensions or produce positive match. | Definition §22.1; increment allocation §10. |
| WP03-HARM-05 | Resolution preserves original unresolved assertion. | Definition §22.1; increment allocation §10. |
| WP03-HARM-06 | Source mapping supports source-justified one-to-many/many-to-one without duplicate-edge test overlap. | Definition §22.2; increment allocation §10. |
| WP03-HARM-07 | Mapping project and exact-revision consistency are enforced. | Definition §22.2; increment allocation §10. |
| WP03-HARM-08 | JSON Pointer follows RFC 6901 field-relative rules, including malformed syntax/escape rejection and invalid, out-of-range, leading-zero and '-' array-index rejection. | Definition §22.2; increment allocation §10. |
| WP03-HARM-09 | Pointer resolution is reproducible against exact immutable revision/source field. | Definition §22.2; increment allocation §10. |
| WP03-HARM-10 | Material source/typed discrepancy blocks positive scope interpretation. | Definition §22.2; event specification §15. |
| WP03-HARM-11 | Duplicate mapping edges are prevented by explicit uniqueness integrity. | Definition §22.2; event specification §15; increment allocation §10; Gatty1 R-03 observation. |
| WP03-HARM-12 | TECH-01 T31-A–T31-G immutability checks remain allocated. | Definition §22.3; increment allocation §10. |

All WP03-HARM cases are PLANNED, NOT EXECUTED. They are acceptance/test traceability only and do not authorise implementation or test coding.
