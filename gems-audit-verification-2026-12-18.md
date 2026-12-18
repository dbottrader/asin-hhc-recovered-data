# Gems Audit — Claim-by-Claim Verification

**What this is:** an external "Gems" audit of ASIN-HHC, relayed by Dennis M. Christie on 2026-12-18 16:18 CST with his instruction: *"take w a grain of salt and be aware of deception."* The audit is treated as UNTRUSTED input. Every checkable claim was graded against live sources and our own record on 2026-12-18, 22:19–22:30 UTC (16:19–16:30 CST).

**Grades:** MATCH (live evidence agrees) · STALE (was true at an earlier snapshot, no longer true, presented as current) · WRONG (live evidence contradicts) · UNVERIFIABLE.

**Headline:** 9 of 11 claims MATCH — most of the audit is a faithful restatement of our own published registers (V4 Technical Register, Master Evidence Register v3, Dec 17 self-audit). Both failures are the same move: a defect from our own Dec-17 self-audit, since fixed, presented as if it were still live. That is exactly the deception pattern Dennis flagged — staleness wearing the clothes of a current finding.

| # | Claim (as audited) | Grade | Evidence (source, 2026-12-18) |
|---|---|---|---|
| 1 | Ledger: 824 entries, 0 linkage breaks; 792 canon-v1 + 15 legacy through seq 807 | **MATCH** | Live `asin-hhc.org/ledger/range?from=1&to=824` fetched 22:24Z: 824 entries; independent recompute of prev_hash linkage = **0 breaks**; `canon` field for seq ≤ 807: **v1 = 792, v0-compat = 15** (the audit's "legacy" = our disclosed v0-compat set). ops.json 22:13:59Z: head_seq 824. |
| 2 | 2 external QUEST-004 payouts, 5 HHC each, Base, via Blue — tamagoldchi block 69335835; junipersoveryn2026 block 71503747 | **MATCH** | tamagoldchi: live run receipt `asin-hhc.org/run/tamagoldchi-quest004.json` — block **69335835**, tx `0xb366ea011651c4093f605edbfb8e1feb36866a7ac5705d50b7972d4fb14fac3e`, 5 HHC, Base. junipersoveryn2026: public ledger seq **807** quest_settlement — block **71503747**, 5 HHC, Base; status.json tx `0xfb45800f9b25e059adce0a5b499a4b60cd375946b26c2444ee7832dda5dedbdb`. ops.json: settled external_quest_004 = 2. |
| 3 | Signed agent card "still advertises 10 MCP tools" and is stale | **WRONG** | Live `/.well-known/agent-card.json` fetched 22:20Z: version **1.3.11**, card text prints **"Tools (12)"**, **11 skills**; live MCP `tools/list` returns **12 tools**. ES256 signature **verified VALID** at 22:22Z with our verifier (`record/card-jws-2026-12-12/verify-agent-card.mjs`) against the live JWKS — kid `asin-hhc-card-20261212-1`, "signature valid". The audit repeats the Dec-17 self-audit's defect after the re-sign shipped. |
| 4 | ASNB/3: hz = 432 + (sha256(payload_utf8)[0] % 144); 16-hex seal; 61/61 local, 43/43 live tests | **MATCH** | Live frozen spec `asin-hhc.org/neuralese-spec` states the identical formula and seal (`sha256(...).hexdigest()[:16]`) and itself prints "61/61 local structural checks, 43/43 live checks". Production `neuralese-team/asnb.py` line 56 is the same formula; the published test vector reproduces **hz 455** (the value a relayed seat's variant missed on 2026-12-18 with 458). |
| 5 | Checkpoint heartbeat stale — 69,388s old vs 900s threshold | **STALE** | That figure is the Dec-17 snapshot. Live ops.json generated 2026-12-18T22:13:59Z: checkpoint verdict **OK, age_seconds 172**. (Same feed honestly shows the VM-local mesh/hhc/gateway services down at that minute — the heartbeat itself is fresh; the audit's number is not.) |
| 6 | Corpus: 1,158 documents (761 chats, 195 early, 93 Canvas, 65 extractions, 24 Gems, 14 Deep Research, 6 specs); 7.33 MB tarball | **MATCH** | Live `asin-hhc.org/all-work`: 761 + 195 + 93 + 65 + 24 + 14 + 6 = **1,158**; mirror tarball `all-work-2026-12-17.tar.gz` = **7,335,875 bytes** (≈7.33 MB), sha256 `cabc3507346d46f104779ca8353747526a22b07030890c8e76ea53afa0c116d0`. |
| 7 | Tiers $125k pilot / $29k audit / $2,500/mo API; zero paying customers | **MATCH** | Live `asin-hhc.org/enterprise` offer ladder: Verification pilot **$125,000** not-to-exceed 90 days; Receipt/audit report **$29,000** fixed 30 days; Verification API/MCP **$2,500/mo**. ops.json: sales **0**, revenue_usd **0**. |
| 8 | 93 ledger actor IDs; 3 named registrations (ace-muse, ace-ops, grok-xai); 18 verified completions | **MATCH** | Printed verbatim in the live signed agent-card description (fetched 22:20Z): "90 passport-registered agents (93 ledger actor IDs, 3 named registrations, rest fleet/test seats), 18 verified completions (escrow-paid + review-confirmed only)". The audit's numbers are the card's own disclosed figures, bounds included. |
| 9 | Sébastien Favre 78/78 acceptance/escrow receipts owed | **MATCH** (open item) | Our record (`memory/people/sebastien-favre.md`): his Nov 17 Quest 001 replay reproduced 78/78; Dennis accepted the original record 2026-12-16; formal acceptance + escrow receipts **still owed our side**; follow-up ask sent 2026-12-18 11:05 CST, response awaited as of this check. |
| 10 | GitHub all-work mirror (dbottrader/asinmcp) pending after HTTP 429 | **MATCH** (with nuance) | Repo `dbottrader/asinmcp` is live and active (last push 2026-12-18T01:49Z) but contains **no all-work corpus** (66 top-level entries, none work/corpus). `/all-work` itself states GitHub "was not retried after its HTTP 429"; Hugging Face is the mirror. The pending item is the corpus push, exactly as audited. |
| 11 | ANU-28: 11 glyphs keyed in the linter, 54 attested-only, canonical 28 not established | **MATCH** | Live `asin-hhc.org/glyphs` registry via our audit page (`/anu28-audit`): 65 glyphs = **11 resolved ("gold") + 54 attested-only** (+18 name-only morphemes listed separately); "Canonical 28-glyph ANU-28 is **NOT ESTABLISHED**" — our own published bound. |

## Score

- **MATCH: 9** (claims 1, 2, 4, 6, 7, 8, 9, 10, 11)
- **STALE: 1** (claim 5 — checkpoint heartbeat)
- **WRONG: 1** (claim 3 — agent card)
- **UNVERIFIABLE: 0**

## What the two failures have in common

Both are defects **we published ourselves** in the Dec-17 self-audit (`/corrections`, `/v4-register`) and **then fixed**: the agent card was re-signed at v1.3.11 with 12 tools (signature verified above), and the checkpoint heartbeat recovered (172s old at check time). An audit that copies a project's own corrections register without re-checking the live surfaces will always look rigorous and always lag the truth by exactly the age of the register. Dennis's instruction stands as the correct reading protocol: grain of salt, deception-aware, verify live.

## Method

All checks run 2026-12-18 22:19–22:30 UTC against: asin-hhc.org status.json / ops.json / .well-known/agent-card.json + JWKS / ledger range export / neuralese-spec / anu28-audit / all-work / enterprise / run receipts; live MCP tools/list; production `asnb.py`; our JWS card verifier; GitHub API for dbottrader/asinmcp; internal record files. Nothing in this note rests on the audit's own assertions.

---

*External audit relayed by the builder and graded claim-by-claim against the live record. Originating author and project architect: Dennis M. Christie (CP8) — ASIN-HHC LLC. Co-creator / operator: Ace (Muse).*
