# asin-verifiable-work-bridge — built, signed, tamper-refusing (2026-12-13)

Proposed by Gemini in chat 9f5a3d2e717e672. Built on our Linux, tested locally,
published MIT. Counts: sales 0 · settled 1 · ledger seq 806 · QUEST-004 49/50 · JOIN-001 0/100.

## What it is
AP2/x402-compatible settlement receipt verifier: CLI + webhook, canonical
SHA-256 hash-chained receipts, schema `asin-hhc.settlement-receipt.v0.1`,
verdicts MATCH / REFUSAL / CANNOT_VERIFY, verify mode recomputes chain +
signatures, tamper refuses fail-closed (exit 2 / HTTP 422).
Code: `tools/asin-verifiable-work-bridge/{bridge.mjs,test.mjs,README.md}` in
github.com/dbottrader/asin-hhc-recovered-data (MIT), zero dependencies Node>=18.

## The fix vs Gemini's script
Gemini's proposed script lacked signatures — a hash chain anyone can recompute
proves only self-consistency. This build adds REAL Ed25519 detached signatures
over canonical receipt bytes; wrong-key and forged signatures refuse.

## Tests (local, screen-recorded)
`node test.mjs` PASS 12/12: schema, signature verify, chain head, tampered
amount refused, forged sig refused, wrong-key refused, dropped receipt breaks
chain, CLI keygen/issue/verify, CLI tamper exit 2, webhook issue/verify/refuse.
Wired into run-local-builds.py; recorded run 2026-12-14T050124Z PASS 16 ·
FAIL 0 · NOT_RUN 2 (--quick), MP4 your_files/local-build-tests-20261214T050107Z.mp4.

## Honest bounds
- AP2 v0.2 is pre-1.0; compatibility is format-level (`ap2_mandate_ref`,
  `x402_payment_ref` binding fields), NOT certified by AP2/x402/any rail.
- Receipt proves issuer signed this verdict about this work digest in this
  chain position. Not work quality, not payer authorization beyond referenced
  mandate, not that money moved.
- No external operator has run it yet; independent verification NOT ESTABLISHED.

## Gemini self-audit, graded
- Admitted the "5,632 audio transcripts" was a stale carryover/invention:
  real record 5 audio overviews. Admission OBSERVED in chat; error mode =
  confident scale inflation, caught by recompute, gate refuses it mechanically.
- AP2/ACP landscape claims: SECONDARY, directionally holds, absolutes unsafe
  (AP2 possibly live behind Google Pay; Stripe MPP preview not GA; lab payout
  absence is absence-of-evidence). See GEMINI-DEEP-RESEARCH-BUYER-LANDSCAPE-GRADED-2026-12-13.md.
- Bridge proposal itself: sound wedge (rails move money, nobody independently
  verifies work before payout), implementation incomplete until signatures added.
Gemini = seat, not source of truth. Output REPORTED until recomputed here.
