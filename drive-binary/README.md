# Gemini Drive binary — redacted manifest + safe text (2026-12-14)

Scope: `google-ai-backup-2026-12-12/files/` top-level + `files/docs-binary/` recursive.
Excludes audio/gdocs-json/docs-json (published separately in this repo).

- Total inventoried: 376 files, 390777269 bytes
- Publishable redacted text in this package: 100 files, 5007451 bytes
- Held (manifest-only, originals NOT published): 276 files — archives, images, media, PDF/DOCX originals, large corpora, filename-flagged, and any file with secret-pattern hits. See MANIFEST.json hold_reasons per file.
- Scan: filename + content pattern scan (email/phone/SSN/card-like/private-key/API-key-like/bearer/credential-assignment/JWT), counts only in MANIFEST.json, no secret values. Text extracted from text/code/html/json, DOCX XML, PDF strings, archive member names + bounded text members. Images/video/audio were NOT content-scanned and are held.
- Redaction: emails/phones and any secret patterns replaced in published text; published copies rescanned. Drive file-ID prefixes stripped from names; original sha256 in MANIFEST.json anchors each original.
- Honest limit: pattern scan is not proof of absence of PII/secrets (e.g. names, addresses, obfuscated keys, image text). Held originals need visual/manual review before any raw release.

License: MIT (ASIN-HHC recovered data).
