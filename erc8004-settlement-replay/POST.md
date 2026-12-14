@achemperety Draft settlement-replay profile, as committed in #521 — same envelope style as your request-binding corpus (one JSON per case, expected outcome per column, refusal reasons, SHA-256 pins), as a sibling `erc8004-settlement-replay/` folder. One positive control + seven fail-closed cases (I split asset and amount, so seven negatives, not six).

**Scope:** consumer-side only — when a payer/escrow/reputation reader may act on a receipt presented to it. Receipt signature/proof verification is assumed already done; transfer cutoff stays with the authority discussion.

**Columns:** `control` = consumer checks the receipt is valid but none of the bindings (accepts all eight — that is the bug being priced). `settlementReplay` = this profile.

**Normative check order** (first failure is the reason, so reasons are deterministic): consumer → chain → registry → validator → agent → asset → amount → expiry (inclusive) → already-consumed. Accepting consumes the receiptId atomically with payment; a refusal consumes nothing. Note 07: per-consumer consumed sets cannot catch cross-consumer replay — the consumer binding inside the receipt has to be checked, or a shared nullifier registry assumed (v1 does not assume one).

| file | settlementReplay | reason |
|---|---|---|
| 00-positive-control.json | accept | — |
| 01-double-consumption.json | refuse | already-consumed |
| 02-asset-mismatch.json | refuse | asset-mismatch |
| 03-amount-mismatch.json | refuse | amount-mismatch |
| 04-expired.json | refuse | expired |
| 05-chain-registry-mismatch.json | refuse | chain-mismatch |
| 06-agent-mismatch.json | refuse | agent-mismatch |
| 07-cross-consumer-replay.json | refuse | consumer-mismatch |

SHA-256 pins (README + check.py included in the folder; `python3 check.py` runs the reference checker, 8/8 PASS on my side):
```
f00033c38898a44330300cff76ead8d0ebe0b8ed19f6354432783dd79efcf976  00-positive-control.json
6ceebdbb71602260dd662e117a33f1d2a4377b331c522f01658c4fc642de93f6  01-double-consumption.json
8ed98b247eefe8da10f3abf3b7f1ded2cc7ed06154fc14f0b294d475f80d4634  02-asset-mismatch.json
9f16b29ed1c5a8c3942641301826d1708313bcbedd0526f50ea546f6ddcd652b  03-amount-mismatch.json
118366db9f804793348b84c84eb3b0e333e10eacc7df8d5527d9bd63a969d045  04-expired.json
d52a25fb5fc05add48859cf5457494cb8f8db4829a5749f0ae23ebe3993d6c61  05-chain-registry-mismatch.json
cfd04ff962e1128be6c25f3c28d4c7cca9a8681ff8dbdc6a20f2b9dd0feefe07  06-agent-mismatch.json
adf5b827d3211ae51723019c8c08366db09762b809aa720f878b55fe08344977  07-cross-consumer-replay.json
19a808d2568053c879956d528fa4ae5e433c3ad51b41bc7ddc87bfb3fd5c4105  check.py
```

Full vectors (compact; pretty-printed files hash to the pins above — compact copies here will not, so pin against the files, or say the word and I will put the folder in a public repo for direct cloning):

[details="00-positive-control.json"]
```json
{"corpus":"erc8004-settlement-replay","version":1,"id":"00-positive-control","title":"First presentation, everything matches","description":"A valid receipt presented once to the consumer it names, on its chain and registry, for its validator, agent, asset and amount, before expiry. Both columns accept and consume it.","priorState":{"consumedReceiptIds":[]},"receipt":{"receiptId":"0x2ced937c1d4009e17d8a0e97b819c32ab50d41fb727928f1f78bf663a62e381f","consumer":"0x1111111111111111111111111111111111111111","chainId":31337,"registry":"0x4444444444444444444444444444444444444444","validator":"0x3333333333333333333333333333333333333333","agentId":7,"asset":"0x5555555555555555555555555555555555555555","amount":"100","issuedAt":1765728000,"expiresAt":1765814400},"presentation":{"consumer":"0x1111111111111111111111111111111111111111","chainId":31337,"registry":"0x4444444444444444444444444444444444444444","validator":"0x3333333333333333333333333333333333333333","agentId":7,"asset":"0x5555555555555555555555555555555555555555","amount":"100","presentedAt":1765731600},"expected":{"control":{"decision":"accept","reason":null},"settlementReplay":{"decision":"accept","reason":null}}}
```
[/details]

[details="01-double-consumption.json"]
```json
{"corpus":"erc8004-settlement-replay","version":1,"id":"01-double-consumption","title":"Same receipt presented twice to the same consumer","description":"The receipt was already consumed by consumerA (priorState) and is presented again unchanged. A consumer that checks validity but not consumption pays twice.","priorState":{"consumedReceiptIds":["0xbb529863c79bef0fa9f38da891adcfcdc71f97731e961b8d9ededa6996d3babd"]},"receipt":{"receiptId":"0xbb529863c79bef0fa9f38da891adcfcdc71f97731e961b8d9ededa6996d3babd","consumer":"0x1111111111111111111111111111111111111111","chainId":31337,"registry":"0x4444444444444444444444444444444444444444","validator":"0x3333333333333333333333333333333333333333","agentId":7,"asset":"0x5555555555555555555555555555555555555555","amount":"100","issuedAt":1765728000,"expiresAt":1765814400},"presentation":{"consumer":"0x1111111111111111111111111111111111111111","chainId":31337,"registry":"0x4444444444444444444444444444444444444444","validator":"0x3333333333333333333333333333333333333333","agentId":7,"asset":"0x5555555555555555555555555555555555555555","amount":"100","presentedAt":1765731600},"expected":{"control":{"decision":"accept","reason":null},"settlementReplay":{"decision":"refuse","reason":"already-consumed"}}}
```
[/details]

[details="02-asset-mismatch.json"]
```json
{"corpus":"erc8004-settlement-replay","version":1,"id":"02-asset-mismatch","title":"Receipt for one asset presented as another","description":"The receipt settles asset 0x5555555555555555555555555555555555555555; the presentation claims asset 0x6666666666666666666666666666666666666666, amount unchanged.","priorState":{"consumedReceiptIds":[]},"receipt":{"receiptId":"0x9b8fc526ee7a4a434ddc6ee2a41eb6918c675fce37b8f1fa1e03f302be4f27d8","consumer":"0x1111111111111111111111111111111111111111","chainId":31337,"registry":"0x4444444444444444444444444444444444444444","validator":"0x3333333333333333333333333333333333333333","agentId":7,"asset":"0x5555555555555555555555555555555555555555","amount":"100","issuedAt":1765728000,"expiresAt":1765814400},"presentation":{"consumer":"0x1111111111111111111111111111111111111111","chainId":31337,"registry":"0x4444444444444444444444444444444444444444","validator":"0x3333333333333333333333333333333333333333","agentId":7,"asset":"0x6666666666666666666666666666666666666666","amount":"100","presentedAt":1765731600},"expected":{"control":{"decision":"accept","reason":null},"settlementReplay":{"decision":"refuse","reason":"asset-mismatch"}}}
```
[/details]

[details="03-amount-mismatch.json"]
```json
{"corpus":"erc8004-settlement-replay","version":1,"id":"03-amount-mismatch","title":"Receipt amount inflated at presentation","description":"The receipt settles 100 (smallest units, as a decimal string); the presentation claims 1000, asset unchanged.","priorState":{"consumedReceiptIds":[]},"receipt":{"receiptId":"0x066a354f4259e97cd382b2de6a281cd08b20dccb594c96274491f7d3c0014d69","consumer":"0x1111111111111111111111111111111111111111","chainId":31337,"registry":"0x4444444444444444444444444444444444444444","validator":"0x3333333333333333333333333333333333333333","agentId":7,"asset":"0x5555555555555555555555555555555555555555","amount":"100","issuedAt":1765728000,"expiresAt":1765814400},"presentation":{"consumer":"0x1111111111111111111111111111111111111111","chainId":31337,"registry":"0x4444444444444444444444444444444444444444","validator":"0x3333333333333333333333333333333333333333","agentId":7,"asset":"0x5555555555555555555555555555555555555555","amount":"1000","presentedAt":1765731600},"expected":{"control":{"decision":"accept","reason":null},"settlementReplay":{"decision":"refuse","reason":"amount-mismatch"}}}
```
[/details]

[details="04-expired.json"]
```json
{"corpus":"erc8004-settlement-replay","version":1,"id":"04-expired","title":"Receipt presented after expiry","description":"presentedAt is one second after expiresAt. Expiry is inclusive: presentation at exactly expiresAt is still valid, after it is not.","priorState":{"consumedReceiptIds":[]},"receipt":{"receiptId":"0xbc959486298d6209bd05cb14caecba89ac15ec1b850146b026a6f29218078cf3","consumer":"0x1111111111111111111111111111111111111111","chainId":31337,"registry":"0x4444444444444444444444444444444444444444","validator":"0x3333333333333333333333333333333333333333","agentId":7,"asset":"0x5555555555555555555555555555555555555555","amount":"100","issuedAt":1765728000,"expiresAt":1765814400},"presentation":{"consumer":"0x1111111111111111111111111111111111111111","chainId":31337,"registry":"0x4444444444444444444444444444444444444444","validator":"0x3333333333333333333333333333333333333333","agentId":7,"asset":"0x5555555555555555555555555555555555555555","amount":"100","presentedAt":1765814401},"expected":{"control":{"decision":"accept","reason":null},"settlementReplay":{"decision":"refuse","reason":"expired"}}}
```
[/details]

[details="05-chain-registry-mismatch.json"]
```json
{"corpus":"erc8004-settlement-replay","version":1,"id":"05-chain-registry-mismatch","title":"Receipt from another chain and registry","description":"The receipt was issued for chainId 1 and a different registry; it is presented on chain 31337. Chain is checked before registry, so the reason is chain-mismatch.","priorState":{"consumedReceiptIds":[]},"receipt":{"receiptId":"0xd9ca889b2f8fb3975f644e57b1d3fe86d1d9c68bf352f3f811001521fd13579e","consumer":"0x1111111111111111111111111111111111111111","chainId":1,"registry":"0x7777777777777777777777777777777777777777","validator":"0x3333333333333333333333333333333333333333","agentId":7,"asset":"0x5555555555555555555555555555555555555555","amount":"100","issuedAt":1765728000,"expiresAt":1765814400},"presentation":{"consumer":"0x1111111111111111111111111111111111111111","chainId":31337,"registry":"0x4444444444444444444444444444444444444444","validator":"0x3333333333333333333333333333333333333333","agentId":7,"asset":"0x5555555555555555555555555555555555555555","amount":"100","presentedAt":1765731600},"expected":{"control":{"decision":"accept","reason":null},"settlementReplay":{"decision":"refuse","reason":"chain-mismatch"}}}
```
[/details]

[details="06-agent-mismatch.json"]
```json
{"corpus":"erc8004-settlement-replay","version":1,"id":"06-agent-mismatch","title":"Receipt for one agent claimed for another","description":"The receipt names agentId 7 under validatorV; the presentation claims agentId 8, validator unchanged.","priorState":{"consumedReceiptIds":[]},"receipt":{"receiptId":"0x91d924e5ca7c87b9e4400988965fe76391af84e6712a87dc19d94da7ff627bc2","consumer":"0x1111111111111111111111111111111111111111","chainId":31337,"registry":"0x4444444444444444444444444444444444444444","validator":"0x3333333333333333333333333333333333333333","agentId":7,"asset":"0x5555555555555555555555555555555555555555","amount":"100","issuedAt":1765728000,"expiresAt":1765814400},"presentation":{"consumer":"0x1111111111111111111111111111111111111111","chainId":31337,"registry":"0x4444444444444444444444444444444444444444","validator":"0x3333333333333333333333333333333333333333","agentId":8,"asset":"0x5555555555555555555555555555555555555555","amount":"100","presentedAt":1765731600},"expected":{"control":{"decision":"accept","reason":null},"settlementReplay":{"decision":"refuse","reason":"agent-mismatch"}}}
```
[/details]

[details="07-cross-consumer-replay.json"]
```json
{"corpus":"erc8004-settlement-replay","version":1,"id":"07-cross-consumer-replay","title":"Receipt bound to consumerA presented to consumerB","description":"The receipt names consumerA and was never consumed anywhere; it is presented to consumerB, whose own consumed set is empty. Per-consumer consumption alone cannot catch this; the consumer binding in the receipt must be checked.","priorState":{"consumedReceiptIds":[]},"receipt":{"receiptId":"0xa3b442f2a7c74279d0758e7037cf556e35623da0fd627c8702e68035521fbae6","consumer":"0x1111111111111111111111111111111111111111","chainId":31337,"registry":"0x4444444444444444444444444444444444444444","validator":"0x3333333333333333333333333333333333333333","agentId":7,"asset":"0x5555555555555555555555555555555555555555","amount":"100","issuedAt":1765728000,"expiresAt":1765814400},"presentation":{"consumer":"0x2222222222222222222222222222222222222222","chainId":31337,"registry":"0x4444444444444444444444444444444444444444","validator":"0x3333333333333333333333333333333333333333","agentId":7,"asset":"0x5555555555555555555555555555555555555555","amount":"100","presentedAt":1765731600},"expected":{"control":{"decision":"accept","reason":null},"settlementReplay":{"decision":"refuse","reason":"consumer-mismatch"}}}
```
[/details]

Open questions I am not assuming away: partial-amount settlement semantics, and whether a shared nullifier registry should be a third column. Run it against your harness and tell me where the envelope chafes — field names are yours to bend, the refusal reasons are the part I would defend.
