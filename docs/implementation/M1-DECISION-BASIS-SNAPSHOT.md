# Milestone 1 — Decision and Decision-Basis Snapshot

**Implementation increment:** Decision recording and frozen evidence-basis snapshot  
**Baseline:** AEC-MVIS-001 v0.1; WP-02 conceptual baseline remains frozen  
**Status:** Merged to main in PR #3; PostgreSQL-backed CI passed

## Purpose

Record a decision act and preserve the exact evidence assets and evidence links considered at the time. The snapshot is independent of later EvidenceLink withdrawal, EvidenceAsset replacement, or additional evidence registration.

## Records

- `ReviewDecision`: immutable decision identity, project scope, exact target type/record/revision, decision kind and outcome, conditions/comments, acting user, occurred-at and recorded-at.
- `DecisionBasisSnapshot`: one immutable snapshot per decision, with capture actor/time, a frozen decision-context copy and a SHA-256 digest.
- `DecisionBasisItem`: ordered immutable item containing the exact EvidenceAsset, optional EvidenceLink, disposition, reason and a copied state payload.

An asset may be captured without a link. Where a link is selected, it must belong to the selected asset. Assets must be within the decision's project. Repeated asset/link pairs are refused.

## Captured state

Each item preserves the asset UUID, project, filename, media type, file size, SHA-256, capture/provenance metadata, uploader and upload time, integrity result at capture, and supersession relationships known at capture. A selected EvidenceLink preserves its UUID, exact target type/record/revision, purpose, creator/time and active/withdrawn state including withdrawal actor/time/reason. The item's disposition distinguishes evidence relied upon from evidence considered but not relied upon; an explanation is mandatory for the latter.

The snapshot hash covers the frozen decision context and ordered item payloads. Retrieval recomputes the digest and reports verified or mismatch. The API reconstructs the basis from snapshot copies rather than querying current EvidenceAsset/EvidenceLink fields for the captured state.

## API

- `POST /api/decisions/` — JSON decision and basis capture in one transaction.
- `GET /api/decisions/{decision_id}/` — retrieve the decision and frozen basis, including digest verification.

The create operation requires at least one evidence-basis item. Each item supplies `evidence_asset_id`, optional `evidence_link_id`, `disposition` (`relied_upon` or `considered_not_relied_upon`) and, for the latter, `disposition_reason`.

## CI verification

Source commit `1f6499ec5cef3d2b83ce96a2bb601047d16dc44a` passed GitHub Actions run [46646234461](https://github.com/Seek-Techs/aec-workflow-engine/actions/runs/46646234461). The run passed Django system check, migration consistency, PostgreSQL migrations, HTTP/database health smoke test and 37/37 tests. PR #3 was squash-merged to main as `97f57ffa2c523377c9ae7555fee334923ce8657a`. This is implementation verification only; it does not upgrade acceptance criteria.

## Explicit boundaries

- Formal ApprovalAuthority and ProjectMembership checks are not implemented. The record identifies the acting user but does not establish that the decision was authorised. The API states this explicitly.
- Target record/revision existence and project ownership cannot yet be validated because those domain models are not implemented.
- EvidenceAsset/EvidenceLink references are protected foreign keys, but snapshot reconstruction uses copied state.
- Model-level immutability and SHA-256 digest verification are application controls, not protection against privileged database modification. Database-level tamper-proofing is not claimed.
- The snapshot preserves evidence metadata, hashes and references; it does not duplicate file bytes or guarantee object-store retention.
- The implementation does not provide complete project-wide historical reconstruction, deliverable export, or a full decision/authority lifecycle.

No acceptance criterion is upgraded by this implementation alone. P5-T01 remains blocked pending the complete evidence chain and independent reconstruction test.
