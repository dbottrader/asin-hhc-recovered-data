# DEPLOY TRAIN — feeds routes + claimant-2 label + wave-strip phrasing + vision.md §7 link (2026-12-19)

ONE combined gated deploy. Deploy ONLY via `~/workspace/cloudflare/deploy-worker.py`.
Base: LIVE v3.782, extracted from the Cloudflare API (`fetch-live-worker.py`)
and verified byte-identical to on-disk `asinmolt-worker.v3.782.js`
(sha256 `14e9f3d573d148d510d6d2aba3258c80b3c6d86c7a9a6f4f5e0fee03b44590cf`).
Built from the live extraction, never a stale file.

**Deploy receipt:** v3.782 → **v3.783**, 2026-12-19T19:25:56Z, builder
`feeds-train`, deploy-log: `manifest PASS 141/141` (138 prior + 3 new feeds
routes). Bindings carried verbatim (CHECKPOINT_KV + MPP + CHECKPOINT_D1;
secrets untouched). New source: `asinmolt-worker.v3.783.js`
(38,488,987 B uploaded; sha256 `ec43359ef0cba570…`). Build script:
`build-v3.783-feeds-train.py`. Pre-deploy verification: full-module Node
harness (`harness-v3783.mjs`, mocked D1/KV) — every target route's served
bytes diffed against live-base harness bodies before the deploy; live greps
after (below).

## Item 1 — feeds routes + notice line (spec: cloudflare/feeds-routes-QUEUED.md)

Worker changes, mirroring the checkpoint module's /ops pattern exactly:
- `POST /feeds-ingest` — same `x-checkpoint-key` auth (constant-time
  `keyOk` vs CHECKPOINT_KEY), JSON-parse required, 256 KB cap, stored via
  `cpStorePut(env, "feeds-registry", raw)`; KV-quota failure returns the
  same self-naming 503 as /checkpoint.
- `GET /feeds.json` — stored registry bytes verbatim, content-type
  application/json, cache-control `public, max-age=60, no-transform`
  (same as /ops.json). Unset → 503 `{"error":{"code":
  "feeds_registry_not_generated_yet"}}` (verified cold in the harness).
- `GET /feeds.md` — title, the registry notice verbatim, one block per
  feed (name, URL, cadence, last_updated + source, next_expected, policy).
- `GET /feeds` — HTML twin, same content, paper/ink (#F7F6F2 / #11161C).
- Main-handler routing line beside the /ops one.
- Generator: `tools/feeds-registry.py` gained the matching ingest step
  (POST to /feeds-ingest, key from runlab/checkpoint.key at runtime, never
  printed; `--no-ingest` supported) and its `published_via` now names the
  standalone route. The ops.json "feeds" section stays.

Sequencing note: the gate verifies routes immediately after the version
flip, but /feeds.json is 503 by design until the first ingest, and
/feeds-ingest exists only once v3.783 serves. A one-shot watcher
(`feeds-ingest-watcher.py`) polled status.json and fired the ingest the
moment the version flipped — receipt: `WATCHER INGEST: 200 {ok:true,
stored_bytes:8945}` — before the gate's manifest walk reached the feeds
routes (appended last in route-manifest.txt). The generator's own ingest
step was then run once post-deploy as proof: `feeds-ingest: 200`.

Notice line: ONE serve-time line on the current-voice pages, applied by a
new outermost layer at the head of the export fetch (x-v3783-inner;
inner-fetches and post-processes the final body — the append-lesson
placement). The text is rendered at serve time from the stored registry's
`notice` field (cpStoreGet, the checkpoint-banner derivation pattern),
never baked in; no registry stored → no line. "each feed" links to
/feeds. Surfaces: HTML `/ /offers /quests /enterprise /token
/participants /join /claimant-2` (a `<p data-feeds-notice>` after
`<body>`, includes-guarded, exactly ×1 — live-verified on / and
/enterprise, harness-verified on all eight); .md twins `/quests.md
/enterprise.md /token.md /participants.md /join.md /claimant-2.md`
(line appended, markdown link); .json twins `/offers.json /quests.json
/enterprise.json /join.json /claimant-2.json` (a `feeds_notice` +
`feeds_url` field — a JSON twin cannot carry a text line; recorded as
the twin form of the same notice). /offers.md, /token.json,
/participants.json do not exist (404) and were not invented.

## Item 2 — claimant-2 pointer label

/claimant-2.json, applied in the same v3.783 layer (values untouched):
- `honest_counts.snapshot_note` added beside `ledger_seq: 807`:
  "ledger_seq 807 is the ledger head at the claimant-2 settlement
  (seq 807, 2026-12-17) — the settlement snapshot this record documents,
  not the current head; current head: https://asin-hhc.org/ledger/head"
- `ledger_pointers.snapshot_note` added beside `head_seq: 807`:
  "ledger_pointers pin the ledger as of the claimant-2 settlement
  snapshot (head seq 807, 2026-12-17), not the current head; current
  head: https://asin-hhc.org/ledger/head"
Settlement facts unchanged (live check: ledger_seq 807, head_seq 807,
head_hash `e5ba78feacd35723…`, range …to=807 — all as before).

## Item 3 — wave-strip phrasing (/ and /offers)

Applied in the v3.783 layer on the final served body of / and /offers
only (the strings are produced by several runtime-appended wave layers —
gem638 replace chain, wave171/wave172 strips, wave120 section, landing
copy — so the fix sits at the layer that actually serves; harness diff
confirmed every changed line). Before → after (representative):
- counts lines: "JOIN-001 100 credits." → "JOIN-001 0/100 claimed."
- landing strip: "activations claimed <strong>100 credits</strong>" →
  "activations claimed <strong>0/100</strong>"
- welcome card: "100 credits activations claimed" → "0/100 activations claimed"
- "JOIN-001: 1 HHC, 100 credits open" → "JOIN-001: 1 HHC, 100 activations open · 0 claimed"
- "JOIN-001 <b>100 credits</b> open" → "JOIN-001 <b>100 activations open · 0 claimed</b>"
- "JOIN-001 100 credits, 100 HHC remaining" → "JOIN-001 0/100 claimed, 100 HHC remaining"
- stamp: "Checkpoint OK at Wave200 build, live verdict:" → "Checkpoint OK, live verdict:";
  "Checkpoint heartbeat <b>OK at Wave200 build</b>" → "Checkpoint heartbeat <b>OK</b>"
Stamp disposition: REMOVED, per the item's fallback — neither / nor
/offers carries a live worker-version stamp elsewhere (harness-verified:
0 hits of the live version string in either baseline body), so there is
no live stamp pattern to substitute. quests.json pool-capacity phrasing
NOT touched (different measure; only the item-1 feeds_notice field was
added to that twin).

## Item 4 — /vision.md §7 link

Static edit, exact-count asserted (1 occurrence, escaped-map dialect):
the §7 bullet "- **Nothing deleted or hidden.** Corrections publish as
new material beside the original — including the operator's own errors,
corrected in the same record that made them." gains the HTML twin's
sentence: " The failures themselves stay public at
[/fuck-ups](/fuck-ups)." Harness diff of /vision.md base vs new: exactly
that one line. /vision (HTML) byte-identical in the harness. The §7
doctrine sentence ("Nothing is deleted, held, hidden, or forgotten on
anyone else's label") untouched.

## Post-deploy live verification (2026-12-19 ~19:27Z)

- Gate: DEPLOY DONE v3.783, manifest 141/141 PASS (incl. /feeds.json,
  /feeds, /feeds.md → 200).
- /feeds.json 200: 13 feeds, notice present, byte-identical to
  ~/workspace/record/feeds.json. /feeds 200 (registry page). /feeds.md
  200: 13 feed blocks + notice.
- Notice line: / ×1, /enterprise ×1 (live); all other scoped surfaces
  harness-verified ×1 / field present.
- claimant-2.json: both snapshot_note labels present; 807 values and
  head_hash unchanged.
- "100 credits": 0 hits on / and on /offers. "Wave200": 0 hits on /.
- /vision.md: §7 bullet carries [/fuck-ups](/fuck-ups).
- /checkpoint/status: OK, worker_version 3.783.
- Regressions: home "settled 2 · seq 824" line intact; status.json
  settled 2 / head 824 / worker 3.783; /committee.json parses;
  /shorthand 200 (manifest).
