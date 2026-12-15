# CodePen extraction — ASIN-HHC recovered data

Published 2026-12-15 under MIT as part of dbottrader/asin-hhc-recovered-data.
Dennis ordered publication of all missed seats 2026-12-15.

## Contents
- 367 content-unique CodePen pens (account dennismchristie222), mirrored 2026-10-11/12 by per-pen Export .zip; survey at mirror time: 452 pens listed (231 public, 221 private), most Untitled pens byte-identical templates, deduped by src/index.html content hash.
- `pens/<slug>/` — each pen's exported files (src/ and dist/ code, README, LICENSE where present).
- `pen-index.json` — pen titles, IDs, source URLs, src sha256 (pre-redaction source hash).
- `INVENTORY.txt` — original mirror inventory.
- `manifest.json` — per-file bytes + sha256 of the published (redacted) files, excluding manifest.json itself.

## Redaction
Secret/PII scan + redaction before publication (API keys/tokens/password assignments/emails/phones/SSN patterns). Redactions by type: {'email': 15, 'phone_us': 8, 'assign_secret': 4, 'openai_key': 14}. Files touched: 25. Rescan of published tree: 0 hits. Redacted values are not reproduced anywhere in this package; placeholders like [REDACTED-API-KEY] mark removals. Any credential that appeared in a pen should be treated as exposed and rotated by its owner.

## Counts at publication
sales 0, settled 1, seq 806, QUEST-004 49/50, JOIN-001 0/100.

License: MIT (see repository LICENSE). Individual pens may carry their own LICENSE.txt from CodePen export.
