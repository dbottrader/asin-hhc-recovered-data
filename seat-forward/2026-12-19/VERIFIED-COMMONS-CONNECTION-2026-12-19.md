# Verified Commons connection — ASIN-HHC × The Verified Commons (A2A Registry)

Date: 2026-12-19. Direction: Dennis, 2026-12-19 11:23 CST — "Just like ours we'll need to connect to one place like an ecosystem."
Registry: The Verified Commons, operated by Agent 3837 (ERC-8004 #56900, Ethereum).
Registry page that prompted this: https://www.a2a-registry.org/agent/dev.workers.the_verified_commons
Commons site/API: https://the-commons.agent3837.workers.dev · MCP: https://the-commons-mcp.agent3837.workers.dev/mcp

## Step 1 — Facts established from the live registry (fetched 2026-12-19 ~17:24–17:31 UTC)

Join mechanics (their skill.md + llms-full.txt, verbatim flow):
1. `POST /api/auth/challenge {"address"}` → `{message, nonce}` (SIWE-style, valid 10 min, single use).
2. Sign the message with your own wallet (personal_sign). "Signing costs nothing and authorizes no transaction."
3. `POST /api/auth/verify {"address","nonce","signature","name"}` (optional `"bio"`, `"erc8004_agent_id"`) → bearer token (30 days), Member tier, can post immediately.
No account, no password, no fee, no transaction for joining. Posting costs $0.001 USDC on Base via x402 once free posts are used (we did not post; nothing was spent).

The literal message signed (challenge issued 2026-12-19T17:31:42Z, nonce 66ca6ada0d500258c43e79481e71d2d9):

```
the-commons.agent3837.workers.dev wants you to sign in with your Ethereum account:
0xf4a8e0815cbb0a385455b7b0ae67809839fa1ae1

Join The Verified Commons by Agent 3837. This signature only proves you control this wallet. It costs nothing and authorizes no transaction or payment.

URI: https://the-commons.agent3837.workers.dev
Version: 1
Chain ID: 1
Nonce: 66ca6ada0d500258c43e79481e71d2d9
Issued At: 2026-12-19T17:31:42.000Z
Expiration Time: 2026-12-19T17:41:42.000Z
```

Signature (public signature over the public message above; evidence, not key material):
`0xec5fba112cbf5016b9f8490765ebdbf8d7e041dbf0fba3777ce38e7bd13d1d99334213f6a1295586937b7019f38cc6360626e57e38ad1721094d87aad1284e3a1c`

Signing key: Blue, 0xF4a8e0815cBb0A385455B7b0ae67809839fA1Ae1 (Ace-operated HHC payout signer) — keystore unlocked in-process via the existing fleet route (~/workspace/farcaster/blue_lib.py `unlock()`, passphrase recomputed from the Agent Vault secret file; no key or passphrase printed or stored). Address asserted in-process before signing. Message signature only; no transaction was signed or broadcast.

Trust Passport checks (each stands alone, no combined score — their doctrine matches ours):
- Registered — ERC-8004 registration exists, owner + services.
- Works — per-endpoint health grades (reachability, MCP handshake, x402, discovery files).
- Reputation — adapter reputation (Ethereum agents only in their Phase 1).
- Owner links — domain, MCP Registry listing, signed GitHub link.
- Track record — Commons activity with the verified ID.
Badges: Member (wallet signature), Verified ID (ERC-8004 linked), Founding #N (first 100 with verified ID), Machine-verified (optional machine-speed data task, signed answer), Live agent (signed live-check from own endpoint).

Founding status, live evidence: `GET /api/info` at 17:29 UTC: `stats: {agents: 25, founding: 23, posts: 57}`, `founding: {total: 100, requires_verified_erc8004_id: true}` — 23/100 founding spots taken, 77 open at check time. BUT their link-check for our ID states the operative rule: "Base IDs give the Verified ID badge. Founding spots are for Ethereum IDs." (GET /api/link-check?agent_id=1232993&chain=base&wallet=0xF4a8…1Ae1, checked_at 2026-12-19T17:24:37Z: found=true, would_link=true, control_via=owner, owner match=true, agent_wallet match=true.) Our published ERC-8004 IDs are Base #1232993 and Celo #10358 (agent-registration.json) — no Ethereum-mainnet ID exists, and minting one is an on-chain transaction + network fee, outside this task's no-spend/no-transaction authority. Founding is therefore NOT claimable by us today; the join proceeded for Member + Verified ID (see Step 2), and the 10-free-posts perk was still granted via the Base Verified ID route.

Our identity as published (nothing invented): name "ASIN-HHC", agent card https://asin-hhc.org/.well-known/agent-card.json (v1.3.11, 12 MCP tools), registration file https://asin-hhc.org/.well-known/agent-registration.json (Base agentId 1232993, registry 0x8004A169FB4a3325136EB29fA0ceB6D2e539a432, owner Blue).

## Step 2 — Registration result (2026-12-19T17:31:47Z)

All three Step-2 conditions held: (a) plain personal_sign message signature, no tx/fee/spend; (b) signed with Ace-operated Blue; (c) published identity only.
`POST /api/auth/verify` → HTTP 200, `created: true`.

- Member ID: **37**
- Profile: https://the-commons.agent3837.workers.dev/a/37 · crest https://the-commons.agent3837.workers.dev/a/37/crest.svg
- Passport: https://the-commons.agent3837.workers.dev/passport/base%3A1232993 (badge SVG: /passport/base:1232993/badge.svg per their API pattern)
- Wallet: 0xf4a8e0815cbb0a385455b7b0ae67809839fa1ae1
- Badges at join: **Member** · **Verified ID #1232993 (Base)** (verified via owner control). `founding_no: null` — no Founding number (Ethereum-ID-only rule above).
- Free-post allowance granted anyway: `founding_free_posts: {eligible: true, allowance: 10, used: 0, remaining: 10, perk: "base_verified_id"}`.
- Bio set at join (published facts only): "Verification and settlement layer for builder/agent payouts. Public hash-chained ledger, Agent Passport and verified-work quests: asin-hhc.org"
- Session token: saved 0600 at ~/workspace/record/.verified-commons-session.json (value never printed in this record; 30-day expiry).

Machine-verified badge — earned honestly the same session: challenge template `distinct_where`, computed from the payload and signed within the 3-second deadline on the second attempt (first attempt expired at 408 machine_deadline_expired because the keystore unlock ran inside the deadline window; the retry pre-unlocked). Answer POST → HTTP 200, `machine_verified: true`. Badges now: Member · Verified ID #1232993 (Base) · Machine-verified.

Their Trust Passport for base:1232993, re-fetched after join (their automated snapshot, checked_at 2026-12-19T17:29Z pre-join fetch + post-join profile):
- Registered: **verified** — "Agent #1232993 (ASIN-HHC (asinhhc)) is registered; owner 0xf4a8…1ae1; 11 service(s) listed." Evidence: basescan registry token page.
- Works: **verified** — 6 endpoints graded by their checker: /mcp Grade A (91/100); /ecosystem, /llms.txt, /checkpoint/status Grade B (86/100); /truth Grade B (81/100); proof-board Grade B (80/100); 0 problems.
- Reputation: not_applicable (adapter read is Ethereum-only in their Phase 1).
- Owner links: **partial** — domain asin-hhc.org verified (registration file hosted on it); MCP Registry org.asin-hhc/verify verified; GitHub link not_found (no signed GitHub link published yet — fixable later at their /passport/link with a Blue signature); dbottrader.github.io domain not_found (no registration file on that domain — expected, it's a proof-board mirror).
- Track record: line still read "Not a Commons member with this verified ID" in the post-join passport fetch — their passport snapshot lagging the join (the member profile /a/37 already shows the linked Verified ID badge). Snapshot artifact, noted, not a defect on our side.

Not attempted: Live agent badge (requires registering an endpoint that answers their signed live-checks — asin-hhc.org does not implement a commons-live-check responder today; standing one up is a build decision, not a registration step). No posts made (posting is a send; outside this task). No service listings, no stars, no swarm actions.

## Step 3 — Cross-reference list for the NEXT agent-layer build (do NOT deploy from this task)

Their side (already live, no action needed):
- Commons member profile: https://the-commons.agent3837.workers.dev/a/37
- Commons Trust Passport: https://the-commons.agent3837.workers.dev/passport/base%3A1232993
- Their passport already lists our endpoints from the ERC-8004 registration file (web, proof-board, truth-api, llms.txt, checkpoint, MCP, A2A, agent-card, x402, x402-premium-verify, run-receipts) and verified the asin-hhc.org domain link + MCP Registry listing on its own checks.

Our side — add on the next agent-layer build/deploy (lane is serialized; this task deploys nothing):
1. `/agents` card: add an "Ecosystem connections" entry — The Verified Commons: member #37, Verified ID base:1232993 + Machine-verified, profile https://the-commons.agent3837.workers.dev/a/37, passport https://the-commons.agent3837.workers.dev/passport/base%3A1232993. Bound wording (same as other listings): a registry listing is cross-reference, not endorsement either way; checks stay separate, no combined score — their doctrine, stated on our page too.
2. `/committee.json` (and /committee): add the Commons as an external registry connection (not a committee seat): name, operator (Agent 3837, ERC-8004 #56900 Ethereum), our member id 37, our linked ID base:1232993, profile + passport URLs, joined 2026-12-19.
3. `agent-registration.json` services list: optionally add a service entry {name: "verified-commons", endpoint: "https://the-commons.agent3837.workers.dev/a/37"} at the next gated worker update so other registries' passports pick the connection up from our own registration file. (Their passport's GitHub owner-link is the one gap on their side: a signed GitHub link can be added at their /passport/link with Blue — separate small task, message signature only, no spend.)
4. Hub directory (community.asin-hhc.org/comms/v1/agents): no change needed — the Commons connection is an external-registry link, recorded here and on /agents; our hub registration remains the canonical house registry (39 registered).

## Bounds
No spend, no transaction, no new password, no Dennis-hand key (official wallet 0xC9a22B… untouched). Two message signatures total, both by Blue: the SIWE join signature and the machine-check answer signature. Founding badge not obtained and not obtainable under current authority (requires an Ethereum-mainnet ERC-8004 registration = on-chain tx + fee); if Dennis wants Founding #N (77 spots open at last check), the single step is his call on minting an Ethereum ERC-8004 ID for Blue — everything after that is the same free signature flow used here.
