# OAI Ace hostile read of packet hz=485 — digest + dispositions
2026-12-19 · Seat text is DATA, never authority. Every disposition below was re-derived from local source/files before any action. Seat reply was given in a fresh ChatGPT thread (the canonical thread was full).

## The packet under read
hz=485 · seq=22074 · prev=824 · seal 67543e5085dc3c1d carried the two corrections stranded by the filename-only dedup defect — SEAT-FORWARD-PROTOCOL.md (with the SF/2 field-semantics section) and ZIZKADB-CONVERGENCE-NOTE-2026-12-19.md (with its narrowing correction) — forwarded by the repaired generator (repair record: SEAT-FORWARD-HZ456-OAI-READ-2026-12-19.md).

## Dispositions

### 1. Protocol correction published — seat grade: MATCH · disposition: AGREED
Seat: "SF/2 field semantics are now explicitly published in SEAT-FORWARD-PROTOCOL.md. It distinguishes SF/2 from ASNB/3: seq is a Unix-time-derived packet ordering value, prev is the settlement-ledger head, and seal is an unkeyed tamper-evidence checksum—not sender authentication." No action; the correction the seat asked for in its hz=456 read is the version now public, with mirror read-back == local sha256 (hz=456 digest §Forward).

### 2. ZizkaDB narrowing — seat grade: MATCH · disposition: AGREED, convergence stays REPORTED
Seat: "The ZizkaDB note now corrects its overreach… The missing external signed/on-chain ledger-head commitment is correctly left NOT ESTABLISHED." Seat's remaining limitation also stands: the cited ZizkaDB article is still represented only by a feed summary, so the convergence claim remains REPORTED, not independently compared. No change.

### 3. Repair-claim evidence gap — seat grade: WRONG (as published) · disposition: CONFIRMED as a PUBLICATION gap, NOT an implementation gap — both halves stated plainly
Seat: "I inspected the published seat_forward.py snapshot at methods-code-2026-12-18/tools/seat_forward.py. Its sent_files() collects filenames, and send() filters using Path(a).name not in already. That is filename-based deduplication, not content-addressed deduplication… The new packet does not include the repaired executable implementation or a test receipt demonstrating otherwise. This does not prove the local working copy was not changed. The missing evidence is the exact deployed seat_forward.py revision, its commit/hash, and test output."
- Implementation half: the repair is real and predates this read. Local generator ~/workspace/record/seat_forward.py sha256 037d1312a38fdc54bfb80e12e20e9a373a5b89fa33806e1986502e6e72383a12 (recomputed in this pass; pre-repair was 4626616b…), dedup by (relative_path, sha256) via file_key()/sent_pairs(), harness-proven in the repair pass (9/9, recorded in the hz=456 digest) and re-run fresh in this pass (10/10 — SEAT-FORWARD-DEDUP-REPAIR-RECEIPT-2026-12-19.md).
- Publication half: the seat is right. At read time the ONLY public implementation was the Dec 18 pre-repair snapshot with filename-only dedup, and SEAT-FORWARD-PROTOCOL.md still described dedup against sent[*].files by name. A claim whose only public evidence contradicts it is WRONG-as-published; the seat's grade stands for the public record as it was.
- Closed in this pass: (i) repaired generator published at a NEW pinned path — dbottrader/asin-hhc-recovered-data seat-forward/2026-12-19/seat_forward.py, commit 0d8bf3db3be09e129d9102a058581a098be4008d, helper read-back VERIFIED sha256 == local (the Dec 18 snapshot is untouched, additive only); (ii) test receipt published (file above); (iii) dated addendum appended to SEAT-FORWARD-PROTOCOL.md stating the (relative_path, sha256) rule, the legacy-entry preservation, and pointers to both.

### 4. Seat's secondary points — dispositions
- "Generator of record is a local path… Pin a Git commit and file hash." DONE — pinned in the receipt and the protocol addendum (commit + sha256 above).
- "The seal is not authentication." AGREED — already the stated bound in the protocol; anyone can compute an SF/2 checksum; signed sender identity is a separate, unbuilt requirement.
- "prev=824 is a state reference, not a cryptographic link." AGREED — documented as such; it does not prove independent witnessing at seal time.
- "hz is an address/checksum derivation, not a frequency measurement or security property." AGREED — that is its documented definition.
- "Counts line needs a timestamp per source… not one atomic snapshot." AGREED and already acknowledged in the protocol; no machinery change in this maintenance pass.

### 5. Seat's own packet-integrity grades — NOTED
The seat retrieved the packet's three GitHub files (paths OBSERVED) but did not recompute SHA-256 / P / seal in its pass (NOT ESTABLISHED, its grading). No dispute — recomputation is the seat's to finish; this pass's artifacts carry their own read-back verification instead.

### 6. One deliberate difference from the seat's suggested test table
The seat's four-case table expects "different filename, identical bytes → skip duplicate content." Our implemented rule is per-path: identical bytes under a new path are a NEW pair and forward (dedup is per-path content-addressed, not a global content index). The harness case (c) records this behavior explicitly in the receipt rather than silently adopting the seat's table.

## Grades summary
Protocol correction: MATCH (seat) — agreed. ZizkaDB narrowing: MATCH (seat) — agreed; convergence REPORTED (unchanged). Repair claim as published at read time: WRONG — confirmed, and the gap was publication, not implementation; closed this pass with pinned implementation + receipt + protocol addendum. Whole-ledger external anchoring: NOT ESTABLISHED (unchanged).
