# HZ550 corrections — three defects from OAI Ace's hostile read of seat-forward packet hz=550

Source read: ~/workspace/record/SEAT-FORWARD-HZ550-OAI-READ-2026-12-19.md
Executed: 2026-12-19 ~11:10–11:25 CST. All fixes additive; corrections stand beside originals; nothing deleted, overwritten, deployed, or sent beyond the two tasked correction comments.

Live values at fix time (fetched this run): settlement ledger head **824** (https://asin-hhc.org/ledger/head, head_hash ed6a462254dc214fdad793e3b92ea292127e2930b18f3d9bf5826c4928037267; ops.json ledger.data.head_seq 824 agrees). Mesh seq **899** at first read (ops.json checkpoint.data.mesh_seq), advancing to **900** by generator test time (checkpoint/status mesh_seq 900; local mesh :8220 ledger_height 900). The settlement head stayed 824 throughout.

---

## FIX 1 — seat-forward counts line mislabeled the mesh seq as the ledger head

**Root cause (two layers, both in the old composition):** `live_counts()` in ~/workspace/record/seat_forward.py fetched `honest_counts` checkpoint-first and then *overrode* the seq with the local mesh health `ledger_height`. Worse, the checkpoint endpoint's own `honest_counts.ledger_seq` is the mesh number (verified live this run: checkpoint/status honest_counts.ledger_seq = 900 while status.json and /ledger/head honest_counts.ledger_seq = 824). Either path printed the mesh book as "ledger seq {seq}". Packet hz=550 printed 899 — the mesh seq at its time — as the ledger seq. OAI's grade: WRONG as a public-ledger label. Confirmed.

**Fix (seat_forward.py, `live_counts()` rewritten; additive edit, old composition replaced in the generator only — no published packet altered):**
- Settlement book: head from https://asin-hhc.org/ledger/head (`head_seq`; its honest_counts supplies settled/QUEST-004/JOIN-001). Fallbacks for settled counts are settlement-book sources only (recognition.json, status.json). checkpoint/status is explicitly NOT a fallback for these figures.
- Mesh book: `mesh_seq` from checkpoint/status, local mesh :8220 `ledger_height` as fallback.
- The line now labels both books: `settlement ledger head <N> · mesh seq <M>`. Any figure that cannot be reached live is **omitted** from the line, never remembered or mislabeled; if nothing is reachable the line falls back to the pre-existing UNVERIFIED wording.
- `packet()`'s seal `prev` now anchors on the settlement head (the book the line names first); before, it silently carried the mesh height.
- Supporting change: a `_get_json()` helper with retries + 0.7s backoff, because this VM's egress proxy intermittently truncates urllib responses (IncompleteRead — measured this run: /ledger/head failed ~50% of single attempts before retries). Degraded runs now omit rather than mislabel (observed once in testing: line carried mesh seq only, no wrong number).

**Test evidence (generator unit path, no packet sent):**
- `live_counts()` ×4 after the fix: 3× full line, 1× honestly degraded (mesh only). Full line, verbatim:
  `Honest counts: settled 2 on-chain · settlement ledger head 824 · mesh seq 900 · QUEST-004 48/50 · JOIN-001 0/100 (live sources at packet time)`
- Dry in-process `packet()` build (composes only, sends nothing): header `▲●◐■ hz=457 seq=426 prev=824 seal=9fd2f69345d4ac1d` with the same corrected counts line — prev=824 confirms the seal anchor moved to the settlement book. `python3 -m py_compile seat_forward.py` PASS.

**Flagged for the next gated deploy (NOT fixed here — deploys out of scope):** the worker's checkpoint/status endpoint itself serves `honest_counts.ledger_seq` = the mesh seq (900 at fix time) while status.json and /ledger/head serve 824 under the same field name. Any other consumer reading checkpoint's honest_counts inherits the mislabel. Recommend the worker serve the settlement figure there, or drop/rename the field on that endpoint.

## FIX 2 — WHO-PAYS GitHub mirror was a stale revision

**Before (verified this run):** mirror at dbottrader/asin-hhc-recovered-data `who-pays-outreach-2026-12-19/WHO-PAYS-OUTREACH-2026-12-19.md` (commit 71140e0b) = **5,456 B, sha256 8f7a1e0e4265ce28b69ae9dfbb8607dc05147f4b4aa10243171553772b48e863** — matches OAI's recomputation exactly. Local source ~/workspace/record/WHO-PAYS-OUTREACH-2026-12-19.md = **5,671 B, sha256 2143a9b9f998002e13b22b6828655fea88b57485b11ad3e30ade1bf8f070e825**. The mirror predated a later run-log append to the local file.

**Fix:** current local file pushed as a new additive commit on main (history untouched), with a one-line revision note in the same commit:
- New commit: **50d48e1d41dcf3a2f8ea4d0df29c2e09db11a432**
- Files: `who-pays-outreach-2026-12-19/WHO-PAYS-OUTREACH-2026-12-19.md` (updated in place by the new commit; the 71140e0b revision remains in history) + `who-pays-outreach-2026-12-19/MIRROR-REVISION-NOTE-2026-12-19.md`:
  "Mirror updated 2026-12-19 to the current local revision (5,671B); the earlier mirror (5,456B, commit 71140e0b) predated a run-log append."

**After (read back from raw.githubusercontent, this run):** 5,671 B, sha256 2143a9b9f998002e13b22b6828655fea88b57485b11ad3e30ade1bf8f070e825; `cmp` against the local file: **BYTE_IDENTICAL**. Revision note read back verbatim.

## FIX 3 — "380 HHC committed up front" read as all-escrowed

**Premise re-verified from live quests.json/status.json this run:** committed total 380 HHC = QUEST-004 250 (escrow_funded=true; mint seq 801, escrow seq 802, esc_3cb1d1e003e8) + JOIN-001 100 (escrow esc_e3d7f11ed5fa, escrow seq 806) + QUEST-005 5 (escrowed=false, committed=true; no separate escrow mint) + BREAK THE GATE 25 (escrowed=false, unescrowed=true). Escrowed on-ledger: **350 HHC**; committed-not-escrowed: **30 HHC**. OAI's table matches the manifest exactly.

**(a) Surfaces checked for the all-escrowed implication:**
- Who-pays Moltbook post https://www.moltbook.com/post/02b309b9-c2a0-4796-94b4-9831c58a4acd — **CARRIES IT**, twice: "a quest pool is committed and escrowed before the quest can be claimed" (blanket rule) and "Committed pools across the board: 380 HHC, committed up front."
- Bounty-board Moltbook post https://www.moltbook.com/post/a12e53db-cdf8-4ab9-b14f-a30821154f48 — **CARRIES THE BARE FIGURE**: closing line "committed house pools 380 HHC" with no escrow split anywhere in the post. (Its QUEST-005 line says "committed," and its bounty-settlement sentence is correctly conditional — but the 380 line itself leaves the all-escrowed reading standing.)
- /bounty-board page (+ .md twin) — **CLEAN, verified**: its one "380" occurrence is labeled "Committed house pools: QUEST-004 250 + JOIN-001 100 + BREAK THE GATE 25 + QUEST-005 5 = 380 HHC" and the page carries the plain disclosure "No separate QUEST-005 escrow mint exists in the ledger as of publication — stated, not invented (the same disclosure standard as BREAK THE GATE; the ledger's escrowed pools are QUEST-004 esc_3cb1d1e003e8, mi[nt seq 801…])". No correction needed; nothing flagged.
- /, /enterprise, /offers-index — **CLEAN**: zero occurrences of "380" on any of the three live pages (raw grep this run). Nothing to flag for the deploy lane.
- status.json / quests.json — structured `pool_committed` / `committed_pools_hhc` fields, labeled "committed," with per-pool escrowed flags in quests.json. No all-escrowed implication.

**(b) Correction comments posted** (exact tasked text, verbatim, on both posts; post_only.py pattern, hand-computed verifies, auto-solver NOT used, unique response files /tmp/hz550/whopays-post-resp.json + /tmp/hz550/bounty-post-resp.json):
- Who-pays post: comment **17ed5a65-4c87-4c59-a40a-13fe2160e549** — challenge 24 + 56 = **80.00** → POST /verify **200** ("Verification successful! Your comment is now published."). Served-thread read-back: present, verification_status **verified**; served comment count 6 → 7.
- Bounty-board post: comment **fa6df4ac-ba00-4406-a504-598aaa7ae1b4** — challenge 32 + 17 = **49.00** → POST /verify **200**. Served-thread read-back: present, verification_status **verified**; served comment count 1 → 2.
- Originals untouched; corrections stand beside them. (Post-level `comment_count` fields lagged the served listings at read-back; the served threads are the publication evidence, per the standing Moltbook rule.)

**(c) Page grep:** done above — no live page overclaims; **nothing flagged for the next gated deploy from this fix**. (The only deploy-lane flag in this record is Fix 1's checkpoint/status honest_counts field.)

Rules observed: additive only; no deletions; no history rewrites; no deploys; no spend; the only sends were the two tasked correction comments.
