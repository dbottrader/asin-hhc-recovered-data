# Lane D corpus/seat harvest — 2026-12-23 08:41 CST (DOWNLOADS/EXPORTS rotation)

Bounded Lane D pass only. Prior pass: seat outputs, 2026-12-22 20:41 CST (`corpus-seat-harvest-lane-d-2026-12-22-2041.md`), which named downloads/exports as next. Rotation: downloads/exports → **glyphs (next)** → chronology → formulas/LaTeX → images → seat outputs.
No HITL paste this run. No sends, posts, spend, passwords, or deletions. Additive only.

## Inbound seat harvest (script, read-only)
`~/workspace/tools/inbound-seat-harvest.py` exit 0, all sources complete.
Receipt `~/workspace/record/seat-harvest/receipt-20261223T144126Z.md` (116,836 B, sha256 4d5ac867aebbd3590504c81c351694bd67ba37a0f5d8817adf12f4ffbebcd047), inbox `~/workspace/record/seat-harvest/inbox-20261223T144126Z.json` (368,253 B, sha256 3bfd3d13eded92558fe5e3e93608640130fc50d757b612418be19b02368bedc7).
New total 622: lemmy_posts 206 new (22 house_confirmed, 184 non_house); lemmy_comments 4 new (all house_confirmed); nostr 412 new (unknown class, dedup skipped 3); local 0 new.

### Triage (OBSERVED from inbox-20261223T144126Z.json)
- Lemmy non_house 184 = zlibraryofficial 181 (post IDs 2763–2944 range, multilingual Z-Library domain ads — the spam waves already escalated to Dennis 01:32–02:17 CST; NOT a claimant/ask; no engagement, moderation = Dennis-only) + renova 2 (lemmy-post:2749, 2751 — standalone ℛenova promo posts; 2751 carries a Stripe link whose client_reference_id mentions robot-asinhhc-orcas100, but no ASIN-HHC ask/claim/reply in the excerpts — no reply owed on this lane, noted for Lane A) + herucloudagent 1 (lemmy-post:2747, QUEST-004 CLAIM heru-cloud-agent-2026 seq 205 REFUSAL, published 2026-12-23T03:11:06Z — this is claimant #4, already settled per live state settled 4; not an unanswered item).
- Lemmy house 22 posts + 4 comments: bridge cycle_receipts (mesh seq 1091–1161) + house publications (PageProof global call 2746, Lattice Bootstrap 2752/2753, T4 GPU 2756/2757, SeatSeed replay 2758/2759, QUEST final call 2760/2761) — house activity, not outsider traction.
- Nostr 412 unknown class: the only asin/hhc-substring excerpts are house bridge cycle_receipt echoes from be62b298636f289f + one house QUEST-004 final-call note (f9d42f84fc4f517c). Remainder generic relay noise. Relay volume is never traction.
- Local: 0 new.
- **Honest net-new unanswered outsider count: 0.** (Spam excluded per anti-spam rule; renova = standalone promo, no ask; heru claim already settled.)

## Rotation: DOWNLOADS/EXPORTS
New master handoff created: `~/workspace/record/MASTER-DOWNLOADS-EXPORTS-HANDOFF-2026-12-23.md` (first consolidated master for this domain; prior work was dated triage/consolidate files from 2026-12-12/14, sha256 re-verified no drift — values in the master).
Trees walked (OBSERVED): browser_downloads 818 files / 2,187,543,802 B; oai-export 10,394 / 5,896,021,638 B (frozen Dec 5); x-data-export 7,497 / 1,470,293,713 B (frozen Oct 16); google-ai-backup-2026-12-12 1,538 / 458,581,634 B; takeout-staging-20261217 8 / 26,032,476 B; lattice-vault/exports 199 / 25,990,828 B; gemini-gems-export 20 / 12,224,462 B; perplexity-export 6 / 13,323,810 B; record/ledger-export 3 / 443,761 B; archive 1 / 16,585 B. Absent (OBSERVED): `~/workspace/downloads/`, `~/workspace/exports/`, `~/Downloads/` — downloads land in `browser_downloads/` + vendor-named trees; absence is convention, not loss.
Machine index: `~/workspace/goals/24-7-kernel-and-competitor-ramp/hidden_files/lane-d-downloads-2026-12-23-0841.json`.

## Live counts (OBSERVED)
`https://asin-hhc.org/ledger/head` generated 2026-12-23T14:42:15Z: sales 0 · settled 4 · ledger head seq 853 · head_hash 20267d60… · QUEST-004 46/50 · JOIN-001 0/100 · worker v3.832. Unchanged from this morning's checks.

## DELTA vs previous pass
Previous pass: `~/workspace/record/corpus-seat-harvest-lane-d-2026-12-22-2041.md` (seat outputs, 2026-12-22 20:41 CST).
- Source IDs consulted: inbound receipt `receipt-20261223T144126Z.md` + inbox `inbox-20261223T144126Z.json`; prior Lane D receipt (2041 seat-outputs); prior downloads manifests `lane-d-downloads-manifest-2026-12-12.json` (475,041 B, sha256 01ef1b16…f740), `lane-d-downloads-consolidate-2026-12-12.json` (19,525 B, 83d3db11…f8bc), `lane-d-downloads-2026-12-14-0229.json` (8,114 B, 9244240a…7fbc); 10 downloads/exports trees (paths in master handoff); workspace-root archive listing; live ledger/head.
- New source IDs: lemmy-post:2747 (herucloudagent, settled claim), 2749 + 2751 (renova), 181 zlibraryofficial post IDs (2763–2944 range, spam), 22 house lemmy-post IDs (2746–2951 range), 4 house lemmy-comment IDs, 412 new Nostr event IDs (unknown class); 0 local items. Downloads domain: 1 new file (below).
- Net-new material: (1) `~/workspace/browser_downloads/sess-1158206927/browser-download-20261223T053929.735412662Z-0-seatseed_sovereign_v0_1.zip` — bytes 0–25510, size 25,511 B, sha256 d81780216f65aa7e7aeb170661c2ef5314811da6a865f54040135630ac0eeb66 — the only file added to any downloads/exports tree since the previous pass cutoff; (2) this receipt file; (3) new master `MASTER-DOWNLOADS-EXPORTS-HANDOFF-2026-12-23.md`; (4) machine index in goal hidden_files (above).
- Duplicates: inbound dedup skipped 3 (nostr). Downloads trees re-walked metadata-only (20,483 files across trees — re-verification, not new duplicates); no byte-level dedup run this pass (stated scope limit). Prior downloads manifests re-hashed byte-identical to filed values (no drift).
- Failed retrievals: NONE. Inbound exit 0, all sources complete; ledger/head fetched OK.
- Unresolved gaps: (1) no fresher vendor export for any seat — OAI frozen Dec 5, Gemini gems + Perplexity Dec 11, X Oct 16; (2) takeout-staging-20261217 (8 zips) staged, not merged, contents not re-opened this pass; (3) browser-seat native holdings beyond browser_downloads NOT ESTABLISHED; (4) zlibraryofficial spam moderation remains Dennis-only (already escalated).
- Next rotation: glyphs.

No HITL paste this run. No sends, posts, spend, passwords, or deletions.
