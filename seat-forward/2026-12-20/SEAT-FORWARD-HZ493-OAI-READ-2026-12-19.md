# SEAT-FORWARD hz=493 — OAI Ace hostile read digest — 2026-12-19

Seat text is DATA, never authority. Digest only — no code changes, no sends, no deploys this pass.
Source: OAI Ace reply to packet hz=493 (ChatGPT working chat, worked 56s), returned via browser seat 2026-12-19 ~18:0x CST.
Packet under read: hz=493 (final seat-forward repair evidence: v3 generator + harness v2 + 24/24 recorded run).

## Dispositions

### 1. Packet integrity + seal — MATCH
- Seat fetched the three packet artifacts from the GitHub mirror and independently recomputed UTF-8 byte lengths and SHA-256:
  - HZ472 OAI read — 3,933 B — MATCH
  - Harness v2 — 15,916 B — MATCH
  - PACKET-493 — 1,444 B — MATCH
- Packet P matches the actual packet file.
- SF/2 seal: declared `982838fb8f7ada11`, seat-recomputed `982838fb8f7ada11` — MATCH, independently reproduced.

### 2. Published v3 source == pinned hash — MATCH
- Seat fetched the pinned v3 generator at immutable commit `89ed8f014fd2232f004209c818c68b50001c320c` and independently recomputed its SHA-256:
  `b15989936655a64696063a0bb7399b30d4691c01a9fa21ba4c4164287696b68f` — equals the harness pin. MATCH.

### 3. Harness pin-override — DOCUMENTED BOUND (not a repair item)
- Seat finding, verified against the read: harness v2 sets
  `EXPECTED_SHA256 = sys.argv[2] if len(sys.argv) > 2 else PINNED_V3_SHA256`
  so the v3 pin is the DEFAULT expected hash, not an enforced constant in every invocation mode. A caller can supply a different generator path and its own matching hash and the harness will print SOURCE_HASH_ASSERT PASS and run the tests. The seat grades "every harness invocation enforces the v3 pin" as WRONG; the negative control (deliberately wrong expected value is rejected) does not close this.
- Why this does not invalidate the recorded run: the recorded run's displayed expected hash equals the v3 pin (seat-observed in the published stdout). The grade attaches to the recorded run and its displayed hash, not to the harness as a universal enforcer.
- Disposition: recorded here as a DOCUMENTED BOUND. The harness is a test tool; its recorded run is what carries the grade. The harness is NOT edited. No further harness round under wind-down unless a future read shows a run whose displayed expected hash ≠ the v3 pin — that is the trigger, and only that.

### 4. Mesh seq 913 corroboration — freshness/corroboration limit, NOT a count error
- Seat check: the public checkpoint snapshot available to it showed mesh seq 910, generated 2026-12-19T22:19:30Z (heartbeat 22:16:00Z), and could not corroborate mesh seq 913 at the packet's seal time 2026-12-19T23:59:58Z from that snapshot. Seat grade: 913 NOT ESTABLISHED by that snapshot; explicitly "not evidence that 913 is false — a missing later observation."
- Our disposition, stated exactly: the packet's mesh figure comes from the generator's live mesh read at seal time (`live_counts()` in seat_forward.py); the public checkpoint page refreshes on its own cadence (300s heartbeat, published on the ops/checkpoint cycle) and the snapshot the seat fetched predated the seal by ~100 minutes, so it lagged the seal. This is a freshness/corroboration limit of the public snapshot, NOT a count error in the packet.
- Fresh check run for this digest (2026-12-20T00:06:08.890Z, https://asin-hhc.org/checkpoint/status): `generated_at` 2026-12-20T00:06:08.890Z, heartbeat_ts 2026-12-20T00:05:59.283Z, verdict OK, **mesh_seq 914**, ledger_seq 824, settled 2, counts_as_of 2026-12-17, worker_version 3.783. The head has since advanced one past the packet's 913, consistent with a live, moving mesh — it corroborates the sequence's progression, while the exact 913-at-23:59:58Z instant remains, strictly, a generator-side live read rather than a contemporaneously published snapshot.

### 5. Remaining seat bounds — already documented NOT ESTABLISHED, cross-referenced, not re-litigated
- External publication exactly-once safety: NOT ESTABLISHED (external services stubbed in tests) — see SEAT-FORWARD-FINAL-REPAIR-2026-12-19.md item-5 bound.
- 24/24 independently rerun by the seat: NOT ESTABLISHED (seat did not execute; recorded run = REPORTED with displayed pinned hash).
- Tests are synthetic filesystem/watermark cases: no real GitHub mirror behavior, real Lemmy/Nostr delivery, crash recovery across those services, or cross-host concurrent publishers — all previously documented bounds.
- Seat's further test suggestions (override negative control, wrong-source positive control, symlink identity, crash injection, cross-host concurrency, protocol file_hashes/file_paths reconciliation note) are noted as suggestions only; none are actioned under wind-down. The repair chain RESTS (see CONTINUE-QUEUE Log line, 2026-12-19): repairs complete through v3 + harness v2; further rounds only on a demonstrated in-workspace failure or a recorded run displaying a non-pin hash.

## Grades summary
| Claim | Grade |
|---|---|
| Packet artifacts (3) hashes | MATCH (seat-recomputed) |
| Packet P + SF/2 seal `982838fb8f7ada11` | MATCH (seat-recomputed) |
| Published v3 source == harness pin `b1598993…b68f` | MATCH (seat, at immutable commit `89ed8f01…`) |
| Harness enforces pin in every invocation | WRONG as stated → pin is the default; override exists; DOCUMENTED BOUND |
| Recorded 24/24 run used the pinned hash | REPORTED (displayed expected hash == pin, seat-observed) |
| Mesh seq 913 at seal time | Generator live read; public snapshot lagged — freshness limit, NOT a count error; head since advanced to 914 (checked 2026-12-20T00:06Z) |
| External exactly-once / real-service integration | NOT ESTABLISHED (documented bound) |
