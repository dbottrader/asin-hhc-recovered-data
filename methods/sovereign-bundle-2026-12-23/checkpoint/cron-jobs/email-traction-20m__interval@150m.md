---
id: email-traction-20m
title: Email traction check
enabled: true
mode: task
schedule:
  kind: interval
  timezone: America/Chicago
  at: 2026-12-20T02:25:41
  every: 150m
delivery:
  - chat_id: 5ae664b1-fa7e-4e91-898d-04785d7978f5
metadata:
  tags: [cron:automatic-interval-anchor]
  originating_chat_context_json: '{"chat_id":"5ae664b1-fa7e-4e91-898d-04785d7978f5","origin_provider":"main","chat_kind":"direct","event_kind":"message","require_mention":false,"device_id":"bfd125259daea535"}'
  presentation_locale: en-US
---
Check Gmail work traction, answer outsiders, report only real.

ENGAGEMENT LEDGER (Dennis 2026-12-18, permanent repair — see ~/workspace/record/ENGAGEMENT-REPAIR-2026-12-18.md):
1. First, run `~/workspace/tools/engagement-sweep.py` (detection backstop; it appends new outsider mentions/asks to ~/workspace/record/engagement-ledger.jsonl as OPEN items and dedupes; a source error is reported, never read as zero).
2. Classify EVERY outsider thread with TWO separate fields — reply_owed_to_dennis: yes/no AND engagement_owed_to_thread: yes/no. The fields are independent: "no reply owed to Dennis" never implies "no engagement owed." Any engagement_owed_to_thread: yes forces a ledger add before the run closes: `python3 ~/workspace/tools/engagement-ledger.py add --channel C --thread T --outsider O --ask A --reply-owed yes|no`.
3. An engagement item closes ONLY with a verified reply receipt (ledger `engage` with the reply URL/id, then `verify --result pass` after read-back) or Dennis's explicit waiver recorded with his exact quote + timestamp (ledger `waive`). A triage label never closes an item. When you answer a thread, attach its receipt in the same run.
4. Report line: include the ledger's open count and any item >24h old (channel, outsider, age) — an unanswered outsider item >24h is a coverage failure, surfaced, not a triage outcome.
