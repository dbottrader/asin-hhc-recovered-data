---
id: self-claims-audit
title: Self-claims audit — MEMORY/topic claims vs live truth (6h)
enabled: true
mode: task
schedule:
  kind: interval
  timezone: America/Chicago
  at: 2026-12-19T18:19:00
  every: 6h
metadata:
  originating_chat_context_json: '{"chat_id":"5ae664b1-fa7e-4e91-898d-04785d7978f5","origin_provider":"main","chat_kind":"direct","event_kind":"message","require_mention":false,"device_id":"bfd125259daea535"}'
  presentation_locale: en-US
---
Run the self-claims audit: `python3 ~/workspace/tools/self-claims-audit.py` (allow up to 120s; it fetches asin-hhc.org/ops.json + status.json fresh and diffs status/count/completion claims in ~/MEMORY.md and ~/memory/topics/*.md against live values and record receipts; output lands in ~/workspace/record/public-claims-audit/SELF-LATEST.md).

Reporting rule (Dennis 2026-12-19 standing rule, AGENTS.md): if the tool reports STALE/WRONG=0, stay silent — the run ends with no chat report. If any STALE or WRONG is found, report each one by name in the run's final message: file, line number, the claim as written, and the live/record value that contradicts it. Also append a dated note of the findings to the daily memory file (~/memory/<today>.md). Do NOT edit MEMORY.md or the topic files from this job — corrections are main-session work; this job only detects and names drift. If the live fetch fails (tool exit 2), retry once; if it still fails, report the fetch failure once with the tool's error line.

CONFIRMATION SCAN (added 2026-12-20, Dennis's order "You fix the code" — the sycophancy guard): also run `python3 ~/workspace/tools/confirmation-scan.py`. It scans the thread mirror for assistant replies that confirmed a Dennis factual assertion with an agreement opener and no cited check (graded UNVERIFIED_CONFIRMATION, appended to ~/workspace/record/confirmation-scan-ledger.jsonl). If the scan reports new_hits > 0, name each new hit in the run's final message (user claim + assistant opener + reply latency) alongside any STALE/WRONG findings, and append them to the daily memory note. If new_hits = 0 AND STALE/WRONG = 0, stay silent as above.

COMMS STATE (added 2026-12-20, committee audit convergence — the pre-answer gate's truth table): also run `python3 ~/workspace/tools/comms-state.py` to regenerate ~/workspace/record/comms-state.json from Gmail (inbound/send counts per party in ~/workspace/tools/comms-parties.json; never hand-edit the output). If it exits non-zero, name the failure in the run's final message alongside any other findings. A party whose inbound_count rises above 0 (a first-ever reply) is real traction: name it in the report even if everything else is silent.
