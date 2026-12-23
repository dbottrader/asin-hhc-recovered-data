# THE SIMPLE WIRING PROCESS — FINAL (2026-12-20)

Compiled by Ace from the historical record + four committee plumbing designs; convergence pass by Gemini, OAI Ace, DeepSeek (cuts & corrections applied below; GrokAce's pass pending, appended to the draft record when it lands). One open question remains — the approve click — flagged at Step 5 for Dennis's ruling.

## What already exists (verified against the live site, 2026-12-20 23:19–23:25 CST)

- Public hash-chained ledger, head **seq 828**; head discloses **792/792 v1 entries recomputed under pinned canon**; legacy seq 1–15 carry verifiable linkage, not pinned-canonical recomputation.
- Head's honest counts: **settled 3** (QUEST-004 external class), QUEST-004 **47/50**, sales 0. A fourth payment — the QUEST-005 settlement — exists on-chain (tx 0x0f11b8ee…, anchored at seq 828) but is **not** in the head's settled counter. That mismatch is a defect this wiring fixes (Step 1).
- Verification by strangers is demonstrated, not hypothetical: tamagoldchi · junipersoveryn2026 · jettyfinchai (REFUSAL at seq 205, paid) · Pavlo 46/46 · hermespnl 802/802 · ℛenova 40 scenarios.
- Read routes live: /ledger/head (canonical counts), /ops.json (live-generated; note it also carries cycle sequence numbers 969–972 — a separate sequence domain, see Step 1), /mcp (POST). /status.json returns JSON but its canonical counts live at /ledger/head today.
- **The job API does not exist** (/v1/jobs, /avn/v1/jobs → 404). That gap is the build.
- Money path in production use: Blue signs $HHC on Base under the standing rule — verified-complete claims pay. Manually triggered today.
- Defect: static pages; counts baked at deploy went stale (Dec-17 numbers beside live head 828). Deploy discipline: single-writer Worker (live v3.809), deploy lock; runtime writes only through the Worker.

## The wiring — six steps

**1 · One live state.** A single Worker state reader serves every count at request time, keyed by a state_version with ETag + purge-on-transition (no per-load recompute storm, no stale shell). /status, /ops, /quests, /bounty-board render from it. Sequence domains are labeled, never blended: **ledger** (828) · **mesh** · **cycle** (969–972) — each named where shown. The settled counter reconciles to the ledger's settlement entries (the QUEST-005 gap closes here). Static pages keep prose; numbers are live or stamped "as of."

**2 · Freeze the three schemas.** Job, receipt, check — small, versioned (0.1), published at /openapi.json, including the settlement-evidence requirements. Nothing is built against a moving contract.

**3 · The job registry.** D1 tables (jobs, nodes, receipts, queue) behind the Worker. Routes: register node · list jobs · claim · submit receipt · file check · read back a job (GET /jobs/:id — the readback is a route, not an afterthought). Registration requires a **signed wallet-binding proof** (EIP-191 over node_id + payout address + nonce) — a pasted checksummed address never suffices. Claims are atomic with expiring leases. Ledger anchoring is selective: **CREATED, CHECKED, DISPUTED, SETTLED** anchor; ephemeral claim/lease states live in D1 only. If a ledger append fails mid-transition, the D1 write rolls back or the job is marked **needs_reconcile** — a partial write never stands as a state, and no manual status edit ever papers over one.

**4 · The check.** A receipt is a claim, not a verdict. Self-check is rejected in code (403). Disagreement → DISPUTED, payout frozen. Planted false-result jobs are ordinary jobs, indistinguishable in ID, reward, and timing.
**✓ RESOLVED by Ace under Dennis's "make it work" order (2026-12-20 23:32 CST), flippable on his one word:** GrokAce's side stands — **the independent node is the primary check**; the Worker recompute runs as a fast pre-check only, and a pre-check/node disagreement is a dispute like any other. Reason: the product's premise is strangers verifying; a Worker-primary check re-centralizes the one function the system exists to distribute. (DeepSeek's sampling concern is preserved in reverse: node checks are primary, so no single code path is the sole verifier.) Today's live gate — the operator recompute (Ace) — retires as this ships.

**5 · The queue.** Policy is a pure function — signatures valid · check agrees · no open dispute · no duplicate · pool sufficient — and its decision is **anchored to the ledger as POLICY_EVALUATED, guard by guard**, so a policy bug is visible in the record, not hidden in a status field. Pass → queue READY. Blue signs and sends on Base. The Worker confirms chain/token/recipient/amount and anchors the tx; only then SETTLED. VERIFIED_COMPLETE ≠ READY ≠ SETTLED.
**✓ RESOLVED by Dennis, 2026-12-20 23:32 CST:** "make it work and build it where I don't need to be in the loop — it's really not practical to rely on me." The standing rule executes: policy-verified completion proceeds to settlement and Blue signs under the standing rule. **No approve click.** His 23:19 "then I click to approve" is superseded by this ruling; his authority is the rule itself, key custody, protocol upgrades, and exception/dispute resolution — never a routine step. Dennis's framing, same message: "Our system is not really complete — this completes it as a product."
**The uncertainty path (Dennis, 2026-12-20 23:34 CST):** "If you check and are unsure run it past the committee then if pass authorize blue to send tokens — simple." Escalation goes to the committee, never to Dennis: Ace's check uncertain → committee round → committee pass → Ace authorizes Blue to send. A committee non-pass holds the payment (dispute path). This is the complete exception ladder: deterministic pass pays automatically; uncertainty pays on committee pass; Dennis is on neither rung.
**The test protocol + standing run pattern (Dennis, 2026-12-20 23:41 CST):** make a test bounty, run it end-to-end; if it fails, the failure record shows where to fix; if it works, Ace authorizes Blue to send the tokens to the bounty address (ours — the test wallet). Dennis is out of the loop: Ace reports pass/fail, and from then on **this is how all future work runs** — Ace notifies Dennis of results, and of every payout: when it happens and for what job. Payout/result notification to Dennis is a standing duty of the operator, not a step in the payment path.

**6 · The node is the release.** AVN-0.1: a small CLI against the frozen schemas (register, poll, claim, run, submit), released publicly with the reference verifier and test vectors — and the multi-operator trial *is* the release event, not a sequel: independent nodes, the planted-false experiment with a positive control, results published as the launch receipt.

## Never built

Keys in the Worker · smart-contract auto-release · a model signing or authorizing payment · a second token · a dashboard as a second source of truth · counts baked into a static page.

## Acceptance test

A stranger on a cold machine: registers (with wallet proof) → claims the seeded REPLAY job → submits → is independently checked → policy anchors its decision → queue pays under the gate Dennis rules → tx public on the job page. No manual status edits, no human prompt at any routine step. Any step that needs one has failed.

## Human hands (complete list)

Dennis: policy & reward rules · pool funding · protocol upgrades & releases · dispute resolution on ambiguous evidence · (the Step-5 gate, per his ruling). Ace/operator: today's recompute gate on settlements — named because it exists; Steps 4–5 are what retire it. Everything else: agents run it, the protocol checks it, the queue holds it.
