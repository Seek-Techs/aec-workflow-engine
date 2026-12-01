# Milestone 1 — Independent Decision Reconstruction

**Build:** AEC-WE-M1-0.6.0  
**Baseline:** AEC-MVIS-001 v0.1; WP-02 remains frozen  
**Scope:** Reconstruct one recorded decision and its evidence basis from an exported frozen snapshot package, without reading current EvidenceAsset or EvidenceLink state.  
**Status:** Merged to `main` through PR #4.  
**Merge commit:** `0d4b77c0e47c8d79ea6331aa675c3594b1876666`.

## Purpose

The decision-basis snapshot preserves a decision context and copied evidence/link state. This increment provides a portable package and an offline verifier so an independent reviewer can inspect and verify that preserved basis without querying the live application.

## Capability

- Authenticated endpoint: `GET /api/decisions/{decision_id}/reconstruction/`.
- Returns a JSON attachment with package type/version, frozen decision context, snapshot identity and timestamps, ordered evidence-basis items, copied asset/link states, snapshot SHA-256 and package SHA-256.
- The package is generated from `DecisionBasisSnapshot` and `DecisionBasisItem` records. The export service does not query current `EvidenceAsset`, `EvidenceLink` or `EvidenceSupersession` records.
- `scripts/verify_decision_reconstruction.py` uses only the Python standard library. It checks package integrity, recomputes the original snapshot digest, checks item identity consistency and prints a human-readable decision summary. Run: `python scripts/verify_decision_reconstruction.py path/to/decision-reconstruction.json`.
- A package can be verified after separation from the application and database.

## Hash interpretation

The snapshot digest verifies the decision and ordered evidence-basis content against the digest captured when the decision was recorded. The package digest covers the exported JSON package, including its metadata. These are integrity checks, not digital signatures or proof of who created the export. A person able to rewrite the package and recompute its hashes can create a self-consistent replacement; signing and trusted key management are not included.

## CI verification

Candidate source commit `1d09671b575cf15ac556c5c18ce9a3c2af2b2934` passed GitHub Actions run [46650006175](https://github.com/Seek-Techs/aec-workflow-engine/actions/runs/46650006175): Django system check, migration consistency, PostgreSQL 17 migrations, HTTP/database health smoke test and 40/40 tests.

PR [#4](https://github.com/Seek-Techs/aec-workflow-engine/pull/4) was merged on 1 December 2026. Squash merge commit: `0d4b77c0e47c8d79ea6331aa675c3594b1876666`. The PR source commit tested by CI is distinct from the squash merge commit.

## What this proves

It demonstrates which decision context, EvidenceAsset identities, EvidenceLink identities, evidence metadata, integrity results, supersession state and link state were preserved in the decision basis at capture time. It demonstrates that later changes to current asset/link records do not rewrite the exported snapshot.

## Explicit boundaries

- The package does not contain original evidence file bytes. It preserves file identity, metadata and SHA-256 values. A reviewer who needs to inspect source content must obtain the file separately and verify its bytes against the captured hash.
- The endpoint still uses the decision record to enforce interim access control; reconstructed decision content itself comes from the frozen snapshot.
- This is one-decision reconstruction, not full project-state reconstruction at arbitrary date T.
- It does not answer the ten historical questions in VALIDATION_REPORT.md §5, including historical authority, membership, submission responses, requirement status or project-wide record states.
- It does not create a DeliverableVersion manifest and does not satisfy DLV-01 or DLV-05.
- It advances implementation evidence relevant to EVD-04, but EVD-04 remains subject to its full acceptance test and owner acceptance.
- HIS-01 remains NOT PASSED; project-wide as-at reconstruction is not implemented.
- No acceptance criterion status is upgraded. P5-T01 remains BLOCKED until the complete evidence-chain workflow and export-based independent reconstruction are demonstrated.
