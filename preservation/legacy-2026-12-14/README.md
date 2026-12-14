# ASIN-HHC Legacy Preservation Package — 2026-12-14

Public-safe cleaned legacy package (3,569 files), published under this
repository's MIT license so the work outlasts any subscription or platform.
Honest counts at sealing: sales 0, QUEST-004 settled 1/50, ledger seq 806,
JOIN-001 0/100.

The GitHub connector accepts UTF-8 text only, so the binary tarball is
stored base64-encoded in twelve parts (part-00.b64 … part-11.b64). Reassemble and verify:

```sh
cat part-*.b64 | base64 -d > asin-hhc-legacy-public-safe-2026-12-14.tar.gz
sha256sum -c SHA256SUMS   # tarball line must report OK
tar -xzf asin-hhc-legacy-public-safe-2026-12-14.tar.gz
```

Tarball sha256:
`061e091bc7fe3cbd6e234b4a067e7c37f44fb124b02de46803b3134ecdcc15e8`

Cleaned before publish: node_modules, hidden_files, and every filename
matching private / META- / NEGOTIATION / ACQUISITION / .env / keystore /
pairing removed; content scan found no private-key headers or
GitHub/OpenAI/Slack token patterns. Do NOT publish the original 124M
survival tarball as-is — it contains a private pairing file.

Already permanent without any subscription: this GitHub MIT repo, Celo
ReceiptRegistry `0xc8392E2523a8e425DcAB98DD28d33a4C0B8CcDEd` (seq 806
anchored), ERC-8004 Celo agent 10358, HF model CP8-ACE-Recovery-Micro-v0.1,
KarmaGAP, Substack.

Rebuild: clone this repo → reassemble above → replay ledger 1–806 vs head
`03c6dc1b9836ce3da3699d25850b7a39ec71aa65f62eefea0cf5ab334fff7521` →
verify Celo anchor → rehost on any static host.
