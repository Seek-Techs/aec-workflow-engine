# HIS-01.C.3 — Contractor Submission, Review Comment and Response History

**Work package:** HIS-01.C.3  
**Baseline:** AEC-MVIS-001 v0.1; WP-02 frozen  
**Depends on:** accepted HIS-01.B design; merged HIS-01.C.1 and HIS-01.C.2  
**Branch:** `implementation/his-01-c3-submission-review-response-history`  
**Status:** Technical design proposal for implementation review

## 1. Objective

Add the minimum typed, project-scoped records needed to reconstruct:
- which contractor submission versions existed and were formally submitted;
- who submitted each version, on behalf of which organisation where known;
- which exact version a reviewer examined;
- what each individually attributable review comment said and where it applied;
- which contractor response records existed by a selected historical time; and
- whether a comment remained open, was responded to, was accepted, or was otherwise dispositioned at that time.

This increment is a domain-history implementation, not a workflow automation or approval engine. It does not implement the project-wide query or claim that the ten-question oracle passes.

## 2. Proposed domain records

### 2.1 ContractorSubmission — stable identity

Represents one continuing submission subject within a project and work package. Identity is stable across formal resubmissions where the subject remains the same.

Proposed identity/context:
- UUID identity;
- project UUID;
- submission reference/code unique within project;
- subject/title and work-package reference;
- contractor organisation UUID where known, plus a name snapshot;
- creator and server record time.

Changing the submission's subject materially may require a new identity rather than reusing the existing one. The model should not infer that two similarly named submissions are the same continuing subject.

### 2.2 SubmissionVersion — immutable submitted content

Each formal submission or resubmission creates a distinct immutable version under its stable ContractorSubmission identity.

Each version preserves:
- revision label/sequence;
- non-empty content metadata and/or a registered EvidenceAsset UUID reference, validated for existence and project scope;
- submitting individual actor and display-name snapshot;
- contractor organisation UUID/name snapshot where known;
- submission occurrence time and server record time;
- source reference/provenance and time quality;
- optional predecessor version and correction/resubmission reason.

The contractor's submission occurrence is not the project's receipt event. A separate append-only SubmissionVersionEvent records project receipt, return for revision, acceptance for review or withdrawal. The receipt event has its own occurred_at (when receipt happened) and recorded_at (when it was entered in this system).

A resubmission never overwrites a prior version. A later version does not automatically close review comments on an earlier version. Project receipt/record time remains distinct from the contractor's asserted submission time. The version is the exact object reviewed.

### 2.3 SubmissionVersionEvent — project-side lifecycle events

Records receipt by the project separately from the contractor's asserted submission time, and may record return for revision, acceptance for review or withdrawal. Each event is immutable and preserves actor, project, occurred_at, recorded_at, source reference and reason. Return and withdrawal require a reason. The event does not alter the submitted content version.

### 2.4 ReviewComment — stable comment identity

Represents one review comment raised against a specific SubmissionVersion and an identifiable subject/location within that version.

The identity record links:
- project;
- exact submission version;
- comment reference;
- reviewer attribution and record time;
- subject/location reference.

Comment wording belongs in an immutable ReviewCommentRevision, not a mutable field on the identity. This allows a correction/clarification to preserve the earlier wording and its provenance.

### 2.5 ReviewCommentRevision — immutable comment content

Preserves comment wording, severity/category where supplied, exact subject/location reference, and source basis. A correction creates a new revision with predecessor and reason; it never silently edits the original comment.

### 2.6 ReviewCommentStatusEvent — append-only disposition history

Records lifecycle transitions separately from comment content. Candidate statuses:
- open;
- response_received;
- under_review;
- accepted;
- not_accepted;
- closed;
- reopened;
- withdrawn.

Every transition preserves actor, project scope, occurred_at, recorded_at, source reference and reason. A contractor response does not automatically close or accept a comment. Review disposition is a separate attributable event. The model should validate controlled values and project/parent relationships, but must not impose a universal business transition graph or infer approval authority from role labels.

### 2.7 ContractorResponse — immutable response occurrence

Each distinct contractor response is an immutable record linked to:
- the exact ReviewComment identity;
- the exact SubmissionVersion to which the response relates, where it is supplied as part of a formal resubmission;
- response text and/or referenced response content;
- responding individual and contractor organisation snapshots;
- occurrence time and server record time;
- source reference and time quality.

Multiple responses to one comment are separate records, not updates to one response row. A response may reference an earlier response it clarifies or supersedes, but that relationship does not delete or rewrite the earlier response. If response content needs correction, record a new response occurrence with an explicit correction/supersession relationship and reason. The actual response history remains queryable.

## 3. Relationship and integrity rules

- Submission identity, each SubmissionVersion, ReviewComment identity, each ReviewCommentRevision, each ReviewCommentStatusEvent and each ContractorResponse are distinct records.
- All linked records must share one project.
- A SubmissionVersion may supersede only a prior version of the same ContractorSubmission.
- A ReviewComment must refer to the exact SubmissionVersion examined.
- A ReviewCommentRevision belongs to one ReviewComment.
- A status event belongs to one ReviewComment and must not silently change comment content.
- A ContractorResponse must refer to the same-project ReviewComment.
- If a response links a SubmissionVersion, that version must be in the same project and belong to the same ContractorSubmission as the comment's reviewed version unless the project explicitly records a different related submission relationship. For this increment, prefer same-submission linkage and reject cross-submission ambiguity.
- A response supersession/correction link, if implemented, may only point to a response for the same comment and project; the earlier response remains immutable.
- Foreign-key deletion is protected.
- Append-only and relationship checks are application/model-level, not database-level tamper-proofing. Direct SQL/bulk writes remain outside these protections.

## 4. Timestamp and historical interpretation

Reuse the accepted HIS-01.B attribution contract:
- `occurred_at`: when the submitter/reviewer/contractor asserts the material act occurred;
- `recorded_at`: server-assigned time when the record entered this system;
- `time_quality`: exact, approximate, date-only or unknown;
- actor identity and display-name snapshot;
- actor kind and optional organisation UUID;
- project UUID and source reference.

Do not infer contractor submission time from system receipt time. A late-entered response must remain distinguishable from a response entered at the time it occurred. Missing or unreliable historical timestamps remain unknown; no backfill by inference.

For an as-at reconstruction:
- submission versions and comments are visible in **As Known Then** only from their recorded time;
- **As Now Understood** may include a fact whose occurrence time is at/before T even if recorded later, while showing its later recorded time;
- later responses do not rewrite the comment state at an earlier T;
- a response does not itself establish reviewer acceptance or comment closure.

## 5. Oracle coverage

C.3 primarily supports Question 5: what had the contractor responded by the selected time? It also supplies the submission/comment context needed to interpret that response and supports Question 9's occurred/recorded distinction.

The illustrative timeline expects:
- contractor response 1 received/recorded 18 March;
- response 2 occurs on 24 March;
- at 20 March, only response 1 is included in both views;
- response 2 and any resulting review disposition after 20 March are excluded from the 20 March state;
- later response history must not erase or replace response 1.

The timeline data remain synthetic/ILLUSTRATIVE, not project facts.

## 6. Implementation and test obligations

Tests should demonstrate:
1. stable submission identity and immutable SubmissionVersion content;
2. separate contractor submission, project receipt and system-record timestamps;
3. each resubmission creates a separate version and preserves its predecessor;
3. cross-project and cross-submission relationships are rejected;
4. review comments pin the exact SubmissionVersion examined;
5. comment revisions are immutable and correction-linked;
6. status events are append-only and preserve both timestamps and actor attribution;
7. receiving a response does not automatically close/accept a comment;
8. multiple responses remain independently retrievable and ordered deterministically;
9. response correction/supersession preserves the earlier response;
10. invalid response/comment/version relationships are rejected;
11. occurrence/record-time differences remain available for future dual-view reconstruction;
12. missing times are explicitly marked unknown, not inferred.

## 7. Explicit exclusions

Not included in C.3:
- a dedicated VerificationAttempt model (HIS-01.C.4);
- ProjectMembership or ApprovalAuthority (HIS-01.C.5);
- project-wide history query (HIS-01.D);
- execution of the full ten-question oracle;
- independent project-history export and offline verifier (HIS-01.E);
- production workflow notifications, review assignment, dashboards or automation;
- database-level tamper resistance;
- automatic approval or closure based on contractor response.

## 8. Governance

- WP-02 remains frozen.
- HIS-01 and HIS-02 remain NOT PASSED.
- P5-T01 remains BLOCKED.
- Acceptance criteria unchanged.
- MVP readiness unestablished.

This document is a technical design for C.3 and should be checked against the existing model/migration conventions before application code is written. It does not itself constitute implementation or verification evidence.
