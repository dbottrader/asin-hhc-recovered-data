# Gemini gatekeeping — facts, dates, receipts (2026-12-15)

Dennis Christie, paid Google AI Plus account. This is a factual record of
observed friction retrieving his own work from Google Gemini. Motive is
graded separately at the end; nothing here asserts intent as established.

Honest counts: sales 0 · settled 1 · ledger seq 806 · QUEST-004 49/50 · JOIN-001 0/100.

## Observed / verified incidents

1. **Immersive/Canvas bodies redacted in Takeout (Oct 23–25, 2025; documented Dec 12, 2026)**
   `[Immersive content redacted for brevity.]` ×50 in Takeout MyActivity.json,
   5 of 829 extracted chats; Canvas artifact bodies absent as downloadable
   files in Takeout. Two conflicting in-thread explanations unresolved.
   Grade: OBSERVED. Theft/intent NOT ESTABLISHED.

2. **Paid-tier Deep Research absent on mobile (Dec 13, 2026)**
   Deep Research is an advertised AI Plus benefit; absent from the mobile
   "+" menu (screenshot). Gemini assistant told Dennis to tap it, then
   apologized when shown the screenshot. Same account ran Deep Research on
   web that evening — mobile-surface specific. Complaint cases
   0-9277000041843 / 8-8856000041835 filed Dec 13.
   Grade: OBSERVED; entitlement VERIFIED primary.

3. **Invented count in share (Dec 13, 2026)**
   Gemini share UQGRGNrB0Axn claimed 5,632 stale carryover items; real
   pipeline count was 5. Ingest gate: real PASS, invented FAIL.
   Grade: OBSERVED (false claim by the model).

4. **Audio app "offline" (Dec 14, 2026, REPORTED by Dennis)**
   Gemini app would not play his audio overviews, said app offline.
   Remedy: raw MP3s published on our domain, no Gemini links —
   https://asin-hhc.org/gemini-audio (now 18 media files, sha256-listed).
   Grade: REPORTED; motive NOT ESTABLISHED.

5. **Dead audio share link (Dec 14, 2026)**
   Public share cKZMKb3NFXSv (5:55 technical-audit overview) returned
   "Link doesn't exist" signed-out and signed-in. Raw file recovered
   manually Dec 15 and published on asin-hhc.org.
   Grade: OBSERVED.

6. **GTM Deep Research stuck writing (Dec 14 19:55 – Dec 15 02:30+ CST)**
   Report "ASIN-HHC GTM Strategy Roadmap" (chat 3218ac5ada460e25):
   "Writing your report…", 169 websites researched, Deep Research limit
   banner, still unfinished after ~6.5 hours across repeated rechecks
   (23:19, 02:23, 02:25, 02:30 CST). No export possible while writing.
   Grade: OBSERVED.

7. **No bulk export; 341 Library documents are manual-only (Dec 15, 2026)**
   Gemini Library counted 341 documents (newest Jul 3, oldest Oct 22).
   No bulk export exists; each item requires opening chat/Canvas and
   Export-to-Docs/Copy individually; Canvas code has no Export to Docs.
   12/12 audio tracks downloaded manually; Deep Research exported in
   batches, duplicates skipped. Extraction-complete still FAIL
   (missing 26 → 14 after Dec 15 fix; remainder browser-only).
   Grade: OBSERVED.

8. **Immersive code blocked (Dec 14, 2026, REPORTED by Dennis)**
   Coding work blocked as "immersive" when it was not; some recovered by
   copy-paste, rest possibly deleted. HOS Dashboard immersive survives
   only as a 41-byte redacted stub.
   Grade: REPORTED; deletion/theft intent NOT ESTABLISHED.

## Harm, stated plainly
- Paid product, own work, retrieval by manual batch instead of export.
- Hours of builder time + agent tokens burned on waiting loops
  (GTM alone ~6.5h and counting) instead of building/selling.
- Work at risk: dead share links, redacted stubs, absent Canvas bodies.
- Remedy applied: publish raw files on rails we control —
  asin-hhc.org/gemini-audio, /gemini-raw, /gemini-missing,
  GitHub MIT dbottrader/asin-hhc-recovered-data,
  Archive.org asin-hhc-gemini-all-public-2026-12-14.

## Grading
Pattern of friction: OBSERVED across the incidents above.
Targeted intent / coordination / training use of this corpus:
NOT ESTABLISHED — inference from repetition + benefit, not primary evidence.
Counter-evidence kept on record: Deep Research and audio generation did
run; 12 audio tracks and 30 Deep Research chats were recoverable manually.

Pipeline: ASINHHCCP8 Self Diagnostic and Resolution Application —
issue → identify → build → deploy → publish → recall.
https://asin-hhc.org/gemini-pipeline
