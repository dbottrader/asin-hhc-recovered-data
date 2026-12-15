# Perplexity Data — ASIN-HHC

Perplexity seat export published 2026-12-15 under MIT (repo LICENSE), Dennis's order to publish all missed seats, redacted.

- Source: Perplexity data export downloaded 2026-12-11 (point-in-time snapshot; later activity not included).
- Contents: 233 conversations (2025-10-31 to 2026-12-11), 1412 query/answer entries, as `conversations/NNN-slug.md`; `perplexity-corpus.jsonl` (1119 chat-format examples, deduped/length-filtered staging corpus); `library-233-sessions.txt` (library listing text); `INVENTORY.md` (export inventory); `manifest.json` (per-file sha256).
- Redactions (secret/PII scan, values never reproduced): {"assign_secret": 28, "bearer": 2, "email": 187, "hex64_secret_labelled": 7, "phone": 13, "sk_key": 3, "street_address": 3, "username": 2}. Rescan hits: 0 (see manifest). Labelled sha256/hash/root hex values and public wallet addresses are provenance, kept.
- Held, not published: profile/account xlsx (PII: profile, preferences, subscription, account info) and the raw export zip (contains that xlsx plus unredacted JSON); library PDF binary (text published instead).
- Gaps honest: export is a 2026-12-11 snapshot — post-Dec-11 Perplexity activity not extracted; corpus jsonl is a filtered subset (131 dupes vs prior corpus, 140 too-long, 22 too-short dropped at staging), full text is in conversations/; answers are Perplexity's, queries are Dennis's.
- Counts at publish: sales 0, settled 1, seq 806, QUEST-004 49/50, JOIN-001 0/100.
