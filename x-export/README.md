# X data export — redacted publish (2026-12-15)

Dennis ordered publish-all 2026-12-15. MIT. Source: X archive
`twitter-archive-2026-10-15.zip` extracted under `~/workspace/x-data-export`.

## Published
Dennis's own posts/activity text in `data/` (tweets, tweet-headers, likes,
follower/following lists, Grok chat items, community-note ratings, and small
non-sensitive activity files), after secret/PII redaction. Large files are
split as `*.partNN.txt`; concatenate in order to restore the redacted file.

## Held manifest-only (not published)
- **DM contents and headers** (`direct-messages*`, `direct-message-*`,
  `message-event.js`, DM media): third-party private conversations — privacy
  of others. Manifest entries only.
- **Account PII / profile / device / ad-targeting files** (account, email,
  phone, IP audit, device tokens, personalization, ads, profile, SSO, etc.).
- **Binary media** (tweets_media, grok_chat_media, profile/DM media) and the
  X archive viewer assets: manifest-only with per-file sha256.
- Raw zip and prior inventory files: manifest-only.

## Manifest & redaction
`manifest.json` = summary counts. `manifest-files.partNN.jsonl` = one JSON
object per source file: path, bytes, sha256, disposition, reason, redactions.
Redacted types (values never reproduced): {"email": 29}.
Total redactions: 29. Rescan of published tree: see record.

Source files: 7497; published source files: 33;
held manifest-only: 7464.

Honest counts: sales 0, settled 1, seq 806, QUEST-004 49/50, JOIN-001 0/100.
