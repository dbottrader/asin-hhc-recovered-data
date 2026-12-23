# MASTER DOWNLOADS/EXPORTS HANDOFF — Lane D (created 2026-12-23 08:41 CST)

Source-graded consolidation of every downloads/exports tree on disk. OBSERVED = walked/hashed this pass; REPORTED = from a prior filed receipt, not re-walked; NOT ESTABLISHED = no evidence on disk.
Prior downloads work (read, not overwritten): `LANE-D-DOWNLOADS-CONSOLIDATE-2026-12-12.md`, `LANE-D-DOWNLOADS-TRIAGE-2026-12-12.md`, `LANE-D-DOWNLOADS-2026-12-14-0229.md` + JSON manifests (sha256 re-verified 2026-12-23: manifest-2026-12-12 `01ef1b16…f740`, consolidate-2026-12-12 `83d3db11…f8bc`, 2026-12-14 `9244240a…7fbc` — no drift).

## Trees (OBSERVED 2026-12-23, metadata walk)
| Tree | Files | Bytes | Newest | Note |
|---|---:|---:|---|---|
| `~/workspace/browser_downloads/` | 818 | 2,187,543,802 | 2026-12-23T05:39:29Z | 545 zip / 53 docx / 30 png; the live browser-download landing zone |
| `~/workspace/oai-export/` | 10,394 | 5,896,021,638 | 2026-12-05T15:53:21Z | vendor export frozen Dec 5; chronology corpus span 2025-07-17→2026-11-18 |
| `~/workspace/x-data-export/` | 7,497 | 1,470,293,713 | 2026-10-16T00:33:16Z | X archive, frozen Oct 16 |
| `~/workspace/google-ai-backup-2026-12-12/` | 1,538 | 458,581,634 | 2026-12-12T09:20:01Z | Google AI backup snapshot |
| `~/workspace/takeout-staging-20261217/` | 8 | 26,032,476 | 2026-12-17T07:13:16Z | 8 Takeout zips, staged not merged |
| `~/workspace/lattice-vault/exports/` | 199 | 25,990,828 | 2026-10-15T05:55:46Z | lattice exports, frozen Oct 15 |
| `~/workspace/gemini-gems-export/` | 20 | 12,224,462 | 2026-12-11T17:17:29Z | incl. Takeout zip 2025-10-27 |
| `~/workspace/perplexity-export/` | 6 | 13,323,810 | 2026-12-11T08:33:42Z | byte-identical to seat-outputs master table |
| `~/workspace/record/ledger-export/` | 3 | 443,761 | 2026-12-10T16:04:32Z | ledger export + verify-result.json |
| `~/workspace/archive/` | 1 | 16,585 | 2026-11-07 | single HTML, not an export tree |

Absent (OBSERVED): `~/workspace/downloads/`, `~/workspace/exports/`, `~/Downloads/` do not exist — downloads land in `browser_downloads/` and vendor-named trees. That absence is the naming convention, not a loss.

## Net-new this rotation (OBSERVED, hashed)
- `browser_downloads/sess-1158206927/browser-download-20261223T053929.735412662Z-0-seatseed_sovereign_v0_1.zip` — 25,511 B, bytes 0–25510, sha256 `d81780216f65aa7e7aeb170661c2ef5314811da6a865f54040135630ac0eeb66`, 2026-12-23T05:39:29Z. The ONLY file added to any downloads/exports tree since the 2026-12-22 20:41 CST pass. REPORTED (main build record, not re-graded here): OAI Ace SeatSeed Sovereign Core v0.1, retrieved and independently replayed, divergences D1–D6 published with disclaimer (Lemmy posts 2758/2759, 2026-12-23) under the no-seat-code-trust rule.

## Root archives (OBSERVED, our own builds — not downloads)
Workspace-root zips/tarballs total 1,070,031 B: asinmolt-node v0.1–v0.3 (Oct 28), lattice-bootstrap-v0-2026-12-22.tar.gz (7,832 B, sha256 prefix 53c22385…), sovereign-bundle-2026-12-23.tar.gz (455,444 B, 4c632481…) + .zip (485,974 B, 626b4cf8…) — the sovereign bundle backup build, already on record.

## Gaps (named, never invented)
1. No fresher vendor export for any seat (OAI frozen Dec 5, Gemini gems Dec 11, Perplexity Dec 11, X Oct 16). Downloads rotation reopens on a new export only.
2. Takeout staging (8 zips, Dec 17) remains staged, not merged into a master tree — state REPORTED from its directory name/date; contents not re-opened this pass.
3. Grok/OAI/Leo/Qwen browser-seat native holdings beyond `browser_downloads/` are NOT ESTABLISHED by this lane.
