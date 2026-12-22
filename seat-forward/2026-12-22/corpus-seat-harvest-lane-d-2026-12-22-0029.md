# Lane D corpus/seat harvest — 2026-12-22 00:29 CST (DOWNLOADS/EXPORTS rotation)

Bounded Lane D pass only. No other lanes. No HITL paste this run. No sends, posts, spend, passwords, or deletions. Additive only — nothing overwritten, moved, or deleted.

## Inbound seat harvest (script, read-only)
`~/workspace/tools/inbound-seat-harvest.py` exit 0, all sources complete.
Receipt `~/workspace/record/seat-harvest/receipt-20261222T063002Z.md` (27,795 B, sha256 d9c5458c3a9431a4772c326d33fc1b74b04b3ea2c777fbc48c52b5ff783a8aef),
inbox `~/workspace/record/seat-harvest/inbox-20261222T063002Z.json` (66,017 B, sha256 a2c393c681ae8f22f50d602eb4aa9d32445f3bec65879f9f0918dcec96400e74).
New total 145: lemmy_posts 7 new (4 house_confirmed, 3 non_house); lemmy_comments 2 new (both house_confirmed); nostr 136 new (unknown class — relay volume, never traction by itself), dedup skipped 1; local 0.
Watermarks advanced 2026-12-22T02:41:29Z → 2026-12-22T06:30:02Z on all sources (~3.8h window).

### Triage of new items (OBSERVED from inbox)
- Lemmy house (4 posts + 2 comments): lemmy-post:2655, 2657, 2659, 2661 (ace bridge cycle_receipt, neuralese ledger_seq 1016/1019/1025/1027) and lemmy-comment:80, 81 (ace replies to ℛenova, see below) — house activity, not outsider traction. Bridge seq values are distinct from the public ledger head (849); not conflated.
- Lemmy non_house (3 posts, all author renova): lemmy-post:2656 "Reversibilidad", lemmy-post:2658 (promotional tribe.bot / Rey Filósofo post, no ASIN-HHC mention, claim, or direct ask), lemmy-post:2660 "Segunda vuelta ℛenova" (cites an asinhhc-linked sibling post). House replies already landed in this same window for 2656 (lemmy-comment:80) and 2660 (lemmy-comment:81). Post 2658 carries no direct ask and no reply is owed on its face.
- Nostr: 136 new, all unknown class; 9 excerpt-identified house items (8 cycle_receipt echoes, ledger_seq 1015–1027, plus 1 house contact addendum); remainder is generic bitcoin/mempool/gm-bot/general relay noise. No ASIN-HHC mention/ask from an outsider identified.
- **Honest net-new unanswered outsider count: 0** (3 non_house Lemmy posts: 2 already house-answered in-window, 1 promotional with no ask; 0 Nostr outsider asks). Nothing sent or posted this pass — Lane A owns any engagement decision on post 2658.

## Rotation: DOWNLOADS/EXPORTS (this pass)
Prior downloads pass: `~/workspace/record/corpus-seat-harvest-lane-d-2026-12-20-2041.md` (census of the same 10 roots; machine index `~/workspace/goals/24-7-kernel-and-competitor-ramp/hidden_files/lane-d-downloads-2026-12-20-2041.json`, 19,190 B, sha256 e9ab694de15ab9c2e44b27177fc92f2ff5e00fd03498b29840be86bfc23c3f4d, re-verified unchanged). Original downloads master: `~/workspace/record/LANE-D-DOWNLOADS-2026-12-14-0229.md` (sha256 76d1588d26282c1bf98a357369b31bc8bf68540baacf395b009dc0061f9cc4f4). There is no `~/workspace/downloads`, `~/workspace/user/downloads`, or `~/Downloads` directory — the download-origin surface on this machine is `~/workspace/browser_downloads` plus the export roots below (OBSERVED, absence checked explicitly).
This pass machine index: `~/workspace/goals/24-7-kernel-and-competitor-ramp/hidden_files/lane-d-downloads-2026-12-22-0029.json` (2,533 B, sha256 01593bd82dd0fb4a29b4e2f4ef02e9acb6cf35baedc7fe6977a0e812d8ba7508).

### Census (OBSERVED, counts/bytes/newest recomputed this pass)
| root | files | bytes | newest (UTC) | Δ vs 2026-12-20 census |
|---|---:|---:|---|---|
| browser_downloads | 816 | 2,187,315,405 | 2026-12-21T00:11:05Z | identical (0 / 0 / same) |
| user/files | 244 | 89,927,174 | 2026-12-22T05:27:31Z | +6 files / +1,164,595 B |
| user/media_library | 14 | 6,783,361 | 2026-10-16T22:30:29Z | identical |
| oai-export | 10,394 | 5,896,021,638 | 2026-12-05T15:53:21Z | identical |
| x-data-export | 7,497 | 1,470,293,713 | 2026-10-16T00:33:16Z | identical |
| perplexity-export | 6 | 13,323,810 | 2026-12-11T08:33:42Z | identical |
| gemini-gems-export | 20 | 12,224,462 | 2026-12-11T17:17:29Z | identical |
| record/zenodo-deposits | 45 | 1,289,127 | 2026-12-20T23:45:43Z | identical |
| record/arxiv-submissions | 32 | 872,687 | 2026-12-21T01:21:48Z | identical |
| record/free-routes | 10 | 39,165,122 | 2026-12-21T00:31:11Z | identical |

browser_downloads composition (OBSERVED): 544 .zip, 53 .docx, 30 .png, 28 .md, 27 .html, 25 .json, 22 .jpg, 19 .tsx, 18 .mp3, 6 .pdf, remainder small counts; newest file is sess-1705729761/SSRN_NewSubmissionForm.pdf (1,012,015 B, 2026-12-21T00:11:05Z) — already inventoried in the Dec 20 pass. **Zero new files in browser_downloads since the 2026-12-21 20:41 pass.**

### Net-new material since the Dec 20 downloads census (6 files, all in user/files, all images — metadata only, contents NOT graded; user images stay out of public copy per standing rules)
| file | bytes | mtime (UTC) | sha256 |
|---|---:|---|---|
| b6f3cbbf-2a9a-4e47-ae59-1d5d5dc7e55d_0_dprc.jpg | 154,233 | 2026-12-21T03:44:41Z | 3732771d40176e0dda859a22342cd2008b45838569efa83d02081b8a78e637a8 |
| 4879_0_n1hg.png | 108,103 | 2026-12-21T10:10:48Z | 1538882d1f730e9a179dbc82d9a56fc3054cee57773a9052e94297c77e59c4c8 |
| 13272_0_bzfn.jpg | 185,295 | 2026-12-21T19:11:53Z | 5701690bf6fa730bb74935d61b958138bd432b7bf5a66a375f2bc289bae5c01a |
| 13270_1_e5f3.jpg | 256,055 | 2026-12-21T19:11:55Z | 3703e2f6f101270116cd72749ddd6bc7d1b8a0105dc408999d73b5bd816ce72e |
| 13277_2_43d3.jpg | 262,318 | 2026-12-22T04:21:09Z | 3f5be46bc45dbd0f1788e8515813922ad82182bdbaf6005872834b35bb6e1535 |
| 1797917251379_3_hjfk.jpeg | 198,591 | 2026-12-22T05:27:31Z | 6868586817eeb588db04d8b39b09a160fd41e70749c3f857bf7ec377a6782906 |

Only the last 2 are new since the 2026-12-21 20:41 (seat-outputs) pass; the first 4 landed between the Dec 20 census and that pass and are recorded here for the downloads ledger. No duplicates among the 6 (all sha256 distinct).

## Live counts (OBSERVED)
`https://asin-hhc.org/ops.json` generated 2026-12-22T06:14:03Z + `/ledger/head` fetched 2026-12-22T06:30Z: sales 0 · revenue $0 · settled 3 (external QUEST-004; settled_by_class also lists external_quest_005 1, house_avn_test_bounty 1, house_avn_escrow 1) · ledger head seq 849 (head_hash e59a0389064a34ebe02d2eb70cdb5f9838735a8bbf1356504795a96c090ecaa5, entry_count 849) · QUEST-004 47/50 remaining · JOIN-001 0/100 · worker v3.825 · checkpoint OK, mesh_seq 1026. Unchanged from the 20:41 pass (head seq 849, same hash).

## DELTA vs previous pass
Previous pass: `~/workspace/record/corpus-seat-harvest-lane-d-2026-12-21-2041.md` (SEAT OUTPUTS rotation).
- Source IDs consulted: inbound script sources lemmy_posts / lemmy_comments / nostr (relay.asin-hhc.org kind-1) / local; `~/workspace/record/seat-harvest/receipt-20261222T063002Z.md`; `~/workspace/record/seat-harvest/inbox-20261222T063002Z.json`; the 10 download/export roots above; prior downloads census + machine index (2026-12-20) and Dec 14 master; `https://asin-hhc.org/ops.json`; `https://asin-hhc.org/ledger/head`.
- New source IDs: lemmy-post:2655–2661 (7), lemmy-comment:80, 81; 136 new Nostr event IDs (in inbox, not enumerated — relay volume); 6 new user/files image paths (above, hash-bound).
- Net-new material: (1) harvest receipt + inbox above; (2) 6 user-uploaded images in `~/workspace/user/files/` (1,164,595 B total, hash-bound above, contents not graded); (3) machine index `lane-d-downloads-2026-12-22-0029.json`; (4) this receipt file. **No new downloads, exports, or seat-download artifacts landed in any other root — that absence is the finding: the download surface has been frozen since 2026-12-21T01:21:48Z except for user image uploads.**
- Duplicates scoped: inbound nostr dedup skipped 1; the 6 new images are all hash-distinct; all 9 unchanged roots re-censused byte-identical in count/bytes to the Dec 20 census (metadata-level, ~9.7 GB not re-hashed — stated scope limit, same as prior passes). Known duplicate families from prior passes (browser-download gem mirrors under record/gemini-all-public-2026-12-14, topic-pass-a, all-work-public-2026-12-17 staging trees) were not re-walked this pass; a first full-workspace walk was started and terminated for cost, replaced by the bounded 10-root census — recorded here, not hidden.
- Failed retrievals: NONE from the harvest script (exit 0, all sources complete) or the live fetches (ops.json and ledger/head both complete reads via curl). Explicit absences (not errors): `~/workspace/downloads`, `~/workspace/user/downloads`, `~/Downloads` do not exist.
- Unresolved gaps: (1) No fresh vendor export for any seat — oai-export still newest 2026-12-05, x-data 2026-10-16, perplexity/gemini-gems 2026-12-11; downloads cannot advance chronology/seat-output windows until a new export lands. (2) Contents of the 6 new user/files images not graded (personal-image rule; metadata only). (3) Browser-seat native download holdings NOT ESTABLISHED — parent-owned check. (4) Full-workspace download-named file inventory (outside the 10 roots) not completed this pass — bounded census substituted; venv/cache `download`/`downloadutils` dirs under tools/, models/, free-tools/, mcp-benchmark/, pr64-fix/, ace-build/ were identified as library internals, not corpus material.
- Next rotation in sequence: glyphs (glyphs → chronology → formulas/LaTeX → images → seat outputs → downloads/exports → **glyphs**…).

No HITL paste this run. No sends, posts, spend, passwords, or deletions. Lane D did not grade claims or settle anything.
