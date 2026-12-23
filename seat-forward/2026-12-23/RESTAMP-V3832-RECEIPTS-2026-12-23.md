# RESTAMP v3.832 — RECEIPTS (2026-12-23)

Main-build fix: gated count restamp of the 5 current-voice rows queued by
public-claims audit AUDIT-20261223T060714Z (detected 2026-12-23T06:07:14Z).

## Scope (the 5 queued rows)

| Route | Claim as written | Live value |
|---|---|---|
| / | QUEST-004 47/50 | QUEST-004 46/50 |
| / | settled 3 | settled 4 |
| /offers | settled 3 | settled 4 |
| /offers | QUEST-004 47/50 | QUEST-004 46/50 |
| /eval-dataset.md | QUEST-004 47/50 | QUEST-004 46/50 |

Live truth (status.json, fetched fresh): settled 4 · ledger seq 853 ·
QUEST-004 46/50 · JOIN-001 0/100 · sales 0 · revenue $0.

## Method — v3.831 precedent, followed exactly

- Builder: ~/workspace/cloudflare/build-v3.832-claims-restamp.py, modeled on
  build-v3.831-settlement4.py: masked version restamp (3.831 → 3.832; snapshot
  literal + agent payload byte-untouched, asserted), ONE new outermost layer
  (the _697 self-fetch mechanism, guard x-avn-832-inner, GET/HEAD only),
  exact-string pairs asserted present in the LIVE body at build time.
- Pairs cover every current-voice rendering of the stale counts on the three
  routes (homepage hero line + by-class caption + /claimant-2 nav + Programs
  nav; /offers disclosure captions ×3 occurrences, claimant-#2 caption,
  participant-disclosure string, proof strip, pool-remaining line; the
  /eval-dataset.md "Live operating counts" line restamped whole — its queued
  QUEST-004 claim's own sentence also carried that line's stale settled **3**
  and head **seq 828**; a counts line is restamped whole, never digit-by-digit,
  per the v3.831 LIVE_COUNTS precedent).
- JSON routes untouched (already correct via the v3.831 layer). Dated
  historical records untouched.
- Source: asinmolt-worker.v3.831.js sha256
  ce48b6cfab7a268c35a5e8d10b769ed7149452a8dc6d88fc2a0b00a1d7b14bb9 (byte-untouched
  after build, asserted).
- Output: asinmolt-worker.v3.832.js, 39,855,659 B uploaded,
  sha256 cc0a9ed6552c3e5cc2ec0b039c52788039bcf2cd20059d0c02bef02c98d2cfa3.

## Gate

- Dry-run: `python3 deploy-worker.py asinmolt-worker.v3.832.js --builder
  restamp-v3832 --dry-run` → GATE PASS vs live v3.831 (base == live), bindings
  4 non-secret (AVN_D1, CHECKPOINT_D1, CHECKPOINT_KV, MPP), 188 manifest
  routes planned, nothing uploaded. Logged in deploy-log.md
  (2026-12-23T06:19:58Z DRY-RUN).
- Deploy: same command without --dry-run, started 2026-12-23T06:20:01Z
  (lock ts). **The gate process was killed by SIGTERM (exit signal 15, no
  captured output) during the post-deploy phase, after the PUT had landed** —
  the exact v3.825 failure shape (gate died; deploy landed). No second route
  was improvised and the deploy was NOT re-run.
- State reconstruction after the kill: live /status.json already read
  worker_version 3.832 with settled 4 / 46/50 / seq 853.
- Independent manifest verify (deploy-worker.py's own load_manifest +
  verify_manifest, imported and run against the live site): **188/188 PASS,
  zero failures** — the same check the gate would have logged.
- deploy-log.md therefore carries only the DRY-RUN line for restamp-v3832;
  the gate died before writing its DEPLOY line. The log was NOT hand-edited;
  this receipts file is the record of the sequence.
- Residual: .deploy.lock remains, owner restamp-v3832@htch-runtime,
  ts 2026-12-23T06:20:01Z, pid 28236 (dead). Under deploy-worker.py's own
  rule it is breakable once stale (>30 min) with a logged reason — the next
  gated deploy clears it the way claims-sync-v3826 cleared the v3.825 lock.
  It was not broken by hand.

## Live verification (post-deploy, direct fetches)

- /status.json: worker_version 3.832 · settled 4 · QUEST-004 46/50 · seq 853.
- /, /offers, /eval-dataset.md all return header `x-avn-832: claims-restamp`.
- Every pair's new string present live; every old string absent.
- Remnant scan on the three routes for "seq 849", "235 HHC", "paid 15",
  "47/50": zero occurrences.

## Audit re-run

`python3 ~/workspace/tools/public-claims-audit.py` →
AUDIT-20261223T062713Z: 100 pages · 80 claims graded · **MATCH 49 · STALE 31 ·
WRONG 0** (pre-fix run: MATCH 48 · STALE 36 · WRONG 0 of 84). STALE fell by
exactly the 5 queued rows; **/, /offers and /eval-dataset.md have zero STALE
rows**. The remaining 31 STALE are dated historical records (ace-build-files,
bounty-board, case-810, early-work, more-work, pipeline,
publication-audit-2026-12-19, independent-eval, paper-erratum) and the known
extractor false-positive classes (shorthand seq-space note, vai-matrix
genesis seq 1) — excluded from the queue by rule, standing as published.

## Queue

5 resolution lines appended to ~/workspace/record/claims-remediation-queue.jsonl
at 2026-12-23T06:29:42Z (append-only; no existing line edited or deleted).

## Noticed, out of scope (not fixed, not queued)

- /offers carries a "Metric definitions" block: "settled <b>3</b> = external
  QUEST-004 claims settled (tamagoldchi; claimant #2 junipersoveryn2026, tx
  0xfb45800f…; claimant #3 jettyfinchai, …)" — an enumeration of the first
  three claimants. It is not one of the 5 queued claims (the audit extractor
  does not grade it) and flipping the digit alone would falsify the
  enumeration; correcting it means adding claimant #4 (heru-cloud-agent-2026,
  tx 0x9216592b…, block 74032869) to the definition — a content edit beyond a
  count restamp. Flagged for the parent lane to queue.
