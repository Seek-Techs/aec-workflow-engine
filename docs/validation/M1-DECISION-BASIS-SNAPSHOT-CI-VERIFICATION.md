# Milestone 1 — Decision-Basis Snapshot CI Verification

**Build:** AEC-WE-M1-0.5.0  
**Pull request:** [#3 — Implement immutable decision-basis snapshots](https://github.com/Seek-Techs/aec-workflow-engine/pull/3) — merged  
**Source commit tested:** 1f6499ec5cef3d2b83ce96a2bb601047d16dc44a  
**GitHub Actions run:** [46646234461](https://github.com/Seek-Techs/aec-workflow-engine/actions/runs/46646234461)  
**Result:** Success; 37/37 tests passed  
**Baseline:** AEC-MVIS-001 v0.1; WP-02 remains frozen

## Verified execution

The CI workflow used PostgreSQL 17 and Python 3.12. It completed:
1. Dependency installation.
2. Django system check — no issues.
3. Migration consistency check — no changes detected.
4. PostgreSQL migrations, including `decisions.0001_initial`.
5. Django HTTP startup and database health smoke test.
6. Pytest — 37 tests passed in 5.59 seconds.

The 37 tests include the existing EvidenceAsset, EvidenceLink, supersession and health tests, plus 10 decision-basis tests.

## Decision-basis behaviours exercised

- Decision actor, target revision, kind, outcome, conditions and comments are recorded.
- Exact EvidenceAsset and optional EvidenceLink identities are captured.
- Asset SHA-256 integrity result and supersession state are copied at capture time.
- Link target revision, purpose and active/withdrawn state are copied at capture time.
- Later link withdrawal, asset replacement and new link creation do not change the retrieved snapshot.
- Withdrawn links and evidence considered but not relied upon remain explicitly represented.
- Unlinked assets can be captured; mismatched asset/link pairs and cross-project assets are refused.
- Duplicate basis items, empty basis and malformed item payloads are refused.
- Ordinary model save/delete attempts are refused for decision and snapshot records.
- A direct database-level change to a snapshot item is detected by digest verification.

## Interpretation and limits

This is implementation-level CI verification, not acceptance validation or independent professional reconstruction. PR #3 was squash-merged to main as `97f57ffa2c523377c9ae7555fee334923ce8657a`.

Formal ApprovalAuthority and ProjectMembership checks are not implemented. The recorded actor is identifiable, but the system does not establish that the person held authority for the decision. Target record/revision existence is not yet validated. Model-level immutability is not database-level tamper-proofing; the digest detects content changes but does not protect against a privileged administrator who can alter both data and digest. File bytes are not copied into the snapshot and object-store retention is not guaranteed.

No MVP acceptance criterion is upgraded. P5-T01 remains BLOCKED pending the remaining evidence-chain capabilities and export-based independent reconstruction.
