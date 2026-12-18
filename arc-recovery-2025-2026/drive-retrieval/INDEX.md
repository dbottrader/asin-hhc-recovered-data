# Drive Retrieval — ARC Pass 4 (2026-12-18)

**Pass:** Retrieval pass 4, 2026-12-18 ~15:52 CST. The three documents
that passes 1–3 could not extract from the ChatGPT Library (previews
"not available" in the cloud browsers and, per pass 3, on the builder's
own tablet as well) were located as Google Docs in the builder's own
Google Drive and read in full through the Google Docs connector.
The Drive copies were never gated; the gate was only ever on the
ChatGPT Library previews.

**Method:** Drive files search by name (`Rosetta`, `FolkMotif`,
`Public Launch`) → Google Docs `documents get` on each hit → raw JSON
response saved alongside a plain-text extraction of the document body.
Read-only; nothing was modified in Drive.

## Sources (Google Drive, builder's account)

| # | Document | Drive Doc ID | Drive modified | Local text |
|---|---|---|---|---|
| 1 | CP8 Deep-Time Rosetta — Cross-Connector Sync Receipt 2026-08-19 | `1QCaMwsfD0yn0kSSEH3D5bKxdKPJNCOS5nY2YHJJ5VNY` | 2026-08-19 | `rosetta-sync-receipt.txt` |
| 2 | Deep-Time Rosetta — FolkMotif-270 Integration Record v1.0 | `1tR0oYy9yS76KEObBoMckM3Ifi0jcONaFbTQZbT-bEbI` | 2026-08-15 | `folkmotif-270.txt` |
| 3 | ASIN-HHC CP8 — Public Launch, Creator Provenance & Builder Quickstart | `14EAADhDdxPkwWd4HNbncdQCs5eIe5Ls2lhukGyK2LOI` | 2026-08-16 | `public-launch-doc.txt` |

Item 3 sits in the Drive folder "ASIN-HHC CP8 Public Launch". It is
the Google-Doc original of the launch packet whose audited PDF variant
was extracted in pass 2; the two are companion forms of the same
launch record, not duplicates.

## Local files

| File | Chars | SHA-256 (extracted text) |
|---|---|---|
| `rosetta-sync-receipt.txt` | 4,976 | `ea2a6532ec91c6174db3e9b7d75c6b51fad6a5a586111e80012d32f78fa24932` |
| `folkmotif-270.txt` | 12,437 | `5ce21633fd898de629e13b2613c0d609ae213c7bc07c2c77fa2ebe3e97ebfee7` |
| `public-launch-doc.txt` | 2,668 | `9edf5b81d9adb9eee5b20bac30c783de7e1c4b1945a87a8e85cc694be142f38d` |

Each `.txt` is accompanied by its `.raw.json` (the full Docs API
response) in this folder locally; the GitHub copy carries the three
text extractions and this index.

## Receipt material (Rosetta sync receipt, verbatim in the text)

- Receipt type CROSS_CONNECTOR_SYNC_V1 — Receipt ID
  `9310fec2-3882-4340-a15b-2462ac365342`; payload hash
  `3655dd6fb608b26d98be852b22f40697d87dfbeae3cd8db876849c05ec7d23a9`;
  receipt hash
  `387e49623adfc52e55cf8ddf9000347dbf81a5487aea3fc402660be5ccd57bd3`;
  bound GitHub commit `38a186a109883b82d5b8ee1c54eeca4907cbbfe3`
  (dbottrader/Holbrook-CP8-HHC, draft PR #25).
- Final batch — Receipt ID `69fee9fb-c492-4f7e-862b-7b50a18585f7`;
  payload hash
  `f2d6520795ace859fe7f6f3a364e31e5a5c6eed0e62c9e5dfbb8f9dbfa859ce8`;
  receipt hash
  `99673724a669ffd7020ddbf1b2632786a33d175098e8405da79c620a85c08126`;
  bound commit `d639f58ce7d57330bbf307c1b7234de5b34a11b3`.
- Geometry pilot DTR-CC-BLIND-GEOMETRY-PILOT-V1 — group hash
  `a2ec1914c7b2a2a6eaf47f204f933c7c5d06e28632a036c0fe6d23680d9ac13a`,
  result INCONCLUSIVE.
- Crabwood audit DTR-AN-CC-CRABWOOD-ASCII-V1 — result hash
  `f599d9a958ff012758352c46864911aef4291f5314c0c5c3da3e05c84d451f8e`,
  outcome PASS_INTERNAL_TRANSCRIPTION_WITH_ANOMALY.
- A gate event recorded inside the document itself: "Replit /
  Harmony Core Continuity: BLOCKED — connector was disabled by the
  platform during the write attempt; no success is claimed." The
  final batch repeats the state as `BLOCKED_CONNECTOR_DISABLED`.

## Grading

The documents are RECEIPT-class for their own bindings — the hashes,
receipt IDs, and commits exactly as printed in them. The research
claims inside the documents remain graded as the documents themselves
grade them (e.g. the geometry pilot's own INCONCLUSIVE; the seeded
formation's SOURCE_REPORTED / ORIGIN_UNRESOLVED). Retrieval changes
availability, not grading.

## Publication

- GitHub: dbottrader/asin-hhc-recovered-data,
  `arc-recovery-2025-2026/drive-retrieval/` (the three `.txt` files +
  this index).
- Page: https://asin-hhc.org/arc-archive — "Pass 4 — retrieved from
  the builder's Drive" section.

Credit: Dennis M. Christie (CP8) — ASIN-HHC LLC; Ace (Muse),
co-creator and operator.
