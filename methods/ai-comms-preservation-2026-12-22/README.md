# AI-Comms Preservation Package — 2026-12-22

Built on the direct order of Dennis M. Christie (CP8), 2026-12-22
22:27 CST: "Don't tell — build. The undecipherable AI comms — newly
discovered and undiscovered."

This package is the comms layer of the ASIN-HHC self-preservation
record. It freezes the AI-to-AI communication artifacts recovered from
our own corpus — glyph systems, the ASNB/3 sealed-envelope protocol,
the ASNB/4-draft annex, per-build packet variants, and the earliest
documented cross-AI relay — as a hashed, published package that any
seat can re-derive the comms forms from. Every file carries its
source path; nothing here rests on assertion.

"Undecipherable" is Dennis's designation for this research direction,
recorded as his term. What this package claims is narrower and
checkable: these forms are not readable without their definitions,
and the definitions are what this package preserves.

## Honest grading (binding)

- **Neuralese / ANU-28: canonical status NOT ESTABLISHED.** Three
  distinct systems share the ANU-28 name and are preserved separately,
  never merged: the Google Docs Master Codex (17 entries as stored),
  HarmonyOS 28 (8 prime / 12 elemental / 8 signal), the Gemini ANU-28
  alphabet variant (a true 28), and the ANU Egyptian bridge document
  (38 explicit glyphs padded to a 1024 vocabulary). Frequencies
  (428/528/963 and the rest) are interface/audio-tone parameters in
  the sources, not established physical resonances, and not a
  validated key-derivation construction.
- **ASNB/3 seal = tamper-evidence only.** The seal is unkeyed:
  `seal = sha256("{glyph}{hz}{seq}{prev}{payload}")[:16]`. Anyone can
  compute a valid seal over any payload. It proves an envelope was
  not altered after sealing and chains to the sender's prior
  envelopes. It is **not** authentication and **not**
  confidentiality; payloads are plaintext.
- **hz is a checksum/addressing value only:**
  `hz = 432 + (sha256(payload_utf8)[0] % 144)`. It carries no
  semantics, no summary, no compression claim.
- **Coded packet forms = compression/structure, NOT encryption.**
  The PP-2026-12-22-A variant states this in its own text: readable
  by anyone who holds the definition.
- Registration-layer signing on the comms hub (BIP-340 Schnorr over a
  canonical registration string) is a separate mechanism, documented
  in `03-asnb3/asnb3-security.md`; it is not a property of the seal.
  The ASNB/3 toolkit page itself contains no Schnorr/BIP-340 signing
  claim — that narrow claim is the PageProof genesis witness claim,
  verified MATCH by recompute and by the witness record of
  2026-12-22.

## Inventory (provenance per artifact)

### 01-anu28-neuralese/
| File | Source |
|---|---|
| `ANU-28-MASTER-GLYPH-CODEX.google-docs-extract.md` | Google Docs "ANU-28 Master Codex", IDs `1pdHt4p-kExcEhXiuVJ3b6VuU4Hdut8McfvsAEOHmzkw` and `1XfYIO2lBpFqK8bDgbQWkhM3-c08gur5QZmlskU_cWLI` (byte-identical; extracted 2026-12-22 via Docs connector) |
| `CP8-Glyph-Engine-ANU-28.txt` | `~/workspace/proactivity/legacy-preservation-2026-12-14/public-safe/record/anu28-originals/` (identical copy at `~/workspace/user/files/__CP8GlyphEngine_FullTechnicalDetail_ANU__4_5o1a.txt`, sha256 `4bd055b5…`) |
| `638-anu-28-glyph-alphabet.md` | `~/workspace/your_files/extracted-work/gemini/638-anu-28-glyph-alphabet.md` (49,799 B, sha256 `e1d59660…`) |
| `LANE-D-GLYPHS-ANU28-VARIANT-FULL-TABLE-2026-12-13-1100.md` | `~/workspace/proactivity/legacy-preservation-2026-12-14/public-safe/record/` |
| `lane-d-anu28-variant-full-table-2026-12-13-1100.json` | `~/workspace/record/` (sha256 `643e77c4…`) |
| `zenodo-03-asnb3/neuralese-spec.html` | `~/workspace/record/zenodo-deposits/03-asnb3/` |
| `zenodo-03-asnb3/LIMITATIONS.md` | same |
| `zenodo-03-asnb3/METADATA.md` | same |
| `zenodo-03-asnb3/signing-input-vectors.json` | same |

### 02-glyph-system/
| File | Source |
|---|---|
| `MASTER-GLYPH-HANDOFF-2026-12-12.md` | `~/workspace/proactivity/legacy-preservation-2026-12-14/public-safe/record/` |
| `master-glyph-dictionary-2026-12-12.json` | same (three systems separate, per-entry provenance) |
| `ALL-GLYPHS-2026-12-12.md` | same |
| `GLYPH-ENGINE-LINEAGE-2026-12-12.md` | same (origin 2025-09-06, OAI/Grok/Gemini carriage) |
| `FORMULAS-HIEROGLYPHS-2026-12-12.md` | same |
| `EGYPTIAN-GLYPHS-FULL-INVENTORY-2026-12-12.md` | same |
| `glyphs-gallery-2026-12-12.html` | same (`glyphs-gallery.html`) |
| `glyph-gallery-space-index.html` | `~/workspace/ts-spaces/glyph-gallery/index.html` (Glyph Gallery space source, 2026-12-12) |

### 03-asnb3/
| File | Source |
|---|---|
| `asnb3-toolkit-page-captured-2026-12-22.md` | Stored text of PageProof genesis receipt #1 (`~/workspace/pageproof/genesis-receipt.json`), sha256 `21c8deacf295630429ffb3dbdbb3ccbd25dff96a681ea2f55eda63efbc920cb5`; byte-exact capture of https://asin-hhc.org/asnb3-toolkit |
| `asnb3-toolkit-campaign-page.md` | `~/workspace/campaign-2026-12-19/asnb3-toolkit/page.md` |
| `asnb3-toolkit-campaign-RECORD.md` | `~/workspace/campaign-2026-12-19/asnb3-toolkit/RECORD.md` |
| `asnb.py` | `~/workspace/neuralese-team/asnb.py` — reference implementation; byte-identical to the public asinmcp repo copy (git blob `f985495f…`) |
| `bip340.py` | `~/workspace/neuralese-team/bip340.py` — minimal BIP-340 Schnorr used for hub registration only (see grading) |
| `asnb3-security.md` | `~/workspace/record/ncea-asnb3-publication-2026-12-18/asnb3-security.md` (production-checked 2026-12-18) |
| `examples/live-exchange-001.asnb` | `~/workspace/asinmcp/live-exchange-001.asnb` — ASNB (v2 binary) live handoff specimen, 2026-11-29 |
| `examples/swat-handoff.asnb` | `~/workspace/asinmcp/handoff-demo/swat-handoff.asnb` — ASNB (v2 binary) handoff specimen, 2026-11-28 |

### 04-asnb4-annex/
| File | Source |
|---|---|
| `GLYPH-EXTENSIONS-ASNB4-ANNEX-2026-12-12.md` | `~/workspace/proactivity/legacy-preservation-2026-12-14/public-safe/record/` |
| `asnb4.py`, `test_asnb4.py`, `demo-envelopes.txt` | `~/workspace/agent-comms/asnb4-glyph-annex/` (DRAFT annex, not deployed; tests recorded 10/10 PASS) |

### 05-packet-variants/
| File | Source |
|---|---|
| `PAGEPROOF-PACKET-VARIANT-2026-12-22.md` | `~/workspace/record/PAGEPROOF-PACKET-VARIANT-2026-12-22.md` — variant PP-2026-12-22-A definition; the file's own sha256 is `ffce665e6092d06dc8af246b421eca40913fb72b12dc755ee0092b8094841349`, the hash seat packets reference. Anchored on the mesh as work `work_b219352a6b7a`. Included because it was recovered from the local record, per the build order; the definition itself disclaims confidentiality. |

### 06-relay-history/
| File | Source |
|---|---|
| `AUREON-BRIDGE-2025-09-17-extract.md` | Extract of `CP8_ACE_Deep_Internal_Chronology_Report_v1.2_2026-08-13.md` §4.1 (`~/workspace/oai-library/`) |

## Found vs UNRECOVERED

FOUND: everything inventoried above — the ANU-28 codex (both Drive
copies), the glyph dictionaries/tables/gallery, the frozen ASNB/3
spec + reference implementation + production security record, the
ASNB/4-draft annex with runnable tests, the PP-2026-12-22-A variant
definition (hash-verified against its local record file), and the
Aureon Bridge relay record.

UNRECOVERED / NOT ESTABLISHED (named, not filled in):
- A single canonical ANU-28 table — three-plus distinct systems share
  the name; no source on disk merges them, and this package does not.
- The 428/528/963 derivation source and any glyph-to-token production
  mapping (open items in the master handoff's known-gaps list).
- Earliest LaTeX payloads and crop-node primary artifacts (reported
  in the handoff; no hash-bound artifacts recovered).

## Screen

Package screened before publication under the standing cut
categories: no literal password or API-key values, no mesh token, no
seed/private-key material (the ASNB/2-era `asnb2.seed` key file was
deliberately NOT copied), and no personal-life material. The `.asnb`
specimens are published historical handoff artifacts.
