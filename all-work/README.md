# ASIN-HHC all-work public package — 2026-12-17

Originating author and project architect: Dennis M. Christie (CP8).

Pertinent ASIN-HHC work, scrubbed in place and published as one hash-manifested package. Site index: https://asin-hhc.org/all-work · Machine index: https://asin-hhc.org/all-work.json

## Exact contents

- `chats/` — 761 scrubbed Gemini chats of 829 local (619 ASIN work/mixed + 142 substantive other not ASIN-labeled; 582 clean, 179 mixed with personal passages scrubbed in place). 68 excluded: 11 purely personal / personal-risk non-work + 57 tiny assistant/non-work. 761 + 68 = 829.
- `canvas-deep-early/` — 391 text/html/code/md bodies (canvas-93: 93; canvas/library extraction runs: 65; deep-research-md: 14; gems: 24; early 2025-09/10: 195) plus REPORT-B.md, MANIFEST-B.json, TITLE-INVENTORY-B.md, BINARIES-B.md.
- `specs-legal-visual/` — 6 staged specs/runs (NCEA v0.7, HOS Control Signal Chain, 3 CP8 phi JSONs, CRYPTO primitives) plus REPORT-C.md and MANIFEST-C.json.
- Named items already public in existing repos are listed in REPORT-C.md and TITLE-INVENTORY-B.md, not duplicated. Existing public repos: https://github.com/dbottrader/asin-hhc-recovered-data · https://github.com/dbottrader/asinmcp

## Exact bounds (MISSING means only these)

- Legal standalone files not found after search: Sworn Evidentiary Affidavit; FTC/State AG Regulatory Complaint (standalone name/exact); Formal Notice of Dispute and Demand Letter to Google LLC; Legal Hold and Spoliation Warning.
- ASIN_HHC_Golden_Ratio_Certificate_2025-10-21_v2.pdf and INIT_DEPLOY_BRIDGE_NODES_IBM_GEMINI_FASTAPI: no standalone file found after search; referenced in chats.
- The reported 340 Canvas title list is not local (no title-level list in searched roots); the 93 extracted bodies and 65 further extraction-run bodies are in this package.
- Private voice archive held, not published raw. Binaries noted in BINARIES-B.md are not in this text tarball.

## Screening

Pattern screening and in-place redaction for credentials, private links, contact/identity/financial identifiers, provisional shapes, and personal health/kids/financial passages. Final rescreen 2026-12-17: 0 email, phone, SSN, JWT, known API key, bearer token, private-key block, private link, provisional shape, street address, card/account shape, credential assignment, DOB, private-key-context hex, seed-phrase label, or personal-financial term; all files valid UTF-8. Remaining generic word hits are technical "diagnostic(s)" and crypto/report "custody". Regex screening is not a certification against novel PII in prose.

## Verify

`MANIFEST.json` lists path, bytes, and sha256 for every file in the package except itself. Recompute sha256 per file and compare.

## Publication status

Public interim on Hugging Face (Denniscp8222/ASIN-HHC-Code-Corpus) because GitHub returned HTTP 429 in this task — a hard stop, no GitHub requests or pushes were made after it. GitHub push to dbottrader/asin-hhc-recovered-data under `all-work/` is pending the limit lifting; chunk manifests are prepared locally.
