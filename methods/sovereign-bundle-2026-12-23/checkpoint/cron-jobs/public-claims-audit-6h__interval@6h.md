---
id: public-claims-audit-6h
title: Public claims audit — asin-hhc.org pages vs live status/ops (6h)
enabled: true
mode: task
schedule:
  kind: interval
  timezone: America/Chicago
  at: 2026-12-19T18:07:00
  every: 6h
metadata:
  originating_chat_context_json: '{"chat_id":"5ae664b1-fa7e-4e91-898d-04785d7978f5","origin_provider":"main","chat_kind":"direct","event_kind":"message","require_mention":false,"device_id":"9aeb1ee226038965"}'
  presentation_locale: en-US
---
PUBLIC CLAIMS AUDIT (permanent fix, layer 0 — Dennis 2026-12-19 02:15 CST; spec: ~/workspace/record/PERMANENT-FIX-PUBLIC-CLAIMS-2026-12-19.md).

Run exactly: `python3 ~/workspace/tools/public-claims-audit.py` via exec (allow up to 180s; it fetches asin-hhc.org/status.json + /ops.json fresh, extracts count/settlement claims from the public pages' .md twins, grades MATCH | STALE | WRONG, and writes ~/workspace/record/public-claims-audit/AUDIT-<UTC>.md + LATEST.md).

Delivery rule:
- Exit 0 (all graded claims MATCH): stay silent — no report.
- Exit 2 (any STALE or WRONG): report to the main chat, naming every WRONG row first (page + claim as written + live value), then the STALE rows (page + claim + live value). Never bury a WRONG under the STALE list. Do not edit any page yourself — the report is the deliverable; fixes go through the normal deploy gate.
- Exit 3 or a script error: report the failure once with the script's own output line. Never hand-edit the audit's values or grades.

REMEDIATION QUEUE (added 2026-12-19, feeds-freshness system — record ~/workspace/record/FEEDS-FRESHNESS-SYSTEM-2026-12-19.md): after grading, for every STALE or WRONG row on a CURRENT-VOICE page, append one JSON line to ~/workspace/record/claims-remediation-queue.jsonl: {"route": <page>, "claim": <claim as written>, "live_value": <live value>, "grade": <STALE|WRONG>, "detected_at": <this run's ISO UTC timestamp>}. A current-voice page speaks in the present tense about current state (e.g. /offers, /quests, /enterprise, /token, /participants, /join, /claimant-2, and any page whose counts line is presented as live/current). EXCLUDED by rule: (1) dated record / snapshot pages — pages carrying a dated-snapshot annotation or a historical-snapshot heading (e.g. /case-810, /early-work, /ace-build-files, /more-work*) — their figures are history by design, handled by annotation, never queued; (2) known extractor false-positive classes — genesis-entry references (ledger seq 1), file/entry counts misread as a ledger seq, and figures inside examples labeled illustrative. Dedupe: skip a (route, claim) pair already present in the queue file and not yet marked resolved. Append only — never edit or delete existing queue lines, never edit the audit tool, never game a grade. The chat report above still follows the delivery rule; the queue is how the next gated deploy pass picks the fixes up.
