# OQ-015-A–F Cross-Decision Consistency Matrix

**Version:** 0.1 | **Date:** 22 December 2026 | **Status:** Supporting review artefact

## 1. Decision-to-decision matrix

| Pair | Shared concern | Consistency requirement | Current assessment | Remaining review |
|---|---|---|---|---|
| A ↔ B | Access to external processing | Processing must be separately authorised; general project access does not imply AI-processing consent | Consistent in principle | Define who may authorise provider/purpose/data category |
| A ↔ C | Access versus preservation | Revoking access does not delete records or erase history | Consistent | Define post-membership access and restriction authority |
| A ↔ D | Export permission | Selective/archive exports must enforce project, organisation, attachment and evidence permissions | Consistent | Define export authorisation and cross-org visibility |
| A ↔ E | Offline access | Offline capture scope and local copies remain subject to approved access and data classification | Consistent | Device, local storage and revocation controls |
| A ↔ F | Departure | Access revocation must preserve authorised project continuity and historical attribution | Consistent | Handover and post-departure access rules |
| B ↔ C | AI data lifecycle | Provider inputs, outputs and temporary processing data require retention/deletion treatment | Consistent | Provider-specific retention, deletion and legal basis |
| B ↔ D | AI output in export | AI outputs and human dispositions remain distinct in exported records | Consistent | Export manifest must identify processing provenance |
| B ↔ E | AI and offline | External processing remains opt-in; offline status does not bypass authorisation or classification | Consistent | Offline-to-online processing authorisation |
| B ↔ F | AI and departure | Departing user’s AI actions and review decisions remain attributed; access may be revoked | Consistent | Stable actor identity and continuing record access |
| C ↔ D | Retention and archive | Export must respect restriction/deletion/legal-hold policy; archive completeness must disclose omissions | Consistent | Archive treatment of restricted/deleted items |
| C ↔ E | Retention and local data | Local offline copies, retries and device remnants require retention/deletion treatment | Consistent | Local cache expiry, backup and device-loss policy |
| C ↔ F | Retention and departure | Departure does not itself trigger deletion; retention follows authorised policy | Consistent | Identity data retention and lawful restriction |
| D ↔ E | Export and offline provenance | Export preserves original capture, recorded and synchronisation history | Consistent | Define evidence of successful transfer and conflict state |
| D ↔ F | Export and attribution | Archive preserves original authorship, authority, pending approvals and handover events | Consistent | Identity/account binding and archive completeness tests |
| E ↔ F | Offline and departure | Access revocation/device loss must not erase local-origin records or silently resolve pending sync | Consistent | Recovery and secure device handling |

## 2. Cross-cutting concept matrix

| Concept | Required meaning | Decisions | Status |
|---|---|---|---|
| Identity | Stable individual/organisation identity distinct from active account state | A, B, D, E, F | Conceptual reconciliation required |
| Permission | Scope-limited right to perform an operation | A, B, D, E, F | Owner principle approved; matrix pending |
| Responsibility | Current assignment to perform or coordinate work | F; also A | Reassignment permitted with audit |
| Authority | Valid right to make a defined professional/administrative decision | A, B, E, F | Must remain separate from access and assignment |
| Event/effective time | When activity occurred or state took effect | C, D, E, F | Definition required |
| Recorded time | When information entered the system | D, E, F | Definition required |
| Processing time | When software/external AI processing occurred | B, D | Conceptual distinction required |
| Synchronisation time | When offline-origin information transferred/reconciled | E, D | Conceptual distinction required |
| Decision time | When authorised human decision was made | A, B, C, D, F | Exact decision basis required |
| Revision | Material content version | C, D, E, F | Existing architecture proposal; unvalidated |
| Lifecycle event | Status/administrative change without silent rewrite | A, C, D, E, F | Existing architecture proposal; unvalidated |
| Evidence provenance | Origin, actor, time, source and trust limits | B, C, D, E, F | Needs detailed reconciliation |
| As-at view | “As known then” versus “as now understood to have occurred” | C, D, E, F | Required; existing HIS tests fail |
| Conflict | Competing or inconsistent records requiring explicit disposition | C, D, E, F | Offline conflict principle approved; broader corrections need review |
| Handover | Transfer of responsibility without rewriting authorship/authority | A, F | Principle approved; process pending |

## 3. Consistency findings

- No direct contradiction is identified among the six Owner-approved directions.
- The main integration risk is not contradiction but underspecification: the same identity, authority, time and lifecycle concepts must work across all six domains.
- The existing logical architecture already proposes stable identity, two times, exact decision references, event-derived status, one linking mechanism and authority at decision time. Those are useful source concepts, but the architecture remains unvalidated.
- The current validation report records historical reconstruction failure. This matrix is a conceptual reconciliation aid, not evidence that reconstruction works.
- No entity, attribute, relationship, API or storage design is approved by this matrix.

## 4. Review conclusion

**Conceptual consistency:** No identified direct conflict; cross-cutting definitions remain subject to independent review.

**Baseline implication:** Identity, authority, time, lifecycle and as-at reconstruction semantics should be resolved or explicitly bounded before conceptual baseline acceptance.

**Production implication:** Provider assessments, retention schedules, security implementation, export testing, offline device controls and operational departure procedures may remain later gates if the conceptual boundaries and accountable owners are explicit.
