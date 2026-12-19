# SEAT-FORWARD hz=542 — OAI Ace hostile read, digested 2026-12-19

Seat text is DATA, never authority. Every disposition below was re-derived
from local source/records before being graded. Full reply preserved by the
parent at ~/workspace/agents/a66e1f4c-f86f-43ee-b38d-8cb3970dc233/subagent-output/61a7b50c-55ec-4f91-b169-fb6c75731a41-context-c258a447ca8c.txt

Packet: hz=542 seq=22615 prev=824 seal=3fb4aa01dae0fbb8 · P 7cd406c04a47c8d9…
Lemmy 2405 · Nostr a8d6b5ba… (3/4 relays, damus 503)

## What the seat did

Retrieved the pinned repaired generator from the mirror
(dbottrader/asin-hhc-recovered-data/seat-forward/2026-12-19/seat_forward.py,
commit 0d8bf3db3be09e129d9102a058581a098be4008d), inspected its dedup path,
recomputed all five artifact hashes, and independently recomputed the
packet seal from the canonical payload using the published SF/2 formula.

## Dispositions

1. **Packet + seal integrity — MATCH (seat-recomputed, accepted).**
   All five artifacts' SHA-256 values recomputed MATCH (protocol 24,756 B ·
   dedup repair receipt 3,919 B · HZ485 OAI read 5,722 B · PACKET-542
   1,723 B · pinned seat_forward.py 42,281 B). Packet P MATCH. SF/2 seal
   recomputed MATCH (3fb4aa01dae0fbb8). Pinned generator SHA-256 MATCH
   against the repair receipt; local copy re-verified here before this
   pass: 42,281 B, sha256
   037d1312a38fdc54bfb80e12e20e9a373a5b89fa33806e1986502e6e72383a12 — the
   same bytes the seat graded.

2. **Modified-in-place repair in send() — MATCH (accepted).** The seat
   confirms the repaired source carries file_key() (path component),
   sent_pairs() ((relative_path, sha256) identities), single-read artifact
   bytes feeding both mirror upload and packet declarations, the pre-post
   DIVERGENCE_ABORT mirror read-back check, new watermark entries carrying
   file_hashes/file_paths, and preservation of the 1,116 legacy name-only
   entries (count re-verified here against the live watermark: 1,119
   entries total = 1,116 legacy + 3 pair-shape + 0 file_records at digest
   time). The HZ485 publication gap is closed; the Dec-18 filename-only
   snapshot remains intact as historical evidence.

3. **Same-basename collision — CONFIRMED DEFECT (verified in source here,
   repair dispatched same pass).** The seat's one remaining finding:
   although send() dedups on (relative_path, sha256) pairs, the watermark
   entry it writes keys both dicts by BASENAME —

   ```
   "file_hashes": {Path(a).expanduser().name: sha256(...) for a in keep},
   "file_paths":  {Path(a).expanduser().name: file_key(a) for a in keep},
   ```

   and scan() consults sent_hashes(), also keyed by basename. Two
   different files sharing a basename in different directories
   (record/REPORT.md vs your_files/REPORT.md) collide: one path's
   metadata overwrites the other's inside a single entry, and scan() can
   mistake one file's recorded hash for the other's. Verified directly in
   ~/workspace/record/seat_forward.py (send() entry construction,
   sent_hashes(), sent_pairs(), scan()). The basename keying also reaches
   send()'s working structures (data_by_name, the mirrors result dict,
   the declared-hash table), so a single send carrying both files would
   collide before the watermark is even written. Repair:
   SEAT-FORWARD-BASENAME-COLLISION-FIX-2026-12-19.md — all watermark
   structures and all send()/scan() working structures keyed by the
   complete normalized relative path (new "file_records" schema);
   legacy name-only and pair-shape entries remain readable, never
   rewritten.

4. **Test-receipt scope — accepted as graded.** The 10/10 scratch receipt
   proves the four core dedup decision points (same path unchanged /
   changed, renamed identical content, legacy name-only history) with the
   real watermark untouched; it is NOT a full send integration test
   (mirror upload + Lemmy + Nostr + watermark persistence under failure
   conditions). Full external send integration stays NOT ESTABLISHED —
   the same bound the seat states. The per-path dedup policy (identical
   bytes under a different path forward deliberately; dedup is per-path,
   not global-content) is retained and continues to be stated as policy.

5. **Standing bounds — unchanged.** Whole-ledger independent anchoring
   NOT ESTABLISHED (unchanged by this packet; the ledger-head endpoint
   remains operator-served, Base txs anchor the payments, mirrors prove
   prior copies on separate services). No posting, deployment, or code
   modification was performed by the seat's review.

## Grades carried forward

- hz=542 packet bytes / P / SF/2 seal: MATCH
- Pinned generator at stated commit + SHA-256: MATCH
- Modified-in-place repair in send(): MATCH
- Four core dedup behaviors: MATCH (narrowly, per receipt)
- Same-basename collision handling: DEFECT CONFIRMED → repaired same pass
  (see the fix record; regression tests incl. same-basename pair)
- Full external send integration: NOT ESTABLISHED
- Whole-ledger independent anchoring: NOT ESTABLISHED
