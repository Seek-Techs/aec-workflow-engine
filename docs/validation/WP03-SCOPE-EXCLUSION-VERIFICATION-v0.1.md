# WP03 Scope-Exclusion Verification v0.1

**Work package:** C503-WP03  
**Implementation baseline:** `main` `9ea7cd0cc5aa56d00a85e1e3ab5987d69c81e365`  
**Remediation branch:** `implementation/wp03-ta-remediation`  
**Reviewed code head:** `a4cbba19179aa7a247764e6a83c75d8a6c6cbfaa`  
**Status:** Bounded source inventory; pending independent review.

## 1. Purpose and method

WP03-T17 requires evidence that the WP03 implementation did not introduce decision-specific authority evaluation or later capabilities excluded from its frozen scope.

The inventory reviewed:
- model classes in `backend/apps/history/models.py`, `identity.py`, `membership.py` and `grants.py`;
- WP03 service functions in `backend/apps/history/grant_scope_services.py`;
- decision models/services/views in `backend/apps/decisions/`;
- evidence models/services/views in `backend/apps/evidence/`;
- root URL configuration `backend/config/urls.py`;
- migration 0017 and its reverse guard;
- WP03 tests and current remediation test additions.

This is a bounded repository source inventory. It is not a proof about future branches, external services or runtime code not present in the inspected repository.

## 2. WP03 implementation actually present

The implementation contains the four core WP03 entities and the supporting immutable mapping-correction history record:

- `ApprovalAuthorityScope`
- `UnresolvedScopeAssertion`
- `UnresolvedScopeAssertionResolution`
- `ApprovalAuthorityScopeSourceMapping`
- `ApprovalAuthorityScopeSourceMappingCorrection`

It reuses WP01/WP02 foundations:
- `ApprovalAuthority`
- `ApprovalAuthorityRevision`
- `ApprovalAuthorityHolderBasis`
- `ScopeSchemaVersion`

The WP03 service module contains:
- `record_typed_scope_resolution`
- `record_non_typed_scope_resolution`
- `correct_scope_mapping_metadata`

These services record typed-scope interpretation, unresolved assertion disposition and source-mapping metadata correction. They do not evaluate whether a decision is authorised.

The remediation branch additionally changes `source_json_pointer` model validation to permit the valid empty RFC 6901 root pointer, with migration 0018 recording Django migration state. This aligns implementation with the frozen design and does not add a new capability.

## 3. Exclusion inventory

| Excluded capability | Source inventory result | Evidence / boundary |
|---|---|---|
| WP04 grant lifecycle event records and evaluation | No grant lifecycle evaluator or grant-event service identified in WP03 models/services/routes. | `grants.py` has authority/revision/holder/scope foundations; `grant_scope_services.py` has only typed/untyped scope resolution and mapping correction. |
| WP05/WP06 completion of grant revision lineage or grant-level supersession | WP03 does not add a grant-level supersession evaluator or lifecycle service. Existing revision predecessor data is not represented as completion of WP05/WP06. | No new WP03 service or API for grant-level supersession. |
| WP07 per-grant historical reconstruction service | No per-grant as-at reconstruction service identified. | No such service in `grants.py`, `grant_scope_services.py` or root URL routes. |
| Delegation or sub-delegation | No delegation/sub-delegation model or service introduced. | No delegation class in the inspected history/grants model inventory; no delegation route. |
| Delegation child-grant validation | No child-grant/delegation validation service identified. | No corresponding model, service or route. |
| Authority-verification service or decision-specific scope comparison | No evaluator determines whether a particular decision falls within a grant's matter, typed scope, conditions, limits or validity period. | `ReviewDecision` records a verification status, but decisions API explicitly states formal ApprovalAuthority and ProjectMembership checks are not implemented. |
| Holder-to-individual or role-occupancy evaluation | Identity, membership, role-occupancy and holder-basis records exist, but WP03 does not resolve a grant holder against an individual/role at a decision date. | `identity.py`, `membership.py`, `grants.py`; no evaluator in `grant_scope_services.py`. |
| `AuthorityExercise` | No model or service introduced. | Absent from inspected model classes, services and routes. |
| `ReviewDecision` modification | WP03 does not alter the decision model or decision service. | `backend/apps/decisions/models.py`, `services.py` and `views.py` are outside the WP03 implementation change set. |
| Decision-basis snapshot integration | WP03 does not add grant/scope snapshots to `DecisionBasisSnapshot` or change the decision basis service. | Decision-basis model/service remains in `backend/apps/decisions/`; no WP03 integration added. |
| Project-wide historical reconstruction or export verification | Not implemented by WP03. | Separate HIS-01 plan records project-wide reconstruction as not implemented/not passed; no project-wide query route added. |
| Multi-party, sequential, concurrent or joint-signature approval | No approval-sequence or signature workflow introduced by WP03. | No corresponding WP03 model, service or route. MVP single-step approval is a separate Owner decision. |
| Project-wide authority matrix or participant permission enforcement | Not introduced by WP03. | No grant evaluation or permission matrix route/service added. |

## 4. API and route boundary

The inspected `backend/config/urls.py` exposes health, evidence and decision-basis routes. No WP03 route was added for:
- evaluating a decision against a grant;
- exercising an authority;
- delegating authority;
- validating a child grant;
- resolving an individual/role holder at a decision date;
- multi-party approval;
- project-wide historical reconstruction.

The existing decision API's explicit “not implemented” authority notice is consistent with this boundary.

## 5. Test boundary

The WP03 test suite covers typed scope, unresolved assertions, source mapping, mapping corrections, resolutions, evidence links and PostgreSQL integrity/immutability.

The tests do not introduce or exercise a decision-specific authority evaluator, delegation workflow, AuthorityExercise, multi-party approval or project-wide reconstruction. The new TA-B01–TA-B04 tests remain within the same boundary.

## 6. Result and limitations

**Bounded scope-exclusion finding: NO UNAUTHORISED WP03 CAPABILITY IDENTIFIED in the inspected source inventory.**

This finding means the inspected WP03 implementation remains within its frozen scope. It does not mean the excluded capabilities are implemented elsewhere, accepted for MVP v3, or unnecessary to the wider product.

The finding remains pending:
- current-head CI completion for the remediation branch;
- independent review of the scope inventory and TA-B05 register;
- confirmation that no unreviewed code change is introduced before the evidence package is frozen.

No broader C5-MIG-04, WP04–WP08 or MVP v3 Phase 4 acceptance is implied.
