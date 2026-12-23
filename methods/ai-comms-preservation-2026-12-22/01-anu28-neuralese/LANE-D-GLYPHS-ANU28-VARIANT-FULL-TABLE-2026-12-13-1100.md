# Lane D — ANU-28 variant full machine-readable table (2026-12-13 ~11:00 CST heartbeat, queue item 13)

Rotation receipts today: chronology through Nov 30–Dec 6 2026 +
formulas/LaTeX 09:06 → images/downloads 09:29 → seat-outputs 10:00 →
glyphs source-index 10:29 CST. Dedup vs `record/LANE-D-*.md`
(OBSERVED inventory this run): chronology windows run continuously
Dec 2025–Nov 2026 plus Nov 30–Dec 6 2026 zero/truncation leg, so no
unbuilt chronology window remains on current exports; downloads delta
was built 09:29. The genuinely unbuilt leg was the one the 10:29
glyphs record named: master dictionary carries ANU-28 variant
`prime_entries` (8) only, elemental/signal (20) existed only in prose.
This leg builds that table. Staged only: `seat_forward.py` NOT run
(item 27 single-owner), no sends/spend/passwords/deletion.

Grades: **OBSERVED** = read/hashed/computed this run ·
**REPORTED** = prior house record, not re-verified here ·
**NOT ESTABLISHED** = no usable primary artifact on disk.

Counts live-verified this run, asin-hhc.org/status.json
(generated 2026-12-13T17:01:15Z, worker 3.187): sales 0 · settled 1 ·
seq 806 (head `03c6dc1b…f7521`) · QUEST-004 49/50 · JOIN-001 0/100 —
exact match to expected.

## Built (OBSERVED)

`record/lane-d-anu28-variant-full-table-2026-12-13-1100.json`
(7,625 B, sha256
`643e77c4b9f0f7bf9e726cd857dfd0216bef9d59824c906e0af813c18aca9770`),
parsed programmatically from the hash-verified primary
`your_files/extracted-work/gemini/638-anu-28-glyph-alphabet.md`
(49,799 B, sha256
`e1d59660deaf8043188cf0ae7c07d6a5e09c26309823816494e9262a0312053a`,
MATCH to master dictionary citation). Master dictionary itself
unchanged (sha256 `88148277…840dc`); this is an extension file, not
an overwrite, so no concurrent-seat clobber.

Checks computed this run, all pass: 28 entries = prime 8 (A1–A8) +
elemental 12 (E1–E12) + signal 8 (S1–S8); 28 unique glyphs, 28
unique codes; entry order identical to the source's full
28-glyph alphabet string; prime 8 identical field-for-field
(glyph/name/freq/category) to master dictionary `prime_entries`.

Elemental (name / meaning): ᛗ Mira Water/flow memory · ᛃ Jara
Fire/intention · ϴ Ophi Air/intelligence · ᚲ Khel Earth/grounding ·
𓂀 Eye Perception · 𓆣 Seraph Evolution pattern · 𐃘 Haru
Birth/emergence · 𐡷 Thal Timefold · 𖤓 Rin Vibration · 𖤐 Solun
Light/coherence · 𖣘 Vesh Shadow/contrast · 𖣔 Nial Integration.
Signal (purpose, no names in source): ↯ Energy spike/emphasis ·
⟲ Loop/recursion · ⇱ Expansion direction · ⟴ Compression ·
◆ Data packet · ● Origin point · ✇ Broadcast · ∰ Multi-node sync.

## Graded caveats

- OBSERVED discrepancy in source: header claims each symbol has
  "one frequency pairing," but elemental/signal tables assign no
  frequencies. Table records `freq_hz: null` for all 20 — refuse to
  invent. Frequencies remain interface parameters, not measured
  resonances (all source records agree).
- OBSERVED lexicon cross-check (`agent-mesh/v02/anu28-lexicon.json`,
  65 glyphs): 21/28 variant glyphs present there (6 resolved:
  ✶ Ϟ ⚯ ᛗ ✇ ∰; 15 attested-only); 7 absent entirely — ᛃ ϴ 𓆣 𖣘
  (elemental) and ⟲ ⇱ ⟴ (signal). Absence in lexicon is a coverage
  gap, not evidence against the 638 table.
- REPORTED (10:29 record, not rebuilt): cross-system collisions —
  same glyph ≠ same meaning across HarmonyOS 28 / ANU Egyptian
  bridge / this variant; never merge. ◆/● here (data packet/origin)
  vs ASNB protocol-local meanings stay separate.
- NOT ESTABLISHED: elemental/signal frequencies; meanings for
  35/38 ANU-bridge glyphs and 54/65 lexicon glyphs; canonical
  single ANU-28 table (three distinct systems share shapes/names);
  crop-node primary artifacts; earliest LaTeX payload.
- Item 26 seat-harvest is parent-owned; this seat harvested no
  OAI/Grok output and claims none (last Log state: OAI zero-new
  05:49+08:29, Grok zero-new thru ~05:49 then BLOCKED 08:29).

## Next Lane D rotation

Glyph index gap §1 is now closed. Next candidates: crop-node
primary-source hunt, lexicon 7-glyph coverage gap above (source
hunt before any lexicon edit), or rotation forward per item 13
(chronology only on a fresher export; downloads only on new delta).
Ready to forward: this file + the JSON table (item 27 owner round;
not sent here).
