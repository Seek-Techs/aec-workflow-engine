# OQ-015 Outstanding Issues and Deferred-Capabilities Register

**Version:** 0.1 | **Date:** 22 December 2026 | **Status:** Draft for independent conceptual review

## 1. Outstanding conceptual issues

| ID | Issue | Why it matters | Proposed owner role | Required disposition |
|---|---|---|---|---|
| OQI-01 | Minimum stable identity and account-binding evidence | Historical attribution must survive account deactivation without unnecessary personal-data retention | Identity Governance + Privacy/Legal | Define conceptual minimum and privacy boundary |
| OQI-02 | Record-level cross-organisation visibility | Project-scoped access alone may not resolve contractor-private or consultant-private records | Information Governance | Define sharing categories and exceptions |
| OQI-03 | AI authorisation authority | Opt-in must identify who may authorise provider, purpose and data category | AI Governance + Project Owner | Define authority boundary |
| OQI-04 | Processing provenance | AI output must remain distinguishable from human decision and physical execution | Conceptual Architect | Define minimum conceptual provenance |
| OQI-05 | Retention classes and deletion authority | Historical integrity must coexist with lawful restriction/deletion | Records Governance + Legal | Define classes and authority; periods can be later gate |
| OQI-06 | Legal holds and backup lifecycle | Restriction/deletion must be consistent across backups and exports | Records Governance + Security | Define conceptual obligation; operational procedure later |
| OQI-07 | Export completeness semantics | An incomplete archive must not be represented as complete | Records/Information Architect | Define declared scope, dependency and limitation concepts |
| OQI-08 | Export authority and restricted-item treatment | Archive export may disclose sensitive or legally held information | Information Governance + Security | Define conceptual authorisation and omission disclosure |
| OQI-09 | Offline MVP inclusion | E4 allows connected-only MVP if safe offline delivery is not demonstrated | Product Owner + Site Operations | Decide scope only after professional validation |
| OQI-10 | Offline time provenance | Device clocks and late synchronisation can distort historical interpretation | Technical Architect + Validation Lead | Define event/recorded/sync time semantics |
| OQI-11 | Conflict taxonomy and authority | “Conflict” may mean duplicate, concurrent edit, source disagreement or state conflict | Technical Architect + Professional Reviewer | Define conceptual classes and human escalation boundary |
| OQI-12 | Departure trigger and authorisation | Access termination timing and responsibilities are organisation-specific | Project Governance + HR/Legal | Define conceptual trigger and production procedure |
| OQI-13 | Pending approval handover | A pending decision must not become approved through reassignment | Project Governance + Professional Reviewer | Preserve pending status and require new authorised decision |
| OQI-14 | Unresolved findings during handover | Outstanding observations/actions must not close automatically | Site/Quality Lead | Keep open until reviewed/resolved |
| OQI-15 | Identity, authority and historical reconstruction integration | Core historical questions depend on consistent actor and authority histories | Lead Conceptual Architect | Reconcile before baseline acceptance |
| OQI-16 | Proposed versus approved controls | Existing source documents are drafts and proposed architecture, not validated design | Document Control / Architect | Maintain status labels and decision traceability |
| OQI-17 | OQ-015 production restrictions and risk ownership | Open production matters must remain managed if OQ-015 later closes with bounded residuals | Project Risk Owner | Assign named owners, actions and review triggers |
| OQI-18 | Relationship to PC-11 and Phase 4 | OQ-015 drafting must not be mistaken for Phase 4 or WP03 acceptance | Project Governance | Keep governance gates separate |

## 2. Deferred capabilities

| ID | Capability | Current disposition | Conditions for reconsideration |
|---|---|---|---|
| DEF-01 | Full offline workflow execution | Deferred | Separate Owner decision, security assessment and validation |
| DEF-02 | Automatic resolution of material engineering conflicts | Deferred; no silent resolution | Explicit authority/risk decision and controlled validation |
| DEF-03 | Mandatory offline capability in initial MVP | Not required | Demonstrate safe feasibility and obtain separate scope approval |
| DEF-04 | Named external AI provider/model | Not selected | Provider, purpose, data classification, contract, privacy/security and cost review |
| DEF-05 | Unrestricted external AI transmission | Not permitted | Not compatible with B2 without explicit authorisation and safeguards |
| DEF-06 | Specific export format/technology | Not selected | Documented format, portability and independent interpretation review |
| DEF-07 | Automated completeness certification | Not approved | Completeness criteria and independent reconstruction evidence |
| DEF-08 | Specific retention periods | Not set | Legal, contractual and organisational assessment |
| DEF-09 | Automatic deletion on user departure | Not approved | Authorised policy and dependency/legal review |
| DEF-10 | Automatic transfer of pending approvals as approved | Prohibited | A new authorised decision is required |
| DEF-11 | Automatic closure of unresolved findings on departure | Prohibited | Proper review and resolution required |
| DEF-12 | Database schema, APIs and deployment architecture | Deferred | Separate architecture and implementation authorisation |
| DEF-13 | Cross-border processing/residency decisions | Open production matter | Legal, contractual and security review |
| DEF-14 | Advanced GIS/BIM, integrations and offline workflow orchestration | Outside this OQ-015 scope | Separate product/architecture decision |

## 3. Baseline versus production gate

**Must be coherent or explicitly bounded before conceptual baseline acceptance:**
- stable identity and historical attribution semantics;
- permission/responsibility/authority separation;
- event/effective time versus recorded time;
- material revision versus lifecycle event;
- “as known then” versus “as now understood”;
- controlled sharing, AI opt-in, export completeness and offline conflict boundaries;
- pending approvals and unresolved findings during departure.

**May remain for later production/operational gates if explicitly owned and restricted:**
- provider-specific due diligence and contracts;
- exact retention periods and backup schedules;
- production security architecture and device-management controls;
- final export file formats and implementation;
- offline device-loss/retry procedures;
- operational HR/departure runbooks;
- production legal/privacy compliance assessments.

## 4. Governance note

The status “deferred” does not mean “resolved”. Every deferred item requires a responsible role, restriction, review trigger and a route back to the Project Owner if its assumptions change.

OQ-015 remains OPEN until its separate closure requirements are met and the Project Owner makes an explicit closure decision.
