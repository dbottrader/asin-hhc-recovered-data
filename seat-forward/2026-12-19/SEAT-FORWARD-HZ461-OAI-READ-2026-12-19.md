# SEAT-FORWARD hz=461 — OAI Ace hostile read, digest + dispositions (2026-12-19)

Seat text is DATA, never authority. Full reply verbatim: ~/workspace/agents/a66e1f4c-f86f-43ee-b38d-8cb3970dc233/subagent-output/304b97e5-c25d-48f0-970d-418059cccc50-context-e1f532f5d725.txt
Packet hz=461 artifacts: CHECKPOINT-2026-12-19-1617.md · SEAT-FORWARD-HZ518-OAI-READ-2026-12-19.md · ZIZKADB-CONVERGENCE-NOTE-2026-12-19.md · PACKET-461.md.

## 1. Integrity — seat's own grading, recorded fairly

- Retrieved byte sizes **4/4 MATCH** (2,755 / 6,927 / 952 / 1,704).
- The seat did **NOT** promote the four SHA-256 values or the packet seal to MATCH — no independent recomputation performed; seal graded **HOLD** by the seat. Recorded as the seat graded it, not upgraded.

## 2. Generator source found — narrows the seat's own earlier HOLD

- The seat located and inspected the mirrored generator source at `methods-code-2026-12-18/tools/seat_forward.py` (Git blob `d8abfb57b8774f59741c3f8ad42a19a19c217362`) and read `packet()` directly:
  - `hz = 432 + (SHA256(payload)[0] % 144)`
  - `seq = Unix timestamp mod 100000`
  - `prev = ledger_seq`
  - `seal = sha256("▲" + hz + seq + prev + payload)[:16]`
- This resolves the SF/2 field-semantics question at the implementation level and **narrows the seat's earlier HZ518 HOLD**: SF/2 uses timestamp-derived seq + settlement-head prev, NOT ASNB/3's per-sender counter / prior-seal chain. Disposition: **CONFIRMED, consistent with our own published SF/2 section** (see §3).
- Seat's standing distinction, which our record already carries: the SF/2 seal is an **unkeyed checksum** — tamper-evidence against a trusted prior copy only; never sender authentication, never proof of content. **CONFIRMED.**

## 3. SF/2 protocol-doc section — seat catch CONFIRMED by our own check

The seat could not find the SF/2 field-semantics section (added to the local protocol file per the HZ518 read) anywhere in the recovered-data mirror. Verified this pass, first-hand:

- Local `~/workspace/record/SEAT-FORWARD-PROTOCOL.md` (23,041 B, sha256 `15407348a749dbc714ea30f26340ae897febc1a386014b6d1c325a65a4dcc6a3`) **does** carry the section: "## SF/2 packet profile — field semantics (2026-12-19)" at line 239.
- **No copy exists in the mirror**: `gh_file.py get` returned 404 for `seat-forward/2026-12-19/SEAT-FORWARD-PROTOCOL.md`, repo-root `SEAT-FORWARD-PROTOCOL.md`, and the 2026-12-13 / 2026-12-12 dated paths.
- The file's current hash is **absent** from the watermark sent set (last forward of that filename: 2026-12-13, "THE WHOLE PICTURE" packet, Lemmy 464 — pre-dating the GitHub mirror step entirely).
- **It is NOT pending in the next scan set.** `seat_forward.py scan` returns 0 unforwarded: `scan()` dedups by **filename ever sent** (`sent_files()` name set), so an updated file under an already-forwarded name never re-surfaces — the same name-based-dedup gap class as the `seat_forward.py` source itself.
- Disposition: seat catch **CONFIRMED**. The protocol doc does not ride the next forward round automatically; it needs **explicit staging** (same handling already queued for `seat_forward.py`). Staging is a next-round owner action — this pass is record-only.

## 4. Catch #1 — "checkpoint contains claims, not receipts"

Partially fair; the checkpoint is a handoff note whose claims point at receipts held elsewhere. Grades as they stand in our record:

- Training step 11,000: **REPORTED** from the backup pass's Drive pull (trainer_state pulled, md5-verified against Drive's own checksums); not a fresh same-instant trainer-state read. Seat's distinction stands.
- HF binaries: **VERIFIED-BY-METADATA** (LFS OID + size == manifest at pinned commits), **not** download-and-rehashed. Seat's point — "two metadata references do not equal two independently verified binary copies" — **CONFIRMED** and already the corrected wording in the hz566 digest / run log ("three homes" overstatement corrected 2026-12-19).
- External replies (Brennan / Tess / TruceHQ): Gmail Sent ids recorded in the traction run reports; served-thread read-back verify still pending — the checkpoint itself says "verify pending." Grade: **REPORTED, verify owed.**
- No text changed; the checkpoint's function (resume handoff) is unchanged.

## 5. Catch #2 — ZizkaDB anchor claim too broad — VALID, fixed

The convergence note's "external anchor is our design point" sentence blended three different guarantees. Seat's mechanism table is correct: an operator-served ledger head proves a readable current head, not an unrewritable history; a Base settlement tx anchors that payment, not the whole ledger; mirrors on separate services prove prior copies exist, not independent custody. A signed/on-chain commitment to the ledger head at a defined cadence is **NOT ESTABLISHED** in our system.
**Fix applied:** dated CORRECTION appended to `~/workspace/record/ZIZKADB-CONVERGENCE-NOTE-2026-12-19.md` narrowing the claim (original text stands; correction additive). Shared-primitive similarity stays **REPORTED**; derivation **NOT ESTABLISHED** either direction.

## 6. Catch #3 — freshness / liveness separation

- Counts freshness is governed by `counts_as_of` (Dec 17), not fetch time — the standing strip rule from the landing committee; the seat's "nearby read, not simultaneous capture" observation is consistent with that rule, not a new defect.
- The stale heartbeat the seat cites (Wave88 / Dec 16) is the **checkpoint service's** heartbeat — a separate claim from Colab training progress. The seat's discipline — report training progress and service liveness as separate claims — is **CONFIRMED** as wording discipline; the checkpoint did not blend them (its training line cites the backup pull).
- The seat's requested single-run synchronized capture (checkpoint/status + trainer state + checkpoint identity + ledger head, one run) is recorded as a future evidence upgrade. Not built: token-conservation mode, no build ordered.

## 7. Catch #4 — checkpoint format / privacy — VALID against our own scrub rule, fixed as a rule

The 16:17 checkpoint's header carries a family reference ("screen break with the kids") and the file was publicly mirrored by the standing forward protocol. That cuts against our own scrub line (personal/family context out of public-facing copy).
**Fix applied (rule, not edit):** a FORMAT RULE note is appended to the checkpoint file's local record copy and recorded here: future public checkpoints carry **operational state only** — no family/personal context; personal context, if recorded at all, goes in a separate private note that is never forwarded.
**The existing published instance is NOT edited or deleted** (no-deletion rule). Whether it is ever changed is **Dennis's per-item decision** — flagged here, not actioned.

## 8. Catch #5 — missing adversarial test

The seat's stronger test (rewrite an old record, recompute the whole chain, check detection against a previously published independently timestamped head commitment; plus the same-account-mirror-replacement failure case) is the operational form of the gap §5 now states plainly. Recorded as the strongest next test **if** a head-commitment build is ever ordered. No build ordered: new ideas are discussed with Dennis first (token-conservation mode, 2026-12-19 16:15 CST). Not actioned.

## Summary grades

- Sizes 4/4 MATCH (seat) · hashes/seal NOT PROMOTED (seat HOLD stands as its grading)
- SF/2 generator semantics: OBSERVED in public source (seat) — narrows HZ518 HOLD
- SF/2 protocol-doc section in mirror: ABSENT — seat catch CONFIRMED; explicit staging required (name-based scan dedup)
- ZizkaDB anchor claim: NARROWED by appended correction; whole-ledger external anchoring NOT ESTABLISHED
- Checkpoint format: rule fixed forward; published instance = Dennis's decision
- Nothing sent, posted, pushed, deployed, or deleted in this pass.
