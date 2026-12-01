# Milestone 1 — EvidenceLink implementation

**Scope:** one evidence asset can be related to multiple exact target revisions; withdrawing a relationship preserves the asset and all other relationships.

## Implemented model

`EvidenceLink` has:
- Stable UUID identity.
- Protected foreign key to one `EvidenceAsset` (no file copy).
- `target_type`, `target_record_id` and `target_revision_id`.
- Purpose: `supports`, `contradicts` or `context`.
- Creator and creation timestamp.
- Optional withdrawal timestamp, withdrawing user and mandatory reason.

The target record and revision identifiers are UUID references. They are stored as typed references rather than generic free-text URLs. The target domain models are not yet implemented, so this increment cannot verify that a target exists or independently enforce that the target belongs to the same project. Project context is inherited from the linked asset.

## Lifecycle rules

- A link is created active.
- Target identity, revision, purpose, asset and creator cannot be changed through the model's ordinary save path.
- Withdrawal is a one-time transition requiring actor, timestamp and reason.
- A withdrawn link remains queryable and is returned by the list endpoint with status `withdrawn`.
- A second withdrawal is refused.
- Application-level deletion is refused for EvidenceLink.
- Withdrawing a link does not change or delete its EvidenceAsset or any other link.

These are application/model safeguards, not database-level tamper-proof controls. Direct SQL or privileged database administration can bypass model methods; database-level enforcement remains future work.

## API

All endpoints require an authenticated session.

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/evidence/{evidence_asset_id}/links/` | List all links, including withdrawn links |
| POST | `/api/evidence/{evidence_asset_id}/links/create/` | Create a link |
| POST | `/api/evidence-links/{evidence_link_id}/withdraw/` | Withdraw a link with a reason |

Create fields:
- `target_type`
- `target_record_id` (UUID)
- `target_revision_id` (UUID)
- `purpose` (`supports`, `contradicts`, `context`)

Withdrawal field:
- `reason` (required)

The current interim access rule remains: the evidence uploader or staff/superuser may access its asset and links. ProjectMembership and organisation-level authorisation are not yet implemented.

## Automated coverage

`tests/test_evidence_links.py` covers:
1. One asset linked to multiple distinct target revisions.
2. Purpose, exact target references, creator and creation timestamp.
3. Withdrawal of one link while the asset and another link remain.
4. Listing both active and withdrawn relationships.
5. Continued integrity-checked download of the original asset after link withdrawal.
6. Mandatory withdrawal reason.
7. Refusal of repeated withdrawal without rewriting the first event.
8. Refusal to edit or delete a link.
9. Invalid purpose and missing target identifiers.

CI verification status for this source increment is recorded separately in the build manifest and implementation status after the workflow completes.

## Explicitly not implemented

- Evidence asset replacement/supersession.
- Decision-basis snapshots.
- As-at historical reconstruction and export.
- Existence/project-scope validation against target domain models.
- ProjectMembership and organisation-level access control.
- Database-level append-only enforcement or retention controls.

P5-T01 remains BLOCKED. No acceptance criterion status is changed by this implementation increment.
