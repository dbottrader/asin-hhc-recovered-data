# Provenance — ASIN-NCEA Experimental Reference Package

Every package file's SHA-256 is in `MANIFEST.sha256`. For byte-identical
copies, the manifest hash **is** the source file's hash. Transformed files
(decoded, extracted, renamed, redacted) are marked as such below, with the
transform stated. Local source paths are the assembler's corpus paths on the
steward's machine, recorded so any holder of the same corpus can re-derive
this package exactly.

## Group A — Historical development

Byte-identical copies from `~/workspace/oai-library/`:

| Package file | Source |
|---|---|
| `CP8_ACE_Deep_Internal_Chronology_Report_v1.2_2026-08-13.md` | `~/workspace/oai-library/` (same name; a duplicate `(1)`-suffixed copy in the same folder was not used) |
| `CP8_ACE_Chronology_Lattice_v1.2_2026-08-13.json` | `~/workspace/oai-library/` (same name) |
| `CP8_ACE_Cross_Examination_Packet_v1.1_2026-08-13.md` | `~/workspace/oai-library/` (same name) |
| `CP8_ACE_Cross_Examination_Packet_v1.1_2026-08-13.sha256.txt` | `~/workspace/oai-library/` (same name); a twin copy also exists under `~/workspace/browser_downloads/sess-4054919540/` |

## Group B — Cryptographic architecture

| Package file | Source | Transform |
|---|---|---|
| `ACE_GEM_Codex_Law_428_Summary.pdf` | `~/workspace/implementation-mining/deep-mine/book-extract/ACE_GEM_Codex_Law_428_Summary.pdf` | none |
| `SPEC.md` | staged governance delivery, `~/workspace/runlab/fisher/stage/1rVqCN3lDIvo3aMdKwbWKbj2ONVOL0Qx3/SPEC.md` (Drive file id `1rVqCN3lDIvo3aMdKwbWKbj2ONVOL0Qx3`) | none |
| `asin_ncea_v2.0_hardened.py` | same staged delivery folder | none |
| `ASIN_NCEA_adaptive_state.json` | `~/workspace/gpumesh-src/external_artifacts/kimi_governance_runtime/2026-07-07/ASIN_NCEA_adaptive_state.json.b64` | base64-decoded |
| `HFO-528-spec-extracted.txt` | Google Doc `11ea71r_8sykZat6R9O6et5mUTKuVuIYHiKsfYCMk3as` — "Architectural Specification Report: Harmonic Fusion Operator (HFO-528) for Superposition Key Generation in the ASIN-NCEA Hybrid Stream Cipher Agent" | Drive-held; plain-text extraction via the Google Docs connector, 2026-12-22 (38,000 chars) |
| `harness/run_integration.py`, `harness/ARCHITECTURE_INTEGRATION_REPORT.md`, `harness/requirements.txt` | `~/workspace/runlab/fisher/stage/1io-PBvKpD3Lrv-XUonDukC94uWpuX1lM/asin_ncea_integrated_harness_v0_1/` (Drive zip `asin_ncea_integrated_harness_v0_1.zip`, Drive id `1io-PBvKpD3Lrv-XUonDukC94uWpuX1lM`) | none |
| `harness/HARNESS-README.md` | harness folder `README.md` | renamed only |
| `harness/source_snapshots/*.py`, `harness/source_snapshots/MANIFEST.json` | harness folder `source_snapshots/` | none |
| `harness/source_snapshots/SNAPSHOTS-README.md` | harness folder `source_snapshots/README.md` | renamed only |
| `audit-records/NCEA-RHA-AEAD-LAYERS-2026-12-13.md`, `audit-records/CP8-MATH-AUDIT-CORRECTED-NCEA-2026-12-13.md`, `audit-records/ncea-aead-harness-test-2026-12-13.js`, `audit-records/cp8-math-audit-verifier-2026-12-13.py` | `~/workspace/proactivity/legacy-preservation-2026-12-14/public-safe/record/` | none |

## Group C — Communication and transmission

| Package file | Source | Transform |
|---|---|---|
| `hdis-prototype-extracted.html` | `~/workspace/gemini-library/chats/466-doctype-html-html-lang-en-head-meta-charset-utf-8-title-harm.md`, lines 1–114 (the first of two copies of the prototype in that transcript) | extracted from transcript; 1 redaction: a personal email address in a code comment replaced with `[redacted-personal-email]` |
| `gem-dashboard-encryption.ts` | `~/workspace/runlab/fisher/stage/1Q2fzheIB9UkkETt-AsNJoVJGss_9j4-V/ASIN_HHC_GEM_Dashboard_v1.0/utils/encryption.ts` | none |
| `asin_governance_bridge.py` | staged governance delivery folder (as Group B `SPEC.md`) | none |
| `test_bridge.py` | staged governance delivery folder | none |

## Group D — Identity and verification

| Package file | Source | Transform |
|---|---|---|
| `ASIN_NCEA_identity.pub` | `~/workspace/gpumesh-src/external_artifacts/kimi_governance_runtime/2026-07-07/ASIN_NCEA_identity.pub.b64` | base64-decoded; decoded SHA-256 `912fb03e00bcb817a33a8a67bc96485dcd10cd75663f9ca29515d3cbb3e0bd0c` matches the hash recorded for this public key in the parse archive's `SHA256SUMS.txt` |
| `PoG_consensus_ledger.json` | same folder, `PoG_consensus_ledger.json.b64` | base64-decoded |
| `HHC_wallet_ledger.json` | same folder, plain file | none |

**Excluded by name:** `ASIN_NCEA_identity.pem` (private identity key) exists in
the staged governance delivery folders and in the parse inventory. It was not
copied, decoded, or read into this package. See `README.md` §6.

## Group E — Independent implementation

| Package path | Source | Transform |
|---|---|---|
| `governance-runtime/**` (53 files) | staged governance delivery folder `project/` tree | byte-identical (verified by recursive diff against source); `__pycache__` directories removed |
| `parse-records/parse_report.md`, `parse-records/tree.txt`, `parse-records/SHA256SUMS.txt` | `~/workspace/gpumesh-src/external_artifacts/kimi_governance_runtime/2026-07-07/` | none |
| `parse-records/GOVERNANCE-PARSE-README.md` | same folder `README.md` | renamed only |
| `harness-reproduction/*.json` (5 files) | harness folder `reproduction_output/` | none |

## Package-level files

`README.md`, `EXPERIMENT.md`, and this file were authored at assembly time
(2026-12-22) from the seat dossier relayed by the steward and the verified
local inventory. `MANIFEST.sha256` was generated over the finished package;
it covers every package file except itself.
