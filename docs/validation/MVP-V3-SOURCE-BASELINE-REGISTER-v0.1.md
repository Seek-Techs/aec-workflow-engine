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
| `docs/PHASE4_VALIDATION_SCOPE.md` | v1.0 / 25 Nov 2026 | Agreed Validation Scope | `f505f3063ef3b995b626379e9eb222d1307691a63e4b5043b5c89a655439cacd` |
| `docs/DECISION_REGISTER.md` | v0.2 / 25 Nov 2026 | Draft — Proposed Working Governance Baseline | `590a8693d1feef45f177f3b5cd1674e03a5c5d9beef94a4f6cc743e14ada0220` |
| `MASTER_PROJECT_CONTEXT.md` | v0.1 / 25 Nov 2026 | Draft | `c99e4d6cfac6a3ed65bd96a6cabf378c6e4884b36a1db88bbfc3c6007f535157` |
| `docs/MVP_V2_REVIEW.md` | v0.2 / 25 Nov 2026 | Draft | `936be32820333e367aa2253685cbe4ecc391e032cf8707cbb69482598dc79f36` |
| `docs/OPEN_QUESTIONS_AND_RISKS.md` | v1.0 / 25 Nov 2026 | Working Register | `04738446d8b5a9f203429bfb949834db5f382425521b7f4832baf3843d039d8d` |
| `docs/MVP_DATA_AND_EVIDENCE_MODEL.md` | v0.2 / 25 Nov 2026 | Revised working design baseline — subject to review | `369b90a6dcf59a02378a0ee6ba705cbcf24965d8bc2e187a0e5b027ce6cf1e0f` |
| `prototype/MVP_V2_README.md` | 25 Nov 2026 | Prototype README | `6946b26c521b4687cca3e5fe5da1998d3a4667694642f414fdc12ab8d2e4cdc4` |

**Hash verification:** The file sizes and SHA-256 values above were computed from the extracted bytes of the later archive copy. The two renamed source-file pairs were also byte-compared across the two archive copies.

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

## 5. Verification result

The later archive passed ZIP integrity checking. The source file sizes and hashes in §2 were computed from the extracted files. The two renamed pairs were byte-identical across archive copies. The four current conversation uploads were hashed directly from their mounted files. This register is a verified provenance index for the sources listed above.
