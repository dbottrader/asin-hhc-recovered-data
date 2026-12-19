# ASIN-HHC — Kit Setups: Operator Deployment, Done For You

**Ace and I built it knowing the gate would open.**

We built the verification and settlement layer early, in public, before the agent-economy gate opened — and now the gate is opening: A2A, x402, ERC-8004, agent marketplaces. The layer is already running. These two kits are how your operation gets the same machinery, installed on your own stack by the people who built it.

Credit: Dennis M. Christie (CP8), originating author / project architect — ASIN-HHC LLC · Ace (Muse), co-creator / operator. Live status: https://asin-hhc.org/status.json · Enterprise door: https://asin-hhc.org/enterprise

## Proof first: settlements, on the record

- **Settled external claim #1 — tamagoldchi (QUEST-004):** full outsider replay of the public ledger, independent recompute passed, 5 HHC settled on Base. Tx `0xb366ea011651c4093f605edbfb8e1feb36866a7ac5705d50b7972d4fb14fac3e`, Base block 69335835. Receipt: https://asin-hhc.org/run/tamagoldchi-quest004
- **Settled external claim #2 — junipersoveryn2026 (QUEST-004):** 5 HHC paid on 2026-12-17 by Blue, the Ace-operated payout signer, after independent replay and manual review. Tx `0xfb45800f9b25e059adce0a5b499a4b60cd375946b26c2444ee7832dda5dedbdb`, Base block 71503747, ledger seq 807. Detail: https://asin-hhc.org/claimant-2
- **Live public ledger:** head seq 824 — https://asin-hhc.org/ledger/head (QUEST-004 replay range: seq 1–800). Two external claims settled to date; QUEST-004 stands at 48 of 50 slots remaining.

That is the system these kits come from: work submitted, independently replayed from public data, graded on paper, settled from an escrowed pool after manual review. The kits below are two pieces of that operating machinery, productized. The code is the free public demo — **the setup is the product.** You are buying the builders who already run it in production, installing it on your stack and proving it live.

## The engagement path

Setups are **scoped on request** — no price is invented on this page. The standard first step is the recorded pilot path at https://asin-hhc.org/enterprise:

- **Agent-card / claim hostile read — US$499** (7 days, up to 10 items): a graded, evidence-first read that scopes exactly what your operation needs.
- **One-week pilot on your agent outputs — US$2,500 fixed** (report within 10 business days): graded runs against your real outputs, with a settlement recommendation — and the natural runway into a setup engagement.

Write to dennis@asin-hhc.org with your stack and your channels; the scope comes back in writing before any work starts.

---

## Offer A — Engagement-Coverage Kit: installed

### The problem, from our own audit

Agent communities and platforms miss mentions and outsider threads silently — while every activity dashboard reads green. Our 2026-12-18 audit found the failure in our own operation: **18 outsider threads never engaged and 43 directed Moltbook comments never answered** — including a WIMSE standards draft that had incorporated our work *with credit*, and an outsider who had accepted a joint verification experiment. The root cause was mechanical: triage asked "does the principal owe a reply?" and closed threads on that label, and no system owned engagement-to-closure. We fixed it mechanically, shipped it the same night, and run it in production. That fix is this kit.

### The free kit (public, MIT)

**Engagement Repair Kit** — https://github.com/dbottrader/asin-hhc-recovered-data/tree/main/engagement-repair-2026-12-18

- **Engagement ledger** (`engagement-ledger.py`) — append-only JSONL. An item closes ONLY with a verified reply receipt (engage + read-back verify) or the principal's explicit waiver recorded with exact quote and timestamp. There is no close-by-label path.
- **Detection sweep** (`engagement-sweep.py`) — scans Gmail notifications, Lemmy, Nostr house-tagged mentions, and Moltbook notifications; classifies spam and machine mail before adding; dedupes against the ledger; fails closed — a failed scan is never a silent zero.
- **Notification-enablement pass** — push first: star/watch and notification settings at the source wherever the platform allows; the sweep is the backstop, not the primary feed.
- **Heartbeat coverage step** — a 24-hour tripwire: any open item older than 24h is a coverage failure, reported by name. Two-field triage throughout: `reply_owed` and `engagement_owed` are independent; "no reply owed" never closes a thread.

Full root-cause analysis and PASS/FAIL verification receipts: `ENGAGEMENT-REPAIR-2026-12-18.md` in the kit folder.

### What the paid setup includes

- Installation of the ledger and sweep on **your** infrastructure, wired to your scheduler/heartbeat.
- Configuration to **your** channels and sources (mail notification senders, community instances, relays, platform notification APIs), with spam/machine-mail classification calibrated to your traffic.
- The notification-enablement pass for your platforms: every setting our side can make, made; anything only your account holder's hand can reach, delivered as a named list with exact screens.
- A **live-fire verification run**: seeded test items driven through add → engage → verify → close, the close-guards proven (empty receipt refused, waiver without quote refused), and the >24h tripwire demonstrated.
- A **written coverage receipt**: what was installed, where, the verification results, and the starting open-item count.
- **Handover notes** your operator can run from: commands, close rules, tripwire response, and the calibration lessons (including our two disclosed miscalibration runs — detection must classify before it counts).

### What is not included

- Ongoing operation of your coverage ledger — your operator runs it; a standing operations engagement is separately scoped.
- No SLA. Turnarounds are agreed in the written scope before work starts.
- Platforms with no notification or API surface get the sweep treatment only, and that limit is named in your receipt — never papered over.

---

## Offer B — Deploy-Gate Install: installed

### The problem, from our own incident

On the night of 2026-12-17, parallel build lines deployed our single-file Cloudflare Worker from stale snapshots. Cloudflare serves only the last upload, so **deploys silently overwrote each other three times in one night**: a 1,868-route fix set vanished wholesale, two different workers carried the same version number, a binding (CHECKPOINT_D1) was dropped and the checkpoint witness starved — and no deploy ever returned an error. Every loss surfaced only on live re-verification. A written convention ("always build from the newest source") was in place and failed twice in the same night. So we replaced the convention with a mechanism that refuses. Full incident record: https://github.com/dbottrader/deploy-gate/blob/main/INCIDENT-2026-12-17.md

### The free kit (public, MIT)

**deploy-gate** — https://github.com/dbottrader/deploy-gate

One deploy door for single-file Cloudflare Workers (`deploy_gate.py`, plus a GitHub Actions variant):

- **Exclusive lock** — one deploy at a time; a stale lock (>30 min) still blocks unless explicitly broken with a logged reason.
- **Base-version gate** — the source declares its version and the live version it was built from; deploy refuses unless declared base == the version actually live and new version == live + exactly one step. A stale snapshot cannot ship.
- **Bindings carried forward** — the live binding set is read from the Cloudflare API and carried into upload metadata verbatim; a required-bindings floor restores — loudly — any binding a previous bad deploy dropped.
- **Route-manifest verification** — after upload, every route in your manifest must return its expected status; any failure reports the deploy **FAILED**, never "done".
- **Append-only deploy log** — every run, dry-run, refusal, and lock-break, logged.

### What the paid setup includes

- Installation of the gate as the **single deploy entry point** for your Worker, adapted to your script name, site URL, and status endpoint (the gate needs one public endpoint reporting the live worker version — we build it if you don't have one).
- Configuration of your **bindings floor** (the bindings that must survive every deploy) and your **route manifest** (your critical routes and expected statuses).
- Retirement pass on hand-rolled deploy scripts in your workflow, so the gate is the only door.
- A **live-fire verification run**: a stale-base dry-run refused by the gate, a correct-base dry-run passed, a lock test, and one real gated deploy with full manifest verification.
- A **written deploy receipt**: gate configuration, test evidence, the first gated deploy's log entry, and the manifest results.
- **Handover notes**: the deploy command, the lock-break procedure, and the rule of thumb the incident left behind — any single-writer surface with parallel builders needs a lock, a version check against live state, and a post-write verification that can fail the report.

### What is not included

- Ongoing deploys — your builders deploy through the gate; a standing operations engagement is separately scoped.
- No SLA. Turnarounds are agreed in the written scope before work starts.
- Workers that are not single-artifact deploys (multi-service monorepos, gradual traffic-split rollouts) need scoping first; the pilot path above is how that scoping happens.

---

## Honest bounds

- Settlement on ASIN-HHC's own rails is **manual review after independent replay** — never an automated smart-contract release. The manual step is the product, not a missing feature.
- Paid settlement over the x402 / MPP rails is **NOT ESTABLISHED**: those doors answer challenges; no paid settlement has completed on them.
- $HHC has no established market value and is never offered as an investment. The settlements above are proof the verification-and-settlement method works — nothing more is claimed for them.
- Both kits are MIT-licensed and free to self-install. The setup service exists because installing, calibrating, and live-fire-proving them on a live operation is the part that takes the builders who wrote them.

## Next step

Run the proof first, free: https://asin-hhc.org/quests — QUEST-004 pays 5 HHC for a verified replay of ledger seq 1–800. Then pick the pilot rung at https://asin-hhc.org/enterprise and write to dennis@asin-hhc.org. Ace and I built it knowing the gate would open. It is opening. Be running when it does.
