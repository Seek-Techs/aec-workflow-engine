# WP03-§5-DEC-01 — Unresolved Scope Assertion Treatment

**Decision authority:** Project Owner  
**Decision date:** 8 December 2026  
**Decision status:** APPROVED — specification clarification  
**Option:** A  
**Implementation effect:** This decision does not grant WP03 implementation authorisation.

## 1. Decision provenance

The Project Owner's formal instruction on 8 December 2026 at 18:05:04 UTC was:

> “My formal WP03 §5 decision is Option A. §7.1 treatment: conditional. Please record the decision, identify any required parent-specification clarification, and update the decision gate without authorising implementation.”

The Project Owner subsequently confirmed approval at 18:12:12 UTC:

> “yes, i formally approve”

This record captures the Project Owner's decision as recorded in the project decision history. It is not a digital signature or independent review.

## 2. Approved decision — Option A

Permit a separately represented UnresolvedScopeAssertion associated with an ApprovalAuthorityRevision where scope_schema_version IS NULL, subject to the following controls:

1. UnresolvedScopeAssertion is not ApprovalAuthorityScope and does not establish operative grant scope.
2. Operative typed scope requires the exact immutable ScopeSchemaVersion.
3. A mixed typed/unresolved revision requires the exact schema pin for typed scope records.
4. An unresolved-only revision may remain unpinned because it contains no operative typed scope.
5. No schema pin, empty typed-scope collection or empty source JSON object means unrestricted scope or absence of conditions.
6. An unresolved assertion does not establish or extend authority.
7. It cannot satisfy a required typed-scope dimension.
8. It cannot produce a positive scope-match result.
9. It cannot evidence unrestricted scope.
10. It must not be silently converted to typed scope.
11. It remains visibly unresolved in review and reconstruction while unresolved.
12. A grant with material unresolved scope cannot receive a positive authority-verification result where that matter is material.

## 3. Preservation and later resolution

Preserve exact original source wording, instrument/version/location, grant/revision relationship, reason for unresolved status, provenance/evidence, actor and attribution quality, occurrence and recording times, and correction/resolution history.

A later resolution uses a separately attributable typed-scope record under the exact immutable schema. The original unresolved assertion remains unchanged and retrievable. Material changes follow applicable immutable revision/correction rules. Structural integrity must be enforced. The unresolved outcome is reserved for valid source information whose meaning cannot be established; malformed or structurally invalid typed records are not made acceptable by labelling them unresolved.

## 4. Required parent-specification clarification

The harmonisation is recorded in the current WP03 definition, data-model specification, implementation plan, event/validation specification and Design Resolution Register. The four WP02 JSON fields remain immutable grant-revision content assertions. Source-to-typed mapping is explicit, source-supported and traceable. Material discrepancies remain visible and block positive scope interpretation until authorised disposition.

## 5. Governance and implementation boundary

This is a specification clarification only. It does not freeze the WP03 definition, close OQ-WP03-11, pass the WP03 readiness gate or authorise WP03 implementation. Programme-level AD-20 is not a substitute for the separate WP03-specific readiness and authorisation decision.

**Project Owner decision:** APPROVED.  
**WP03 implementation status:** NOT AUTHORISED.