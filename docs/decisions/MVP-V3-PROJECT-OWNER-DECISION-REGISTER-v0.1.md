# MVP v3 — Project Owner Decision Register v0.1

**Project:** AEC Workflow Intelligence Engine  
**Source baseline:** November 2026 conceptual review documents and repository `main` at `9ea7cd0cc5aa56d00a85e1e3ab5987d69c81e365`  
**Register date:** 16 December 2026  
**Status:** Reconciliation register; this document does not make new Project Owner decisions.

## 1. Decision-recording rule

This register distinguishes:
- explicit Owner-approved decisions recorded in repository documents;
- provisional Owner directions recorded in prior project conversations;
- unresolved decisions requiring further Owner direction;
- implementation choices that exist in code but do not, by themselves, constitute Owner acceptance.

Assistant recommendations are not Owner decisions. Silence, implementation convenience, code existence and a prior assistant summary do not close a decision.

## 2. Validation Report §15 decisions

| ID | Decision required | Current evidenced disposition | Status | Required next action |
|---|---|---|---|---|
| DEC-007 | Whether “Partially Matched” is a comparison classification. | Project Owner provisionally accepted: Matched, Missing, Conflicting, Not Assessable, Requires Professional Review; exclude Partially Matched pending unambiguous rules. | PROVISIONALLY ACCEPTED — FORMAL RECORD/HARMONISATION OUTSTANDING | Prepare a controlled Owner decision record and reconcile all baseline classification lists and tests. |
| DEC-010 | Meaning of `ExecutionRecord`. | Project Owner provisionally accepted separating PlannedActivity, WorkExecution and ProcessingRun rather than one overloaded record. | PROVISIONALLY ACCEPTED — FORMAL RECORD/HARMONISATION OUTSTANDING | Prepare a controlled Owner decision record; reconcile Entity Review, Logical Architecture, implementation terminology and future model boundaries. |
| XG-01 | Hold point / release-to-proceed decision. | Applicability depends on project ITP or contract requiring release before pouring, covering or backfilling. No Owner applicability decision located. | PENDING OWNER DECISION | Confirm whether this applies to the first target users and scenarios. |
| XG-02 | Lot or pour identity linking tickets, specimens and element. | Applicability depends on concrete acceptance being assessed per pour or batch. No Owner applicability decision located. | PENDING OWNER DECISION | Confirm target-user and concrete-work requirements. |
| XG-03 | Provisional acceptance pending later results. | Applicability depends on elements being accepted before later-age tests report. No Owner applicability decision located. | PENDING OWNER DECISION | Confirm whether provisional acceptance is required in the first release. |
| XG-04 | Concession, deviation or “accept as built” disposition. | Applicability depends on the contract allowing non-conforming work to be accepted by a named authority. No Owner applicability decision located. | PENDING OWNER DECISION | Confirm contract/use-case applicability and required authority boundary. |
| XG-05 | Record-level visibility between organisations. | Applicability depends on multiple contractors or consultant-private drafts on one project. No Owner visibility policy located. | PENDING OWNER DECISION | Decide whether first-release access requires record-level organisation segregation. |
| XG-06 | Offline capture and synchronisation conflicts. | Applicability depends on field users lacking reliable connectivity. No Owner offline-scope decision located. | PENDING OWNER DECISION | Confirm whether offline operation is in first-release scope. |
| XG-07 | External approvals recorded second-hand. | Applicability depends on client or regulator approvals occurring outside the platform. No Owner decision located. | PENDING OWNER DECISION | Confirm whether external approval evidence and provenance are in first-release scope. |
| XG-08 | Precedence between conflicting sources. | Applies only where the contract defines a document-precedence rule. The system must record, not invent, precedence. No project-wide Owner rule located. | PENDING OWNER DECISION | Decide whether the MVP records project-specific precedence rules or defers them. |
| §15.4 / AD-4 | Whether unconfirmed requirements may participate in comparisons. | No explicit Owner decision located. A prior assistant recommendation to exclude unconfirmed requirements from confirmed comparisons is not an Owner decision. | PENDING OWNER DECISION | Decide treatment of confirmed, pending, disputed and preliminary requirement sets; define whether preliminary assessment is a separate mode. |
| §15.5 / AD-3 | Single-step or multi-party approval. | Owner-approved Single-Step Approval decision dated 2 December 2026. Multi-party, sequential, concurrent and joint-signature approval are deferred. See `docs/decisions/HIS-01-C5-OWNER-DECISION-AD3-SINGLE-STEP-APPROVAL.md`. | RESOLVED — OWNER APPROVED | Reconcile the 14 December Phase 4 documentation review to reference this decision. Do not claim project-specific authority matrices are established. |
| §15.6 / OQ-015 / AD-6 | Retention, deletion, residency, export and visibility policy. | No complete Owner policy decision located. Existing evidence export functionality is not a retention/deletion policy. | PENDING OWNER DECISION | Prepare a policy decision paper covering retention, deletion, legal holds, residency, export, access and historical preservation. |
| §15.7 | First-release deliverables. | No explicit Owner-approved deliverable list located. An earlier assistant suggestion to prioritise inspection records and compliance/evidence reports is not an Owner decision. | PENDING OWNER DECISION | Present a bounded deliverable shortlist with dependencies and user value for Owner selection. |

## 3. Logical Architecture §15 decisions

| Architecture ID | Decision | Current reconciliation | Status |
|---|---|---|---|
| AD-1 | Which records need full revisions versus status events? | Current implementation uses immutable revisions for document/requirement/observation/action/comment content and append-only events for lifecycle changes. This is an implemented pattern, not a located global Owner decision covering every record. | IMPLEMENTED IN PART — FORMAL ARCHITECTURE DISPOSITION OUTSTANDING |
| AD-2 | Basis snapshot: references to immutable revisions or copies. | Current decision-basis implementation captures a JSON snapshot and explicit evidence-basis items, with integrity and reconstruction tests. No separate global Owner decision resolving the original architecture choice was located. | IMPLEMENTED CHOICE EXISTS — FORMAL OWNER DISPOSITION OUTSTANDING |
| AD-3 | Single-step or sequenced multi-party approval. | Resolved by the Owner-approved Single-Step Approval decision dated 2 December 2026. | RESOLVED |
| AD-4 | Whether unconfirmed requirements may take part in comparisons. | No explicit Owner decision located. | PENDING |
| AD-5 | Offline scope for field capture. | No explicit Owner decision located. | PENDING |
| AD-6 | Retention, deletion, residency and export policy. | No complete Owner policy decision located. | PENDING |
| AD-7 | Visibility between organisations on a project. | No explicit Owner decision located. | PENDING |
| AD-8 | Reconciliation of DEC-007 and DEC-010. | Provisional Owner directions exist in prior project conversation; formal decision records and document harmonisation remain outstanding. | PROVISIONAL — FORMAL RECORD/HARMONISATION OUTSTANDING |
| AD-9 | Granularity of source positions on drawings. | Current `RequirementRevision.source_position` is JSON, but no approved source-position granularity rule was located. | PENDING |

## 4. Additional provisional Owner direction

The Project Owner provisionally accepted approval-authority Option C: authority may attach to a named individual and/or an organisational role. The current `ApprovalAuthorityHolderBasis` supports named-individual, role and combined individual-and-role basis types. The provisional direction does not by itself settle all grant lifecycle, validity, delegation, conflict or evaluation rules.

Status: **PROVISIONAL OWNER DIRECTION — formal reconciliation with the controlling C5 design and acceptance baseline remains required.**

## 5. Required Owner decision papers

Prepare decision papers for:
1. Formal confirmation of DEC-007 and DEC-010, preserving their provisional status and exact accepted direction.
2. XG-01–XG-08 applicability to first target users.
3. AD-4 treatment of unconfirmed requirements in comparisons.
4. AD-5 offline scope.
5. AD-6/OQ-015 retention, deletion, residency and export.
6. AD-7 cross-organisation visibility.
7. AD-9 drawing source-position granularity.
8. First-release deliverable scope.
9. Formal disposition of AD-1 and AD-2, including whether current implementation choices are accepted as the product baseline.

Do not implement new features whose meaning or scope depends on an unresolved decision. Independent work that does not depend on those decisions may continue under existing authorisation.

## 6. Acceptance implication

A provisional decision is not a fully harmonised acceptance baseline. An implementation choice is not a Project Owner decision. A decision marked RESOLVED does not automatically pass its related product acceptance criteria.

The decision register must be updated only when an explicit Owner decision or controlled record is available.
