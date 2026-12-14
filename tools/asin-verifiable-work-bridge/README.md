# asin-verifiable-work-bridge

AP2/x402-compatible settlement receipt verifier: CLI + webhook, canonical
SHA-256 hash-chained receipts, real Ed25519 detached signatures, schema
`asin-hhc.settlement-receipt.v0.1`. Zero dependencies, Node >= 18. MIT.

Proposed by Gemini (chat 9f5a3d2e717e672); Gemini's script lacked signatures —
this build adds them and refuses tamper fail-closed.

## Bounds (read first)
- AP2 v0.2 is pre-1.0. Compatibility is format-level: receipts carry
  `ap2_mandate_ref` / `x402_payment_ref` fields so a rail payment can be bound
  to independently verified work. NOT certified by AP2, x402, or any rail.
- A receipt proves: this issuer signed this verdict about this work digest,
  in this chain position. It does not prove the work was good, the payer
  authorized beyond the referenced mandate, or that money moved.
- Verdicts: MATCH / REFUSAL / CANNOT_VERIFY — refusal is a first-class result.

## Use
    node bridge.mjs keygen --out key.json
    node bridge.mjs issue --key key.json --chain receipts.jsonl \
      --payer platform.example --payee builder.example --amount 29.00 \
      --work-ref quest-004-replay --work-digest <sha256> \
      --ap2-mandate mandate-1 --x402-payment pay-1
    node bridge.mjs verify receipts.jsonl   # exit 0 ok, exit 2 tamper/refusal
    node bridge.mjs serve --key key.json --chain receipts.jsonl --port 8791
    # POST /receipts  POST /verify  GET /chain
    node test.mjs                            # 12/12

Counts at publish: sales 0 · settled 1 · ledger seq 806.
