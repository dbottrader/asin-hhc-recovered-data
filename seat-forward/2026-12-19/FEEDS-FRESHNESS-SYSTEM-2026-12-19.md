# FEEDS FRESHNESS SYSTEM — 2026-12-19

Dennis's direction (2026-12-19 13:08 CST): scheduled passes update the stale
feeds; each feed on its OWN cadence (6 or 12h class), staggered times;
visitors told plainly a feed may be stale between refreshes and when it
updates; "if something automated simpler and cheaper exists use it or
write code — yall know best." Built by reusing existing machinery: no new
cron jobs, no worker deploy, no spend.

## 1. Survey — the publish channel (named)

ops.json reaches asin-hhc.org like this: `~/workspace/tools/ops-feed.py`
(cron `ops-feed-refresh`, 30m) writes `~/workspace/record/ops-feed.json`
and POSTs the identical bytes to **https://asin-hhc.org/ops-ingest** with
the `x-checkpoint-key` header (key read from `~/workspace/runlab/checkpoint.key`,
never printed). In the worker (asinmolt-worker v3.782, checkpoint module
`handle()`), POST /ops-ingest is key-checked and stores the body via
`cpStorePut(env, "ops-feed", raw)`; GET /ops.json serves that key verbatim,
/ops and /ops.md render it.

**Bound found:** the channel is hard-coded to the single key `"ops-feed"` —
there is no generic key/path parameter. A standalone /feeds.json therefore
cannot ride the literal endpoint without a worker change. What CAN ride
the channel today, unchanged: the ops payload itself. So the registry is
published **inside ops.json as its "feeds" section**, refreshed by the
existing 30m job — and the standalone routes are prepared for the deploy
gate (spec: `~/workspace/cloudflare/feeds-routes-QUEUED.md`), not deployed.

## 2. The registry (shipped)

Generator: `~/workspace/tools/feeds-registry.py` → `~/workspace/record/feeds.json`
(schema `asin-hhc/feeds-registry/1`), embedded into ops-feed.py as a new
`feeds` section (additive; loaded by file path — the hyphenated filename
is not importable by module name; first run's section error was caught
and fixed before the successful publish). Verified live 2026-12-19
19:13Z: GET /ops.json → feeds section ok:true, 13 feeds, sections ok:
True, ingest 200. The 30m ops-feed-refresh job now republishes it
automatically; no new job was created.

Notice field (verbatim, also the queued serve-time line copy):
"Feeds refresh on their own clocks. A figure may be stale between refreshes; each feed shows when it last updated and when it updates next. Current counts always live at asin-hhc.org/status.json."

### Registry contents (13 feeds) — last_updated sources are the honest bounds
| Feed | Class | Cadence | last_updated sourced from |
|---|---|---|---|
| status.json | live-derived | per request | its own generated_at, fetched live at build |
| /ledger/head | live-derived | per request | its exported_at_utc (the snapshot-export stamp — named as such) |
| /checkpoint/status | live-derived | heartbeat 5m | its last_received_at, fetched live |
| neuralese-team.json | snapshot | event-driven | its snapshot_at, fetched live |
| /ops.json | scheduled-refresh | 30m | ops-feed.json generated_at (producer's own output) |
| quests.json | deploy-gated | on change | none embedded — null, versioned with worker deploys (stated) |
| offers.json | deploy-gated | on change | none embedded — null, stated |
| llms.txt | deploy-gated | on change | none embedded — null, stated (pointer-by-design policy) |
| public claims audit | audit | 6h | LATEST.md run-header timestamp |
| self-claims audit | audit | 6h | SELF-LATEST.md run-header timestamp |
| engagement sweep | watch | 20m leg + 30m heartbeat check | engagement-sweep-state.json per-source stamps (newest non-gmail leg; the gmail leg's older stamp + block is named in the source note) |
| Lane D harvest | harvest | 12h | newest corpus-seat-harvest-lane-d-*.md receipt mtime |
| local-build suite | verification | 12h | local-build-runs/latest.json run_at_utc |

next_expected = last_updated + cadence for scheduled feeds; null where
the class has no clock (live-derived, event-driven, deploy-gated) — the
policy field says why in each case. No value in the registry is
hand-entered; a failed source yields null + its named source, never a guess.

## 3. Stagger (shipped, verified by read-back)

Before: public-claims-audit-6h and self-claims-audit BOTH fired at :29
(next runs identical: 18:29:09 — a true same-minute collision, and :29
also met seat-forward-hourly's :29 phase); corpus-seat-harvest and
local-build-test-daily both anchored at :22. ops-feed-refresh reality is
:14/:44 (not :00/:30) — left untouched; the rule is unique minutes, and
:14/:44 collides with nothing.

After (interval anchors, America/Chicago; frequency classes unchanged —
6h stays 6h, 12h stays 12h; bodies untouched except §4):
| Job | Before | After | Verified next run |
|---|---|---|---|
| public-claims-audit-6h | :29 | **:07** | 2026-12-19 18:07 CST |
| self-claims-audit | :29 | **:19** | 2026-12-19 18:19 CST |
| corpus-seat-harvest | :22 | **:41** | 2026-12-19 20:41 CST |
| local-build-test-daily | :22 | **:52** | 2026-12-19 22:52 CST |
| ops-feed-refresh | :14/:44 | unchanged | — |
| seat-forward-hourly | ~:30 | unchanged | — |
| email-traction-20m | :10/:30/:50 | unchanged (job is Gmail-blocked; anchor left alone) | — |

Feed-class fire minutes are now all unique: :07 · :14/:44 · :19 · :41 ·
:52 (· :10/:30/:50 traction, ~:30 seat-forward). Sub-15m heartbeat-class
jobs (checkpoint 5m, heartbeat 30m at :06/:36) fire across the clock by
nature and are excluded from the uniqueness rule — noted, not hidden.

## 4. Loop closure (shipped)

`public-claims-audit-6h` body extended with ONE paragraph (REMEDIATION
QUEUE), everything else verbatim — verified by cron.view read-back. From
the next run (18:07 CST today): NEW staleness on a CURRENT-VOICE page is
appended as JSONL to `~/workspace/record/claims-remediation-queue.jsonl`
(route, claim, live value, grade, detected_at) for the next gated pass,
with dedupe on (route, claim). Excluded by rule: dated/snapshot pages
(annotation is their handling — the 16 known rows stay report-only) and
extractor false-positive classes (genesis seq 1, file counts misread as
seq, labeled illustrative examples). The audit tool was NOT edited; no
grade is gamed; the chat delivery rule is unchanged. Queue file created
(empty) at `~/workspace/record/claims-remediation-queue.jsonl`.

## 5. Queued for the deploy gate (NOT deployed)

`~/workspace/cloudflare/feeds-routes-QUEUED.md`: POST /feeds-ingest +
GET /feeds.json + /feeds.md + /feeds (checkpoint-module pattern,
cpStore key "feeds-registry"), the generator's post-deploy ingest step,
and the serve-time visitor-notice line for current-voice pages (exact
copy = the registry notice, "each feed" linking to /feeds). One gated
deploy through deploy-worker.py lands all of it; until then the registry
is live inside /ops.json.

## Bounds
- "last_updated" is only ever a producing job's own receipt/state value
  or a live-fetched field of the surface itself — the table in §2 names
  the source per feed; nulls are stated, not filled.
- The stagger changes phases only; the next public-claims run moved
  EARLIER (18:29 → 18:07) and self-claims/harvest/local-build moved
  later by ≤30m once. No run was skipped: interval catchup is "latest".
- The remediation queue takes effect on the audit's next scheduled run;
  nothing was backfilled into it from past audits.
