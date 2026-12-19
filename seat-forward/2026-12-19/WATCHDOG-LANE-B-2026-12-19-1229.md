# Watchdog Lane B — Publish/Discoverability Stale-Count Audit

- Run: no-sleep-watchdog, Lane B seat, 2026-12-19 12:29 CST dispatch
- Fetched: 2026-12-19 18:30 UTC (12:30 CST), all pages crawled <1 min before reading
- Mode: READ-ONLY. No deploy, no worker edits, no sends/spend/passwords/deletions. Fix note only.
- Scope note: Lane A item40 and Lane D deepening were running in parallel — not duplicated. No deploy attempted (separate deploy train may be live).

## Live counts used (re-verified this run, not trusted from dispatch)

Source 1: https://asin-hhc.org/status.json — generated_at 2026-12-19T18:30:36.938Z, worker_version 3.781
Source 2: https://asin-hhc.org/ledger/head — generated_at 2026-12-19T18:30:37.198Z, worker_version 3.781

| Field | Live value |
|---|---|
| sales | 0 |
| revenue_usd | 0 |
| settled | 2 (external_quest_004 2, house 0) |
| ledger_seq / head_seq | 824 |
| head_hash | ed6a462254dc214fdad793e3b92ea292127e2930b18f3d9bf5826c4928037267 |
| QUEST-004 slots | 48/50 |
| JOIN-001 claimed | 0/100 |
| worker_version | 3.781 |

Dispatch expectation (sales 0, settled 2, seq 824, 48/50, 0/100, worker 3.781) MATCHED live exactly.

Stale test: a count is STALE only when presented as the current head/count while contradicting live. Correct historical uses are NOT stale and are listed separately: seq 807 = claimant #2 settlement-ledger entry; seq 802 = QUEST-004 escrow / historical seq-802 head (802/802 links); seq 801/805/806 = pool mint / JOIN-001 mint/escrow entries.

## Per-surface table

| Surface | HTTP | Counts vs live | Verdict |
|---|---|---|---|
| https://asin-hhc.org/ | 200 (content retrieved) | settled 2, seq 824, 48/50 all match; seq 807 only as settlement entry (correct) | PASS, with 1 ambiguity (JOIN phrasing, below) |
| https://asin-hhc.org/offers | 200 | sales 0, settled 2, seq 824, 48/50; JOIN stated as "100 credits open" (correct) | PASS — zero stale |
| https://asin-hhc.org/enterprise | 200 | head seq 824, 48/50, JOIN 0/100; seq 807 only as settlement entry (correct) | PASS — zero stale; corporate-first framing CONFIRMED (below) |
| https://asin-hhc.org/claimant-2 | 200 | seq presented as 807 in 3 places vs live 824 | STALE ×3 (below) |
| https://asin-hhc.org/quests.json | 200 | honest_counts match live exactly (sales 0, settled 2, seq 824, 48/50, 0/100); worker 3.781; head hash matches; no "807" anywhere on page | PASS — zero stale |
| https://asin-hhc.org/llms.txt | 200 | seq 807 presented as counts/head in primary text; packet version and MCP count also stale; 314 total "seq 807" matches incl. tool catalogue | STALE (below); header discloses live endpoints govern |
| https://asin-hhc.org/.well-known/agent-card.json | 200 | ledger range/head presented as 807 / seq 1-807 in 4 places vs live 824 | STALE ×4 (below) |

No instance found on any checked surface of: settled 1, 49/50, or nonzero sales.

## Stale instances (exact URL + quoted snippet)

### https://asin-hhc.org/claimant-2
1. Header counts line: "Counts sales 0 settled 2 seq 807 QUEST-004 48/50 JOIN-001 0/100."
2. "Honest counts: **sales 0 · settled 2 · ledger seq 807 · QUEST-004 48/50 slots left · JOIN-001 0/100**"
3. "Current head is seq 807 — do not conflate ranges: eligibility is 1–800, full ledger is 1–807."
   (Same page correctly labels the historical use: "802/802 links at the historical seq-802 head" — not stale.)

### https://asin-hhc.org/.well-known/agent-card.json
1. Description: "Agent Passport is computed live from a public hash-chained ledger (seq 1-807) anyone can replay"
2. Skill ledger-replay-verification: "Fetch the public mesh-ledger snapshot (seq 1-807) at https://asin-hhc.org/ledger" and "(807-head ledger; historical replay 802/802 links)" — the 802/802 part is correctly historical; the 807-head part is stale.
3. Skill quest-004-replay-claims: "(48/50 left, sales 0, settled 2, ledger seq 807)"
4. Skill truth-verification-api: "checks a claimed settlement against the STALE truth record snapshot only (board 2026-12-01, 78 entries; NOT the live ledger seq 807)" — explicitly calls 807 the live ledger; live is 824.
   Mitigation on the card itself: its description directs readers to status.json as canonical ("derive counts from it, not from card or page snapshots") — disclosed lag, still stale bytes in a signed card (card version 1.3.11).

### https://asin-hhc.org/llms.txt
Header mitigation (lines 0–14): live endpoints are listed first and "where they disagree with the live endpoints above, the live endpoints govern" — disclosed. Stale bytes remain:
1. "# ASIN-HHC machine-first current packet (v3.686)" — packet labeled current at v3.686 vs live worker 3.781.
2. Dated system entry (2026-12-17, worker v3.644): "ledger recompute (seq 807) and QUEST-004 checker wired together"
3. Archive-index line: "Counts sales 0 settled 2 seq 807 QUEST-004 48/50 JOIN-001 0/100"
4. Corporate blockquote: "Honest counts: sales 0, settled 2, ledger seq 807."
5. "Mesh ledger: seq 807, head hash e5ba78feacd357232f92b800efbb0c689e24f7811a027db1fb3f0fb0b3775384 (embedded public snapshot seq 1-807)" — inside a block dated "Facts as of 2026-12-17, worker v3.633" (dated/disclosed, still the only head hash llms.txt carries).
6. Health door entry: "Counts sales 0 settled 2 seq 807 48/50 0/100."
7. Comms door entry: "Counts sales 0 revenue $0 settled 2 seq 807."
8. Challenge door entry: "Counts sales 0 settled 2 seq 807."
9. Kernel/Passport door entry: "Counts sales 0 settled 2 seq 807 48/50 0/100."
10. MCP door entry: "(10 free read-only tools" — live MCP tool_count is 12 (status.json; llms.txt itself states 12 tools in its Machine-doors section).
11. Mass class: browser find reports 314 total matches for "seq 807" in llms.txt. The overwhelming majority are tool-catalogue checker descriptions embedding the check-time tuple, e.g. "honest counts exact sales 0 settled 2 seq 807 48/50 0/100" and "counts exact sales 0 settled 2 seq 807 48/50 0/100" (representative lines 303, 311, 322, 328, 335, 341, 346…). Counted as one class here rather than 300+ rows; the primary-text instances are items 2–9 above.

### https://asin-hhc.org/ (ambiguity, not hard stale)
- "JOIN-001 activations claimed **100 credits** · last reported Dec 17, 2026" and repeated "JOIN-001 100 credits" phrasing. Live JOIN-001 claimed is 0/100; 100 is the pool size. /offers states the same pool correctly as "100 credits open". The homepage wording can be misread as claimed=100 — recommend rewording to "0/100 claimed, 100 credits open" in a future deploy train. All other homepage counts match live.

## Corporate-first framing — /enterprise
CONFIRMED corporate-first:
- Title/H1: "Verification & settlement for builder/agent payouts"
- Section "What corporations actually buy": "Risk reduction. Fewer false claims reaching a payout. An audit trail your legal and compliance teams can re-walk without trusting us."
- Buyer-language ladder present: Verification Pilot US$125,000 not-to-exceed / 90 days; Receipt/Audit Report US$29,000 / 30 days; Verification API/MCP US$2,500 per month; plus $499 / $29 / $2,500 fixed offers table.
- Bounds correct: "Settlement is manual review after independent replay — never an automated smart-contract release." and "Paid settlement over the x402 / MPP rails is NOT ESTABLISHED".

## Fix note (for the next deploy train — NOT deployed by this run)
1. /claimant-2: replace the 3 current-head seq 807 statements with seq 824 / full ledger 1–824 (keep the settlement-entry seq 807 and historical seq-802 references untouched).
2. /.well-known/agent-card.json: update seq 1-807 → seq 1-824, "807-head" → 824-head, "ledger seq 807" → 824, "live ledger seq 807" → 824; re-sign (JWS) after edit.
3. /llms.txt: update primary-text counts to seq 824 (items 3,4,6,7,8,9), packet label to the then-live worker version, MCP "10 free read-only tools" → 12; the dated 2026-12-17 blocks and the tool-catalogue check-time tuples are historical records — annotate or regenerate rather than silently rewriting, per the no-overwrite rule.
4. Homepage: reword JOIN-001 "activations claimed 100 credits" → "0/100 claimed (100 credits open)".
