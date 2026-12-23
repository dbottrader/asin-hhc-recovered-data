# DEPLOY RECEIPT — asinmolt-proxy v3.826 CLAIMS SYNC (2026-12-22)

Order: Dennis 2026-12-22 15:52 CST — "Deploy what we got. I'm not building
anything new." Scope: the existing, finished public-claims remediation
queue only. No features, no new pages, no new copy — stale counts
corrected to live values.

## Live values used (read fresh at build time, all three sources agree)

- Ledger head: seq **849**, hash **e59a0389064a34ebe02d2eb70cdb5f9838735a8bbf1356504795a96c090ecaa5** (/ledger/head)
- honest_counts (status.json + ops.json): sales 0 · revenue $0 · settled **3**
  (external QUEST-004) · reconciled_settled_total **6** · QUEST-004 **47/50** ·
  JOIN-001 **0/100** · counts_as_of 2026-12-21
- Live worker before deploy: **v3.825**

## Build

- Script: `~/workspace/cloudflare/build-v3.826-claims-sync.py` (builds only)
- Source: `asinmolt-worker.v3.825.js` sha256 fa77fc7549f20a90b488afcc194682839120246384d264d3df90c0df1c97f232 (byte-untouched after build)
- Output: `asinmolt-worker.v3.826.js` sha256 **d60522383e0fcad47c8e0df72410b3ed1782e4af949052cb8590647f724ef372**, 39,757,878 chars
- Preflight harness: JSON patch + every asserted text pair verified against
  the live (pre-deploy) served bodies before building; snapshot literal
  byte-untouched (828 entries, head 07e9c476...); agent payload unchanged
  (1.1.0, sha256 5d18e175...); inserted layer syntax-checked with node --check.

## Mechanism (one new outermost layer, guard x-avn-826-inner, GET/HEAD)

Same pattern as v3.822 (JSON parse+patch) and the counters passes
(exact-string pairs). Nothing else in the worker changed beyond the
standard version restamp.

Text routes — exact-string corrections of the served counts lines:
- `/` — "different book (head seq 828)" → 849; homepage Honest-counts strip
  seq 828 → 849; offers strip line seq 828 → 849
- `/offers` — Claimant #2 strip: "ledger seq 828." → 849
- `/agents` + `/hub` (301 → /agents; the audited /hub content is the /agents
  body) — entrance line "ledger 828, three settlements…" → 849; "Ledger seq
  828, head <code>07e9c476…</code>" → "Ledger seq 849, head <code>e59a0389…</code>"
- `/agents.md` — "Ledger seq 828, head `07e9c476…`" → 849 / `e59a0389…`
- `/definition.md`, `/definition`, `/new-field.md`, `/new-field` —
  "public ledger head seq 828" → 849
- `/model.md`, `/model`, `/proof-of-work.md`, `/proof-of-work` —
  "Live counts (verified 2026-12-20): … ledger seq 828 …" →
  "(verified 2026-12-22): … ledger seq 849 …" (date corrected with the
  counts it stamps, per the v3.776 precedent)
- `/quests.md` — counts line seq 828 → 849; `/quests` — same line, HTML form

JSON routes — parse + absolute field patch:
- `/checkpoint/status` (was gen-828: ledger_seq 828, counts_as_of 2026-12-20,
  no QUEST-005 class) → ledger_seq 849, settled_by_class += external_quest_005 1,
  house_avn_test_bounty 1, house_avn_escrow 1, reconciled_settled_total 6,
  settled_scope label, counts_as_of 2026-12-21
- `/checkpoint.json` + `/api/checkpoint/status` (was gen-824: settled 2,
  ledger_seq 824, QUEST-004 48/50, counts_as_of 2026-12-17) → settled 3,
  ledger_seq 849, QUEST-004 47/50, same classes/total/label, counts_as_of 2026-12-21
- `/status.json` — celo.honest_counts.ledger_seq 828 → 849;
  live_state.counts.counts_as_of 2026-12-20 → 2026-12-21 (top-level fields
  were already correct via the v3.822 layer; the patch is idempotent over it)
- `/.well-known/agent-registration.json` — description "Counts: sales 0,
  settled 2, seq 824, QUEST-004 48/50, JOIN-001 0/100." → "settled 3, seq 849,
  QUEST-004 47/50" (countdrift679 only ever carried this string 806 → 824)

## Gate (deploy-worker.py — the only route used)

- **Lock break (logged):** the stale `.deploy.lock` from the killed v3.825
  gate run (owner update-error-timeline-correction-v3825@htch-runtime,
  pid 16877 dead, lock dated 2026-12-22T02:58:37Z, age 68,576s at deploy)
  was broken via `--break-lock` with the reason recorded in deploy-log.md.
- GATE PASS: live v3.825 | declared base v3.825 | new v3.826 (exactly +1)
- Bindings carried forward verbatim: AVN_D1 (d1), CHECKPOINT_D1 (d1),
  CHECKPOINT_KV (kv_namespace), MPP (service); 4 secrets untouched
  (AVN_OPS_TOKEN, CHECKPOINT_KEY, NUANCE_API_KEY, TRUTH_API_KEY)
- UPLOADED v3.826 (deployment asinmolt-proxy)
- **Manifest verify: 185/185 PASS** — "DEPLOY DONE: v3.826 live"

## Independent post-deploy verification (fresh fetches, not the gate's)

- status.json: worker_version **3.826**; celo honest_counts ledger_seq 849;
  live_state.counts counts_as_of 2026-12-21
- `/`, `/agents`, `/agents.md`, `/definition.md`, `/model.md`,
  `/new-field.md`, `/offers`, `/proof-of-work.md`, `/quests.md`, `/quests`:
  all counts lines read seq **849** (agents pages pair it with head
  e59a0389…); zero remaining "seq 828 / ledger 828" hits on those routes
- `/checkpoint/status` + `/checkpoint.json`: settled 3, ledger_seq 849,
  QUEST-004 47/50, JOIN-001 0/100, settled_by_class {external_quest_004 3,
  house 0, external_quest_005 1, house_avn_test_bounty 1, house_avn_escrow 1},
  reconciled_settled_total 6, counts_as_of 2026-12-21
- `/.well-known/agent-registration.json`: "Counts: sales 0, settled 3,
  seq 849, QUEST-004 47/50, JOIN-001 0/100."

## Public-claims audit re-run

`python3 ~/workspace/tools/public-claims-audit.py` →
**AUDIT-20261222T220520Z: 80 claims · MATCH 50 · STALE 30 · WRONG 0**
(before: MATCH 41 · STALE 39 · WRONG 0). Exactly the 9 queued rows cleared.
The remaining 30 STALE rows are all on dated historical / publication
records that stand as published and were never in the remediation queue
(/ace-build-files.md, /bounty-board.md, /case-810.md, /early-work,
/independent-eval.md, /more-work.md, /more-work-4.md, /paper-erratum.md,
/pipeline.md, /publication-audit-2026-12-19.md, /shorthand.md,
/vai-matrix.md) — left untouched by design (additive-only; originals stand).

## Queue bookkeeping

9 resolved entries appended to
`~/workspace/record/claims-remediation-queue.jsonl` (2026-12-22T22:06:53Z),
following the queue's existing resolved-entry convention.

## Deliberate non-changes (observed, out of scope)

- Embedded LEDGER_SNAPSHOT stays at 828 entries / head 07e9c476... — it is a
  labeled seq 1–828 snapshot; status.json's live_state snapshot fields
  (snapshot_head_seq 828, span "snapshot seq 1-828 + registry overlay
  seq 829-849") describe it truthfully and were not falsified to 849.
- `/.well-known/agent-card.json` + `/agents.json` carry older counts inside
  the signed agent card payload; refreshing those requires a re-sign build
  (prior dedicated builds did this) — not part of this queue or this order.
- /agents(.md) still prints "Worker v3.721" in its byline — a version
  mention in page copy, not a count; the queue row covered the seq claim only.
