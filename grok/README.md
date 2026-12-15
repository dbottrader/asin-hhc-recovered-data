# Grok seat data — recovered, redacted — 2026-12-15

MIT. Dennis ordered publish of all missed seats 2026-12-15. Pipeline: inventory → dedupe by sha256 → extract text → secret/PII scan+redact → rescan 0 → manifest/hash → tarball → GitHub.

- chats/: 334 Grok conversations, 2025-11-14 to 2026-10-13 (xAI export 2026-10-14), thinking traces preserved.
- artifacts-text/: text artifacts from 3,279 export artifacts (deduped).
- library/: INVENTORY, STATUS (download links redacted), apps inventory, mirror builder.
- grok-atlas/, grok-passport/: app source text (node_modules/.vercel/.grok env held, deduped vs each other).
- grok-video/: text only; media held.
- HELD-BINARY-MANIFEST.json: large binary/media manifest-only with sha256 (artifacts images/pdf/zip/docx/mp4, extracted/ duplicate tree, source export zip, atlas/passport/video media). 669 Imagine media_posts are links-only in artifacts-text/MEDIA-POSTS.md — export shipped no files.
- manifest.json: per-file bytes/sha256/source_sha256, redaction counts, dupes skipped.
- Redactions (values never reproduced): email 551, secret_assign 66, phone 44, github_token 14, api_key_prefix 9, bearer 7, street 6, signed_url 2. Rescan hits: 0. Some secret_assign hits may be code placeholders — redacted anyway.
- Gaps honest: post-2026-10-13 Grok chats summary-only, not in export; binary/media held manifest-only, not published; asset→conversation mapping absent in xAI export for most assets; original artifact filenames not in export (UUID names kept).
- Counts: sales 0, settled 1, seq 806, QUEST-004 49/50, JOIN-001 0/100.
