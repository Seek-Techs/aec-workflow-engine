# Milestone 1 — EvidenceAsset implementation note

**Build target:** AEC-WE-M1-0.2.0  
**Baseline:** AEC-MVIS-001 v0.1  
**Status:** Implementation source committed; CI verification pending.

## 1. Scope

This increment implements the first Evidence domain capability only: file registration as one EvidenceAsset, stable UUID identity and project UUID scope, capture/source metadata, uploader and upload time, SHA-256 capture, integrity re-check against stored bytes, metadata retrieval, verified download, and application-level refusal of ordinary ORM update/delete.

EvidenceLink, replacement/supersession, withdrawal history, decision-basis snapshots and full project membership/organisation access control are not implemented in this increment.

## 2. Evidence integrity behaviour

The hash is calculated from uploaded bytes before storage. Stored bytes are subsequently read and hashed again when metadata is retrieved or a download is requested.

- verified: stored bytes match the registered SHA-256.
- mismatch: stored bytes exist but produce a different SHA-256; download is refused.
- missing: the storage object cannot be opened; download is refused.

SHA-256 establishes whether retrieved bytes match the bytes registered by this application. It does not establish who created the file, when it was captured, whether its contents are technically correct, or whether the source is trustworthy. Those are separate provenance and professional-review questions.

## 3. API surface

All routes require an authenticated user.

| Method | Route | Purpose |
|---|---|---|
| POST | /api/evidence/ | Multipart file registration |
| GET | /api/evidence/{evidence_asset_id}/ | Metadata and current integrity check |
| GET | /api/evidence/{evidence_asset_id}/download/ | Download only after successful hash verification |

Registration fields: project_id (UUID), file, optional captured_at, optional source_device_or_import_method, and provenance_trust_level (unknown or self_reported). The uploader cannot declare provenance independently verified.

## 4. Interim access boundary

The current MVP has no Project or ProjectMembership implementation. Until that exists, retrieval is limited to the original uploader or a staff/superuser account. This is a temporary protective restriction, not the final project/organisation authorisation model. It must be replaced before multi-user project deployment.

## 5. Immutability boundary

The Django model refuses ordinary instance updates and deletes. This is an application-level safeguard, not a tamper-proof database control: a database administrator or direct SQL operation could bypass it. Storage retention, privileged deletion, object versioning and append-only audit enforcement remain future work under the approved governance and retention decisions.

## 6. Automated tests

The test suite covers registration metadata and SHA-256, stored-file re-verification, altered-file detection, download refusal after alteration, verified download, empty-file rejection, invalid project identifiers, provenance self-assertion limits, ORM immutability, uploader access restrictions and unauthenticated access.

No acceptance criterion is declared passed by this note. Test outcomes and the build commit must be recorded after CI execution.
