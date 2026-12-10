# C5-IMPL-03 — WP03 Implementation Authorisation Request v0.1

**Proposed increment:** C503-WP03 — Typed Grant Scope  
**Definition:** `docs/implementation/C5-IMPL-03-WP03-IMPLEMENTATION-DEFINITION-v0.1.md`  
**Current verified baseline:** `ef103e20ef0c7edf53122494e095e62aafd9d1c8`  
**Status:** PREPARED FOR TECHNICAL REVIEW — NOT AUTHORISED

## 1. Reason for separate authorisation

WP01 and WP02 are now accepted, merged and post-merge verified. They establish the immutable scope-schema version foundation and stable grant identity/revision foundation.

WP03 adds typed scope records that consume those foundations. It is a distinct implementation increment and must have a bounded definition, test allocation, technical review and explicit Project Owner authorisation.

## 2. Proposed implementation scope

Authorise only:
- `ApprovalAuthorityScope` typed scope-dimension representation;
- exact `ApprovalAuthorityRevision` parent relationship;
- mandatory exact `ScopeSchemaVersion` pinning and parent/schema consistency;
- schema-defined dimension identity, value type, allowed value and operator/semantics validation;
- explicit unknown, unsupported and unresolved representations;
- explicit unrestricted scope only where source and schema establish it;
- source wording and exact source-location traceability;
- immutability, protective deletion and project/schema/revision integrity;
- additive WP03 migration required for these records;
- WP03 focused tests and WP01/WP02 regression.

The overall C5-MIG-04 acceptance and consolidated migration evidence remain assigned to WP08.

## 3. Prohibited scope

No authorisation is sought for:
- WP04 lifecycle events or lifecycle evaluation;
- WP05 grant revision lineage completion;
- WP06 grant-level supersession;
- WP07 per-grant reconstruction;
- WP08 C5-MIG-04 consolidation/acceptance;
- WP09 consolidated acceptance/regression package;
- C5-IMPL-04 delegation;
- C5-IMPL-05 authority verification, holder matching, grant evaluation or conflict resolution;
- C5-IMPL-06 AuthorityExercise or decision integration;
- project-wide reconstruction/export verification;
- multi-party approval.

A stored typed scope value does not establish that a grant authorises a person or decision.

## 4. Proposed preconditions

Before coding:
1. Independent technical review of WP03 Definition v0.1.
2. Review findings resolved and disposition recorded.
3. WP03 acceptance/test allocation approved.
4. WP08 migration boundary and additive migration sequence confirmed.
5. Refresh `main` SHA and migration state; run/verify required baseline CI.
6. Create a new WP03 implementation branch from the verified baseline only after authorisation.

The current baseline SHA is a planning reference. If `main` advances before authorisation, it must be refreshed and reverified; do not assume this SHA remains current.

## 5. Required evidence and gates

The WP03 implementation PR must provide:
- exact Definition v0.2 and WP03 definition traceability;
- migration impact statement;
- predeclared expected test results;
- focused PostgreSQL tests including direct-SQL integrity tests;
- fresh and upgrade migration evidence;
- WP01/WP02 regression results;
- successful required CI on exact PR head;
- normal independent technical review;
- separate technical acceptance and Project Owner acceptance;
- separate merge authorisation;
- post-merge CI on exact merge commit.

No review waiver is requested or implied.

## 6. Requested Project Owner decision

After technical review, the Project Owner may approve or decline the following:

> I approve WP03 Typed Grant Scope Definition v0.1 and authorise C503-WP03 implementation from the refreshed, verified main baseline, limited to the scope and exclusions in the definition and this request. This does not authorise WP04–WP09 or any authority-evaluation, delegation, decision-integration, project-wide reconstruction or export capability. It does not accept C5-IMPL-03 as complete, grant HIS-01/HIS-02 acceptance or establish MVP readiness.

Until the Project Owner gives that explicit decision, WP03 implementation authorisation remains NOT GRANTED.
