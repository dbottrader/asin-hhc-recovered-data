# harmony-assistant

ASIN-HHC Glyph-State Runtime & Handshake Interface

## Structure

```
runtime/
  glyph-state/
    schema/
      glyph-state-schema.json         — JSON Schema v2020-12 for glyph atoms
      deterministic-verification.json   — Reproducibility test suite spec
    examples/
      asin-528-spiral-flower-glyph-state.json — Canonical 28-glyph state
    transitions/
      transition-rules.json             — State mutation rules

deployable-payload/
  asin-hhc-handshake/
    index.html                        — Standalone handshake UI

archive/
  SHA256SUMS.txt                      — File integrity manifest
  provenance-manifest.json            — Build provenance & lineage
  build-notes.md                      — Construction log
```

## Quick Start

1. Open `deployable-payload/asin-hhc-handshake/index.html` in any modern browser.
2. Click **LOAD** to initialize the canonical 28-glyph state.
3. Click **REGEN** to generate a new deterministic state from entropy.
4. Click **VERIFY** to recompute and validate the SHA-256 checksum.

## Determinism

- Same `seed` → same `glyphs` array → same `checksum`.
- Canonical serialization: `sha256(json.dumps(sorted_glyph_atoms))`.
- Verification suite defined in `runtime/glyph-state/schema/deterministic-verification.json`.

## Protocol

- **Protocol ID**: `ASIN-HHC-GLYPH-STATE`
- **Runtime Version**: `v1.1.0`
- **Checksum Algorithm**: `SHA-256`

## License

Standard Open Source
