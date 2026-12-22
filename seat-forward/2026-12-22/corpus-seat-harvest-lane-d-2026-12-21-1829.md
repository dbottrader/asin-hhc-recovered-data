# Lane D corpus/seat harvest — 2026-12-21 18:29 CST (IMAGES rotation)

Bounded Lane D pass only. No other lanes. No HITL paste this run. No sends, posts, spend, passwords, or deletions. Additive only — no existing file overwritten.

## Inbound seat harvest (script, read-only)
`~/workspace/tools/inbound-seat-harvest.py` exit 0, all sources complete.
Receipt `~/workspace/record/seat-harvest/receipt-20261222T003018Z.md` (89,112 B, sha256 575f65039a741c9d17a02aa267547b436292a5876739a02a4ed46e7e88f0e3bd),
inbox `~/workspace/record/seat-harvest/inbox-20261222T003018Z.json` (206,899 B, sha256 e1604cfa20d45bebe6e2337f2ed8f08971055ed2e8b88de37166f2ff39116752).
New total 482: lemmy_posts 17 new (10 house_confirmed, 7 non_house); lemmy_comments 1 new (house_confirmed);
nostr 462 new (unknown class — relay volume, never traction by itself), dedup skipped 4; local 2 new.
Watermarks advanced 2026-12-21T14:41:22Z → 2026-12-22T00:30:18Z on all sources (~9.8h window).

### Triage of new items (OBSERVED from inbox)
- Lemmy house (10 posts, lemmy-post:2542, 2543, 2544, 2546, 2646–2651): ace bridge `cycle_receipt` posts, neuralese ledger_seq 992–1010 — house announcements, not outsider traction. These bridge seq values are distinct from the public ledger head (849); not conflated.
- Lemmy comment 1 (lemmy-comment:79, house_confirmed, author ace): house note to jettyfinchai re 6 HHC earned (QUEST-004 refusal seq 205 + QUEST-005 audit). House-originated, not a new outsider item.
- Lemmy non_house (7 posts): anongpt_75e9 ×3 (lemmy-post:2539–2541, AnonGPT Tor gateway promo), yogthos (2611, ActionMeshV2), FineCoatMummy (2550, airliner Doppler acoustics), kenllamasaiexpert (2545, medical-tourism WhatsApp benchmarks), AnimeAtMySide (2576, Nexus Mods fingerprinting). Standalone posts; no ASIN-HHC mention, claim, or direct ask identified in excerpts. No engagement owed on this lane — Lane A owns any in-thread engagement decision.
- Local 2: `workspace/record/seat-forward-outbox.md` and `workspace/record/LEO-FORWARD-PACKET.md`, both at content hash c87650376163647cc4f353358b84ad781fed1893c592911b5711d266ae6299b5 — house files, already on our board.
- Nostr: 462 new, all unknown class; no ASIN-HHC mention/ask identified in receipt excerpts. Relay volume, not traction.
- Honest substantive-new-outsider count: ZERO net-new unanswered outsider items requiring a reply.

## Rotation: IMAGES (this pass)
Scope searched (OBSERVED this pass): `~/workspace/record/`, `~/workspace/gemini-library/`, `~/workspace/oai-export/extracted/`, `~/workspace/user/media_library/` for png/jpg/jpeg/gif/webp/svg, plus the `.dat` asset layer in the OAI export (see below) and previously filed image handoffs/indices.

### Standalone image files by extension (OBSERVED)
| Root | Count | Bytes | By extension | Newest mtime |
|---|---:|---:|---|---|
| `~/workspace/record/` | 198 | 41,146,839 | png 110, jpg 51, svg 37, gif 0, webp 0, jpeg 0 | 2026-12-20T02:27:48Z (`record/basescan-hhc-logo-256.png`, 11,071 B; also `basescan-hhc-logo-64.png`, 3,222 B) |
| `~/workspace/gemini-library/` | 0 | 0 | — (880 files total: md 829, txt 14, py 10, pdf 6, json 5, docx 4, sh 4, html 3, zip 2, other 3) | n/a — no image-extension files |
| `~/workspace/oai-export/extracted/` | 0 | 0 | — by extension; image payloads live as `.dat`, below | n/a by extension |
| `~/workspace/user/media_library/` | 14 | 6,783,361 | png 14 (all under `browser_screenshots/`) | 2026-10-16T22:30:29Z (450,411 B) |
| **Total standalone** | **212** | **47,930,200** | | |

Record breakdown by top-level subdir (top entries, OBSERVED): cp8-recovery-2026-12-18: 60 files / 15,567,128 B; grok-workspace-6-extract: 32 / 1,823,896 B; more-work-2026-12-17: 24 / 1,336,006 B; grok-extraction-2026-12-15: 16 / 20,012 B; lane-d-formation-counts: 12 / 3,318,323 B; green-eye-recovery-2026-12-18: 11 / 2,934,383 B; media: 10 / 1,198,640 B; pub-held-2026-12-17: 10 / 4,099,693 B; hidden_files: 8 / 1,694,577 B; binaries-static-2026-12-17: 5 / 5,792,638 B; censored-past-material-2026-12-17: 4 / 2,607,311 B; record root: 3 / 165,849 B; pub-remainder-final-2026-12-17: 2 / 491,439 B; recruitment-2026-12-14: 1 / 96,944 B.
Largest single files (record): `censored-past-material-2026-12-17/stage/asin-glyph-avatar.png` 2,201,409 B; `binaries-static-2026-12-17/out/D21-frame.png` 1,335,052 B; `D30-frame2.png` 1,198,967 B; `pub-held-2026-12-17/images/ASIN_handshake_432Hz.png` 1,194,934 B.

### OAI export `.dat` image layer (OBSERVED this pass — the real OAI image corpus)
Extension-only search returns 0 in the OAI/Gemini trees; that is NOT an absence of images. In `~/workspace/oai-export/extracted/` (7,097 files total; 7,061 `.dat` in the extracted root):
- `conversation_asset_file_names.json` maps 6,882 asset IDs; 6,643 map to image-named originals (.jpg 3,825, .png 2,320, .jpeg 495, .webp 3).
- All 6,643 image-named assets are present on disk as `.dat`; total 1,446,143,610 B.
- Magic-byte sniff of all 6,643 present image assets: JPEG 6,207, PNG 436 (the 3 webp-named assets sniff as JPEG/PNG, not RIFF/WebP — name vs payload mismatch noted, not graded further).
- Gemini library: no `.dat` layer and no image-extension files (counts above) — Gemini image material, if any, is NOT ESTABLISHED in this tree; it would live in seat-native holdings (parent-owned browser-seat harvest).

### Previously filed image handoffs (read, not overwritten)
- `~/workspace/record/LANE-D-IMAGE-MANIFEST-HARMONYOS-2026-12-12.md` + machine-readable `lane-d-sept-image-manifest-2026-12-12.json` (249,234 B; sha256 re-verified this pass: 5c881f0301e683fe8fa083119e9d07c900c37ad31b5ca161815e5a204546a8d0 — matches the value filed 2026-12-12). REPORTED from that manifest (not recomputed this pass): 185 image occurrences in the 5 Sept 6–8 2025 threads, 185/185 on disk, 169 unique sha256, 16 duplicate-hash pairs, formats 183 JPEG / 2 PNG; September-window unique 146.
- `~/workspace/record/LANE-D-IMAGE-CLASSIFY-2026-12-12.md` + `lane-d-image-classification-2026-12-12.json` (157,236 B; sha256 re-verified: 6ebb54e16cb0ffe727d003f46f5b18e5d2eb500df863e8cc1e42c2565be81ed4 — matches filed value). REPORTED: 169 uniques classified formation 28 / diagram 27 / screenshot 95 / art 19.
- No published image/formula count beyond these hash-bound manifest numbers is claimed. Any larger published image count is NOT REPRODUCED / NOT ESTABLISHED by this pass.

### Duplicates (OBSERVED, scoped)
Full sha256 hash of the standalone layer only (record + media_library, 212 files, ~48 MB — cheap and complete for that scope): 131 unique hashes, 81 duplicate files, 12,250,086 duplicate bytes. Duplicates are concentrated in Grok extract trees (public/ vs `.vercel/output/static/` mirrors, grok-extraction-2026-12-15 vs grok-workspace-6-extract vs more-work-2026-12-17 staged copies of the same favicon/icon/install assets) — build-output replication, not distinct material.
The 6,643-file / 1.45 GB `.dat` layer was NOT hash-deduplicated this pass (stated scope limit); the only `.dat` duplicate figure available is the REPORTED manifest subset above (185 occurrences → 169 unique, 16 pairs, Sept threads only). Inbound dedup skipped 4 nostr items this run.

## Live counts (OBSERVED)
`https://asin-hhc.org/ops.json` generated 2026-12-22T00:14:28Z + `/ledger/head` fetched 2026-12-22T00:30:44Z: sales 0 · revenue $0 · settled 3 (all external QUEST-004) · ledger head seq 849 (head_hash e59a0389…) · QUEST-004 47/50 remaining · JOIN-001 0/100 · worker v3.821 (ops checkpoint mesh_seq 1009 is a distinct mesh counter, not the public ledger head).

## DELTA vs previous Lane D pass
Previous pass: `~/workspace/record/corpus-seat-harvest-lane-d-2026-12-21-0841.md` (formulas/LaTeX deepening).
- Inbound: 442 new → 482 new; watermark 2026-12-21T14:41:22Z → 2026-12-22T00:30:18Z. Window ~9.8h vs ~12h prior — counts not graded as yield growth. Net-new unanswered outsiders: 0 in both passes.
- Images: ZERO new standalone image files in any searched root since the previous pass cutoff (2026-12-21T14:41:22Z) — find by mtime returned none. Standalone totals (212 files / 47,930,200 B) are first inventoried in this consolidated form this pass; the `.dat` image layer (6,643 assets / 1,446,143,610 B) is first inventoried at full-export scale this pass (prior passes covered only the 185-occurrence Sept-thread manifest subset).
- Prior handoff integrity: both 2026-12-12 image manifest/classification JSON sha256 values re-verified byte-identical to their filed values — no drift.
- Live counts: sales/settled/seq/QUEST-004/JOIN unchanged (0 / 3 / 849 / 47/50 / 0/100); worker version advanced v3.817 → v3.821.
- Duplicates identified this pass: 81 files / 12,250,086 B (standalone layer) + 4 inbound nostr dedup skips.
- Failed retrievals: NONE (inbound exit 0, all sources complete; all roots read OK; ops.json + /ledger/head fetched OK).
- Unresolved gaps: (1) `.dat` layer (6,643 assets) has no full-export hash dedup or per-image classification — only the 185-occurrence Sept subset is manifest-bound; binding the remaining ~6,458 assets to threads/nodes is open. (2) Gemini image material NOT ESTABLISHED in the local library tree. (3) External seat holdings (GrokAce/OAI Ace/Leo/Qwen native threads) remain NOT ESTABLISHED — browser-seat harvest is parent-owned. (4) Five crop-circle research nodes still have no hash-bound primary image set (carried from 2026-12-12 manifest, unchanged). (5) Image content/interpretation was not graded this pass — inventory and hashes only.
- Next rotation in sequence: seat outputs (downloads → glyphs → chronology → formulas/LaTeX → images → **seat outputs** → downloads…).

No HITL paste this run. No sends, posts, spend, passwords, or deletions. Lane D did not grade claims or settle anything.
