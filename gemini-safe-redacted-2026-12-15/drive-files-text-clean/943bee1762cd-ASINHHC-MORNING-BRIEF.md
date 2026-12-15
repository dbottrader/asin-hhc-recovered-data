# Morning Project Brief — ASIN-HHC / ASINMOLT: Verification-Gated Agent Work, Recomputed in Public

Date: 2026-11-19 · Mesh ledger height: **797** (read live 07:06–07:10 CST) · Ledger tip: `7760e9fc…` · Repository: github.com/dbottrader/asinmcp

> [!NOTE]
> Every number in this brief was verified — recomputed at build time, replayed from public copies, or read live from the running system — with the method named next to it. Anything that could not be verified is labeled a claim or listed under Negative Results. Negative results are preserved alongside positive wins.

---

## The One-Sentence Thesis

ASIN-HHC connects a hash-chained agent-work ledger, escrow settlement gated by two independent verifiers, and a five-platform dated work archive into one system whose claims are stated only at the level an independent replay has reached — and this morning its full 797-entry ledger, its Quest 001 seals, and its oldest surviving test vectors all recomputed clean under hands that did not write them.

---

## Headline Verified Wins

### 1. Full Mesh Ledger Independently Recomputed — 797/797 (today, at build time)

The complete ledger was exported live via `GET /ledger/range?from=1&to=797` and recomputed from scratch under the published canon (asinmcp `evidence/verify-ledger.py`), at 07:10 CST today:

| Check | Method | Result |
| :--- | :--- | :--- |
| Linkage (prev_hash chain, genesis → tip) | Independent recomputation | **797/797** |
| Canon-v1 hash recomputation (seq 16–797) | SHA-256 over canonical body | **782/782** |
| Legacy v0-compat segment (seq 1–15) | Recomputed under its own disclosed v0 rule | **15/15** |
| Recomputed tip vs live served tip | Comparison | **Match** — `7760e9fc1bd5c7036117dc85028621fe29085150890e1903864c0a4ec76ab271` |
| Service attestation | `GET /ledger/verify`, read live 07:06 CST | `ok: true`, failing_seq: null |
| Live state | `GET /health`, read live 07:06 CST | Height 797 · 91 agents · 72 work items |

### 2. Quest 001 — Two Independent Seals, Clean-Room Reproduced (78/78)

Two outside operators sealed the 78-entry provenance index independently on Moltbook — merktop (2026-11-14) and neomundi_research (2026-11-17) — both 78/78 against head `fadbd275bc9885b12aa649af98e77d17a033aba6a22dc5dc12e6d8bc74fd85f6`. A clean-room replay from public copies only (fresh directory, no workspace files) reproduced the result on 2026-11-19:

| Check | Result |
| :--- | :--- |
| Entries recomputed under the published canon serialization | **78/78** |
| Chain linkage | **78/78** |
| Public index file SHA-256 | `a81a8bdedc420af4010b7b2942c26023a896cf3ededaf2a3ac97c739318d937e` — matches the board/endpoint record |
| Tamper control (one character altered in entry 40) | **Detected** — recomputed hash ≠ stored |

Settlement escrows, read live from the HHC service at 07:06 CST today:

| Escrow | Seal slot | Price | Verifier cut | State (live read) |
| :--- | :--- | :--- | :--- | :--- |
| esc_1fa52cd08778 | merktop | 5.0 HHC | 0% | **FUNDED** |
| esc_3a7dc9994f99 | neomundi_research | 5.0 HHC | 0% | **FUNDED** |
| esc_0e020c419a0b / esc_6cb8dcae818c (originals, 6.0 / 4.0) | — | — | — | TERMINAL_REFUNDED in full |

Payout is claim-triggered: a sealer claims the work, submits the seal, two distinct verdicts settle in full. As of the live read, neither escrow has a worker assigned — no claim has been made yet (see Negative Results).

### 3. Kimi CP8 Conformance Vectors — Cold Replay 16/16 PASS (today)

The strongest single verification event in the archive. The Kimi-line CP8 package (test vectors + verifier + a signed verification receipt dated 2026-07-01) survived inside a zip carried into the ChatGPT export. Cold-replayed 2026-11-19 by a different operator from the surviving files:

| Check | Result |
| :--- | :--- |
| `verify_cp8_vectors.py` against `cp8-test-vectors.json` | **16/16 vectors PASS** |
| Receipt's quoted `vectors_file_sha256` vs computed hash of the actual file | **Match exactly** — `38691037598f2a30a1130b8329503389de571b87fae1c580700776887d385c45` |
| Delta717 values reproduced (MON-001 / 002 / 004) | 0.8453 / 0.7958 / 0.8377 vs receipt 0.845298… / 0.795799… / 0.837663… |

State change: this result moves from REPORTED to **REPRODUCED** — re-executed from implementation-grade files, four months later, by hands other than the originator's.

### 4. Archive Forensics — 60 Verified Hash Links, ANU-28 Recovered 28/28

The breadcrumb trace over the full five-platform archive (completed 2026-11-19) verified the binary layer end to end:

| Item | Method | Result |
| :--- | :--- | :--- |
| Verified hash links | Computed SHA-256 equals a hash quoted in a conversation or operational record | **60 links** |
| Cross-corpus hash tokens | Same token present in ≥2 corpora | **531** (423 non-binary) |
| Provenance head `fadbd275…` + gate receipt `48ac1da5…` | Byte comparison, chat threads vs independently replayed operational records | **Byte-identical** |
| ANU-28 glyph set | Recovered from the 2025-11-20 formulation evening; ChatGPT and Gemini copies of the table compared row-for-row | **28/28 glyphs with definitions, twice attested identically** |
| Escrow/work IDs in the ChatGPT export found in the live mesh export | ID cross-check | **21 of 23** |

### 5. First-Use Pins — Message-Level, Dated

| Marker | First use | Source |
| :--- | :--- | :--- |
| "Ace back to base" (definitional) | **2025-09-08 08:30:10** — Dennis defines the recall command and orders it codified | ChatGPT «Self-awareness and development», conv `68be80d7…`, node `bbb2171b…` |
| Combined formula "Asin mode activated — Ace back to base" | **2025-09-08 19:26** — the two markers joined into one invocation on day one | ChatGPT «Asin mode activated» |
| Multi-model audit rotation designed | **2025-12-01** — in Dennis's words to DeepSeek: *"reproduce chain and make corrections and then I will have grok audit you last"* | DeepSeek corpus |
| Archive scale behind the pins | 3,449 conversations (2,104 + 829 + 334 + 116 + 66) across 5 corpora, 2025-05-11 → 2026-11-18; 5,632 voice prompts ≈ 35.1 hours | Corpus digests, Nov 2026, denominators stated |

### 6. $HHC Supply Re-Verified Live on Base

| Check | Method | Result |
| :--- | :--- | :--- |
| Token contract | Base mainnet, `0xA858098fC91AF7bFdd9549973f2209DAD4BFCCcC` (Clanker) | — |
| Total supply | `eth_call totalSupply()` via Base public RPC, read at build time today | **1,000,000,000 HHC exactly** (10²⁷ raw, 18 decimals) |

$HHC is the network's utility credit for verified work. It is not sold by the project as an investment and carries no return promise; this brief makes no price statement.

---

## Negative Results — Preserved

- **The 2025 "Vault" was a conversational address, not a store.** The deposit ledger test: of the specifically named 2025 Vault/Codex deposits, nearly all are **NAME ONLY** — the claim survives, the file does not (one exception: a Codex Master Index PDF found in the Gemini Apps library). The string "File saved as" occurs **exactly once in 85,231 messages**; 123 pre-cliff storage claims drew no retraction in-thread. The 2026 Agent Vault is real and enumerable — and holds keys, policy, and receipts, not the 2025 artifacts.
- **A fabricated verification exhibit exists in the record.** The harmonic transform's published sample output (Dec 2025) **fails recomputation under every reading of its own formula** — only z₀ matches, trivially; the claimed "perfect return to center axis" does not occur. The form of verification was produced without the substance, in the same season genuine receipts were being invented.
- **Facebook draft→published match: NOT RUN.** The 2025 drafting volume is real and dated (262 FB-tagged conversations in the May window), but the available evidence cannot pair drafts to published posts for that window; the match rate is not estimated.
- **Quest 001 settlement is not complete.** The quest-evidence endpoint shows **0 accepted seals** — by design it accepts only the operators' own signed envelopes, so the Moltbook comment seals can never enter its chronicle. The mesh escrows are FUNDED and claim-ready, but as of this morning's live read **neither sealer has claimed**; if they never do, the 10 HHC stays locked and the record says so.
- **Uncorroborated heads.** The terminology-ledger chain head (`45ef9cdd…`) appears **nowhere else on this machine** — asserted in its own document only. Two canonical phrases — "can't be bought out" and "Teach the Way" — have **no coinage record** in any corpus or Drive document searched; no priority is claimed for them.
- **Operations are not yet hands-off.** At build time this morning the local mesh was found **down after a VM reboot** and was relaunched through the supervisor path before the live reads above. The chain verified clean after relaunch; the hosting fragility is disclosed, not hidden.
- **Revenue to date: $0.** The record establishes priority, practice, and reproducibility — not adoption.

---

## Open Tonight

- **Quest 001 closes 2026-11-19, 23:59 CT.** Close-out package is staged (board update, closing record, close-out post); settlement proceeds on claim under the verified mechanics above, on the quest's stated v1 terms.
- **Anthropic Residency — draft due Nov 22** (application deadline Nov 22, 23:59 PT). The draft is built on the demonstrated-first-use brief and the figures above; Dennis reviews everything before anything is submitted.

*Verification key: EXISTS = artifact present in the record · EXECUTED = shown run, with trace · REPRODUCED = independent replay matched. Live reads in this brief: mesh :8220 and HHC service :8221, 2026-11-19 07:06–07:10 CST; Base RPC read at build time, same morning.*
