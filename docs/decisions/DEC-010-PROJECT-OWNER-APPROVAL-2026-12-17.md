# DEC-010 — Project Owner Approval: Three Distinct Execution Concepts

**Project:** AEC Workflow Intelligence Engine  
**Decision ID:** DEC-010  
**Decision date:** 17 December 2026  
**Decision authority:** Project Owner  
**Status:** APPROVED — conceptual refinement only  
**Scope:** MVP v3 Phase 4 conceptual validation

## 1. Approved option

The Project Owner approves **Option B: Three Distinct Execution Concepts** for MVP v3 Phase 4 conceptual validation.

The approved concepts are:

1. **PlannedActivity:** Represents intended construction activities, including planned dates, work packages, locations, responsible parties and applicable construction requirements.
2. **WorkExecution:** Represents actual physical construction work, including dates, locations, completed quantities, responsible parties, supporting evidence and recorded outcomes.
3. **ProcessingRun:** Represents software-side processing, including requirement extraction, document comparison, automated analysis, exact input versions, processing versions, outputs and subsequent human-review dispositions.

These concepts replace the generic `ExecutionRecord` as the working conceptual basis for Phase 4 Stage 1 validation. They are not a final entity design or approved database schema.

## 2. Approved design principles

The conceptual model must preserve the distinction between what was planned, what physically happened, what the software processed and what was subsequently reviewed or decided by an authorised person. The concepts must remain independently identifiable and historically traceable.

## 3. Conditions

1. Avoid unnecessary duplication of existing entities and audit records.
2. Define explicit relationships between planned activities, actual work, inspections, test results and processing records.
3. Preserve source provenance and historical information.
4. Ensure automated processing does not constitute engineering approval.
5. Verify the conceptual model against drainage, earthworks and reinforced-concrete scenarios.

## 4. Implementation and acceptance boundaries

This decision approves conceptual refinement only. It does not authorise additional application development, approve a final database schema, grant WP03 technical acceptance, close TA-B01–TA-B05, establish Phase 4 completion, grant HIS-01/HIS-02 acceptance or establish MVP readiness.

## 5. Project Owner product-value direction

Future progress assessment should increasingly consider real-world usability and economic value, not merely implementation records, migrations and successful CI runs.

The intended product should help construction professionals understand:
- What work was planned.
- What work was actually completed.
- Whether completed work satisfies project requirements.
- What evidence supports the findings.
- What corrective actions remain outstanding.
- Who reviewed and authorised the relevant decisions.

The goal is a practical, user-friendly engineering platform that reduces manual administration, improves accountability and supports defensible project decisions.

This direction informs validation and product prioritisation. It does not independently authorise implementation or change approved acceptance criteria.

## 6. Required follow-through

1. Record DEC-010 in the controlled Project Owner Decision Register.
2. Update relevant conceptual architecture and entity documentation.
3. Maintain WP03 technical acceptance remediation separately.
4. Prepare the three engineering scenarios for controlled walkthroughs.
5. Record usability, administration-reduction and decision-traceability evidence without silently altering acceptance criteria.
