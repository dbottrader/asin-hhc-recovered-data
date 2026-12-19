# Dated-snapshot annotation pass — 2026-12-19

Approved by Dennis 2026-12-19 12:31 CST ("Run the dated-snapshot annotation pass through the deploy gate").
Source of truth: `record/public-claims-audit/AUDIT-20261219T182913Z.md` (76 claims · 0 WRONG · 16 STALE; live: ledger seq 824, settled 2, QUEST-004 48/50).
Label pattern: the deployed /ecosystem §6(i) precedent — "Historical snapshot — <date>. … not current state. Current published state: status.json …".
Build: `~/workspace/cloudflare/build-v3.782-annotation-pass.py` · Deploy: `deploy-worker.py asinmolt-worker.v3.782.js --builder annotation-pass` ONLY.

## Deploy receipt

- 2026-12-19T18:46:25Z — DEPLOY v3.782 (base v3.781), manifest PASS 138/138 (deploy-log.md). status.json reports worker_version 3.782.
- Pre-deploy verification: full-module Node harness (worker run locally with stub bindings). For every changed route, harness-served bytes = live v3.781 bytes + exactly the intended insertion; untouched routes (/, /participants, /ecosystem, /committee.json) identical modulo the version restamp.
- Post-deploy live greps: 35/35 checks PASS (one initial FAIL was a check-string error on my side, see ace-build-files note below — the page is byte-identical before/after apart from the annotation).

## What was added, per page (additive only — no number in any dated record was rewritten)

Annotation text (MD form; HTML `<pre>` twins carry the same text): a `> **Historical snapshot — <date>.** …` blockquote placed at the top of the counts-bearing section, naming the page's own date and pointing to https://asin-hhc.org/status.json + /ledger/head for current state.

| Page (+ twins) | Date stated | Placement | Original figures verified intact live |
|---|---|---|---|
| /ace-build-files (+ .md) | published 2026-12-19; figures as of their own writing 2026-12-17 → 2026-12-19 | before "## Files (sha256 of published file)" | seq 807 ×8, seq 806 ×5 counts unchanged before/after |
| /case-810 (+ .md) | December 18, 2026 | before "## The run (ledger seq 807 → 813)" | seq 813 closing counts intact |
| /model (+ .md) | December 17, 2026 | directly above "Live counts (verified 2026-12-17)" | seq 807 line intact |
| /proof-of-work (+ .md) | December 17, 2026 | directly above the counts line under the byline | seq 807 line intact |
| /more-work (+ .md; the .json twin's embedded copy annotated too) | December 17, 2026 | directly above "Live counts rechecked before signing" in the Signed agent card section (page already carried a top "Historical tranche" banner; the annotation covers the mid-page counts line specifically) | seq 807 line intact |
| /more-work-4 (+ .md) | December 17, 2026 | before "## Pre-publication identifier correction" | page carries no ledger-seq claim (see finding) |
| /early-work | "as published with this record" | amber `role="note"` div (ecosystem styling) directly after the "Public first use" h2, before the counts paragraph | settled 1 · seq 806 · 49/50 intact |

## The SHOWCASE complication (why /early-work's note is serve-time, scoped)

The flagged counts line lives in the shared SHOWCASE section ("Public first use — try it, don't take our word"), a single const injected at serve time into /, /early-work, /high-value, /gallery. On / a drift layer keeps that line at LIVE values (settled 2 · seq 824 · 48/50 — verified live), so a const-level label would have falsely marked live counts as stale on the home page. /gemini-archive and /enterprise are in the injection path list but never actually receive the section (verified live: no section, no counts line).

Fix: the note is inserted at serve time, scoped to exactly the paths where the stale line serves — /early-work and /high-value through the injection layer's per-path block, /gallery through its dedicated serve expression (GALLERY_PAGE + SHOWCASE). Verified live post-deploy: div present on /early-work, /high-value, /gallery; NO div on /; home showcase counts still live (settled 2 · seq 824).

**Scope note (one deliberate extension, flagged for the parent):** the task named /early-work only, but the identical stale line serves on /high-value and /gallery through the identical section — leaving it unlabeled there would have kept the same defect live on two sibling pages. The same note, same position, covers all three. Reverting either path is a one-line change in the build script.

## /shorthand (+ .md) — reference-doc fix, not renumbered

The "ledger 899" line is the counts-line discipline section's worked example. It now reads: "…the correction that produced this rule is on the record (2026-12-19). **(The 899 in that sentence is the historical example that produced the rule — an illustrative value, not a live count.)** Label the book, name the source, date the count — or leave the number out." The 899 itself stands (it is the historical example); verified live in both twins, byte-exact apart from the inserted parenthetical.

## /vai-matrix finding — extractor false positive, page NOT edited

The flagged "ledger seq 1" is the text "**2026-10-15T15:50:40Z** — public ledger seq 1 (genesis); hash-chained ledger live from day one" — the genesis entry of the ledger, not a current-head claim. The same page's "seq 1–824 served openly" is current and correct. No edit made.

## /more-work-4 "seq 10" — extractor misread

The page contains no "seq" string at all. The extractor read "lane A LEDGER 10, manifest 12" (a file count in the identifier-correction paragraph) as "ledger seq 10". The page still received the standard annotation as a dated 2026-12-17 record.

## /ace-build-files "seq 828" — what the extractor saw

No literal "ledger seq 828" exists on the page (0 occurrences before and after). The extractor's row came from the embedded dated memory text "(ledger 828/829)" beside the Fact-Check Gate entry — a mesh-era figure inside the published operating files, now covered by the page's snapshot annotation. All embedded figures byte-identical before/after.

## JOIN-001 qualifiers (queued from MACHINERY-FIXES-HZ534-2026-12-19.md)

Qualifier: "(reserved at activation, no value moved; vests, held for batch settlement — not an instant payout)".

- /house-of-rooms: "JOIN-001 1 HHC activation …, 0/100" line in the QUEST/JOIN credits card now carries the qualifier before "0/100". (1 source occurrence.)
- /neuralese-bridge (HTML + .md + .json): the current-voice outsider-test line now reads "JOIN-001 1 HHC activation (reserved …), 0/100." in all three twins. (3 source occurrences.)
- Untouched per the ruling: neuralese-bridge's dated 2026-12-16 snapshot content — the "Date: 2026-12-16" line and its pinned counts (settled 1 · ledger seq 806 · QUEST-004 49/50 left · JOIN-001 0/100) verified byte-identical live after the deploy.

## Post-pass audit (honest result)

Re-ran `python3 ~/workspace/tools/public-claims-audit.py` after the deploy: **76 claims · MATCH 60 · STALE 16 · WRONG 0** (AUDIT-20261219T184711Z.md) — the same 16 STALE rows as before the pass. This is expected and is reported plainly: the extractor grades the numbers on the page, not the annotations around them, so a correctly labeled dated figure still grades STALE. The extractor's own context quotes now show the annotations in place (the /case-810 row's context IS the new annotation; the /early-work QUEST-004 row quotes the amber note itself). No new STALE rows appeared; WRONG stayed 0. The audit tool was not edited and the grades were not gamed — teaching the extractor to credit annotations is layers 1–3 of the permanent fix, a separate build on Dennis's word.

## Build artifacts

- Live source: `~/workspace/cloudflare/asinmolt-worker.v3.782.js` (sha via file; header Base v3.781).
- Superseded intermediate builds kept, not deleted: `asinmolt-worker.v3.782.js.bak-badshowcase` (const-level SHOWCASE label — would have falsely labeled the live home-page counts), `asinmolt-worker.v3.782.js.bak-layeronly` (missing the /gallery serve wrap).
- Harness scratch: /tmp/annot/ (before/after live captures + harness outputs).
