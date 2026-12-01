# Milestone 1 — EvidenceAsset replacement and supersession

**Build increment:** AEC-WE-M1-0.4.0  \n**Verification:** GitHub Actions run [46640950371](https://github.com/Seek-Techs/aec-workflow-engine/actions/runs/46640950371), success; 27/27 tests passed.  
**Baseline:** AEC-MVIS-001 v0.1; WP-02 conceptual baseline remains frozen.

## Purpose

Implement the logical architecture rule that replacement creates a new EvidenceAsset that supersedes the earlier asset. The original asset and its file remain preserved and retrievable.

## Supersession event

`EvidenceSupersession` is a separate, immutable event linking:
- `original_asset`
- `replacement_asset`
- `superseded_by` (the user who recorded the replacement)
- `reason`
- `occurred_at` (when the supersession took effect)
- `recorded_at` (when the system recorded the event)

The original and replacement are distinct EvidenceAssets. One asset may be replaced once, and may itself be the replacement in a preceding event and the original in a later event. This permits a linear chain such as A → B → C while preventing a second replacement branch from the same original and preventing cycles. Both assets must belong to the same project.

The lifecycle status is derived from the supersession event: an asset with an outgoing supersession event is `superseded`; otherwise it is `registered`. No status update is written back to the immutable EvidenceAsset row.

## API

All endpoints require an authenticated session and retain the interim uploader/staff access rule.

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/evidence/{original_asset_id}/replace/` | Upload a new asset and record its supersession of the original |
| GET | `/api/evidence/{evidence_asset_id}/history/?at={ISO-8601}&view={as_known_then|as_now_understood}` | Reconstruct the asset's supersession state at a selected time |

Replacement multipart fields:
- `file` — replacement file (required)
- `reason` — supersession reason (required)
- `occurred_at` — optional ISO 8601 event time; defaults to current time
- `captured_at`, `source_device_or_import_method`, `provenance_trust_level` — optional evidence provenance fields

The replacement inherits the original asset's project scope. The actor is the authenticated user making the replacement request. A different project cannot be selected.

Evidence metadata now reports:
- `lifecycle_status`
- `supersedes_asset_id`
- `superseded_by_asset_id`

## Historical query semantics

The history endpoint requires `at` and accepts:
- `as_known_then`: an event is visible only when its `recorded_at` is on or before the selected time.
- `as_now_understood`: an event is visible when its `occurred_at` is on or before the selected time, including an event recorded later.

The response reports `not_yet_registered`, `registered` or `superseded`, plus the relevant asset relationship and event metadata. This is a scoped supersession-history query, not yet the complete project-wide historical reconstruction service described in LOGICAL_ARCHITECTURE §11.

## Automated tests

`tests/test_evidence_supersession.py` exercises:
1. Replacement creates a distinct asset and preserves original file bytes and SHA-256.
2. Actor, reason, occurred-at and recorded-at are preserved.
3. Original and replacement metadata distinguish superseded and registered states.
4. A linear A → B → C replacement chain remains retrievable.
5. An already-superseded original cannot be replaced again.
6. Missing reason and missing/empty file are rejected.
7. Supersession events cannot be edited or deleted through model methods.
8. Cross-project supersession is rejected.
9. As-known-then and as-now-understood queries return different states for a back-entered event.
10. Invalid history query parameters are rejected.

## Boundaries and limitations

- The event is protected by application/model safeguards and database uniqueness/foreign-key constraints. Direct SQL or privileged database administration can still bypass model-level immutability.
- The actor is the authenticated user; formal ApprovalAuthority and ProjectMembership enforcement are not implemented.
- The event time is supplied by the user or defaults to system time; no independent trusted-time service exists.
- A replacement does not automatically transfer or rewrite EvidenceLinks. Existing links remain attached to the original asset. New links to the replacement are separate records.
- Decision-basis snapshots, project-wide as-at reconstruction and export are not implemented.
- Retention, restriction and lawful deletion remain unresolved.

This increment does not change EVD-03 or any other acceptance status. P5-T01 remains BLOCKED until the complete evidence chain and required decision-basis behaviour are implemented and tested.
