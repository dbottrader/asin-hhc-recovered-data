# Lane D corpus/seat harvest — 2026-12-20 20:41 CST (downloads/exports rotation)

## Inbound seat harvest (script, read-only)
`~/workspace/tools/inbound-seat-harvest.py` exit 0, all sources complete.
Receipt `~/workspace/record/seat-harvest/receipt-20261221T024125Z.md` (10,755 B, sha256 ffe04878a60f673fc910d023a4f65c3e72ee7dc7aaeaa532b04a00707a4892ae),
inbox `~/workspace/record/seat-harvest/inbox-20261221T024125Z.json` (25,170 B, sha256 dd668ab6f010f1e98286a3bfe81e9c4eb58cfc3b25153a510adbb91277a18bfb).
New total 52: lemmy_posts 2 new (both house_confirmed); lemmy_comments 0;
nostr 50 new (unknown class — relay volume, never traction by itself); local 0.
Dedup skipped: nostr 1. Watermarks advanced 2026-12-21T00:30:38Z → 2026-12-21T02:41:25Z on all sources.

### Lemmy non_house triage
- NONE — both new Lemmy posts are house bridge mirrors, no non_house items this window:
  lemmy-post:2495 (ace, cycle_receipt ledger_seq 964, ACCEPT) and
  lemmy-post:2496 (ace, cycle_receipt ledger_seq 966, ACCEPT). No engagement owed.
- Nostr: 50 new; 5 are house bridge cycle_receipts (author be62b298636f289f, ledger_seq 963–967, ACCEPT);
  remainder is general relay volume (bitcoin-fee/gm-bot/WORD5/general posts) with no ASIN-HHC mention/ask identified in the receipt excerpts. No engagement owed.
- Honest substantive-new-outsider count: ZERO net-new unanswered outsider items.

## Rotation: downloads/exports — after seat outputs
Previous downloads master: `~/workspace/record/LANE-D-DOWNLOADS-2026-12-14-0229.md` (2026-12-14).
This pass = counts-only census of 10 intake/export roots (no full rehash) + full hash
inventory of files with mtime after the 2026-12-20T14:41:17Z watermark (60 files).
Machine index: `~/workspace/goals/24-7-kernel-and-competitor-ramp/hidden_files/lane-d-downloads-2026-12-20-2041.json`
(19,190 B, sha256 e9ab694de15ab9c2e44b27177fc92f2ff5e00fd03498b29840be86bfc23c3f4d).

### Census (OBSERVED, counts/bytes only, .hatch-browser excluded where present)
| root | files | bytes | newest UTC |
|---|---:|---:|---|
| browser_downloads | 816 | 2,187,315,405 | 2026-12-21T00:11:05Z |
| user/files | 238 | 88,762,579 | 2026-12-19T09:07:11Z |
| user/media_library | 14 | 6,783,361 | 2026-10-16T22:30:29Z |
| oai-export | 10,394 | 5,896,021,638 | 2026-12-05T15:53:21Z |
| x-data-export | 7,497 | 1,470,293,713 | 2026-10-16T00:33:16Z |
| perplexity-export | 6 | 13,323,810 | 2026-12-11T08:33:42Z |
| gemini-gems-export | 20 | 12,224,462 | 2026-12-11T17:17:29Z |
| record/zenodo-deposits | 45 | 1,289,127 | 2026-12-20T23:45:43Z |
| record/arxiv-submissions | 32 | 872,687 | 2026-12-21T01:21:48Z |
| record/free-routes | 10 | 39,165,122 | 2026-12-21T00:31:11Z |

Notes:
- oai-export newest remains 2026-12-05 — NO fresher OAI export has landed, so the chronology span bound (nodes to 2026-11-18) is unchanged; no chronology window advance is warranted.
- user/media_library, x-data-export unchanged in newest-mtime since prior censuses.
- browser_downloads growth vs the 2026-12-14 census (652 files / 183,649,435 B) is dominated by browser session directories; counts are not directly comparable as corpus yield — flagged, not graded as harvest progress.

### New-since-watermark material (60 files, OBSERVED hashes in machine index)
Grouped, not enumerated in full here (full path/byte-range/sha256 list is in the machine index):
- arxiv-submissions (27 files): paper .tex originals/fixed/journal versions, journal submission packages for proof-of-pay (Paper A) and post1-paper (Paper B) — main-submission/anonymized .tex+.docx, references.bib, cover letters (incl. cover-letter-final.pdf), evidence/editor annexes, checklists, SSRN PDFs (paper-a-ssrn.pdf, paper-b-ssrn.pdf) + SSRN-PDF-LOGs, paper-a-archive.pdf, paper-a-ledger.pdf + LEDGER-PDF-LOG, eligibility-inquiry.md.
- zenodo-deposits (17 files): 07-ledger-v2 (ledger-seq-1-828.json + errata/schema/checksums/readme/metadata), 08-convergence-cover packet, 09-paperA-v3 / 10-paperB-v3 (main.tex, corrections diff, erratum, metadata, files list).
- free-routes (10 files in census root incl. subdirs counted in the 60): paper.md/.bib, hdsr-proposal.md/.typ/.pdf, readiness.md, joss-repo-prep (worker v3.js 39,058,673 B, CONTRIBUTING, release notes, push log).
- browser_downloads (2 files): DigiTrans-Sponsored-Assessment.pdf (121,582 B, sha256 dbce45b689656c4c…) and SSRN_NewSubmissionForm.pdf (1,012,015 B, sha256 1ac06504940b3660…) — session downloads, content NOT graded this pass.
- Duplicate pairs inside the 60 (byte-identical): journal-versions proof-of-pay main.tex == zenodo 09-paperA-v3/main.tex (7857c762…); journal-versions post1 main.tex == zenodo 10-paperB-v3/main.tex (38a0a175…); corrections diff copies in 09/10 (5e3b5e1e…); erratum copies in 09/10 (ff40fa6f…). These are intentional deposit mirrors, counted as duplicates in the delta, not net-new substance.

## Live counts (OBSERVED, asin-hhc.org/ops.json fetched 2026-12-21T02:14:02Z — the feed's own generated_at; this run did not re-fetch separately)
sales 0 · revenue $0 · settled 3 (external_quest_004 3, house 0) · ledger head seq 828 (head_hash 07e9c47689301ded174ffe3e68a17f896c2e98f45debffe05c3addf8c639f864, entry_count 828, worker 3.807) · QUEST-004 slots remaining 47/50 · JOIN-001 0/100 · mesh_seq 966 (checkpoint OK).
Note: Nostr bridge receipts in this window carry ledger_seq 963–967 — those are neuralese-team cycle ledger_seq values in the bridge payloads, distinct from the public ledger head seq 828; not conflated.

## DELTA vs previous pass
Previous pass: `~/workspace/record/corpus-seat-harvest-lane-d-2026-12-20-1829.md` (seat outputs).
- Source IDs consulted: inbound receipt-20261221T024125Z + inbox-20261221T024125Z (lemmy_posts, lemmy_comments, nostr, local); `~/workspace/record/seat-harvest/state.json` watermarks (2026-12-21T02:41:25Z, all sources); 10 download/export roots listed in the census (paths above); machine index lane-d-downloads-2026-12-20-2041.json; https://asin-hhc.org/ops.json (feed generated 2026-12-21T02:14:02Z, as embedded in the ops record).
- New source IDs: lemmy-post:2495, lemmy-post:2496; 50 new Nostr event IDs (unknown class, inventoried in inbox-20261221T024125Z.json, not enumerated — relay volume, not traction); 60 new-mtime file paths in download/export roots (inventoried with sha256 in the machine index).
- Net-new material: each of the 60 files in the machine index is an artifact with path, size (byte range 0–(size−1)) and sha256 recorded there; substantive groups: Paper A/B journal submission packages + SSRN/Ledger PDFs under record/arxiv-submissions/, Zenodo deposits 07-ledger-v2 / 08-convergence-cover / 09-paperA-v3 / 10-paperB-v3 under record/zenodo-deposits/, free-routes HDSR/JOSS prep under record/free-routes/, 2 browser-download PDFs. Plus this receipt and the machine index itself.
- Duplicates: 4 byte-identical mirror pairs inside the 60 (8 files, listed above: 2× main.tex 27,510 B + 14,795 B, 2× corrections diff 15,296 B, 2× erratum 6,096 B — duplicate bytes = 27,510+14,795+15,296+6,096 = 63,697 B counted once substantively); inbound dedup skipped 1 nostr item.
- Failed retrievals: NONE (inbound exit 0, all sources complete; all 10 roots read OK).
- Unresolved gaps: (1) content of the 2 browser-download PDFs NOT ESTABLISHED this pass (hashed only); (2) no full-tree rehash — dedup against the 2026-12-12/14 downloads baselines beyond the 60-file window is NOT ESTABLISHED; (3) browser_downloads count growth is session-directory noise, not separated from genuine downloads beyond the 2 new files; (4) external seat holdings (GrokAce/OAI Ace/Leo/Qwen native threads) remain NOT ESTABLISHED — browser-seat harvest is parent-owned; (5) no fresher OAI export (newest 2026-12-05), chronology span unchanged. Next rotation: glyphs (rotation restarts).

No HITL paste this run. No sends, posts, spend, passwords, or deletions. Lane D did not grade claims or settle anything.
