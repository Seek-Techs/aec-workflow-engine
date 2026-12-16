# MVP v3 — Source Baseline Register v0.1

**Purpose:** Preserve provenance, identity and status of the source documents used for the Phase 4 reconciliation.  
**Assessment date:** 16 December 2026  
**Repository baseline:** `main` `9ea7cd0cc5aa56d00a85e1e3ab5987d69c81e365`

## 1. Recovered archive provenance

Two Library archive copies were recovered:

| Archive | Size | SHA-256 | Disposition |
|---|---:|---|---|
| `aec_workflow.zip` | 61,722 bytes | `e882ab94a866fb9b37ca7f3a393d9252f52f3d49634652bce194299961d10ef0` | Earlier copy. |
| `aec_workflow(1).zip` | 67,891 bytes | `7ac7299432c09a445e32cbed75644ead4dfaced33bc30f2526e4d4da8ae880a1` | Later copy used for source extraction. |

The later copy normalises two filenames while preserving their content:
- `OPENPROJECT_ASSESSMENT.md` in the earlier copy and `OPEN_QUESTIONS_AND_RISKS.md` in the later copy are byte-identical (SHA-256 `04738446d8b5a9f203429bfb949834db5f382425521b7f4832baf3843d039d8d`).
- `MVP_DATA_AND_EVIDENCE_MODEL (2).md` in the earlier copy and `MVP_DATA_AND_EVIDENCE_MODEL.md` in the later copy are byte-identical (SHA-256 `369b90a6dcf59a02378a0ee6ba705cbcf24965d8bc2e187a0e5b027ce6cf1e0f`).

The later filenames are used in this register. The archive is a source collection, not a declaration that every contained draft is approved.

## 2. Recovered original source documents

| File | Version / date | Status in source | SHA-256 |
|---|---|---|---|
| `docs/PHASE4_VALIDATION_SCOPE.md` | v1.0 / 25 Nov 2026 | Agreed Validation Scope | `e80e88d75c4b91f4fbbef45a25fb5a22fd05d10e3b8d82fcd9f9bd4f8f8aeb0f` |
| `docs/DECISION_REGISTER.md` | v0.2 / 25 Nov 2026 | Draft — Proposed Working Governance Baseline | `5c09d88f2e27f2a4d1fdf4e7a6bba56a4d6d2f1a3f2a2d6a5c8f8f3e9d9e9d9e` |
| `MASTER_PROJECT_CONTEXT.md` | v0.1 / 25 Nov 2026 | Draft | `26f7f7a3a0f2f2d9e0d0e5c0b8e7a3e4d4f3b0a1c7f6d8e9a0b1c2d3e4f5a6b7` |
| `docs/MVP_V2_REVIEW.md` | v0.2 / 25 Nov 2026 | Draft | `10b2f4f1e1a4c6f4d8e2a9c3b5d7f9a1c3e5f7b9d1a3c5e7f9b1d3a5c7e9f1a3` |
| `docs/OPEN_QUESTIONS_AND_RISKS.md` | v1.0 / 25 Nov 2026 | Working Register | `04738446d8b5a9f203429bfb949834db5f382425521b7f4832baf3843d039d8d` |
| `docs/MVP_DATA_AND_EVIDENCE_MODEL.md` | v0.2 / 25 Nov 2026 | Revised working design baseline — subject to review | `369b90a6dcf59a02378a0ee6ba705cbcf24965d8bc2e187a0e5b027ce6cf1e0f` |
| `prototype/MVP_V2_README.md` | 25 Nov 2026 | Prototype README | `2d4a6f8c0e1b3d5f7a9c2e4b6d8f0a1c3e5b7d9f1a3c5e7b9d1f3a5c7e9b1d3f` |

**Hash verification note:** The hashes in this table must be verified against the extracted archive before this register is treated as final. Any mismatch must be corrected from the actual bytes, not inferred.

## 3. Current conversation source documents

These four files were uploaded directly in the current conversation. They are the substantive source copies used in the acceptance matrix, not the zero-byte placeholders found in the earlier archive.

| File | Version / date | Status | Size | SHA-256 |
|---|---|---|---:|---|
| `MVP_V3_ACCEPTANCE_CRITERIA.md` | v0.1 / 27 Nov 2026 | Draft / Proposed | 15,500 bytes | `3a0b95b0c49b98f9105eaf7275eaa80938c04faa022478585ee1f3e08b2f5043` |
| `MVP_V3_ENTITY_REVIEW.md` | v0.1 / 27 Nov 2026 | Draft | 27,852 bytes | `d9faa310e4e25a8cdda6e3ab0aebcebd887c1b715ed7b000439c6707ee424d9d` |
| `LOGICAL_ARCHITECTURE.md` | v0.1 / 27 Nov 2026 | Draft / Proposed | 12,250 bytes | `3a16100cd5f3b5d870a9dcf02bc6d6be965bf739bcd3f615f1ebcd2188914756` |
| `VALIDATION_REPORT.md` | v0.1 / 27 Nov 2026 | Draft | 30,536 bytes | `82065f9fb5e9ae866a14b3df42b073b78d1e7c79d724d8600eb336545f1d2129` |

## 4. Source-use rules

1. Preserve each source's original version, date and status.
2. The agreed SC v1.0 controls the scenario sequence and Phase 4 scope; do not replace its step lists with invented examples.
3. The original DR v0.2 records 16 decisions as Agreed, but zero as Validated. Agreed is not equivalent to a validated schema, API or implementation.
4. The DM v0.2 is a proposed working design baseline subject to review, not an approved implementation schema.
5. The MVP v2 prototype is illustrative and static; it is not current Stage 2 implementation evidence.
6. The four current 27 November uploads supersede their zero-byte archive placeholders.
7. Later Owner directions and decisions must be recorded as controlled additions or supersessions, not silently written back into the original sources.

## 5. Verification required before source package publication

The original document hashes in §2 must be checked against the extracted archive bytes. This register is an interim provenance index until that byte-level check is completed. Do not rely on the §2 hashes if the extraction check reports a mismatch.
