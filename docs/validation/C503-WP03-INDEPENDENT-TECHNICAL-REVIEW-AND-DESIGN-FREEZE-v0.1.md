# C503-WP03 — Independent Technical Review and Design-Freeze Record v0.1

**Repository:** `Seek-Techs/aec-workflow-engine`  
**Pull request:** [#31 — C503-WP03 C5-MIG-04 implementation design](https://github.com/Seek-Techs/aec-workflow-engine/pull/31)  
**Reviewed head:** `e18ea67afa5a6812a68bbbc36d28bb998a3fe4a9`  
**Review date:** 14 December 2026  
**Review scope:** four core WP03 entities, relationships, uniqueness, provenance/history, discrepancy handling, migration sequencing and verification coverage.  
**Review status:** technical design review completed; seven design decisions dispositioned.  
**Production code:** not reviewed or created as part of the design review.

## 1. Review method and limits

The review examined both PR #31 design documents, the current `backend/apps/history/grants.py` grant foundation, the current `backend/apps/evidence/models.py` and evidence-link service, migrations 0015/0016 and evidence migration 0004, and the supplied MVP v3 entity-review, logical-architecture and validation artefacts.

This is an independent technical assessment of the design content. No authenticated third-party GitHub reviewer identity is asserted. PR #31 had no submitted review or inline review threads at the reviewed state. CI run #403 completed successfully on the reviewed head; this is not database implementation evidence.

## 2. Executive decision

**DESIGN FREEZE: APPROVED FOR C503-WP03 IMPLEMENTATION WITHIN THE AUTHORISED BOUNDARY.**

The four core domain entities are retained. The frozen design adds one supporting immutable mapping-correction history table, reuses the existing EvidenceLink mechanism with target-specific PostgreSQL integrity triggers, and fixes the seven previously open decisions.

The freeze is not technical acceptance, production acceptance, test passage, merge approval, or wider MVP v3 Phase 4 acceptance.

## 3. Findings and dispositions

| Finding | Severity | Review finding | Required disposition |
|---|---|---|---|
| TR-01 | High | Single-column FKs plus duplicated `project_id` do not by themselves prevent a child from referencing a parent in another project or revision. | Frozen: FKs with `PROTECT` plus PostgreSQL insert triggers validating project, exact revision and schema-pin consistency for every relationship. |
| TR-02 | High | Resolution's optional resulting scope could point to another grant revision or project; no current chain constraints were specified. | Frozen: same-project/same-revision trigger; controlled disposition/resulting-scope rules; single append-only resolution chain. |
| TR-03 | High | Application-only JSON Pointer resolution could be bypassed by direct SQL, despite the requirement that structural pointer errors be rejected. | Frozen: application and PL/pgSQL RFC 6901 resolution over the exact JSONB source field, tested against shared vectors. |
| TR-04 | High | Materiality was acknowledged but not represented, attributed or given a deterministic blocker rule. | Frozen: optional disputed-scope FK and materiality outcome on immutable resolution records; material/unassessed remain blocking; non-material requires an attributable reason and does not itself establish scope. |
| TR-05 | High | Mapping metadata corrections with the same four-part unique key had no implementable history pattern. | Frozen: separate immutable mapping-correction event for same-key metadata correction; new superseding mapping for a changed edge. |
| TR-06 | Medium | A single nullable EvidenceLink FK could not represent multiple links and would be awkward to create because EvidenceLink targets exact record/revision identifiers. | Frozen: reuse existing polymorphic EvidenceLink for multiple links; add explicit target-type allow-list and PostgreSQL target/project/revision integrity triggers. |
| TR-07 | Medium | Decimal JSON representation was undefined and could permit binary-float loss or multiple equivalent serialisations. | Frozen: canonical decimal JSON string, exact Decimal arithmetic, explicit lexical grammar and precision/scale validation. |
| TR-08 | High | Migration sequence did not identify the evidence migration dependency or protect historical data against a destructive reverse migration. | Frozen: history 0016 + evidence 0004 dependency; additive 0017; no backfill; irreversible migration guard after persistence; forward recovery only. |
| TR-09 | Medium | Matrix did not directly test all seven decision outcomes, the resolution chain, same-key mapping correction, multiple evidence links or DB pointer resolver. | Frozen: add DD-01-T01–DD-07-T01 and relationship-integrity cases. |

## 4. Four core entity review

### 4.1 ApprovalAuthorityScope

**Disposition: ACCEPT WITH FROZEN CONTROLS.**

Retain one row per operative typed scope dimension. Keep direct FKs to the exact parent revision and exact `ScopeSchemaVersion.version_id`. Do not persist a second independent value-type field. Do not impose uniqueness on `(revision_id, dimension_code)` unless the pinned schema explicitly defines that dimension as single-valued; repeated dimensions may be required for multiple subjects.

The database must reject a scope row unless:
- the revision, schema version and scope row share the same project;
- the schema version equals the parent's exact schema pin;
- the parent pin is non-NULL;
- the typed row is immutable after insertion.

Schema-driven dimension/value/operator validation remains an application contract plus database enforcement where feasible. No latest-schema fallback is allowed.

### 4.2 UnresolvedScopeAssertion

**Disposition: ACCEPT WITH FROZEN CONTROLS.**

Retain the exact immutable revision, one of the four WP02 source fields, a non-NULL field-relative pointer, original wording where present, reason, source reference, evidence linkage, attribution and distinct occurrence/recording times.

Add nullable `disputed_scope_id` to identify the typed row involved in a source/typed discrepancy. It must belong to the same exact revision and project. This link does not convert the unresolved assertion into typed scope.

Structural pointer errors are rejected. They are not unresolved source meaning. An unresolved assertion never establishes scope, unrestricted scope or a positive match.

### 4.3 UnresolvedScopeAssertionResolution

**Disposition: ACCEPT WITH FROZEN CONTROLS.**

Use the existing `HistoricalEventMixin` attribution/time contract. Retain a controlled disposition, reason, source reference, optional resulting scope and materiality outcome. The resulting scope must belong to the same revision/project and must be supported by a source-mapping edge created atomically.

Resolution is a single append-only chain per assertion, with sequence number, predecessor FK, one root, one successor per predecessor, contiguous sequence and same-assertion validation. No mutable current-status field is authoritative.

### 4.4 ApprovalAuthorityScopeSourceMapping

**Disposition: ACCEPT WITH FROZEN CONTROLS.**

Retain the exact four-part uniqueness key:
`(revision_id, source_field_name, source_json_pointer, target_scope_id)`.

The key permits one-to-many and many-to-one mapping but rejects duplicate edges. The target scope must belong to the exact source revision/project. Mapping rows are immutable.

A changed edge is a new row with a supersession reference and reason. A same-key metadata correction is a separate immutable correction event, not a duplicate edge or in-place update.

## 5. Foreign-key and relationship controls

The design must implement both ordinary FKs and cross-column integrity triggers. `PROTECT` is required for historical parent/source relationships; application `PROTECT` alone is not the database integrity boundary.

| Child | Parent relationship | Database rule |
|---|---|---|
| Scope | Grant revision | FK; same project |
| Scope | Scope schema version | FK; same project; exact equality to parent revision pin |
| Assertion | Grant revision | FK; same project |
| Assertion | Disputed scope (optional) | FK; same project and exact same revision |
| Resolution | Assertion | FK; same project |
| Resolution | Resulting scope (conditional) | FK; same project and exact same revision as assertion; exact pinned schema |
| Resolution | Prior resolution (optional) | Self-FK; same assertion; contiguous sequence; one successor |
| Mapping | Grant revision | FK; same project |
| Mapping | Target scope | FK; same project and exact same revision |
| Mapping | Superseded mapping (optional) | Self-FK; same project/revision; one successor; reason |
| Mapping correction | Mapping | FK; same project/revision; append-only sequence |
| EvidenceLink | Assertion/resolution/mapping target | Existing generic target fields; target-specific DB trigger verifies target existence, exact revision and same project as EvidenceAsset |

All critical negative relationship cases must be attempted through direct PostgreSQL SQL, not only Django model validation.

## 6. Uniqueness and immutability

Mandatory constraints:
- four-part unique mapping edge;
- one resolution-chain root per assertion;
- unique resolution sequence per assertion;
- at most one successor per resolution;
- at most one superseding mapping per mapping;
- unique mapping-correction sequence per mapping;
- no update/delete for the four core entities, resolution rows or mapping-correction rows;
- no mutation of mapping identity/edge fields;
- evidence target identity immutable after insertion; withdrawal remains a separate historical event.

Do not add unsupported uniqueness on source pointer alone, target scope alone, or dimension code alone.

## 7. Provenance and history

Use `GrantCreatorAttributionMixin` for created typed scope, unresolved assertion and mapping records. Use `HistoricalEventMixin` for resolution and mapping-correction events. These existing patterns preserve account/identity attribution quality and distinguish occurrence from recording.

Do not infer an individual from an account. Unknown, imported and disputed attribution remain expressible. Source references and evidence links are required/optional as specified; no source wording, actor identity, event time or evidence is fabricated.

The existing EvidenceLink mechanism supports multiple links to one target. Its polymorphic target design has a known dangling/cross-project risk in the broader validation artefacts; for the new WP03 target types, the migration must add target-specific PostgreSQL validation triggers and direct-SQL negative tests. No claim of a conventional FK is made for the generic target columns.

## 8. Seven design decisions — final disposition

| Decision | Frozen resolution |
|---|---|
| DD-01 — discrepancy materiality | Optional `disputed_scope_id` on assertion; immutable resolution carries `not_applicable`, `unassessed`, `material` or `non_material`. Material and unassessed block positive interpretation. Non-material requires reason/attribution and is not a positive scope result. |
| DD-02 — resolution vocabulary | `typed_scope_recorded`, `confirmed_not_scope`, `source_withdrawn`, `unable_to_resolve`. Typed scope requires resulting scope plus matching mapping; other dispositions prohibit resulting scope. |
| DD-03 — resolution history | One append-only linear chain per assertion; sequence 1 root, predecessor FK, contiguous sequence, one successor, same-assertion trigger. |
| DD-04 — mapping correction | Changed edge: new mapping with supersedes FK and reason. Same-key metadata correction: separate immutable `ApprovalAuthorityScopeSourceMappingCorrection` event. Never update or duplicate the edge. |
| DD-05 — multiple evidence links | Reuse existing EvidenceLink; multiple links per assertion/resolution/mapping; register three target types and validate target/revision/project with PostgreSQL triggers. |
| DD-06 — decimal JSON | JSON string with canonical base-10 grammar; exact Python Decimal parsing; schema precision/scale validation; reject JSON float/number and non-canonical forms. |
| DD-07 — PostgreSQL pointer validation | Full deterministic PL/pgSQL RFC 6901 resolver over exact JSONB source field, mirrored by application resolver and shared vectors. |

These are physical-model dispositions within the approved WP03 representation and provenance boundary. They do not add authority evaluation, change WP02 source fields, alter WP01 digest semantics or introduce later work-package capabilities.

## 9. Migration sequencing and safety

1. Add `history.0017_c503_wp03_typed_scope_assertions_mapping.py`, dependent on `history.0016_c503_wp01_wp02_corrective_integrity` and `evidence.0004_evidencelinkwithdrawal`.
2. Create four core tables plus the supporting mapping-correction history table.
3. Add FKs, controlled checks, unique constraints and indexes.
4. Add project/revision/schema-pin/resolution-chain/mapping-correction integrity triggers.
5. Add the PL/pgSQL pointer resolver and assertion/mapping insert triggers.
6. Add immutable-row triggers.
7. Extend EvidenceLink target validation for the three WP03 target types.
8. Execute fresh PostgreSQL migration, upgrade from current accepted schema, representative populated upgrade, regression, recovery and direct-SQL integrity tests.

No automatic backfill is permitted. Do not alter 0015/0016 or the four WP02 JSON fields. The migration must be marked irreversible for production data; use forward recovery rather than destructive rollback once WP03 records may exist.

## 10. Verification coverage

The companion matrix v0.2 retains:
- WP03-HARM-01–12;
- recovered WP03-T01–T17;
- TECH-01 T31-A–T31-G;
- C503-AC01–AC18 allocation;
- MIG-01–MIG-08.

It adds:
- DD-01-T01–DD-07-T01;
- direct PostgreSQL cross-project, wrong-revision, wrong-schema and missing-target tests for every new relationship;
- resolution-chain branching/concurrency/cycle tests;
- mapping same-key correction and changed-edge supersession tests;
- multiple EvidenceLink target/revision/project/withdrawal tests;
- exact decimal round-trip tests;
- shared application/PostgreSQL JSON Pointer vectors;
- immutable-row UPDATE/DELETE tests for every new table.

All test obligations remain NOT EXECUTED until a candidate implementation commit is tested on PostgreSQL and evidence is recorded. SQLite-only evidence is insufficient.

## 11. Review disposition and freeze boundary

**Design disposition:** APPROVED FOR IMPLEMENTATION within C503-WP03 and the accepted C5-IMPL-03 v0.2/C5-MIG-04 boundaries.

**Design freeze:** YES, against design and matrix v0.2.

**Production code:** not part of this review.  
**Migration:** not created or executed as part of this review.  
**Tests:** not executed as part of this review.  
**Technical acceptance:** NOT GRANTED.  
**Production acceptance:** NOT GRANTED.  
**PR merge:** NOT authorised by this review.  
**Wider MVP v3 Phase 4:** NOT COMPLETE / NOT READY.

Any implementation change that alters accepted semantics, the four core entity responsibilities, exact mapping key, schema pin, source-field set or exclusions requires a controlled design change and, where the accepted meaning changes, separate Project Owner approval.
