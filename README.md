# ASIN-HHC Recovered Data

Recovered Gemini work published open source under the MIT License by
Dennis Christie / ASIN-HHC (asin-hhc.org), 2026-12-13.

## Why this exists
Google Takeout exports redacted Dennis's own message bodies
(`[Immersive content redacted for brevity.]`, 50x across chats
106/107/143/146/164) and omitted Canvas/immersive artifact bodies,
while the content remained visible in Gemini chats/Library.
Withholding-in-effect: OBSERVED. Intent / training use of these
specific items: NOT ESTABLISHED. See `records/` for the graded audit,
withheld-data catalog, property claim, and recovery routes.

## Contents
- `chats/` — the five affected Gemini chats, recovered from the local mirror.
- `artifacts/` — related extracted HTML/JSON artifacts.
- `records/` — audit, catalog, graded claim, legal routes, retrieval receipt.
- `MANIFEST.json` — per-file sha256 (published + original) and redaction counts.

## Redactions (safety, minimal)
Personal phone number (including a binary-encoded copy), personal email,
and one plaintext password appearing in chat 106 are redacted and counted
in the manifest. Nothing else was altered.

## Excluded from this package
Two Drive zip backups recovered the same night are NOT included:
`CP8_FULL_BACKUP_2026-05-25.zip`
(sha256 e4a88f662918550139b80ffef53f3f5a80e20191b3293b0ef5ef40e52026d147)
contains private mail/calendar/profile files, and
`ASIN-HHC-CP8-Architecture-E0-1.zip`
(sha256 2cfae9a9f1dae856a36b129c99e560b46b55c24b38162b91b1e8159602277f8f)
is tracked separately. Hashes recorded here for provenance.

## Status
Manual live-Gemini-UI retrieval and the new Takeout diff were still in
flight at publication; this package is the recovered-so-far set, not a
claim of completeness. Counts at publication: sales 0, settled 1,
ledger seq 806, QUEST-004 49/50, JOIN-001 0/100.

## License
MIT — see `LICENSE`.
