# PIG-WP03-01 / WP03 — BR-01 to BR-06 Closure Package

**Prepared:** 11 December 2026  
**Repository baseline:** 00d97d2ffdb205ecf5d633c6acf1b2b24c2099ee  
**Purpose:** Documentation and governance remediation only.  
**Implementation status:** WP03 NOT AUTHORISED.

## 1. Scope and authority

This package implements the Project Owner's instruction to address BR-01 through BR-06 in the specified priority order. It contains documentation, decision-record, resolution-register and planned acceptance/test-traceability changes only. It contains no application code, model changes, migrations, implementation-test code or implementation authorisation.

PIG-WP03-01 remains PASS — accepted by the Project Owner. Gatty1's R-03 observation is carried forward as a specific mapping uniqueness/integrity test obligation.

## 2. Repository changes

| Priority | Blocker | Proposed controlled change | State on this documentation branch |
|---|---|---|---|
| 1 | BR-05 | File approved WP03-§5-DEC-01 as standalone decision record | Filed; PR review/merge pending |
| 2 | BR-01 | Harmonise five parent specifications | Amendments staged; merge and post-merge consistency verification pending |
| 3 | BR-06 | Add OQ-WP03-11 and closure conditions | Register entry staged; OQ remains OPEN |
| 4 | BR-03 | Correct WP03 acceptance/test traceability | Planned traceability staged; no test execution claimed |
| 5 | BR-04 | Incorporate mapping integrity, uniqueness and JSON Pointer | Requirements and planned tests staged; no implementation enforcement claimed |
| 6 | BR-02 | Present formal source-gap disposition proposal | Proposal only; explicit Project Owner decision pending |

## 3. BR-02 — formal disposition proposal

### 3.1 Unrecovered source materials

- WP03-AC13–AC18.
- WP03-T18–T40, including original wording and numbering gaps.
- OQ-WP03-01–10.
- Separate authoritative WP03 v0.2 source/review package.
- Original C1–C12 checklist.
- Four-part workflow_5.docx.
- Original review allocation/disposition records associated with the missing v0.2 package.

These materials remain UNRECOVERED. No text, numbering, test intent or disposition has been reconstructed by inference. C503-AC01–AC18 are not substitutes for WP03-AC13–AC18.

### 3.2 Proposed Project Owner disposition

The Project Owner is invited to approve this controlled limitation:

1. Record every item above as UNRECOVERED and preserve known identifier ranges and numbering gaps exactly.
2. Do not reconstruct missing acceptance criteria, tests, open questions, checklist items or reviewer dispositions from working drafts, C503 criteria, assistant-generated content or technical inference.
3. Use the recovered authoritative WP03 v0.1 source (WP03-AC01–AC12 and WP03-T01–T17) plus separately identified, explicitly approved post-v0.1 decisions/clarifications (including DEC-01 and TECH-01) as the available WP03 source baseline.
4. Treat WP03-HARM-01–12 as newly derived planned tests for approved DEC-01/TECH-01 semantics, not as replacements or reconstructions of WP03-T18–T40.
5. Keep missing original criteria/tests outside the claimed coverage statement. The definition must state this limitation and must not claim complete historical source recovery.
6. If missing source material is later recovered, assess it as a controlled delta before definition freeze or implementation; do not silently overwrite the approved baseline.

**Proposed disposition:** ACCEPT THE UNRECOVERED SOURCE LIMITATION, subject to the controls above. This is a proposal, not an approved decision. BR-02 remains OPEN until the Project Owner explicitly accepts or rejects it.

## 4. Test and evidence status

WP03-HARM-01–12 are planned traceability cases only. No code, migrations or automated test execution is included. T31-A–T31-G remain required future direct-PostgreSQL verification cases under TECH-01. The R-03 uniqueness observation is included as WP03-HARM-11.

## 5. Governance status

- PIG-WP03-01: PASS — Project Owner accepted.
- OQ-WP03-11: OPEN — semantic direction approved; closure evidence and Owner closure decision pending.
- BR-01: amendments staged; merge and post-merge verification pending.
- BR-02: OPEN — formal disposition proposal awaits Project Owner decision.
- BR-03: traceability staged; validation and merge pending.
- BR-04: integrity and pointer requirements incorporated into planned baseline; implementation enforcement not tested or claimed.
- BR-05: DEC-01 record staged; merge pending.
- BR-06: OQ-WP03-11 entry staged; OQ remains OPEN pending closure conditions.
- WP03 definition: NOT FROZEN.
- WP03 implementation: NOT AUTHORISED.

This report does not authorise coding, migrations, model changes, implementation-test code or implementation activity. Merge remains subject to normal review and branch-protection controls.