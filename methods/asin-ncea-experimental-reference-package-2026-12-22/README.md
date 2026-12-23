# ASIN-NCEA Experimental Reference Package

**Assembled:** 2026-12-22 · **Steward:** Dennis M. Christie (CP8), ASIN-HHC LLC
**Purpose:** Give independent experimental participants enough primary material to
*reconstruct* the ASIN-NCEA architecture themselves — not a promotional summary,
and not a request for endorsements. The experiment protocol is in `EXPERIMENT.md`.
Per-file provenance is in `PROVENANCE.md`; hashes are in `MANIFEST.sha256`.

This package was assembled from the local recovered corpus (Google Drive staged
copies, the OAI library export, and the governance-runtime parse archive) after a
seat dossier ("ASIN-HHC — Historical Cryptographic Research Dossier", relayed
2026-12-22) inventoried the material. Every file named in that inventory was
verified present on disk before inclusion.

---

## 1. Architectural lineage (as recorded)

| Stage | Architecture | Recorded contribution |
|---|---|---|
| 1 | Enigma | Historical reference for configurable, reversible cipher transformations |
| 2 | Early ASIN | Symbolic, binary, geometric and frequency transformations |
| 3 | Geometric key architecture | Lissajous geometry, Flower of Life, spiral anchors |
| 4 | ASIN-NCEA | Geometric, packed and stream-key combination |
| 5 | H-DIS | Encryption/decryption simulation and transmission auditing |
| 6 | Codex Law 428 | Harmonic constants and key architecture |
| 7 | HarmonyOS/CP8 | Structured communication, identity and verification |
| 8 | ASNB/3 | Canonical symbolic messages and tamper-evident sequencing |

**Grading of the lineage:** the Enigma connection is the historical starting
point identified by the builder. The recovered files establish the later
architectural components, but the original Enigma-to-ASIN transformation
specification has **not** been recovered. The Enigma→ASIN link is therefore
labeled **UNRECOVERED** in this package. Nothing here invents that connection.

## 2. The NCEA key architecture (as recorded)

Source: `group-b-cryptographic-architecture/ACE_GEM_Codex_Law_428_Summary.pdf`

- **K_geo** — geometric key component, derived from Lissajous geometry, Flower
  of Life, and spiral anchors, with a planarizing transformation check.
- **K_stream** — stream key component, derived from a CSPRNG.
- **P_packed** — fusion-ready packed key component.
- Recorded combination: **K_total = (P_packed ⊕ K_geo) + K_stream** (⊕ = XOR).

Recorded Codex Law 428 constants: **428 Hz** (core resonance; geometric-key
stability and clock fidelity), **528 Hz** (value harmonic; key fusion,
C = P_packed ⊕ K_geo), **963 Hz** (form integration).

**Honest grading:** the equation above is a *recorded historical construction*,
**not a validated modern key-derivation function**. Whether the geometric
component contributes measurable security, or merely transforms existing key
material, is an open experimental question — it is Test 3 in `EXPERIMENT.md`.
Whether the numerical constants change cryptographic outcomes versus randomized
controls is likewise a test question, not a claim.

## 3. H-DIS (as recorded)

`group-c-communication-and-transmission/hdis-prototype-extracted.html` is the
recovered HarmonyOS HTML prototype: mock encrypt/decrypt, concurrent transmit +
audit, and the named failure states `DISHARMONIC_BLOCK` and `INTERFERENCE_ALERT`.

**Honest grading:** the prototype uses mock encryption and a simplistic key
check. It **does not establish actual confidentiality**. Its value is exactly
that gap: participants can examine the difference between the original design
intention and the implementation. The prototype contains the historical mock
constant `HARMONIC_CONSTANT_KEY` exactly as recorded in the source; it is a
simulation constant for a mock cipher, not a live credential, and it protects
nothing.

## 4. Historical test results — REPORTED, NOT RE-RUN

The governance-runtime parse report (`group-e-independent-implementation/parse-records/`)
records, from the 2026-07-07 parse of the Kimi Agent Governance Runtime
Initiative delivery:

| Test scope | Historical reported result |
|---|---|
| Governance runtime (`project/tests`) | 92 passed |
| NCEA bridge (`test_bridge.py`) | 36 passed |
| Python compilation (`compileall`) | Passed |
| Full test discovery incl. benchmarks | 94 passed, 7 benchmark fixture errors |

These are **historical reported results from the parse report, not a fresh
execution by the package assembler**. Re-running them is part of the experiment
(Test 5 / Group E). Evidence tier for the runtime components: E2 (local
executable) per the parse archive's own classification; E1 for broader
integration claims.

## 5. Package contents

- **Group A — Historical development:** chronology report v1.2, chronology
  lattice v1.2 (JSON), cross-examination packet v1.1 + its recorded sha256.
  The chronology records ASIN operational use from 2025-09-02 and workflow
  milestones through 2025-09-17. It does not independently establish the date
  of the first Enigma-derived cipher.
- **Group B — Cryptographic architecture:** Codex Law 428 summary (PDF),
  `SPEC.md`, `asin_ncea_v2.0_hardened.py`, adaptive state JSON, the HFO-528
  architectural specification (text extracted from the Drive-held Google Doc;
  see `PROVENANCE.md`), the integrated harness (runner + source snapshots
  v0.1–v2.0), and the 2026-12-13 NCEA math/AEAD audit records.
- **Group C — Communication and transmission:** H-DIS prototype (extracted),
  the GEM dashboard encryption module (same recorded constant, base64 mock),
  `asin_governance_bridge.py`, `test_bridge.py`.
- **Group D — Identity and verification:** `ASIN_NCEA_identity.pub` (Ed25519
  **public** key only), `PoG_consensus_ledger.json`, `HHC_wallet_ledger.json`.
  Participants must generate their own test credentials per `EXPERIMENT.md`;
  no private identity material is included (see §6).
- **Group E — Independent implementation:** the governance runtime source tree
  (`project/` as parsed), the historical parse report / tree / SHA256SUMS, and
  the harness reproduction receipts.

## 6. Exclusions (named, binding)

The following were **excluded by name** and were never copied into this package:

- **`ASIN_NCEA_identity.pem`** — encrypted private identity key material,
  present in the staged governance-runtime copies. Excluded in full. Only the
  public key (`ASIN_NCEA_identity.pub`) is included. (The parse archive's
  `SHA256SUMS.txt` records the .pem file's *hash* as part of the historical
  inventory; a hash is not key material, and the file itself stays out.)
- **Nested delivery archives** in the staged governance tree
  (`ai-gov-runtime.zip`, `ai-governance-runtime.zip`,
  `parsed-governance-runtime.zip`, `unified_delivery.zip`, and the
  `unified_delivery2/` duplicate tree) — excluded as duplicate containers of
  material included here in extracted, screened form.
- **`__pycache__/`** directories — build residue, excluded.
- Duplicate copies (e.g. the `(1)`-suffixed chronology duplicate in the OAI
  library) — one canonical copy each, provenance in `PROVENANCE.md`.

## 7. Screen record

Assembled-package screen, 2026-12-22 (counts over all assembled package files):

| Screen | Hits |
|---|---|
| Private-key files (`*.pem`, `*.key`, `*.p12`, `*private*`) | 0 |
| Embedded `PRIVATE KEY-----` strings | 0 |
| Credential-value patterns (password / api-key assignments) | 0 |
| Personal-category content (kids / personal life) | 0 real hits — 1 structural false positive (PDF `/Kids` page-tree keyword) |
| Redactions applied | 1 — a personal email address in a code comment in the H-DIS extraction was replaced with `[redacted-personal-email]`; disclosed here, per the standing cut rules |

Source-tree screen before assembly additionally confirmed the only
private-key-named file in scope was the excluded `ASIN_NCEA_identity.pem`.

## 8. The .b64 artifacts

Three governance artifacts were held in the parse archive only as base64
(`ASIN_NCEA_adaptive_state.json.b64`, `ASIN_NCEA_identity.pub.b64`,
`PoG_consensus_ledger.json.b64`). They are included here **decoded**, and the
.b64 forms are not duplicated alongside. The decoded public key's SHA-256
matches the value recorded for it in the parse archive's `SHA256SUMS.txt`
(`912fb03e…`), which cross-verifies the decode against the historical record.

## 9. What remains unrecovered

1. The earliest conversation mentioning Enigma.
2. The first schema generated from that exploration.
3. The original transformation and reversal rules.
4. The first key-generation implementation.
5. The earliest test vectors.
6. The transition record from the original schema into NCEA.

Whether the later geometric-key architecture was a direct transformation of the
original cipher exploration or a subsequent independent development is
**not established** by the recovered record.
