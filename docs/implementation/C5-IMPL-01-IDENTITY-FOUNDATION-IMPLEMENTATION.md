# C5-IMPL-01 — Identity Foundation Implementation Record

**Work package:** HIS-01.C.5 / C5-IMPL-01  
**Implementation branch:** `implementation/c5-impl-01-identity-foundation`  
**Status:** Implemented in candidate branch; verification pending  
**Scope authority:** Owner-approved C.5 implementation plan v0.1, AD-3, AD-4 and Design Acceptance Matrix v0.2

## 1. Implemented records

The candidate branch introduces four domain records in the history application:

- `IndividualIdentity`: stable, immutable person-identity record with a source reference.
- `IndividualAccountBinding`: immutable, project-scoped relationship between an IndividualIdentity and an immutable provider/account subject. A Django account FK is optional and is not itself proof of identity.
- `IdentityPolicyReference`: immutable project-specific policy revision with source reference, structured policy content and effective interval.
- `IdentityBindingStatusEvent`: append-only status history for Pending, Verified, Disputed and Revoked, including actor/account and optional actor identity, policy/evidence references, occurrence/record/effective times and reason.

No existing identity or authority data is backfilled.

## 2. Services

`create_pending_account_binding` creates the binding and its initial Pending event in one transaction.

`record_binding_status_transition` locks the binding row and appends a validated transition. It refuses invalid transitions, cross-project policy references, missing reasons, unsupported time combinations and positive verification without a policy-designated account/identity pair and the policy's declared evidence types. Each evidence reference must preserve its type, reference and provenance. Policy validity boundaries fail closed when their source precision, timezone and inclusive/exclusive interpretation are not represented.

A Disputed binding remains non-positive until a separate, attributable transition resolves it. Revoked is terminal for that binding. A replacement/reassignment is represented by a separate binding record.

## 3. Safety boundaries

- Authentication/account possession alone does not verify a person.
- Mutable usernames/display names are not used as account subject identifiers.
- The policy's verifier account/identity pair is an explicit project-configured assertion; this implementation does not authenticate the underlying policy source or the authority of the person registering it.
- No identity provider federation, project membership, role occupancy, approval authority, delegation, decision integration or public API is included.
- Overlapping or merely touching effective binding intervals are rejected conservatively by model validation because boundary inclusivity is not yet represented. No PostgreSQL exclusion constraint or race-proof overlap guarantee is claimed in this stage.
- Application-level immutability guards are not a database-tamper-proof guarantee. The binding exposes its latest recorded status; it does not claim that this is an effective-at-time historical projection.

## 4. Migration and tests

Migration: `history.0007_identity_foundation`.

Focused tests cover stable identity immutability, initial Pending creation, immutable account subject, unknown occurrence time, overlapping/touching/non-overlapping rebinding, policy/evidence/verifier requirements, evidence provenance, dispute resolution, terminal revocation, event immutability, project isolation, unresolved policy boundaries and invalid transitions (17 test methods).

All fixtures are synthetic and labelled ILLUSTRATIVE.

## 5. Verification record

CI execution for the exact candidate PR head, PostgreSQL migration, Django checks and full test suite are pending. This record does not claim those checks have passed. Record the exact tested source SHA and workflow run ID here only after successful execution.

## 6. Governance

WP-02 remains frozen. HIS-01 and HIS-02 remain NOT PASSED. P5-T01 remains BLOCKED. Acceptance criteria remain unchanged. MVP readiness remains unestablished. C5-IMPL-01 remains subject to code review, CI evidence and explicit owner acceptance.
