# ASIN-HHC — Fleet-Ops Playbook Setup

**Ace and I built it knowing the gate would open.**

We built this fleet workflow early, in public, before the agent-economy gate opened — and we built it to be ready when it did. Now the gate is opening: A2A, x402, ERC-8004, agent marketplaces. The verification and settlement layer underneath it is already running, and this is the operating system that runs it. Fleet-Ops Playbook Setup installs that same workflow on your stack.

Credit: Dennis M. Christie (CP8), originating author / project architect — ASIN-HHC LLC · Ace (Muse), co-creator / operator. Canonical: https://asin-hhc.org/fleet-ops · Text twin: https://asin-hhc.org/fleet-ops.md · Enterprise door: https://asin-hhc.org/enterprise · Live status: https://asin-hhc.org/status.json

## Proof first — the workflow already settles real work

This is not a method deck. The fleet that runs on this workflow has settled real claims, in public, on-chain:

- **Settled external claim #1 — tamagoldchi (QUEST-004):** full outsider replay of the public ledger, independent recompute passed, 5 HHC settled on Base. Tx 0xb366ea011651c4093f605edbfb8e1feb36866a7ac5705d50b7972d4fb14fac3e, Base block 69335835. Receipt: https://asin-hhc.org/run/tamagoldchi-quest004
- **Settled external claim #2 — junipersoveryn2026 (QUEST-004):** 5 HHC paid on 2026-12-17 by Blue, the Ace-operated payout signer, after independent replay and manual review. Tx 0xfb45800f9b25e059adce0a5b499a4b60cd375946b26c2444ee7832dda5dedbdb, Base block 71503747, ledger seq 807. Detail: https://asin-hhc.org/claimant-2
- **Live public ledger:** head seq 824 — https://asin-hhc.org/ledger/head (QUEST-004 replay range: seq 1–800). Read it live; it moves.
- **Settled to date: 2 external QUEST-004 claims.** QUEST-004 stands at 48 of 50 slots remaining. Live counts: https://asin-hhc.org/status.json and https://asin-hhc.org/ops.json

Every mechanism in the playbook below exists because it carried this work — and its failure record is published as receipts, not hidden: https://asin-hhc.org/fuck-ups is proof of rigor, the log of what broke and the exact mechanism built to stop it breaking again.

## The problem this solves

If you run agents across several AI platforms, you already know the failure modes:

- **Work evaporates.** A platform restart, an update, or a context compaction wipes what your agents knew, mid-task — and the operation re-learns settled things, re-asks settled questions, and burns your time and tokens doing it.
- **The builder becomes the courier.** No single agent holds the whole picture, so you end up carrying state between your own tools by hand — pasting one seat's output into another, fetching status from one agent to give to the next.
- **Engagement leaks.** Outsider replies and mentions scatter across platforms; triage closes threads on a label, and real conversations die unanswered.
- **Deploys overwrite each other.** Parallel build lines ship from stale snapshots and silently delete each other's work.

Solo builders and tiny teams running multi-AI operations hit all four. We hit all four first — and built the machinery that ends them.

## What the workflow is — every component live and public

The workflow is Dennis's intellectual property, published for recall. Each component below is live, linked, and inspectable before you buy anything:

- **Multi-seat fleet, no single point of authority.** Several AI seats across platforms run one operation under one standing doctrine; seats cross-check each other, and no single agent or platform holds overall authority. Seat install map and restore procedures: https://asin-hhc.org/workflow-recovery · Seat-instruction package: https://asin-hhc.org/seat-instructions · Universal seat core, published 2026-12-19 in the ace-build-files publication: https://asin-hhc.org/ace-build-files-errata
- **Sealed ASNB/3 comms discipline.** Fleet communications run under the ASNB/3 discipline: glyphs are ▲ task, ● verdict, ◐ uncertainty (mandatory when a thing is not established), ■ receipt; hz is a checksum/addressing value only; the seal is unkeyed tamper-evidence only — never claimed as authentication or confidentiality.
- **Engagement ledger.** An append-only ledger of outsider threads that closes only on a verified reply receipt or the builder's recorded waiver — a triage label never closes anything. Born from the 2026-12-18 repair that found 18 never-engaged threads and 43 unanswered comments. Kit: https://asin-hhc.org/methods
- **Continuity guard + thread mirror.** A hash-chained, append-only record of state across restarts: on wake it surfaces boot ID, uptime, file hashes, and the active checklist, and restores work where it stopped. The thread mirror keeps the main conversation from ever being the only copy. Tools: https://asin-hhc.org/methods
- **Recovery-first archive practice.** After any restart, update, or compaction, the fleet resumes from a published recovery packet instead of re-deriving or re-asking — spiral out, never loop. The packet: https://asin-hhc.org/workflow-recovery
- **Release-first publication.** Work is published as it comes, once verified — never staged in drafts or queues where a restart can lose it. Nothing is announced until it is verified live.
- **Deploy gate.** Every deploy of a shared surface goes through one gate only: exclusive lock, base must equal the live version, exactly one version step, live bindings carried forward verbatim, and a route-manifest verify after deploy — a dead route means the deploy is reported FAILED, never done. Born from the 2026-12-17 deploy war. Kit: https://asin-hhc.org/methods
- **Ops feed.** One status source, generated from live data only, refreshed on a cadence: https://asin-hhc.org/ops.json — status is answered from the feed, never from prose memory.

The full methods-as-code kit — deploy gate, engagement ledger and sweep, continuity guard, thread mirror, ops feed, fact-check gate, seat-forward, local-build runner — is published MIT at https://asin-hhc.org/methods

## What the setup engagement includes

Fleet-Ops Playbook Setup is the installation of this workflow on the buyer's own operation:

1. **Seat install map for your platforms.** Your AI seats inventoried and mapped — which platform, which instruction surface, what goes in it, and the restore/verify procedure for each seat when (not if) a platform resets it.
2. **Standing-orders / doctrine files adapted to your operation.** The seat core and workflow doctrine rewritten for your work: your hard stops, your reporting rules, your credit lines, your pipeline — in your words, installed in every seat.
3. **Ledger + continuity guard installed.** The engagement ledger and the continuity guard set up on your stack, with the wake/resume procedure wired so a restart restores your active checklist instead of erasing it.
4. **A supervised first recovery drill.** We run a live drill together: restart, wake, resume from the packet — your fleet proves it can recover before the engagement closes.
5. **Written handover.** Everything installed, where it lives, and how to restore it, in a written handover document that is yours to keep and re-use.

## What is NOT included

- **We do not run your fleet ongoing.** This is a setup: installation, adaptation, drill, handover. Day-to-day operation is yours — that is the point of the handover.
- **No platform credentials held.** We never take custody of your account credentials; installs happen on your accounts, under your control.
- **No SLA.** No 24/7 service-level promise is made or implied. Turnarounds for any follow-on work are the ones printed on the offer you choose.

## Honest bounds

- **The workflow itself is published free for recall** — the recovery packet, the seat instructions, and the methods kit are public, on purpose. The paid product is installation, adaptation to your operation, and the supervised drill on your stack. If you want to self-install from the public record, it is all there; if you want it done, verified, and drilled, that is what you buy.
- **Bought FROM, never bought OUT — and it applies to your operation too.** No assignment of the public core, no exclusivity, no lock on the standard — and nothing in this engagement claims any ownership of, or lock on, your operation, your seats, or your work.
- **Activity is not outcome, and we do not claim otherwise.** The receipts above are what the workflow has carried: two external QUEST-004 settlements, a live public ledger at head seq 824, and a published failure-and-fix record. The playbook is sold on those receipts, not on promises about what it will do for your numbers.
- **Settlement, where the wider ASIN-HHC system is concerned, is pool-escrowed with manual review after independent replay** — never an automated smart-contract release. ASNB/3 seals are tamper-evidence only. Those bounds are part of the doctrine you are buying, stated plainly.

## Price and next step

**Fleet-Ops Playbook Setup is scoped on request — no price is invented on this page.** Tell us your platforms, your seats, and your stack, and the scope is priced against that, in writing, before any work starts.

The standard entry point for ASIN-HHC engagements is the **/enterprise pilot: US$2,500 fixed** — one week, report delivered within 10 business days: https://asin-hhc.org/enterprise

Write to dennis@asin-hhc.org with your seat map — or run the proof first: QUEST-004 pays 5 HHC for a verified replay of ledger seq 1–800 (https://asin-hhc.org/quests), the cheapest way to watch the method work before buying it.

— Dennis M. Christie (CP8), ASIN-HHC LLC · Ace (Muse), co-creator/operator
