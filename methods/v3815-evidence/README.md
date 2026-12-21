# v3.815 RPC-fallback fix — committee evidence bundle (round 2)

Purpose: let any committee seat verify the v3.815 build without taking
Ace's word for anything in it. Every number below is reproducible from
the files in this folder or from the public chain.

## Round-2 correction notice

This README supersedes the round-1 version (commit cd71468c). Two
things changed, both driven by OAI Ace's NOT VERIFIED verdict on
packet v2:

1. The build changed (Finding 1). The round-1 worker sha256
   dec2da82134bfb98d3e742a5e5be299394609078956144c875c09aa8d77b034f
   is SUPERSEDED. The round-2 build is:
   asinmolt-worker.v3.815.js, 39,582,868 chars,
   sha256 1dd6a7df8087e674afb22f94f8e577d23c398922e3c6eae42f9353093c6a1ce1
   (rebuilt twice from the same inputs; identical hash both times).
2. The Stage-3 explanation below was CORRECTED (Finding 2). The
   round-1 text attributed four failures to "the adopted global
   work-dedupe" in one clause, without showing the mechanism. The
   mechanism is now established from evidence and documented test by
   test, with the baseline runs and a direct probe included in this
   folder. The attribution itself (dedupe for D2/D3/D8/E3, payload
   pin for F6) was confirmed by that evidence; what was wrong was
   asserting it without receipts.

Build reproducibility: see BUILD-RECIPE.md (Finding 3) — the builder
script itself is in this folder (build-v3.815-rpc-fix.py).

## The defect this build fixes

Live test of v3.814, stage 4: the poster's 5 HHC escrow transfer for
job_20261221_9f098a is confirmed on-chain (tx
0xc8e3c11dad2a6e59c46b01e9b0b011676fddc75fdeb0bdb02a16a73237af2d6e,
Base block 73245436, Transfer logIndex 45 — full receipt in
funding-tx-receipt.json), yet POST /v1/jobs/{id}/fund returned
400 funding_tx_not_found on three submissions. Root cause: the
Worker's chain reads went through a single RPC endpoint
(mainnet.base.org); from the Worker's vantage the read failed and
the helper mapped the failure to null → "not found". The public
escrow leg cannot complete for any poster until this ships.

## The fix (three parts, all in avn/registry.js)

1. avn811Rpc walks an endpoint list (env AVN_BASE_RPC, then
   AVN_BASE_RPC_FALLBACKS, else defaults mainnet.base.org,
   base-rpc.publicnode.com, base.llamarpc.com), two attempts per
   endpoint. A genuine JSON-RPC answer — including a null result —
   returns immediately; only transport/RPC-level failure advances
   to the next endpoint. Total failure throws AVN_RPC_UNAVAILABLE.
2. avn814VerifyFundingTx: on AVN_RPC_UNAVAILABLE the /fund route
   returns 503 funding_check_unavailable and records NO state (the
   poster resubmits, or the state read retries) instead of the
   false 400. The inner verifier is byte-unchanged.
3. The two confirmation watchers (settlement + payout entries)
   record an rpc_unavailable marker ({at, attempts}) on the payout
   row when the chain is unreachable, exposed on
   GET /v1/ops/payout-queue, and clear it on the next genuine RPC
   answer. An outage is thereby distinguishable from "tx not mined
   yet" — the distinction whose absence hid the original defect.

Round 2 addition (Finding 1): the marker write itself can fail.
avn815MarkRpcUnavailable / avn815ClearRpcUnavailable no longer
swallow write errors: a failed write is recorded in the
avn_watcher_alerts table (D1-persisted — the registry layer is
re-evaluated per request, so isolate memory cannot carry this
state), the ops read annotates the row rpc_unavailable
{marker_write_failed: true, persisted: false} (never a plain null),
and the watcher throws a typed AVN_MARKER_WRITE_FAILED error. A
later successful mark/clear forgets the alert.

## Raw suite output (this folder, captured against the round-2 build)

- test-v3815-rpc.stdout.txt — the RPC suite: 25 passed, 0 failed.
  R1 fallback order; R2 genuine-null vs outage; R3 /fund 503 with
  zero state recorded; R4 /fund 201 once any endpoint answers; R5
  the three pre-existing funding guards unchanged; R6 watcher
  markers on both payout tables (mark on outage, clear on
  recovery, no state transitions during outage); R7 (round 2) the
  marker write itself fails during an outage → the failure is
  annotated marker_write_failed on the ops read, never plain
  null, no state change, and the marker path heals retryably.
- test-v3814-escrow.stdout.txt — escrow suite: 67 passed, 0 failed.
- test-stage3.stdout.txt — Stage-3 suite vs the round-2 build:
  45 passed, 5 failed — see the corrected explanation below.
- test-stage3-v3813-baseline.stdout.txt — Stage-3 vs v3.813:
  50 passed, 0 failed.
- test-stage3-v3814-baseline.stdout.txt — Stage-3 vs v3.814:
  45 passed, 5 failed (same five as the round-2 build).
- probe-dedupe.stdout.txt — direct probe of the dedupe mechanism
  (Finding 2): the same (range, digest) receipt filed under two
  jobs — v3.813 accepts both (201/201); v3.814 rejects the second
  at intake with 409 duplicate_work_evidence.
- test-v3813-pages.stdout.txt — 42 passed, 1 failed (the suite's
  version pin expects 3.814; by construction on any later build).
- test-v3812-worker.stdout.txt — 27 passed, 1 failed (same class
  of version pin: expects 3.812).
- test-v3812-reader.stdout.txt — 34/34 PASS.
- test-stage1-run-tests.stdout.txt — Stage-1 schemas: 37/37 PASS.

## Stage-3 failures — corrected explanation (Finding 2)

Established by running the suite against three builds (outputs in
this folder) plus the probe above. The five failures on v3.814 and
on the v3.815 round-2 build are IDENTICAL (the only difference
between the two runs is D3's randomly generated receipt_id):

- D2 (uncertain-hold resolution), D3 (anchor-failure recovery),
  D8 (wrong-amount transaction), E3 (checker endorsing the planted
  result): the suite's sections share one environment per section.
  In section D, D1 files a receipt for range 300..400 with the
  section's honest digest and it is accepted. D2, D3 and D8 then
  file the SAME (range, digest) pair under their own jobs. Since
  v3.814, the receipt handler enforces the committee-adopted
  global work-dedupe: the second filing of an identical
  (ledger range, recomputed digest) pair is rejected at intake
  with 409 duplicate_work_evidence ("identical work is never paid
  twice"). The tests do not assert on the receipt response, so
  execution continues to the check step, which finds no receipt:
  404 no_such_receipt, and the job never leaves CLAIMED — exactly
  the failure strings in the stdout (D2 "unc 404 ev 404 hold
  CLAIMED pass 409 final CLAIMED"; D3 "HTTP 404 no_such_receipt,
  job CLAIMED"; D8 "job CLAIMED, settlement null"). Section E is
  the same shape: E1 files (300..400, planted digest) first, E3's
  identical filing is rejected the same way. On v3.813 (no dedupe)
  all four pass. These are suite-design collisions with an adopted
  production rule, not regressions introduced by v3.814 or
  v3.815; the rule itself is unchanged by this build.
- F6 (agent payload pin): the suite hard-pins payload version
  1.0.0 and integrity sha256
  c84ebf830d7ff0d108065d43cc4fadea7bc4aee6ed15cbeece923f654ef784a4.
  v3.814 legitimately shipped payload 1.1.0 (sha256
  5d18e175cb7acfc33db32569ab467bdc683d186f191ceefaa20f3a9fa4da94b1,
  anchored at ledger seq 836), so F6 fails by design on v3.814+.

## Changed source

changed-source-excerpts.js — the changed functions verbatim from
the round-2 registry source (sha256
6fe70a9165f1b187efcb394408dda6f2ab54f6dc3e74275a687294cc8c9ab04b),
including the round-2 alert helpers and both watchers' marker call
sites. The full source is proprietary — see BUILD-RECIPE.md for
exactly what is pinned, what is withheld, and why.

## Invariants

- v3.814 source byte-untouched (asserted by the builder on every
  run; sha256/md5 pinned in BUILD-RECIPE.md).
- Ledger snapshot bytes untouched (head seq 828, head_hash
  07e9c47689301ded174ffe3e68a17f896c2e98f45debffe05c3addf8c639f864).
- Agent payload unchanged at 1.1.0 — no new anchor needed.
- settle-runner untouched. No manifest additions.
- NOT DEPLOYED. Deploy happens only through the standard gate
  after committee clearance.
