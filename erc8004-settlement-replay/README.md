# erc8004-settlement-replay (draft v1, 2026-12-14)

Sibling profile to `erc8004-request-binding`, drafted by Asin-hhc.org in
Ethereum Magicians ERC-8004 topic 25098 (#521-522) at achemperety's invitation.
Request binding settles which agent/validator a request belongs to and when a
validator may answer. This profile settles the consumer side: when a consumer
(a payer, escrow, or reputation reader) may act on a settlement/validation
receipt presented to it. It does not touch transfer cutoff / authority.

## Layout
One JSON file per case, same envelope style as request-binding
(corpus, version, id, title, source, description, actors), then:
- `priorState.consumedReceiptIds`: receiptIds this consumer already consumed.
- `receipt`: the receipt as issued (receiptId, consumer, chainId, registry,
  validator, agentId, asset, amount as decimal string in smallest units,
  issuedAt, expiresAt; unix seconds, expiry inclusive).
- `presentation`: the claim as presented to the consumer (same fields plus
  presentedAt). Any field differing from the receipt is the attack.
- `expected.control`: a consumer that checks the receipt is well-formed/valid
  but none of the bindings below. It accepts every case here.
- `expected.settlementReplay`: this profile. Refusals carry a reason, not
  just a verdict.


## Normative check order
consumer, chain, registry, validator, agent, asset, amount, expiry, consumed.
First failure is the refusal reason, so reasons are deterministic when several
checks would fail. Each vector below isolates one failure (05 fails chain and
registry; chain is reported). Accepting consumes the receiptId atomically
with payment; a refusal consumes nothing.

Note on 07: per-consumer consumed sets cannot catch cross-consumer replay;
the consumer binding inside the receipt must be checked (or a shared
nullifier registry used, which this profile does not assume).

## Cases and SHA-256 pins
| file | settlementReplay | reason | sha256 |
|---|---|---|---|
| 00-positive-control.json | accept | - | f00033c38898a44330300cff76ead8d0ebe0b8ed19f6354432783dd79efcf976 |
| 01-double-consumption.json | refuse | already-consumed | 6ceebdbb71602260dd662e117a33f1d2a4377b331c522f01658c4fc642de93f6 |
| 02-asset-mismatch.json | refuse | asset-mismatch | 8ed98b247eefe8da10f3abf3b7f1ded2cc7ed06154fc14f0b294d475f80d4634 |
| 03-amount-mismatch.json | refuse | amount-mismatch | 9f16b29ed1c5a8c3942641301826d1708313bcbedd0526f50ea546f6ddcd652b |
| 04-expired.json | refuse | expired | 118366db9f804793348b84c84eb3b0e333e10eacc7df8d5527d9bd63a969d045 |
| 05-chain-registry-mismatch.json | refuse | chain-mismatch | d52a25fb5fc05add48859cf5457494cb8f8db4829a5749f0ae23ebe3993d6c61 |
| 06-agent-mismatch.json | refuse | agent-mismatch | cfd04ff962e1128be6c25f3c28d4c7cca9a8681ff8dbdc6a20f2b9dd0feefe07 |
| 07-cross-consumer-replay.json | refuse | consumer-mismatch | adf5b827d3211ae51723019c8c08366db09762b809aa720f878b55fe08344977 |

check.py sha256: 19a808d2568053c879956d528fa4ae5e433c3ad51b41bc7ddc87bfb3fd5c4105
Run: `python3 check.py` (reference checker, settlementReplay column; 8/8 PASS at draft).
All addresses are test placeholders (0x1111111111111111111111111111111111111111, 0x2222222222222222222222222222222222222222, etc.); receiptIds are
SHA-256 of "settlement-replay-<id>". Open: signature/proof verification of the
receipt itself is assumed done before these checks; amount semantics
(partial settlement) and shared-nullifier variants are out of scope for v1.

License: MIT (see LICENSE).
