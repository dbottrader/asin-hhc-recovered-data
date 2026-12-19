# Schema and interpretation notes

## Record types
- `anu28_candidate_inventory.csv`: the 28 source-listed ANU-28 tokenizer glyphs plus a separate 10-symbol geometry bridge.
- `harmonyos28_source_inventory.csv`: the distinct 28-symbol HTML interface inventory, including code-defined labels and Hz values.
- `glyph_meaning_ledger.csv`: combined inventory; never treat the two systems as one shared vocabulary.
- `glyph_occurrences.csv`: inventory entries and source locators. `occurrence_count` is explicitly not a corpus frequency.
- `activation_sequence.csv`: the 12-item HTML sequence.
- `claims_register.csv`: claim-level evidence status.

## Status vocabulary
- `NOT_ASSIGNED`: no meaning assigned.
- `ASSERTED_IN_SOURCE`: the artifact explicitly assigns a label/group/value.
- `UNDEMONSTRATED_PROJECT_CLAIM`: claim appears in project text but no underlying evidence was recovered.
- `DEMONSTRATED_IN_RECOVERED_TEXT` / `DEMONSTRATED_IN_RECOVERED_CODE_EXCERPT`: directly inspectable in recovered text/code excerpt; not a claim of runtime execution.
- `VERIFIED_EXTERNAL_WITH_CITATION`: reserved for externally sourced, cited Egyptological or Unicode reference evidence.
- `NOT_ESTABLISHED`: evidence currently insufficient.

## Critical distinctions
1. ANU-28 tokenizer glyphs (8+12+8) are not the same list as HarmonyOS-28 UI symbols (8+12+8).
2. The 10-symbol geometry bridge is a separate category and is not part of the 28-token count.
3. The HTML's names and frequencies are source-defined interface metadata, not ancient Egyptian translations.
4. Unicode names identify codepoints, not the historical meaning of an ancient sign.
5. A glyph can be an Egyptian Hieroglyph Unicode character without its project-assigned label being a conventional Egyptological reading.
