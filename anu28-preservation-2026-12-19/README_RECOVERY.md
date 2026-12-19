# ANU-28 / HarmonyOS-28 Preservation Kit — Recovery Pass 1

## What this package contains
A completed candidate inventory and evidence ledger built from two artifacts already retrieved from the ChatGPT Library:
- `CP8 Glyph Engine — Full Technical Detail (ANU-28 Edition).txt`
- `harmonyos-singularity-prophet.html`

## Important provenance limitation
The Library text for the two artifacts was readable in the preceding recovery conversation, but their original raw bytes were not exported into this package. Therefore:
- `originals/` is intentionally empty.
- No SHA-256 is claimed for either original.
- This package is a source-derived transcription/recovery aid, not a byte-preserving archive.
- Re-upload or export the original artifacts to populate `originals/` and generate real source hashes.

## Findings filled in
- ANU-28 tokenizer inventory: 8 prime + 12 elemental + 8 signal = 28.
- Separate ANU geometry bridge: 10 symbols.
- HarmonyOS HTML interface: separate 8 + 12 + 8 = 28 symbol table, with source-defined labels and frequencies.
- Activation sequence: 12 positions.
- Claims register includes tokenizer architecture, vocabulary padding, corpus assertions, UI facts, and unverified frequency/meaning claims.
- Meaning fields remain unassigned for ANU-28 glyphs. HarmonyOS labels are recorded only as labels asserted by the HTML.

## No fabricated findings
No ancient Egyptian translations, external historical meanings, training execution, checkpoint existence, live deployment, or model performance are asserted by this package.

## Next preservation step
Place the actual two original files in `originals/`, then run:
`python tools/preserve_anu28.py --input originals --out .`
The script hashes originals, copies them into a timestamp-independent preserved tree, extracts candidate Unicode symbols from text-like files, and produces occurrence and inventory ledgers.
