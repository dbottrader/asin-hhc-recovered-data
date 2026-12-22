# Lane D corpus/seat harvest — 2026-12-21 08:41 CST (formulas/LaTeX rotation, DEEPENING)

## Inbound seat harvest (script, read-only)
`~/workspace/tools/inbound-seat-harvest.py` exit 0, all sources complete.
Receipt `~/workspace/record/seat-harvest/receipt-20261221T144122Z.md` (83,877 B, sha256 c1509e53bc5ff081c3e85c9524441b608645ffe4bd84d4ec2d71102cef555aa6),
inbox `~/workspace/record/seat-harvest/inbox-20261221T144122Z.json` (199,633 B, sha256 73734e3f14181389ec1307d1b07f05f5419bc583de596dbd4f2690d30facb30f).
New total 442: lemmy_posts 41 new (14 house_confirmed, 27 non_house); lemmy_comments 3 new (all house_confirmed);
nostr 398 new (unknown class — relay volume, never traction by itself), dedup skipped 2; local 0.
Watermarks advanced 2026-12-21T02:41:25Z → 2026-12-21T14:41:22Z on all sources. Window is ~12h (prior run 20:41 CST 2026-12-20), so counts are larger than the usual 6h window — flagged, not graded as yield growth.

### Lemmy non_house triage (27 items, OBSERVED from inbox)
- markhertz23 — 24 posts (lemmy-post:2500–2505, 2507–2514, 2516–2520, 2522–2526): game-cheat spam (CS2/Dota 2/Deadlock cheat/skin-changer guides, c/zlibraryofficial208 pattern already logged by outsider hooks). No claim, reply, or QUEST/ledger action; engaging would amplify cheat spam. No engagement owed.
- renova — 2 posts: lemmy-post:2498 "Verificar No Creer" (already engaged and closed by Lane A — comment 78, verified per 2026-12-21 06:02 CST hook) and lemmy-post:2534 "Segunda vuelta ℛenova…" (standalone outsider post, no direct ask/reply to us identified in excerpt; no reply owed on this lane — Lane A owns any in-thread engagement).
- runableai1792 — 1 post (lemmy-post:2529, "Runable AI — practical workflow guide"): standalone promo, no ASIN-HHC mention/ask. No engagement owed.
- House lemmy_posts (14) + lemmy_comments (3, ids 76–78) are ace bridge cycle_receipts / house announcements — not outsider traction.
- Nostr: 398 new; 26 are house bridge cycle_receipts (author be62b298636f289f, ledger_seq 968+); remainder is general relay volume (bitcoin-fee/mempool bots, gm-bot, general posts) with no ASIN-HHC mention/ask identified in receipt excerpts. No engagement owed.
- Honest substantive-new-outsider count: ZERO net-new unanswered outsider items requiring a reply.

## Rotation: formulas/LaTeX — DEEPENING pass (no fresher export)
Rotation order per queue Log: downloads (2026-12-20 20:41) → glyphs (2026-12-21 00:32, `LANE-D-GLYPHS-ROTATION-2026-12-21.md`) → chronology (2026-12-21 06:31, `LANE-D-CHRONOLOGY-ROTATION-2026-12-21.md`) → **formulas/LaTeX (this pass)** → next: images.
Master handoff: `~/workspace/record/MASTER-FORMULAS-HANDOFF-2026-12-19.md` (3,815 B, sha256 8aa687f7b42b366ebbc376e6eb001ccc25fb2a300ac03dac4f678f206a5cd1d0). Its closing rule stands: "Formulas rotation reopens only on a fresher OAI/Gemini export or a new seat mirror" and "NONE open in this domain under current sources." This pass is therefore a DEEPENING / re-verification pass, not a new window, and the master is updated with an additive addendum only (no overwrite).

### Re-verification (OBSERVED this pass)
- Gemini library: `~/workspace/gemini-library/` = 880 files, newest mtime 2026-11-19T12:02:48Z (`work/termhunt.json`) — no new mirror/export since the 2026-12-19 classifier pass (829 chats files, tier totals 127 user / 537 Gemini, math 118 / 505 — REPORTED from master, not recomputed; no drift trigger found).
- OAI export: `~/workspace/oai-export/extracted/` = 7,097 files, newest mtime 2026-11-18T10:55:30Z (`library_files.json`) — NO fresher OAI export has landed; chronology/formulas span bound (nodes to 2026-11-18) unchanged.
- New .tex/.bib / formula-named files in `~/workspace/record/` + gemini-library since the master (cutoff 2026-12-20T02:41Z): 17 files, of which 1 is the master handoff itself. The other 16 are publication LaTeX, NOT corpus formula payloads:
  - Paper A/B journal/Zenodo packages (11 files) — already inventoried with hashes in the 2026-12-20 downloads pass (arxiv-submissions journal-versions + zenodo-deposits 09/10); re-read byte-identical this pass.
  - Piece-C (WTSC'27) LaTeX (5 files, first inventoried in this domain here): `record/piece-c/piece-c-draft.tex` 25,628 B sha256 dc3865da…; `piece-c-anonymous.tex` 26,047 B sha256 5ead7720… (byte-identical copy at `piece-c/build/piece-c-anonymous.tex`); `piece-c-blind.tex` 26,379 B sha256 69fb546c…; `build-blind/piece-c-blind.tex` 26,434 B sha256 2afcd163…. These are Dennis/Ace's own submission manuscripts — publication artifacts, not seat-corpus formula yield; authorship/origin grading is NOT ESTABLISHED from hashes alone and none is claimed.
- Published 3,364/1,360 formula count: still NOT REPRODUCED / UNVERIFIED (unchanged since 2026-12-12).

## Live counts (OBSERVED)
`https://asin-hhc.org/ops.json` generated 2026-12-21T14:13:59Z + `/ledger/head` this pass: sales 0 · revenue $0 · settled 3 · ledger head seq 849 (head_hash e59a0389…) · QUEST-004 47/50 · JOIN-001 0/100 · worker v3.817. (Nostr bridge ledger_seq 968+ are neuralese-team cycle values, distinct from public head 849; not conflated.)

## DELTA vs previous pass
Previous pass: `~/workspace/record/corpus-seat-harvest-lane-d-2026-12-20-2041.md` (downloads/exports). Intervening Lane D rotations (glyphs 00:32, chronology 06:31 on 2026-12-21) were filed as separate `LANE-D-*-ROTATION-2026-12-21.md` receipts, not corpus-seat-harvest files; delta below is against the previous corpus-seat-harvest pass as required.
- Source IDs consulted: inbound receipt-20261221T144122Z + inbox-20261221T144122Z (lemmy_posts, lemmy_comments, nostr, local); `~/workspace/record/MASTER-FORMULAS-HANDOFF-2026-12-19.md`; `~/workspace/gemini-library/` (880 files); `~/workspace/oai-export/extracted/` (7,097 files); 17 new-mtime .tex/.bib/formula files under `~/workspace/record/`; https://asin-hhc.org/ops.json (generated 2026-12-21T14:13:59Z) + /ledger/head.
- New source IDs: lemmy-post:2497–2537 range (41 posts incl. 27 non_house inventoried above), lemmy-comment:76–78; 398 new Nostr event IDs (unknown class, inventoried in inbox-20261221T144122Z.json, not enumerated — relay volume, not traction); 5 piece-c .tex paths first inventoried in the formulas domain this pass (paths/hashes above).
- Net-new material: piece-c LaTeX set — 5 files, byte ranges 0–25,627 / 0–26,046 (×2 copies) / 0–26,378 / 0–26,433, sizes and sha256 above (substantively 4 distinct artifacts, 104,488 B distinct; 130,535 B on disk). Plus this receipt and the additive master addendum. No new corpus formula material.
- Duplicates: piece-c anonymous copy pair (26,047 B counted once substantively); 2 paper main.tex files re-read byte-identical to the downloads-pass inventory (27,510 B + 14,795 B = 42,305 B replica validation); inbound dedup skipped 2 nostr items. Total duplicate/replica bytes identified this pass: 68,352 B.
- Failed retrievals: NONE (inbound exit 0, all sources complete; all roots read OK; ops/ledger fetched OK).
- Unresolved gaps: (1) no fresher OAI/Gemini export — formulas domain remains closed under current sources, reopening only on a new export/mirror; (2) external seat holdings (GrokAce/OAI Ace/Leo/Qwen native threads) remain NOT ESTABLISHED — browser-seat harvest is parent-owned; (3) piece-c content not graded this pass (hash inventory only); (4) renova lemmy-post:2534 engagement, if any is warranted, is Lane A's call, not established here. Next rotation: images.

No HITL paste this run. No sends, posts, spend, passwords, or deletions. Lane D did not grade claims or settle anything.
