---
id: ops-feed-refresh
title: OPS FEED refresh — regenerate asin-hhc.org/ops from live sources (30m)
enabled: true
mode: task
schedule:
  kind: interval
  timezone: America/Chicago
  at: 2026-12-17T20:13:57
  every: 30m
metadata:
  tags: [cron:automatic-interval-anchor]
  originating_chat_context_json: '{"chat_id":"5ae664b1-fa7e-4e91-898d-04785d7978f5","origin_provider":"main","chat_kind":"direct","event_kind":"message","require_mention":false,"device_id":"bfd125259daea535"}'
  presentation_locale: en-US
---
Regenerate the OPS FEED (Dennis 2026-12-17 20:06 CST — the no-human-bridge fix). Run exactly: `python3 ~/workspace/tools/ops-feed.py` via exec (allow up to 120s; the script fetches live sources with curl, writes ~/workspace/record/ops-feed.json, and POSTs the identical bytes to https://asin-hhc.org/ops-ingest, which the worker serves at /ops, /ops.json, /ops.md). Success = script prints "sections ok: True" and "ingest: 200". On success stay silent — no report. On any failure (a section ok:False, ingest non-200, script error), retry once; if it still fails, report the failure once with the script's own error line. Never hand-edit the feed values — the feed is machine-generated from live sources only.
