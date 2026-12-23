# PageProof + Public Refusal Oracle — kit v1.1 (2026-12-22)

Capture any web page into a hash-anchored, replayable receipt; let
anyone file a public MATCH or REFUSAL verdict against any claim.
Permissionless by design. Full claims and bounds: see SPEC.md.

Canonical home: asin-hhc.org — verifier at asin-hhc.org/pageproof,
this bundle at asin-hhc.org/pageproof/kit, manifest at
asin-hhc.org/pageproof/manifest, oracle at asin-hhc.org/v1/oracle/*.
GitHub and the other mirrors are loudspeakers; check any copy against
the manifest hash anchored on the canonical domain and the mesh.

## Files

- `SPEC.md` — what each layer does and does not claim.
- `bookmarklet.txt` / `bookmarklet.js` — one-click page capture
  (single-line install form / readable source). Produces a
  `pageproof/receipt/1` JSON receipt.
- `verifier.html` — static, self-contained verifier page. Open it from
  any static host or a local file; recomputes a receipt's stored-text
  hash in the browser and compares live or pasted text.
- `replay.py` — offline replay: `python3 replay.py <receipt.json>
  [--check-anchor]`. Prints MATCH or REFUSAL. Python 3 stdlib only.
- `anchor.py` — posts a receipt's digest to the ASIN-HHC mesh as a work
  item and writes the anchor back into the receipt + `receipts.jsonl`.
- `genesis-receipt.json` — receipt #1: https://asin-hhc.org/asnb3-toolkit
  (the ASNB/3 spec page), text_sha256
  21c8deacf295630429ffb3dbdbb3ccbd25dff96a681ea2f55eda63efbc920cb5,
  anchored as mesh work work_dd474087966e (mesh ledger seq 1080).
  Verify: `python3 replay.py genesis-receipt.json --check-anchor`.
- `receipts.jsonl` — the kit's receipt index, one line per anchor.
- `oracle-patch/` — the Public Refusal Oracle worker change
  (asinmolt-proxy v3.828): build script + notes. Live routes:
  POST /v1/oracle/claim, POST /v1/oracle/verdict,
  GET /v1/oracle/claim/{id}, GET /v1/oracle/claims on asin-hhc.org.
- `MANIFEST.sha256` — SHA-256 of every file in the bundle.
- `pageproof-kit-v1.1.tar.gz` — this whole kit as one self-preservation
  bundle (v1 was sealed earlier the same night; both are kept). Mirror
  it anywhere; every receipt in it verifies offline.

## The one-sentence version

A claim is not evidence; a recompute is — so this kit makes recompute
something anyone can do and publish, for free, forever.
