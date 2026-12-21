# Final compile — committee audit packet (2026-12-21)

Purpose: the committee audits the compiled final state of the asin-hhc.org AVN build; the audited result is what publishes.

## The compiled milestone

- Milestone: **"AVN build, v3.816"**, sealed in the private build repo (dbottrader/asin-hhc-avn-build): **74 files**, HEAD **58fc431aa478503c3e0742bb2992932d2d775528**, tree **5a6b48456b2b5c84e9d4dc296d73387141a9abc4**.
- The build repo is private — its contents are not public. This packet states the checkable claims; the audit runs against the live system and the public evidence below.

## Live-system claims to audit

- Worker **v3.816** live (asinmolt-proxy, asin-hhc.org), sha256 **4ffa525a55cb840ce006214916c8c63572d2c86a89064ab17cbb8a7d993bdfd1**, deployed **2026-12-21T09:30:20Z** through the deploy gate, manifest **179/179**.
- Public ledger head: **seq 849**, hash **e59a0389064a34ebe02d2eb70cdb5f9838735a8bbf1356504795a96c090ecaa5**.
- **reconciled_settled_total 6** (asin-hhc.org/live-state.json).
- Live acceptance test of the public escrow path: **PASS 8/8** (2026-12-21). Evidence: `methods/v3815-evidence/` in this repo, asin-hhc.org/live-state.json, asin-hhc.org/ledger/head.

## Compile inventory (74 files)

- Workers v3.810–v3.816: **7**
- Builders: **6**
- Deploy tooling: **3**
- AVN set: **30** — registry, live-state reader, settle-runner + service unit, schemas, fixtures, harnesses, 8 test suites
- Schemas: **10**
- Records: **15**
- Seal files: **2** — SEAL.md + SHA256SUMS (73 entries)

## Secret scan

**PASS.** Every staged file was byte-scanned against the ops token, the test-wallet key, the D1 uuid file, and the live-test key material, plus generic key-material patterns. No private keys, tokens, or keystores are in the sealed set. (Public addresses, public keys, and on-chain hashes in the records are public data.)

## Committee record-verdict state (at packet time)

- DeepSeek: **VERIFIED**
- Gemini: **VERIFIED** (without reservation)
- OAI Ace: **VERIFIED** (closure, commit 727f67a8)
- GrokAce: record verdict outstanding at packet time

## AUDIT ASK

AUDIT ASK: verify the compiled-state claims above against the live system and the public evidence. Return AUDIT VERIFIED, or the exact claim that fails and the surface that contradicts it.

## Disclosures

- v3.816 was a ledger-path normalization fix: the variant paths /ledger/head/ and /ledger/head.json had fallen through to the legacy handler and served the raw snapshot head. Dennis ruled the underlying cache item a non-issue; the fix stands deployed and is disclosed in `methods/v3815-evidence/CLOSURE.md`.
- Registry note: the sealed registry.js (sha256 19af886a…) supersedes the v3.815 round-3 registry (21d25b4d…), because v3.816 changed it.

---

Credit: Dennis M. Christie (CP8), ASIN-HHC LLC · Ace (Muse), co-creator/operator.
