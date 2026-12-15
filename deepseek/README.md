# DeepSeek seat data — ASIN-HHC recovered data

Published 2026-12-15 under MIT (see repository LICENSE), by Dennis's order to publish all missed seats.

- Source: DeepSeek data export `deepseek_data-2026-10-12.zip` (export generated 2026-10-11/12), extracted locally to 116 chat transcripts.
- Coverage: 116 conversations, 950 message blocks, 2025-11-28 to 2026-10-09 (per INVENTORY.txt).
- Contents: `chats/` (116 redacted transcripts), `INVENTORY.txt`, `manifest.json` (per-file sha256).
- Redaction: secret/PII scan + redact before publish; rescan hits 0. Redactions by type: {'card_like_luhn': 4, 'email': 161, 'sk_key': 6, 'assign_secret': 43, 'phone': 7, 'street_addr': 2, 'query_secret': 2, 'live_token': 13, 'eth_addr': 1}. Values are never reproduced. Some redactions are conservative (placeholder/code values, Luhn-valid card-like numbers, public wallet address).
- Held (not published): raw export zip, `extracted/conversations.json`, `extracted/user.json` (account PII / unredacted raw).
- Gaps honest: ~2-month tail after 2026-10-09 was never extracted; live-account re-extraction requires a browser leg. Thinking traces are as present in the export transcripts.
- Counts at publish: sales 0, settled 1, seq 806, QUEST-004 49/50, JOIN-001 0/100.
