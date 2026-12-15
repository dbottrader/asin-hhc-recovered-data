# Gemini extraction pipeline

MIT. ASIN-HHC — Dennis Christie / Ace. Published 2026-12-15.
Site: https://asin-hhc.org/gemini-pipeline · Raw data: https://asin-hhc.org/gemini-raw
Honest counts at publish: sales 0, settled 1, ledger seq 806, QUEST-004 49/50, JOIN-001 0/100.

Local program (Python stdlib only, runs on VM or VPS unchanged) that keeps
Gemini data extraction continuous instead of stalling on browser sessions:

1. Inventory census of local Gemini corpora
2. Ingest inbox / browser downloads — sha256, dedup, classify
   (known-id / audio / deep-research / canvas-immersive)
3. Secret/PII pattern scan — counts only, values never output, hits quarantined
4. Publish-staging tarball + manifest
5. Live-verify site / GitHub / Archive.org doors
6. Graded PASS/FAIL receipt — no fake done

Run: `python3 gemini-extraction-pipeline.py`
State: `~/workspace/record/gemini-extraction-pipeline/` (inbox/, publish-staging/,
quarantine/, receipts/, LATEST.md). Wired to a 30-minute continuous cron;
browser seat only for the receipt's `browser_only_next` ids. Anything downloaded
from signed-in Gemini is hashed, scanned, staged and receipted within one tick.

Test receipts 2026-12-15: compile PASS; run 2 = 6/7 PASS, 39 files staged,
0 quarantined, 6 live doors HTTP 200; run 3 idempotence PASS (0 new, 42 dup).
Honest FAIL remains: extraction-complete FAIL — 26 missing/unverified,
23 browser-only (Deep Research bodies, audio share, canvas bodies, CP8 titles).
Those bytes exist only in the signed-in Gemini web UI; this program guarantees
they are processed the moment they land, and reports the gap until they do.

sha256(gemini-extraction-pipeline.py) =
eae41efb3f56d14c59147c47f734bb8342f7b97c4dca8072656aeb79889cd638
