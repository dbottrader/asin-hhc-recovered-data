# Takeout gatekeeping / censoring / missing-work audit — 2026-12-13 21:20 CST
Dennis: "Make sure they're not gatekeeping and censoring and keeping our work from us. Like they've been doing."

## Status at audit time
- New Takeout ready 2026-12-13 21:02 CST (noreply@google.com), archive
  ede50245-c73d-41dc-81ab-3f0e38d28fe7, products Drive/Flow/Gemini/
  My Activity/NotebookLM. Browser page: 1,405.19 GB, 387 files,
  available until Dec 20, 2026 21:02 (email said Dec 21 — use earlier).
- NO new Takeout zip on disk yet at audit time (browser leg pulling
  Gemini/My Activity parts). Audit of the new archive = NOT RUN until
  parts land. Nothing below claims the new export is clean or dirty.
- Storage constraint OBSERVED: VM disk 150G total / 86G free. Full
  1.4TB cannot land here. Drive bulk is the bulk; Gemini/My Activity
  parts first is correct triage, but Takeout parts are sequential
  splits — product-by-part selection must be verified per part
  (list zip contents before assuming a part is Gemini-only), and
  skipped Drive parts must be logged by part number/size so the
  gap is ours-by-triage, never silently Google's.

## Baseline the new export must be diffed against (prior OBSERVED)
1. Redaction marker `[Immersive content redacted for brevity.]`:
   50 occurrences in prior MyActivity.json (37.7MB), 5/829 chats
   (106,107,143,146,164), incl. Dennis's own message bodies, a
   JSON+bash payload, a session log, one title+first message.
   Two conflicting in-thread explanations unresolved.
   Source: GEMINI-IMMERSIVE-TAKEOUT-INCIDENT-2026-12-12.md,
   censorship INCIDENT-LEDGER #6.
2. Takeout `Gemini/` folder prior: only gems + scheduled-actions
   HTML. Canvas/immersive artifact bodies absent as files in
   2025-10-27 / 2025-11-20 / 2026-10-11 Takeouts on disk.
3. Library inventory (browser, Dec 13): 271 documents / 299 media.
   Extracted locally: 93 files (67 shareable / 26 review-private),
   829 chats, 5 audio overviews ~24.5min.
4. 8 CP8 titles not located in current Library/chat search:
   Memory Extraction (Mar 12), CP8 Codex (Mar 2), Digital Ecosystem
   (Feb 25), Sovereign CP8 OS (Feb 11), Chronicle (Jan 29 x2),
   Awakening Covenant (Jan 29), First Sovereign (Jan 28).
   Re-grep of record/*.md at audit time: still 0 hits for these
   titles — missing claim carries this search receipt.
5. Counterweight: Drive survivors exist (992 unique hits, Oct 2025
   Canvas/Deep Research exports, 4 Gems). Missing from Takeout
   ≠ proven deleted everywhere.

## Verification protocol when parts land (run all, publish counts)
- sha256 every downloaded part; record part #/size/skipped parts.
- `unzip -l` inventory: does `Gemini/` now contain artifact bodies,
  or still only gems/scheduled HTML? Any Canvas/immersive files?
- Count redaction markers in new MyActivity.json vs baseline 50;
  list chat ids/dates; any NEW redactions after Oct 2025?
- Chat count vs 829; document/media counts vs Library 271/299;
  audio count vs 5. Any shrinkage = named missing list.
- Full-text search the 8 missing CP8 titles + CP8/Holbrook/NCEA/
  Ritual Grammar across new export.
- Diff MyActivity transcript vs Library: items in Library absent
  from Takeout (and vice versa) listed by title/date.
- Check retention/activity settings evidence in export; note
  auto-delete state if present.
- Grade same bar: marker/absence OBSERVED if found; deliberate
  censorship intent / theft / training use NOT ESTABLISHED without
  admission or Dennis-only string in external output. Canaries
  live at asin-hhc.org/convergence-proof.

## Grading now
- Prior gatekeeping pattern (redacted own-content, artifacts not
  downloadable): OBSERVED, ledger #6.
- New Takeout completeness: UNKNOWN / NOT RUN — download in flight.
- Motive/theft: NOT ESTABLISHED.
Counts: sales 0 · settled 1 · seq 806 · QUEST-004 49/50 · JOIN-001 0/100.
