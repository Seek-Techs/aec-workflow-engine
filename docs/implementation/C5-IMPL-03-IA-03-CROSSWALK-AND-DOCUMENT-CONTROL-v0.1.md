# C5-IMPL-03 — IA-03 Supporting-Document Crosswalk and Control v0.1

**Work package:** HIS-01.C.5 / C5-IMPL-03  
**Status:** Updated against the repository-controlled approved Definition v0.2; precondition-closure control document  
**Controlling decision:** AD-14  
**Implementation boundary:** C5-MIG-04

## 1. Purpose

The repository contains broader C.5 design and implementation-planning documents that describe the complete authority-history programme. C5-IMPL-03 is only the grant identity, scope and lifecycle increment.

This crosswalk prevents earlier broad planning allocations from being interpreted as permission to implement delegation, authority evaluation, decision integration or project-wide reconstruction inside C5-IMPL-03.

## 2. Controlling hierarchy

For the C5-IMPL-03 increment, apply this order:

1. AD-14 — approval of the C5-IMPL-03 Implementation Definition v0.2.
2. The complete repository-controlled C5-IMPL-03 Definition v0.2 at `docs/implementation/C5-IMPL-03-IMPLEMENTATION-DEFINITION-v0.2.md`.
3. C5-IMPL-03 Increment-Specific Test Allocation at `docs/validation/C5-IMPL-03-INCREMENT-TEST-ALLOCATION-v0.1.md`.
4. This supporting-document crosswalk.
5. Broader C.5 design, API/service, event/validation, implementation and migration/test planning documents.

The higher-level documents continue to govern the wider C.5 programme and later increments. They do not enlarge the scope of C5-IMPL-03.

## 3. Supporting-document disposition

| Repository document | Broader content relevant to this increment | C5-IMPL-03 interpretation |
|---|---|---|
| `docs/implementation/HIS-01-C5-IMPLEMENTATION-PLAN-v0.1.md` | §3.1 and §5–§13 describe the full C.5 sequence, including delegation, authority verification, decision integration and export. | Retain as the programme plan. Apply only the grant representation, scope, provenance, validity, lifecycle and per-grant reconstruction items assigned to C5-IMPL-03. |
| `docs/implementation/HIS-01-C5-DATA-MODEL-SPECIFICATION-v0.1.md` | Contains broader C.5 model inventory and relationships. | Use only the C5-IMPL-03 records and invariants in Definition v0.2. Later-increment entities remain deferred. |
| `docs/implementation/HIS-01-C5-EVENT-AND-VALIDATION-SPECIFICATION-v0.1.md` | Describes authority-verification and broader validation behaviours. | C5-IMPL-03 preserves grant events and per-grant reconstruction quality. Holder matching, candidate evaluation, conflict assessment and positive authority verification remain deferred to C5-IMPL-05. |
| `docs/implementation/HIS-01-C5-API-SERVICE-SPECIFICATION-v0.1.md` | Contains service/API responsibilities for delegation, authority exercise, decision integration and reconstruction. | No such service/API behaviour is authorised in C5-IMPL-03. Only endpoints/services strictly required by the approved grant representation and per-grant projection may be designed/implemented after the implementation gate opens. |
| `docs/implementation/HIS-01-C5-MIGRATION-AND-TEST-PLAN-v0.1.md` | Describes the broader C5 migration and C5-AT test programme. | C5-MIG-04 is restricted to Definition v0.2. Use the increment-specific test allocation; do not claim deferred C5-AT cases passed in C5-IMPL-03. |
| `docs/validation/HIS-01-C5-TEST-TRACEABILITY-MATRIX-v0.1.md` | Contains programme-level test-to-increment allocations that predate AD-13/AD-14. | Retain as historical programme traceability. For C5-IMPL-03 execution, use the increment-specific allocation and record deferred tests against their later increment. |
| `docs/implementation/HIS-01-C5-DESIGN-ACCEPTANCE-MATRIX-v0.2.md` | Records the overall accepted C.5 conceptual design and C5-AT coverage. | Do not rewrite or weaken the overall design expectations. It remains the design-level source; implementation allocation is governed by Definition v0.2 and the increment-specific allocation. |
| `docs/implementation/HIS-01-C5-DESIGN-RESOLUTION-REGISTER-v0.3.md` | Records owner-resolved design decisions and unresolved source-dependent matters. | Remains design history. No project-specific authority rule, source authenticity or issuer entitlement is inferred by C5-IMPL-03. |

## 4. Non-inference rule: issuer and source provenance

C5-IMPL-03 records the issuer assertion, source instrument/version/location and provenance information required by Definition v0.2.

Recording those fields does not establish:
- that the named issuer was legally or contractually authorised to issue the grant;
- that the source instrument is authentic;
- that the source is complete or legally effective;
- that the grant is applicable to a particular decision;
- that the named holder is entitled to exercise it.

Those are authority-evaluation or external source-authenticity questions. Positive authority verification remains allocated to C5-IMPL-05.

## 5. Source-dependent rules remain source-dependent

C5-IMPL-03 must not invent project-specific rules for:
- membership prerequisites;
- role appointment or role-holder entitlement;
- validity interpretation where source wording is ambiguous;
- grant precedence;
- parent/child effects;
- issuer entitlement;
- approval cardinality.

Where Definition v0.2 or the authoritative source does not resolve a matter, preserve the appropriate unknown, incomplete, unresolved, contradictory or unsupported condition. Do not silently infer a rule.

## 6. Definition v0.2 filing and section-level alignment

The complete approved Definition v0.2 is now recorded on the governance closure branch at:

`docs/implementation/C5-IMPL-03-IMPLEMENTATION-DEFINITION-v0.2.md`

The source was filed from the supplied complete document without reconstructing or substituting its contents. The repository file is the controlling increment-specific baseline once the documentation PR is integrated into `main`. The allocation and this crosswalk were checked against the actual definition, including:

- §§3–4: included models, responsibilities and explicit exclusions;
- §§5–7: holder-basis representation, separate revision/supersession relationships and mandatory immutable scope-schema versioning;
- §§8–9: source provenance and validity precision/boundaries;
- §§10–11: lifecycle events, two historical views and reconstruction-quality states;
- §§12–13: project/database integrity and C5-MIG-04 boundary;
- §§14–15: C503-AC01–18 and the grant-representation versus authority-evaluation test boundary;
- §§16–18: technical gates, traceability and disposition of TR-03-01 through TR-03-06.

The crosswalk does not claim that implementation tests have run or that any acceptance criterion has passed. The overall design acceptance matrix and ten-question oracle remain unchanged.

## 7. Governance

This crosswalk controls interpretation of existing supporting documents for C5-IMPL-03 only. It does not authorise implementation, migration development, branch creation, technical acceptance, merge, HIS-01/HIS-02 acceptance or MVP readiness.
