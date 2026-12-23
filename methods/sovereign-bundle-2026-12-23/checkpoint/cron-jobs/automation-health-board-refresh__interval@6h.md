---
id: automation-health-board-refresh
enabled: true
owner: space:automation-health-board
execution:
  kind: space_action
  slug: automation-health-board
  action: refreshSnapshot
  args: {}
mode: task
schedule:
  kind: interval
  timezone: America/Chicago
  at: 2026-11-05T10:07:30
  every: 6h
metadata:
  tags: [cron:automatic-interval-anchor]
  originating_chat_context_json: '{"chat_id":"5ae664b1-fa7e-4e91-898d-04785d7978f5","origin_provider":"main","chat_kind":"direct","event_kind":"message","require_mention":false}'
  presentation_locale: en-US
---
Invoke the web artifact's published scheduled action and retain its run history.
