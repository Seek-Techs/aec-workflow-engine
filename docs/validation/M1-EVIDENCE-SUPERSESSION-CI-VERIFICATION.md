# Milestone 1 EvidenceAsset supersession CI verification

**Build:** AEC-WE-M1-0.4.0  
**Scope:** EvidenceSupersession model, migration, replacement API, historical query and automated tests  
**Workflow result:** Pending — update only after the exact pull-request head has completed CI.

## Required checks

- PostgreSQL 17 starts and becomes healthy.
- Django system check passes.
- Migration consistency check passes.
- PostgreSQL migrations apply, including EvidenceSupersession.
- Django HTTP startup and database health smoke test pass.
- pytest passes, including EvidenceAsset, EvidenceLink and supersession tests.

## Required behaviours under test

- Replacement registers a new EvidenceAsset; the original asset remains retrievable.
- Both assets retain their distinct content hashes and files.
- Supersession event records original, replacement, actor, reason, occurred-at and recorded-at.
- A linear replacement chain remains navigable.
- Cross-project replacement and duplicate replacement of one original are refused.
- Supersession event cannot be edited or deleted through application model methods.
- As-known-then and as-now-understood historical queries distinguish a back-entered supersession event.

## Interpretation

A successful workflow demonstrates only the tested replacement and scoped historical-query behaviours. It does not complete project-wide historical reconstruction, decision-basis snapshots, evidence export, formal approval authority, project membership or P5-T01. Acceptance statuses remain unchanged.
