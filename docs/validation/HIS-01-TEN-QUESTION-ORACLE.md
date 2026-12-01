# HIS-01 — Ten-question oracle for the illustrative drainage timeline

**Fixture:** `test_data/his01/drainage_timeline_illustrative.json`  
**Status:** Proposed test oracle; all data are ILLUSTRATIVE, not project facts.  
**Primary query:** 20 March 2026, 17:00 Africa/Lagos (+01:00).  
**Views:** `as_known_then` and `as_now_understood`.

## 1. Interpretation rules

- `as_known_then` includes an event only when `recorded_at <= T`.
- `as_now_understood` includes an event when `occurred_at <= T`, even if it was recorded after T. The response must still display the later `recorded_at`.
- Event time and record time answer different questions. The system must not treat a document's printed issue date as proof that the project received or knew the document.
- A record with no reliable historical data returns `unknown` or `incomplete`, not an invented state.
- The timeline in VALIDATION_REPORT.md §5 says the inspection was performed on 14 March and entered on 16 March. Since the primary query is 20 March, that inspection is included in **both** views. The additional 15 March query is needed to demonstrate the back-entry distinction.
- The source timeline does not supply every fact needed to answer all ten questions (for example, exact construction authorisation, role grants and detailed status wording). The JSON fixture adds synthetic facts explicitly marked ILLUSTRATIVE so the expected answers are deterministic.

## 2. Expected answers at 20 March 2026

| # | Question | As known then | As now understood to have occurred |
|---|---|---|---|
| 1 | Which document versions had been uploaded/received by the project? | DRG-004 Rev 02 only. Rev 03 had not been received. | Rev 02 had been received. Rev 03 had been issued on 15 March but was not received by the project until 2 April; do not report it as received/uploaded by 20 March. |
| 2 | Which revision was authorised for construction? | DRG-004 Rev 02, authorised 3 March. Rev 03 was not authorised. | Same. The later knowledge that Rev 03 was issued does not create an authorisation event. |
| 3 | What did the requirement say and was it confirmed? | REQ-DRAIN-004 Rev 1 wording, confirmed 2 March. Rev 2 amendment did not occur until 5 April. | Same. The 5 April amendment must not rewrite the 20 March requirement state. |
| 4 | What was the observation and corrective-action status? | OBS-DRAIN-001 was open. CA-DRAIN-001 remained open/awaiting verification; attempt 1 had not verified it. | Same. No closure decision existed by 20 March. |
| 5 | What had the contractor responded? | Response 1 only, received 18 March. Response 2 did not occur until 24 March. | Same. |
| 6 | Which verification attempts existed? | Attempt 1 only; outcome `not_verified` on 20 March. | Same. Attempt 2 on 24 March is after T. |
| 7 | Which evidence was linked then? | EL-INSP-001 was active and linked to the inspection. | Same. Its withdrawal on 25 March is after T. |
| 8 | Who held what role and authority? | Contractor representative, site inspector and consultant engineer memberships were valid. The named consultant engineer held the recorded, time-bounded authority for corrective-action verification/closure within the drainage work-package scope. | Same. Do not infer authority from the role label; return the actual grant and its scope/validity. |
| 9 | Was information already recorded, or only later back-entered? | The inspection/observation performed 14 March were recorded 16 March, before T, so they were already known by 20 March. Rev 03 issue information was not recorded in the project until 2 April. | Inspection/observation are understood to have occurred 14 March and were recorded 16 March. Rev 03 is understood to have been issued 15 March, but the project did not receive/record it until 2 April. Show both timestamp pairs. |
| 10 | Was DRG-004 Rev 03 knowable to the project on 20 March? | No. It was received on 2 April; its 15 March issue date is not evidence of project receipt. | No. The later record establishes that it had been issued on 15 March, but it still had not been received by the project on 20 March. |

## 3. Additional back-entry boundary query

Query at **15 March 2026, 12:00 Africa/Lagos (+01:00)**:

- `as_known_then`: exclude INSP-DRAIN-001 and OBS-DRAIN-001 because their records were not entered until 16 March.
- `as_now_understood`: include the inspection and observation as events that occurred on 14 March; show their 16 March record times and flag them as back-entered relative to T.

This additional query demonstrates HIS-02's back-entry rule without changing the primary 20 March acceptance question.

## 4. Later-event exclusion checks at 20 March

Both views must exclude the following as events occurring after T:

- Contractor response 2 (24 March).
- Verification attempt 2 (24 March).
- Consultant acceptance of closure (26 March).
- EvidenceLink withdrawal (25 March).
- Requirement amendment Rev 2 (5 April).

For the document-issue event DRG-004 Rev 03, the event time (15 March) is before T but its record time (2 April) is after T. Therefore it is excluded from *as known then* and included in *as now understood* as an **issue event only**. The separate receipt event remains after T in both views.

## 5. Acceptance use

This oracle is a test specification, not implementation evidence. HIS-01 remains NOT PASSED until the implemented project-wide query returns these answers, and the remaining source-defined historical questions are exercised with reproducible tests and export evidence. HIS-02 remains NOT PASSED until the additional back-entry query passes.
