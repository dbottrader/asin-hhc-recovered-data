# Experiment 001 — File Count Reconciliation
## 140 (historical parse) → 105 (published package)

**Freeze date:** 2026-12-22 · **Status:** FROZEN with the Experiment 001 protocol
**Authoritative sums:** `SHA256SUMS` in this freeze package — a byte-identical
copy of the published package's `MANIFEST.sha256`
(SHA-256 of the sums file itself:
`ac628b3ad65fdbc290e09dc4afc6d4332a85f53f355b78f4c635dd398c310a77`).

## The two counts, defined exactly

**140** — files parsed from ONE source archive, the Kimi Agent Governance
Runtime Initiative zip (source SHA-256
`2d65a4298e1a2781bc78978e0f6a008084979bdedc41f412fa94e66cb18afeb7`, parsed
2026-07-07). Inventory by kind, from the parse report:

| Kind | Count |
|---|---:|
| python | 86 |
| markdown | 18 |
| txt | 7 |
| cache | 6 |
| other | 6 |
| json | 5 |
| zip | 4 |
| html | 3 |
| yaml | 2 |
| pem | 1 |
| pub | 1 |
| sh | 1 |
| **Total** | **140** |

The parse report also records **46 duplicate SHA-256 groups** inside that
corpus and names the duplicate containers: `project/`, `parsed_project/`,
`unified_delivery2/ai-governance-runtime/`, and nested zip copies.

**105** — files in the published ASIN-NCEA Experimental Reference Package
(mesh seq 1093, bundle SHA-256
`3e0d413af337453085af6cf9742e15e82ef53e57e0866263cf61f860f30d3e0e`):
104 entries in `MANIFEST.sha256` plus `MANIFEST.sha256` itself.
By section: root docs 3 entries (README.md, EXPERIMENT.md, PROVENANCE.md) ·
Group A 4 · Group B 28 · Group C 4 · Group D 3 · Group E 62
(governance-runtime 53, harness-reproduction 5, parse-records 4).

**Headline delta: 140 − 105 = 35.**

**Structural fact (read first):** the two counts do not describe the same
corpus. The 140 counts a single zip. The 105 is a multi-source assembly —
it adds material that was never inside that zip (Group A chronology trio,
the Codex Law 428 PDF, the integrated-harness snapshots, the H-DIS extract,
the HFO-528 extraction, the math-audit records, assembly-written docs and
reproduction receipts) and it omits material that was inside the zip. A
pure subset reconciliation is therefore impossible in principle; what
follows closes every item the records support per-file, and marks the rest
UNRESOLVED with the reason. No counts were invented to force the delta
closed.

## Closed items — hash-verified exclusions from the parse corpus

The parse archive's own `SHA256SUMS.txt` lists exactly 6 top-level
artifacts. Five of the six were excluded from publication, each verifiable
by hash:

| # | File | Reason code | SHA-256 (per parse SHA256SUMS.txt) |
|---|---|---|---|
| 1 | ASIN_NCEA_identity.pem | EXCLUDED_PRIVATE_KEY | `7ea77575ec5f47e66d791fbe24425ee940a9b1808363eab3ca7d88929ab92a4b` |
| 2 | unified_delivery.zip | EXCLUDED_ARCHIVE | `d2ec6ab2c52c744015ae6e4f90fec0d553f3f97e9f5683b9f2a3b4761b878f8b` |
| 3 | ai-gov-runtime.zip | EXCLUDED_ARCHIVE | `250f1a1908bea04e57a80d6d7afef3733dd4cdfc945bdf1e069b8c74c5b0d097` |
| 4 | ai-governance-runtime.zip | EXCLUDED_ARCHIVE | `4878a0c6cab5155a508a36d0ef89fd6ad56db09979aff66bf27ddbe6c3c01360` |
| 5 | parsed-governance-runtime.zip | EXCLUDED_ARCHIVE | `ef7b0f0717615088de302efd498d6c5cc98a5274fa16d4c65ea553c0dc85b161` |

**Closed subtotal: 5 files** (1 EXCLUDED_PRIVATE_KEY + 4 EXCLUDED_ARCHIVE).

The sixth artifact was published:

| File | Reason code | SHA-256 |
|---|---|---|
| ASIN_NCEA_identity.pub | PUBLISHED_PUBLIC_ONLY | `912fb03e00bcb817a33a8a67bc96485dcd10cd75663f9ca29515d3cbb3e0bd0c` |

It appears in the published package at
`group-d-identity-and-verification/ASIN_NCEA_identity.pub` with the
identical hash (decoded from the parse archive's `.b64` form; decode
verified against the parse record at assembly).

## Recorded transformations (counted once, never duplicated)

Three parse-archive artifacts were stored base64-encoded and were
published decoded, per the assembly receipts — a form change, not a
duplication and not an exclusion:

- `ASIN_NCEA_adaptive_state.json` → Group B
- `ASIN_NCEA_identity.pub` → Group D (also PUBLISHED_PUBLIC_ONLY, above)
- `PoG_consensus_ledger.json` → Group D

## Reason codes with zero files in this reconciliation

- **EXCLUDED_BENCHMARK_FIXTURE — 0 files.** The parse report's "94 passed,
  7 benchmark fixture errors" is a test-run result (missing
  `pytest-benchmark` plugin), not a set of files. No files were excluded
  under this code.
- **GENERATED_TEST_CREDENTIAL — 0 files.** No test credentials were
  generated during assembly and none are in the published package. The
  code exists in the spec for future experiment runs.
- **PARSE_ONLY_NOT_PACKAGED — at least 1 named file, not counted in the
  closed subtotal.** The parse report names `kimi_governance_inventory.json`
  (full per-file inventory with hashes and duplicate groups) as a parse
  output. It is not in the published package, and it was not located in
  the searched trees (`~/workspace/gpumesh-src`, `~/workspace/runlab`, or
  the wider workspace). The other parse outputs — `parse_report.md`,
  `tree.txt`, `SHA256SUMS.txt` — WERE packaged (Group E, parse-records).

## Categorically recorded exclusions (per assembly receipts, not per-file)

The assembly receipts record these exclusions by category, without a
per-file count:

- `unified_delivery2/` duplicate tree — EXCLUDED_DUPLICATE
- `__pycache__/` — excluded (the parse inventory's "cache" kind is 6
  files; the published runtime copy retains 5 `.pytest_cache` files from
  the staged delivery, so the cache delta is not a clean 6)
- Duplicate `(1)` chronology copy — EXCLUDED_DUPLICATE, 1 file named
  (this file belongs to the Group A source set, not to the 140-file parse
  corpus, so it does not enter the delta arithmetic)

## UNRESOLVED remainder

**Unresolved remainder: 30 of the 35-file headline delta**
(35 − 5 closed).

Reason: an exact per-file accounting of the remaining delta cannot be
derived from the records that exist. The parse report quantifies
duplication as **46 duplicate SHA-256 groups**, not as a per-file
exclusion list, and the one parse output that held per-file hashes for
all 140 files — `kimi_governance_inventory.json` — is not in the
published package and was not located on disk (searched
`~/workspace/gpumesh-src`, `~/workspace/runlab/fisher`, and the full
workspace tree, 2026-12-22). In addition, the published package's
governance-runtime subtree (53 files) was sourced from a staged delivery
folder whose contents the assembly receipts verify by recursive diff
against the package copy, not against the zip parse — so the two
inventories were never joined file-by-file. Closing this remainder
requires recovering `kimi_governance_inventory.json` or re-parsing the
source zip; until then it stands as UNRESOLVED, by the freeze rule that
no count may be invented to force a delta closed.

## Headline (for citation)

- Parse corpus: **140**
- Published package: **105** (104 manifest entries + the manifest)
- Headline delta: **35**
- Closed, hash-verified: **5** (1 private key + 4 archives)
- Unresolved remainder: **30** (reason stated above)
