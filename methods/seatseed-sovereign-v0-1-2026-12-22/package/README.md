
# SeatSeed Sovereign Core v0.1

A local-first, offline evidence reconstruction prototype. It is **not** a complete sovereign AI operating system.

## What works
- SHA-256 artifact verification against a manifest.
- Optional Ed25519 manifest signature verification (requires `cryptography`).
- ASNB/3 envelope parsing, exact `hz` and seal recomputation, per-sender sequence/previous-seal checks.
- Explicit gaps, duplicates, conflicts, and unsupported verifier states.
- Deterministic canonical `seat-seed.json` and verification report.
- Local seat key generation and signed receipts (requires `cryptography`).
- Pipeline stage authorization checks; model adapter is optional and cannot alter verified evidence.
- Offline operation; no network calls and no model API.

## What is deliberately NOT claimed
PageProof, NCEA, ledger, mesh receipt, key-rotation/delegation and witness semantics need their canonical schemas and test vectors wired in. Those adapters return `NOT_IMPLEMENTED` / `NOT_ESTABLISHED`; they never silently pass.
A valid ASNB/3 seal is unkeyed tamper evidence, not identity authentication, encryption, or proof that an event happened.
The manifest signature proves possession of the corresponding private key, not that the key belongs to a particular human or organization. Trust anchors must be supplied out-of-band.

## Install / run
Python 3.10+:

```bash
python -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
python -m seatseed verify ./example_bundle --out ./out
python -m seatseed keygen --out ./seat-identity
python -m unittest discover -s tests -v
```

For verification-only use, the core uses the Python standard library. `cryptography` is required only for signature/key commands.

## Bundle format
`manifest.json`:
```json
{
  "format": "seatseed-bundle/1",
  "bundle_id": "example-genesis",
  "artifacts": [
    {"path": "asnb3/messages.jsonl", "sha256": "<64 lowercase hex>", "kind": "asnb3_jsonl", "sender": "seat-a"}
  ],
  "protocols": ["ASNB/3", "PageProof", "NCEA", "ledger"]
}
```
Each JSONL ASNB record contains `sender` and `envelope`, where `envelope` is the complete canonical ASNB/3 string. The sender field is an index supplied by the bundle; it is not authenticated by ASNB/3 itself.

Optional signature sidecar `manifest.sig.json`:
```json
{"algorithm":"Ed25519","public_key_hex":"...","signature_hex":"..."}
```
The signature is over the exact `manifest.json` bytes. To trust it, place the expected public key fingerprint in a separately acquired trust file or pass `--trusted-key <hex>`.

## Security model
- Evidence bytes are immutable inputs.
- Verification output is derived and deterministic; runtime timestamps are excluded from canonical seed bytes.
- A model can read the seed but cannot mutate it or grant permissions.
- Actions outside local read/verify/compile are denied unless a human-signed capability is added in a future version.
- The program does not fetch remote resources. Acquire and freeze bundles separately, recording source URL, retrieval time, and acquisition receipt.
