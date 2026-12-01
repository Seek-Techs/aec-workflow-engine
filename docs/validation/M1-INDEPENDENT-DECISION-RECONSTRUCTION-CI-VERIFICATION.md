# Milestone 1 — Independent Decision Reconstruction CI Verification

**Build:** AEC-WE-M1-0.6.0  
**Pull request:** [#4 — Add independent decision reconstruction export and verifier](https://github.com/Seek-Techs/aec-workflow-engine/pull/4)  
**Candidate source commit tested:** `1d09671b575cf15ac556c5c18ce9a3c2af2b2934`  
**GitHub Actions run:** [46650006175](https://github.com/Seek-Techs/aec-workflow-engine/actions/runs/46650006175)  
**Result:** Success; 40/40 tests passed  
**Database:** PostgreSQL 17  
**Runtime:** Python 3.12; Django 5.2.8  
**Baseline:** AEC-MVIS-001 v0.1; WP-02 remains frozen  
**Merge:** PR #4 merged 1 December 2026; squash merge commit `0d4b77c0e47c8d79ea6331aa675c3594b1876666`.

## Verified execution

The workflow completed:
1. Dependency installation.
2. Django system check — no issues.
3. Migration consistency check — no changes detected.
4. PostgreSQL migrations.
5. Django HTTP startup and database health smoke test — `{"status": "ok", "database": "connected"}`.
6. Pytest — 40 tests passed.

The 40 tests comprise the existing evidence, supersession, decision snapshot and health tests, plus the independent reconstruction tests.

## Reconstruction tests

- Export creates a JSON attachment with decision context and ordered evidence-basis items.
- After the decision is recorded, live EvidenceAsset and EvidenceLink rows are deliberately altered through direct queryset updates. A subsequent reconstruction export retains the original captured file name, content hash, link purpose, target revision and active state.
- The exported package passes the standalone verifier, which runs as a separate Python process using only the exported JSON file and Python standard library.
- The verifier renders decision identity, project, target type/record/revision, outcome, actor ID, event/record times, conditions/comments and evidence metadata.
- A changed captured file name in the exported package is rejected by the package digest check.
- Reconstruction export obeys the existing decision access rule; another user receives not-found and an unauthenticated request receives 401.

## Interpretation

This is implementation-level CI verification of a one-decision reconstruction package. It demonstrates that the exported decision basis can be inspected and its hashes recomputed without querying current EvidenceAsset or EvidenceLink records.

It is not full project-wide historical reconstruction at arbitrary date T. It does not implement the ten questions in VALIDATION_REPORT.md §5, including historical requirement status, submission responses, membership or approval authority. It does not create a DeliverableVersion manifest and therefore does not satisfy DLV-01. It does not include original evidence file bytes; separate source files are needed for content inspection and hash comparison.

The SHA-256 values provide integrity checks, not digital signatures or trusted authorship. An actor able to alter a package and recompute its hashes can create a new self-consistent package.

## Governance

- WP-02 remains frozen.
- No acceptance criterion status is upgraded.
- EVD-04 remains subject to its complete acceptance test and owner acceptance.
- DLV-01 and HIS-01 remain NOT PASSED.
- P5-T01 remains BLOCKED.
