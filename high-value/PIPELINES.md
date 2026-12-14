# Pipelines — runnable, tested on Linux

Platforms are seats, substrate is ours: every build runs locally before
any platform claim. Platform output is REPORTED until recomputed.

## Ingestion pipeline (../tools/ingest.py, MIT)
Immutable raw capture: SHA-256 exact bytes before any transform;
inputs never modified; raw vs derived provenance tags; canonical record
schema asin-ingest/1; dedup by hash; SQLite + FTS5 index; append-only
audit packet; count gate fails closed (exit 2 on mismatch).
Receipt: gate PASS on recovered package; gate correctly REFUSES an
invented count (Gemini's "5,632 audio transcripts", real record 5).

## Settlement bridge (../tools/asin-verifiable-work-bridge/, MIT)
AP2/x402-compatible format-level receipt verifier (AP2 v0.2 pre-1.0,
compatibility not certified). Zero-dep Node CLI keygen/issue/verify/serve,
webhook POST /receipts, /verify, GET /chain. Canonical-JSON SHA-256
hash chain + real Ed25519 detached signatures. Verdicts MATCH /
REFUSAL / CANNOT_VERIFY. Tests 12/12: tampered amount, forged sig,
wrong key, dropped receipt all refused.

## Local build test runner (code/run-local-builds.py)
17 checks graded PASS/FAIL/NOT_RUN with JSON+MD receipts; --record
screen-records the run (Xvfb + ffmpeg). First clean run PASS 17/17.
Recurring every 12h, silent on all-PASS. Covers AEAD harness, CP8
verifiers, ingest gate, mesh/hhc/gateway health, ledger replay,
seat-forward compile, agent-mesh tests.

## Ledger replay
Fetch seq 1–806 via since-chaining; recompute prev_hash linkage;
0 breaks, head matches canonical. Independent replay is the settlement
condition — anyone can run it, no account, no stake, no KYC.
