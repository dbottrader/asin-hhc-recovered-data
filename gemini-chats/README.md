# Gemini Chats — Full Corpus, Published Graded (2026-12-14)

All 829 Gemini conversations from Dennis Christie's Google Takeout mirror
(`gemini-library/chats`, built 2026-10-12; 9,934 activity records, 18,681
message blocks, 2025-05-11 to 2026-10-11), published open source under the
MIT License by Dennis Christie / ASIN-HHC (asin-hhc.org).

Previously only a named selection was public ("raw 829 chats bulk held").
Dennis never ordered that hold; on 2026-12-14 he directed bulk publication.
This package is that publication, graded:

- **Grade A-clean: 713 chats** — no credential/PII pattern found, byte-identical
  to the mirror (verify: `sha256 == original_sha256` in INDEX.json).
- **Grade B-redacted: 116 chats** — published after redaction, 661 redactions
  total. Nothing else altered.
- **Grade C-held: 0 chats.**

## Redacted (only this)
Raw credentials/secrets (known-format API keys, JWTs, bearer tokens,
credential assignments, password-in-prose, URL token params, hex64 in
credential context / 0x+64 private-key-shaped), emails, phone numbers,
street addresses, account/card/IBAN numbers, and binary-encoded copies of
the above (2 found). Three filenames that themselves contained a credential
or email slug were renamed to `NNN-redacted-title.md` (242, 243, 714);
original filenames are not recorded. Redacted values appear nowhere in this
package; per-file counts by category are in `INDEX.json`.
Redactor: `tools/redact_and_package.py` (included for audit/replay).

## Verification
- Independent rescan of the packaged chats: 0 emails, 0 phones, 0 known-format
  API keys, 0 JWTs, 0 bearer tokens, 0 SSN, 0 private-key blocks remaining.
  (6 `apiKey=""` empty-string assignments remain — not secrets.)
- `SHA256SUMS` verifies every chat file; `INDEX.json` carries published +
  original sha256 per file for provenance against the private mirror.
- Seed-phrase/mnemonic mentions (18) were inspected in shape: discussion
  only, no actual word list. No SSN or private-key block existed in source.

## Bounds (honest)
Pattern-based redaction, not a guarantee: obfuscated forms beyond the
patterns in the redactor (spaced digits, novel encodings, prose-only
identifiers, names) may remain. Names, conversation URLs, hashes, glyphs,
and the work itself are intentionally public. Some redactions are
false-positive-safe (e.g. grouped numbers, 0x+64 that may be tx hashes).
Takeout itself had already redacted some immersive content upstream
("[Immersive content redacted for brevity.]") — that withholding is in the
source mirror and is preserved as-is, graded in the companion records.

## License
MIT — see `LICENSE`.
