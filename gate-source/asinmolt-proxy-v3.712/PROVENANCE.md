# PROVENANCE — asinmolt-proxy x402 premium gate extract (worker v3.712)

Published 2026-12-18 for outsider conformance checking (Ryan Gillespie,
Optitransfer / x402-conformance), under the project's standing orders:
proprietary code is open (2026-12-17); the only scrub is personal
information.

## Full source file

| | |
|---|---|
| File | `asinmolt-worker.v3.712.js` — the asinmolt-proxy Cloudflare worker serving asin-hhc.org |
| Bytes | 35,360,568 |
| SHA-256 | `d2bcadef9c8f1421077d0e0ad89907dc7860b9486e271422f3f27566ed5b7cf0` |
| Header (in file) | "asinmolt-proxy v3.712 (2026-12-18) … Base v3.711. Bindings: CHECKPOINT_KV + MPP + CHECKPOINT_D1." |

**Live-version verification (2026-12-18):**
- `https://asin-hhc.org/status.json` reports `"worker_version": "3.712"` (fetched and parsed during this extraction).
- Deploy log (`~/workspace/cloudflare/deploy-log.md`): `2026-12-18T05:36:36Z | DEPLOY | 3.712 | 3.711 | manifest PASS 31/31`.
- On-disk newest source == live version. No drift.

## The extract

| | |
|---|---|
| File | `asinmolt-proxy-x402-gate-v3.712.js` |
| Bytes | 32,659 |
| SHA-256 | `1a9e649990a6f6c35f032e38c06fb380c57e43e0af2ffd0752d36f11ccd1ab8a` |
| Source ranges | Original lines **2237–2697** (Part 1, the complete x402 block) + original lines **18323–18359** (Part 2 appendix, route dispatch) |
| Checks | Part 1 verified byte-identical to the original block after extraction (`cmp` clean); whole extract passes `node --check` |

**What the extract covers** — the complete payment-gate unit:
- `/verify/premium` — `x402HandlePremium`: x402 v2 (and legacy v1) challenge, acceptance bind-check, PayAI facilitator `/verify` + `/settle`, and `x402PremiumBundle` (server-side recompute attestation over the public ledger: canon v1 SHA-256 per entry + prev_hash linkage, head + checkpoint state, digest-bound receipt).
- `/fetch/premium` and `/token-check/premium` — `x402HandlePaid` over `sfSafeFetch` (SSRF-guarded fetch → clean Markdown + visible/hidden prompt-injection screens + receipt hash) and `sfTokenCheck` (Base token code/proxy/owner/selector flags + receipt hash).
- The x402 discovery document — `x402Discovery()` (served at `/.well-known/x402`), plus the `/api` 402 discovery response built from `x402PaidSpec` (appendix).
- All supporting code the handlers call inside the file: requirements builders (v2 + v1), 402 challenge builders, the bazaar extension schema, canon-string + SHA-256 helpers, URL policy, HTML cleaning, screening rules, Base RPC helpers.

**Replacement applied:** exactly one rule — Dennis's personal Gmail
address → `dennis@asin-hhc.org`. Occurrences inside the extracted ranges:
**0** (the scrub changed no byte of the gate unit; in the full file the
address occurs 32 times on 24 lines, all in embedded non-gate page/corpus
content, per the pre-publication scan in
`~/workspace/record/RYAN-GATE-ANSWER-PACKAGE-2026-12-18.md` §2). No other
edit was made. The pre-publication scan found **no live credential values
anywhere in the full source** — the worker's real secrets are
Cloudflare-managed bindings, referenced by name only.

**What the extract omits:** everything else in the 35 MB worker — all
other routes, pages, tools, and embedded content (the ledger, checkpoint,
comms, quests, WIMSE, and corpus surfaces). Two in-file dependencies are
referenced by the gate but not reproduced, because they are data/service
helpers, not gate logic:
- `LEDGER_SNAPSHOT` (const, original line 17187) — the embedded public-ledger snapshot the premium verify recomputes over. The same ledger is public at https://asin-hhc.org/ledger.
- `cpStoreGet` (async function, original line 1689) — checkpoint-store read (D1-first, KV fallback) used for the bundle's checkpoint field.

The full worker source is available on request to the project; this
extract is the complete payment-gate unit.

## Cold-verify commands (all PASS, run 2026-12-18)

```text
curl -s https://asin-hhc.org/verify.py | python3 -                  → RESULT: PASS
curl -s https://asin-hhc.org/case-810/verify-810.py | python3 -     → RESULT: PASS
curl -s https://asin-hhc.org/register.py | python3 - --self-test    → SELF-TEST PASS
```

The first recomputes the public ledger and the ASNB/3 test vectors from
public bytes alone; the second reproduces the ledger segment containing
the permanent seq-810 REJECT and the seq-811 ACCEPT; the third reproduces
the comms hub's published BIP-340 registration test vector.

## Publication

Repo: `dbottrader/asin-hhc-recovered-data`, branch `main`, folder
`gate-source/asinmolt-proxy-v3.712/` — commit recorded in the project
record (`~/workspace/record/RYAN-REPLY-FINAL-FOR-DENNIS.md` and the
seat-forward completion note) once the push read-back verified.
