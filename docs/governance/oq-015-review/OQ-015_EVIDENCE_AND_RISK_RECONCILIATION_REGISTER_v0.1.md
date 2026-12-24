# OQ-015 Evidence and Risk Reconciliation Register

**Project:** AEC Workflow Intelligence Engine  
**Date:** 22 December 2026  
**Version:** 0.1  
**Status:** Draft for independent conceptual review  
**Authority:** Project Owner / Gatty1  
**Coverage:** OQE-01 through OQE-20

---

## 1. Purpose and status rules

This register tracks evidence and risks arising from the six approved OQ-015 conceptual directions. The six decisions are approvals for conceptual drafting only.

### Status vocabulary

- **Draft prepared:** a working artefact exists but has not been accepted.
- **Pending:** evidence or assessment has not yet been established.
- **Partially evidenced:** source documentation supports part of the requirement, but the required closure evidence is incomplete.
- **Not established:** the available sources do not demonstrate the required outcome.
- **Deferred to production gate:** not required to complete conceptual drafting, but must be addressed before the relevant production use.
- **Conceptual baseline blocker:** unresolved matter materially changes the meaning, boundary or consistency of the conceptual model and must be resolved or explicitly bounded by the Project Owner before baseline acceptance.

“Pending” does not mean that no work exists. It means that the specific closure evidence required by this register has not been established.

## 2. Readiness distinction

Not every OQE is a blocker to conceptual drafting or independent conceptual review.

- **Conceptual baseline requirements:** establish the coherent meaning, scope, authority boundaries, identity/time/lifecycle semantics and explicit exclusions.
- **Production/operational requirements:** establish legal, contractual, security, provider, device, retention-period and operational procedures before relevant deployment or use.
- **Validation requirements:** demonstrate the behaviour through controlled evidence before acceptance of the relevant capability.

A production-specific item may remain open during conceptual baseline review if its dependency is explicitly stated, the conceptual boundary is safe, and a named owner/review trigger is recorded.

## 3. OQE-01–OQE-20 register

| ID | Current evidence status | Applicable approved decision(s) | Outstanding requirement | Risk/consequence if unresolved | Proposed responsible role | Evidence required for closure | Recommended disposition | Gate classification |
|---|---|---|---|---|---|---|---|---|
| OQE-01 | Draft prepared: consolidated specification v0.1 exists; not independently reviewed or Owner-accepted | A–F | Confirm the specification faithfully incorporates all six decisions and separates approved principles from proposals | Contradictory or overstated conceptual baseline; later documents may treat draft controls as approved | Conceptual Architecture Lead; Project Owner accountable | Reviewed specification; comment/disposition log; Owner acceptance of exact revision if adopted | Submit v0.1 for independent conceptual review; revise only against recorded findings | **Conceptual baseline blocker** to baseline acceptance; not a blocker to review |
| OQE-02 | Not established: no completed role-and-organisation access matrix evidenced in supplied artefacts | A, F | Define project/organisation roles, least-privilege scope, private drafts, controlled sharing and departure access | Unauthorised disclosure or inability to establish who could access records | Information Governance Lead / Project Access Owner | Approved conceptual role-and-organisation matrix; production policy and permission tests later | Prepare conceptual matrix now; operational permissions validated at production gate | Conceptual baseline requirement at principle level; production enforcement is later gate |
| OQE-03 | Not established: no complete classification/sharing rules evidenced | A, B, D, E, F | Define information categories and permitted sharing/processing/export/offline treatment at conceptual level | Confidential or restricted information may be processed, shared or exported inappropriately | Information Governance / Data Protection Lead | Classification and handling matrix; contractual mapping; Owner-approved exceptions | Define conceptual categories and boundaries; legal/security validation before production | Conceptual boundary required; detailed legal mapping is production gate |
| OQE-04 | Not established: no provider-specific assessment or authorisation evidenced | B | Assess providers, purposes, data categories, terms, location, retention, deletion, outage, exit and security | Unauthorised disclosure, provider lock-in, unlawful processing, unavailable core workflow | AI Governance Lead with Legal, Security and Procurement | Provider due-diligence pack; contractual/privacy/security assessment; explicit provider approval | Keep external AI disabled by default; defer provider selection and actual transmission | Production/operational gate; not a blocker to conceptual review if opt-in boundary remains explicit |
| OQE-05 | Not established: no legal/contractual/data-protection retention assessment evidenced | C, D, E, F | Establish applicable retention obligations, ownership, restrictions, deletion authority and legal-hold basis | Premature deletion, unlawful retention, confidentiality breach or inability to reconstruct decisions | Legal Counsel / Records Governance Lead | Applicable legal/contractual assessment; approved record-class schedule and authority | Preserve hybrid direction; record exact periods and legal conclusions as production dependencies | Production/operational gate; conceptual model must retain an explicit policy dependency |
| OQE-06 | Not established: no approved record-class schedule, backup/DR or legal-hold procedure evidenced | C, D, E, F | Define retention classes, backup expiry, restore behaviour, legal holds and authorised restriction/deletion | Inconsistent lifecycle across primary records, exports, backups and offline copies | Records Governance Lead with Security/IT Operations | Approved schedule; backup/DR procedure; legal-hold workflow; deletion evidence | Develop as a production policy package; do not invent retention periods in conceptual model | Production/operational gate |
| OQE-07 | Not established: D4 approved direction exists; detailed export specification does not | D, C, A, F | Specify export scope, package contents, stable identifiers, revisions, relationships, evidence, authority, history and documented interpretation | Export may be incomplete, vendor-dependent or unable to support handover/reconstruction | Information Architecture / Records Lead | Export content and structure specification; sample manifest; declared completeness rules | Draft conceptual export requirements; format selection deferred | Conceptual baseline requirement at capability/meaning level; detailed format is later gate |
| OQE-08 | Not established: no completed export access/integrity security assessment | D, A, C | Define authorisation, attachment-level controls, sensitive-data handling, integrity evidence and export auditability | Data leakage, unauthorised archive access, tampering or misleading integrity claims | Security Lead / Information Governance Lead | Threat assessment; export permission test; integrity verification evidence; audit review | Include required outcomes in concept; implementation controls at production gate | Conceptual access/integrity principles required; technical security assessment is production gate |
| OQE-09 | Not established: no independent archive reconstruction test; source DLV-05 is Fail | D, C, A, F | Demonstrate that an independently interpretable archive can reconstruct a declared decision/evidence chain and disclose omissions | Archive may be unusable or falsely represented as complete | Independent Validation Lead; practising-engineer reviewer | Controlled export package; test protocol; independent reconstruction report; limitations and defects | Make reconstruction an acceptance criterion; do not claim capability before test | Validation gate before export acceptance; not required to complete drafting |
| OQE-10 | Partially evidenced: E4 names initial candidate types, but approval is conditional on professional validation; no validated scope evidenced | E, A, F | Confirm whether observations, photographs, field measurements and draft site notes are safe and useful offline; decide whether any are in MVP | Offline records may be incomplete, insecure or misinterpreted as approved | Site Operations Lead / Practising Engineer / Product Owner | Candidate workflow assessment; data classification; professional review; Owner-approved scope decision | Keep candidate-only status; connected-only MVP remains permitted | Conceptual baseline blocker only if offline is represented as committed MVP scope; otherwise production/MVP scope gate |
| OQE-11 | Not established: no offline security/synchronisation/conflict validation evidenced | E, C, A, F | Define and validate local protection, identity/time provenance, conflict states, human resolution and retention compatibility | Silent overwrite, duplicate records, data loss, unauthorised local access or false approval | Security Lead and Technical Architecture Lead | Threat/risk assessment; synchronisation/conflict test evidence; human-resolution procedure | Preserve explicit-conflict principle; defer implementation design and tests | Production/validation gate |
| OQE-12 | Not established: no device-loss, retry, duplicate or recovery procedures evidenced | E, A, C, F | Define operational response to lost devices, revoked access, interrupted transfer, duplicates, retry and recovery | Unrecoverable or duplicated field records; exposure after departure/device loss | IT Operations / Security Operations | Approved device-loss and recovery procedures; retry/duplicate test results; incident exercise | Defer detailed procedures to operational design; retain as mandatory pre-production condition | Production/operational gate |
| OQE-13 | Partially evidenced: F4 principles and safeguards approved; no operational departure/handover procedure evidenced | F, A, C | Define trigger, authoriser, timing, access adjustment, outstanding task handover and continuity | Departed users retain access, or project work becomes orphaned | Project Governance / HR / Project Manager | Approved departure/handover procedure; access-revocation and assignment-reconciliation evidence | Draft conceptual handover sequence; operational policy before production | Conceptual principle required; detailed procedure is production gate |
| OQE-14 | Partially evidenced: source entity review identifies stable identity need; Owner F decision explicitly requires historical identity/account-binding preservation; implementation not evidenced | F, A, C, D, E | Determine minimum stable identity and account-binding evidence for historical attribution, balanced with privacy and retention duties | Historical decisions become unattributable, or excessive personal data is retained | Identity Governance Lead / Legal and Privacy Lead | Identity lifecycle concept; privacy assessment; historical attribution test; approved retention basis | Resolve identity semantics during conceptual review; detailed identity controls at production gate | **Conceptual baseline blocker** if identity semantics remain ambiguous |
| OQE-15 | Partially evidenced: logical architecture states identity/access, authority, two times, revisions/events and as-at reconstruction principles; validation report records historical reconstruction Fail | A–F | Reconcile identity, authority, event/effective time, recorded time, processing/sync time, lifecycle and historical reconstruction across all six decisions | Conflicting histories, false as-at claims, inability to defend decisions | Lead Conceptual Architect / Data Governance Lead | Cross-cutting definitions; reviewed consistency matrix; traceable examples; independent architecture review | Treat as principal conceptual reconciliation item; no schema prescribed | **Conceptual baseline blocker** |
| OQE-16 | Not established: source logical architecture is explicitly unvalidated and acceptance criteria require human architecture review | A–F | Independent technical architecture review of conceptual responsibilities, dependencies, integrity and boundaries | Logical contradictions or hidden complexity may be carried into baseline | Independent Solution Architect | Review scope, reviewer independence/competence, findings, dispositions and signed conclusion | Commission independent conceptual architecture review after this draft is issued | Required before baseline acceptance; review can now proceed |
| OQE-17 | Not established: no independent practising-engineer review of OQ-015-specific professional safeguards evidenced | B, D, E, F | Review distinction between AI output, evidence, professional review, authority, offline capture and pending approvals | Workflow may imply professional acceptance where only automation or administration occurred | Independent Practising Civil/Structural Engineer, as relevant | Reviewer scope/competence/independence; comments and dispositions; Owner decision on material findings | Obtain professional review of relevant conceptual controls; not a substitute for formal approval | Required before baseline acceptance where professional controls are affected; production review remains ongoing |
| OQE-18 | Not established: acceptance criteria state no criterion passed; scenario walkthroughs not authorised by current direction | A–F | Assess applicable conceptual requirements against source evidence and later controlled validation; preserve Stage 1/Stage 2 distinction | Conceptual claims may be mistaken for demonstrated capability | Validation Lead / QA Lead | Criterion-by-criterion evidence; scenario/model version; expected/actual results; evaluator/reviewer; separate Stage 1 and Stage 2 outcomes | Do not execute scenarios now; prepare evidence mapping and seek separate authorisation when prerequisites are met | Validation gate; not a blocker to drafting or independent review |
| OQE-19 | Not established: no complete named-owner/action/trigger register for all OQ-015 production dependencies evidenced | A–F | Assign accountable roles, risks, actions, restrictions, review triggers and residual acceptance route | Deferred matters become unmanaged and are mistaken as resolved | Project Risk Owner / Project Manager | Approved risk register with named accountable individuals, actions, due/review triggers and restrictions | Prepare role-level proposals now; named individuals and acceptance require Owner confirmation | Required for formal OQ-015 closure consideration; production obligations remain later gates |
| OQE-20 | Not submitted: no formal closure package or separate Project Owner closure decision | A–F | Demonstrate all closure prerequisites and submit a separate closure decision paper | OQ-015 may be treated as closed without evidence or authority | Project Owner / Gatty1, supported by Governance Lead | Closure pack; completed OQE register; independent reviews; unresolved-item dispositions; explicit dated Owner decision | Keep OPEN; submit for closure consideration only after prerequisites are met | Formal governance gate; currently not ready |

## 4. Risk and dependency summary

| Risk ID | Risk statement | Related OQE | Consequence | Proposed owner role | Control/disposition |
|---|---|---|---|---|---|
| OQR-01 | Access permissions and organisation boundaries remain insufficiently specified | 02, 03, 08, 13 | Unauthorised access or sharing | Information Governance Lead | Define conceptual matrix; validate operational rules |
| OQR-02 | External AI provider and data handling remain unassessed | 03, 04 | Confidentiality, legal, security and provider risks | AI Governance Lead | Default off; no provider transmission before approval |
| OQR-03 | Retention and deletion obligations are not established | 05, 06 | Unlawful deletion/retention or lost history | Legal/Records Governance | No specific periods assumed; policy gate |
| OQR-04 | Export completeness may be asserted without sufficient evidence | 07, 08, 09 | Misleading archive and failed reconstruction | Records/Validation Lead | Completeness declaration and independent reconstruction |
| OQR-05 | Offline capture may be mistaken for accepted or approved work | 10, 11, 12 | Unsafe reliance on unreviewed information | Site Operations/Technical Architecture | Candidate-only scope; explicit states; no offline approval |
| OQR-06 | Departure may erase attribution or leave access active | 13, 14 | Accountability and confidentiality failure | Project Governance/Identity Governance | Stable identity, access review and traceable handover |
| OQR-07 | Cross-cutting time and lifecycle definitions may diverge | 15 | Historical reconstruction failure | Lead Conceptual Architect | Resolve definitions before baseline acceptance |
| OQR-08 | Architecture review may treat proposed logical controls as validated design | 16, 18 | Premature baseline/implementation commitment | Independent Architect / Project Owner | Review with explicit scope and status labels |
| OQR-09 | Professional decisions may be confused with AI or administrative actions | 17 | Invalid or unauthorised engineering acceptance | Independent Practising Engineer | Review authority and status separation |
| OQR-10 | Deferred matters may remain ownerless | 19, 20 | Uncontrolled residual risk and premature closure | Project Risk Owner / Project Owner | Named owners, triggers and explicit closure decision |

## 5. Conceptual baseline versus production gate

| OQE | Conceptual review/baseline treatment | Later production/operational treatment |
|---|---|---|
| 01 | Review specification coherence and traceability | Maintain controlled document revisions |
| 02 | Confirm access concepts and permission/authority separation | Enforce permissions and test access boundaries |
| 03 | Define conceptual information categories and sharing boundary | Legal/contractual classification mapping |
| 04 | Confirm opt-in, default-off and human-review boundary | Provider due diligence, contracts, privacy/security approval |
| 05 | Record retention dependency and no invented periods | Legal/contractual retention schedule |
| 06 | Ensure retention concept covers records, backups and legal holds | Operational schedules, backup expiry and deletion procedures |
| 07 | Define archive/selective export semantics and completeness concept | Specify format, package and export implementation |
| 08 | Define access and integrity outcomes | Threat assessment and security verification |
| 09 | Define independent reconstruction as acceptance evidence | Execute controlled reconstruction validation |
| 10 | Keep offline scope conditional and candidate-only | Professional validation and MVP scope decision |
| 11 | Define explicit conflicts and no silent overwrite | Security and synchronisation tests |
| 12 | Record operational hazards and required controls | Device-loss, retry and recovery procedures |
| 13 | Define access/attribution/handover principles | Operational departure procedure |
| 14 | Resolve stable identity semantics | Privacy-approved identity lifecycle controls |
| 15 | Reconcile cross-cutting identity/authority/time/lifecycle concepts | Implement and test historical reconstruction |
| 16 | Obtain independent conceptual architecture review | Detailed design reviews at later gates |
| 17 | Obtain independent professional review of conceptual safeguards | Role-specific professional governance and operational review |
| 18 | Map acceptance criteria and identify required evidence | Run separately authorised scenarios/tests |
| 19 | Assign risk roles, actions and triggers | Maintain operational risk ownership |
| 20 | Define closure criteria and preserve OPEN status | Separate Project Owner closure decision |

## 6. Proposed responsible roles

The roles in this register are proposals, not confirmed appointments. The Project Owner must assign named individuals and approve accountability before formal closure.

- Project Owner / Gatty1 — decisions, exceptions, baseline and closure.
- Lead Conceptual Architect — cross-cutting conceptual consistency.
- Information Governance Lead — classification, sharing and access policy.
- Legal Counsel / Data Protection Lead — legal, contractual and privacy assessment.
- Records Governance Lead — retention, deletion, legal holds and export.
- Security Lead — security risk and control assessment.
- AI Governance Lead — external AI processing governance.
- Site Operations Lead — offline candidate workflows and field practicality.
- Identity Governance Lead — stable identity and account lifecycle.
- Independent Solution Architect — independent architecture review.
- Independent Practising Engineer — professional control review.
- Validation/QA Lead — evidence mapping and controlled validation.
- Project Risk Owner — risk actions, owners and review triggers.

## 7. Recommended closure sequence

1. Review and disposition the consolidated specification v0.1.
2. Resolve or explicitly bound OQE-02, OQE-03, OQE-14 and OQE-15 at conceptual level.
3. Obtain independent conceptual architecture review (OQE-16).
4. Obtain relevant independent practising-engineer review (OQE-17).
5. Complete role-level risk assignment and obtain Project Owner confirmation of named owners (OQE-19).
6. Reconcile the OQE register and identify production-gate matters that may remain open with explicit restrictions and review triggers.
7. Submit a separate OQ-015 closure paper with evidence, residual risks and exact closure scope.
8. Obtain a separate, dated Project Owner closure decision (OQE-20).

This sequence does not authorise scenario execution, implementation, deployment, Track B or baseline freeze.

## 8. Recommendation

**OQ-015 remains OPEN.**

The evidence package is suitable to support independent conceptual review of the consolidated draft, but it is not sufficient for formal OQ-015 closure.

The conceptual baseline should not be held hostage to every provider-specific, operational or legal detail if those matters can be safely bounded as production gates. However, identity, authority, time, lifecycle, information-sharing boundaries and historical reconstruction semantics must be coherent or explicitly bounded before conceptual baseline acceptance.

**Recommended next state:** Independent conceptual review in progress; OQ-015 OPEN; no implementation authorisation.

---

**End of register.**
