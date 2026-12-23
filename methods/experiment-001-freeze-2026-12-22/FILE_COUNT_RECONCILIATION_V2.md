# Experiment 001 — File Count Reconciliation V2
## Per-file accounting, recovered from the source corpus itself

**Date:** 2026-12-22 (CST) · **Status:** ADDITIVE SUPERSESSION of the per-file
remainder in `FILE_COUNT_RECONCILIATION.md` (V1). V1 is not edited; this
file narrows its UNRESOLVED remainder with new evidence. Where V2 and V1
arithmetic differ, the reason is stated in §3.

## 1. What was recovered

`kimi_governance_inventory.json` itself was **not found** (search record in
§5). What was found is stronger: the parse source archive itself —
`Kimi_Agent_Governance_Runtime_Initiative.zip`, SHA-256
`2d65a4298e1a2781bc78978e0f6a008084979bdedc41f412fa94e66cb18afeb7`,
641,417 bytes — in two byte-identical local copies
(`~/workspace/oai-export/work/artifacts/file_0000000096d47230…zip` and
`file_00000000ae8c71fb…zip`). Extracted in a scratch tree and recomputed:

| Check | Parse report (2026-07-07) | Recompute (2026-12-22) |
|---|---:|---:|
| Member files | 140 | **140** |
| Total uncompressed bytes | 1,490,448 | **1,490,448** |
| Duplicate SHA-256 groups | 46 | **46** |

The recompute matches the parse report on all three figures, so the
extracted member set is the parse corpus, file for file. Every member was
hashed and joined against the published package's `MANIFEST.sha256`
(104 entries), the parse archive's `SHA256SUMS.txt`, the staged delivery
tree (`runlab/fisher/stage/1rVqCN3l…`, the assembly's Group E source),
and the package's own README §6 / PROVENANCE.md statements.

## 2. Per-file accounting of the 140

| Code | Files | Meaning |
|---|---:|---|
| PUBLISHED | 96 | content (by SHA-256) is in the published package |
| SUPERSEDED_VERSION | 18 | an earlier/different version of a file whose later version was published |
| EXCLUDED_FOREIGN_PROJECT | 14 | T81 ecosystem audit bundle-ins — a different project's material carried inside the delivery zip |
| EXCLUDED_ARCHIVE | 4 | nested delivery zips (V1 closed) |
| EXCLUDED_CACHE | 4 | `__pycache__` / pytest run-state residue |
| EXCLUDED_DUPLICATE | 2 | extra copies of a hash-duplicated file; canonical lineage published |
| EXCLUDED_PRIVATE_KEY | 1 | `ASIN_NCEA_identity.pem` (V1 closed) |
| UNRESOLVED | 1 | `install.sh` — named in §4 |
| **Total** | **140** | |

**Not-published instances: 44. Closed with evidence: 43. Unresolved: 1.**

### Full per-file table (all 140, grouped by code)

#### PUBLISHED (96)

| File | SHA-256 | Evidence |
|---|---|---|
| `.pytest_cache/.gitignore` | `3ed731b65d06150c138e2dadb0be0697550888a6b47eb8c45ecc9adba8b8e9bd` | content in package at `group-e-independent-implementation/governance-runtime/.pytest_cache/.gitignore` |
| `.pytest_cache/CACHEDIR.TAG` | `37dc88ef9a0abeddbe81053a6dd8fdfb13afb613045ea1eb4a5c815a74a3bde4` | content in package at `group-e-independent-implementation/governance-runtime/.pytest_cache/CACHEDIR.TAG` |
| `.pytest_cache/README.md` | `73fd6fccdd802c419a6b2d983d6c3173b7da97558ac4b589edec2dfe443db9ad` | content in package at `group-e-independent-implementation/governance-runtime/.pytest_cache/README.md` |
| `ASIN_NCEA_adaptive_state.json` | `86308d8f6df7c51ba5c70cfd9bcb17cf7062727f385e8cfbf2b5713246d3bcb7` | content in package at `group-b-cryptographic-architecture/ASIN_NCEA_adaptive_state.json` |
| `ASIN_NCEA_identity.pub` | `912fb03e00bcb817a33a8a67bc96485dcd10cd75663f9ca29515d3cbb3e0bd0c` | content in package at `group-d-identity-and-verification/ASIN_NCEA_identity.pub` |
| `PoG_consensus_ledger.json` | `fe11d779b98ce851a0d84a0a98f3b0b0faea1c6c29bd410450b0e7b52525b5dc` | content in package at `group-d-identity-and-verification/PoG_consensus_ledger.json` |
| `SPEC.md` | `e206773a0db2ab42a7a994fdb8b83cf468bdafc8d0cd4fbbb4664b6eab06aa04` | content in package at `group-b-cryptographic-architecture/SPEC.md` |
| `asin_governance_bridge.py` | `f308c67b387917df3101bd1d99799b87d0ab98c4efbb62e5e07ba985b0aa16ec` | content in package at `group-c-communication-and-transmission/asin_governance_bridge.py` |
| `asin_ncea_v2.0_hardened.py` | `03ed06171912c009dcaf4eaaaad57dd7bd20d3e88db21a7e7e7d449c4be55bb1` | content in package at `group-b-cryptographic-architecture/asin_ncea_v2.0_hardened.py` |
| `parsed_project/.gitignore` | `f03e4739cfdcd4babc546fad0fa946aeca8a80457f0a7a2a576fdc3374354121` | content in package at `group-e-independent-implementation/governance-runtime/.gitignore` |
| `parsed_project/ai_governance/__init__.py` | `3a27a8d100a092de7e1f8a1ebcc965d60e336fa72339060d730e5f50dc0f11ab` | content in package at `group-e-independent-implementation/governance-runtime/ai_governance/__init__.py` |
| `parsed_project/ai_governance/enforcement/__init__.py` | `d68150a61f7c7f46984d1d974544f90b94bc2744649e0efaa10e73b2ff46776f` | content in package at `group-e-independent-implementation/governance-runtime/ai_governance/enforcement/__init__.py` |
| `parsed_project/ai_governance/enforcement/types.py` | `c41ef5ea0f01da118264bd4984b01207a6907fdc9af90b04a3ce1b4abfccb676` | content in package at `group-e-independent-implementation/governance-runtime/ai_governance/enforcement/types.py` |
| `parsed_project/ai_governance/policy/__init__.py` | `a4e77f6be00306596b9c2fcdb2755815ec96b42cb02d0a97eecee6ccaaf68050` | content in package at `group-e-independent-implementation/governance-runtime/ai_governance/policy/__init__.py` |
| `parsed_project/ai_governance/policy/types.py` | `c1fece78da04ed0a5f7f2fe75513efe1bfdb3bbcaf365f7cdb0c3ca4c43afa87` | content in package at `group-e-independent-implementation/governance-runtime/ai_governance/policy/types.py` |
| `parsed_project/ai_governance/receipt/__init__.py` | `581a58043af92c9248ed3b66a29b5e3e97d327aa025acb6e0b75205344f2db56` | content in package at `group-e-independent-implementation/governance-runtime/ai_governance/receipt/__init__.py` |
| `parsed_project/ai_governance/receipt/types.py` | `798842c3544f4d66531ea694a75c5054381f21f95ce608e2444063bfe8216581` | content in package at `group-e-independent-implementation/governance-runtime/ai_governance/receipt/types.py` |
| `parsed_project/ai_governance/replay/__init__.py` | `5e24e811c748a1bd4ae11280468be7254ac13a04a66cc51ad962b80dcd1e56c5` | content in package at `group-e-independent-implementation/governance-runtime/ai_governance/replay/__init__.py` |
| `parsed_project/ai_governance/replay/types.py` | `f5f109936aab9bad5bb12ca22ea30fd2c541ea27302aedb3fd2ff4705d1f4706` | content in package at `group-e-independent-implementation/governance-runtime/ai_governance/replay/types.py` |
| `parsed_project/pyproject.toml` | `73d63c3478615ce96aa9f2d2e9e8de912b232f6bb69e094b478a5cb263a68b35` | content in package at `group-e-independent-implementation/governance-runtime/pyproject.toml` |
| `parsed_project/requirements.txt` | `6327fdb539d7c4ecd7190d44b186cbab8441c9995b0e2ad66bc65dc2c0c52ea4` | content in package at `group-e-independent-implementation/governance-runtime/requirements.txt` |
| `parsed_project/setup.py` | `adb6f72a49c2243ad55d0872cff02f0324312d5694637759aa88678f3d4b4cab` | content in package at `group-e-independent-implementation/governance-runtime/setup.py` |
| `project/.gitignore` | `f03e4739cfdcd4babc546fad0fa946aeca8a80457f0a7a2a576fdc3374354121` | content in package at `group-e-independent-implementation/governance-runtime/.gitignore` |
| `project/API_UI.md` | `d96de0a8a945ad7cb3019a435e30e711f67829107c09d1df4c1e452a3981e150` | content in package at `group-e-independent-implementation/governance-runtime/API_UI.md` |
| `project/README.md` | `9b7c2ca799edf3314f50e3f4f7fcea58dfdbe771165ee5712a52e176613d7e8f` | content in package at `group-e-independent-implementation/governance-runtime/README.md` |
| `project/ai_governance/__init__.py` | `3a27a8d100a092de7e1f8a1ebcc965d60e336fa72339060d730e5f50dc0f11ab` | content in package at `group-e-independent-implementation/governance-runtime/ai_governance/__init__.py` |
| `project/ai_governance/cli.py` | `58188d6355cc35f647d7e62b40f6cbf0a08db03f47af8aff070fbf32b2b86a98` | content in package at `group-e-independent-implementation/governance-runtime/ai_governance/cli.py` |
| `project/ai_governance/demo.py` | `81a0bc7e2bcd964f4f19d74a303299629ea5352fac8c2e3a46d149da030bbc28` | content in package at `group-e-independent-implementation/governance-runtime/ai_governance/demo.py` |
| `project/ai_governance/enforcement/__init__.py` | `d68150a61f7c7f46984d1d974544f90b94bc2744649e0efaa10e73b2ff46776f` | content in package at `group-e-independent-implementation/governance-runtime/ai_governance/enforcement/__init__.py` |
| `project/ai_governance/enforcement/engine.py` | `9b1497015d2f163df2aa8429de627232fe90ca478f8e4baf3c48d75d4727d241` | content in package at `group-e-independent-implementation/governance-runtime/ai_governance/enforcement/engine.py` |
| `project/ai_governance/enforcement/types.py` | `c41ef5ea0f01da118264bd4984b01207a6907fdc9af90b04a3ce1b4abfccb676` | content in package at `group-e-independent-implementation/governance-runtime/ai_governance/enforcement/types.py` |
| `project/ai_governance/policy/__init__.py` | `a4e77f6be00306596b9c2fcdb2755815ec96b42cb02d0a97eecee6ccaaf68050` | content in package at `group-e-independent-implementation/governance-runtime/ai_governance/policy/__init__.py` |
| `project/ai_governance/policy/evaluator.py` | `57fff2a52dcdfdde6d7200a875b7e34f0eeb07f6e3ef4c4f243bf3f6f243bbb6` | content in package at `group-e-independent-implementation/governance-runtime/ai_governance/policy/evaluator.py` |
| `project/ai_governance/policy/schema.py` | `eebb2ce209195d0852dbc55101aee77085509bdec140249f1a850b4599ff73fc` | content in package at `group-e-independent-implementation/governance-runtime/ai_governance/policy/schema.py` |
| `project/ai_governance/policy/types.py` | `c1fece78da04ed0a5f7f2fe75513efe1bfdb3bbcaf365f7cdb0c3ca4c43afa87` | content in package at `group-e-independent-implementation/governance-runtime/ai_governance/policy/types.py` |
| `project/ai_governance/receipt/__init__.py` | `581a58043af92c9248ed3b66a29b5e3e97d327aa025acb6e0b75205344f2db56` | content in package at `group-e-independent-implementation/governance-runtime/ai_governance/receipt/__init__.py` |
| `project/ai_governance/receipt/chain.py` | `0e186a7839d91741a0ef932bc68ce3f70432f3b08a05468a5b30a196b150fefb` | content in package at `group-e-independent-implementation/governance-runtime/ai_governance/receipt/chain.py` |
| `project/ai_governance/receipt/engine.py` | `bcb8c4ec78ce97c8f1a2b8f4574aa5d41a8156ccaaa3dff41a40df015c3cd749` | content in package at `group-e-independent-implementation/governance-runtime/ai_governance/receipt/engine.py` |
| `project/ai_governance/receipt/types.py` | `798842c3544f4d66531ea694a75c5054381f21f95ce608e2444063bfe8216581` | content in package at `group-e-independent-implementation/governance-runtime/ai_governance/receipt/types.py` |
| `project/ai_governance/replay/__init__.py` | `5e24e811c748a1bd4ae11280468be7254ac13a04a66cc51ad962b80dcd1e56c5` | content in package at `group-e-independent-implementation/governance-runtime/ai_governance/replay/__init__.py` |
| `project/ai_governance/replay/engine.py` | `f60eb8e281b98eb1516702170471aa80909051bfb8c02f3116d143bd4990b221` | content in package at `group-e-independent-implementation/governance-runtime/ai_governance/replay/engine.py` |
| `project/ai_governance/replay/types.py` | `f5f109936aab9bad5bb12ca22ea30fd2c541ea27302aedb3fd2ff4705d1f4706` | content in package at `group-e-independent-implementation/governance-runtime/ai_governance/replay/types.py` |
| `project/ai_governance/sdk.py` | `b590d0476368908c137c5486aeeeb8f754d492f0a491f1366ba12f966453ebac` | content in package at `group-e-independent-implementation/governance-runtime/ai_governance/sdk.py` |
| `project/api/main.py` | `5aef9e0a9daf254273589789ebcc5bb3a2d6541954201b5a373eb3c57f3f999c` | content in package at `group-e-independent-implementation/governance-runtime/api/main.py` |
| `project/benchmarks/__init__.py` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | content in package at `group-e-independent-implementation/governance-runtime/benchmarks/__init__.py` |
| `project/benchmarks/test_latency.py` | `1c268f31a292f39a2164741ca115cb190a3509100ac93cdebe766eb0e7d1c11c` | content in package at `group-e-independent-implementation/governance-runtime/benchmarks/test_latency.py` |
| `project/docs/API_SPEC.md` | `837d141e25ecd9253e834acb9c858732708d27897258f02baf8e6a839290a9cd` | content in package at `group-e-independent-implementation/governance-runtime/docs/API_SPEC.md` |
| `project/docs/ARCHITECTURE.md` | `fe407301a4ec9f02c21388500d86174e2bcbfddc76c1244fbf8982556cae9d37` | content in package at `group-e-independent-implementation/governance-runtime/docs/ARCHITECTURE.md` |
| `project/docs/PROTOCOL.md` | `86e3598349efe41d2a5c7718457a5a6eb655cb4ddf1379905b7765426afae049` | content in package at `group-e-independent-implementation/governance-runtime/docs/PROTOCOL.md` |
| `project/pyproject.toml` | `73d63c3478615ce96aa9f2d2e9e8de912b232f6bb69e094b478a5cb263a68b35` | content in package at `group-e-independent-implementation/governance-runtime/pyproject.toml` |
| `project/requirements.txt` | `6327fdb539d7c4ecd7190d44b186cbab8441c9995b0e2ad66bc65dc2c0c52ea4` | content in package at `group-e-independent-implementation/governance-runtime/requirements.txt` |
| `project/setup.py` | `adb6f72a49c2243ad55d0872cff02f0324312d5694637759aa88678f3d4b4cab` | content in package at `group-e-independent-implementation/governance-runtime/setup.py` |
| `project/tests/test_enforcement.py` | `81d65b68ffde7962831e4b4dd8da9859a175aa0a04b65987283fa3ac61a62e74` | content in package at `group-e-independent-implementation/governance-runtime/tests/test_enforcement.py` |
| `project/tests/test_integration.py` | `9a91372db31b693dde95d9b990bccc70c011a0cdd7850c23b0fad7bc40885957` | content in package at `group-e-independent-implementation/governance-runtime/tests/test_integration.py` |
| `project/tests/test_policy.py` | `5a702fff591dc513c0c6bdec25cc4c54add590ad7f164fabb6dd6d07ad7446bb` | content in package at `group-e-independent-implementation/governance-runtime/tests/test_policy.py` |
| `project/tests/test_receipt.py` | `39c7bc022813923fd24a51cc62470f9b425ad2930928101de47c6bed54c90e84` | content in package at `group-e-independent-implementation/governance-runtime/tests/test_receipt.py` |
| `project/tests/test_replay.py` | `c87b919574015b3888a2b1e529dcdb99f96dcb1579396400f4732ea3b34bd139` | content in package at `group-e-independent-implementation/governance-runtime/tests/test_replay.py` |
| `test_bridge.py` | `6999d866ac1533740f49dd6c68b2bec1a54555782bcd660d84d0a75ec12b1662` | content in package at `group-c-communication-and-transmission/test_bridge.py` |
| `unified_delivery2/ai-governance-runtime/.gitignore` | `f03e4739cfdcd4babc546fad0fa946aeca8a80457f0a7a2a576fdc3374354121` | content in package at `group-e-independent-implementation/governance-runtime/.gitignore` |
| `unified_delivery2/ai-governance-runtime/API_UI.md` | `d96de0a8a945ad7cb3019a435e30e711f67829107c09d1df4c1e452a3981e150` | content in package at `group-e-independent-implementation/governance-runtime/API_UI.md` |
| `unified_delivery2/ai-governance-runtime/README.md` | `9b7c2ca799edf3314f50e3f4f7fcea58dfdbe771165ee5712a52e176613d7e8f` | content in package at `group-e-independent-implementation/governance-runtime/README.md` |
| `unified_delivery2/ai-governance-runtime/ai_governance/__init__.py` | `3a27a8d100a092de7e1f8a1ebcc965d60e336fa72339060d730e5f50dc0f11ab` | content in package at `group-e-independent-implementation/governance-runtime/ai_governance/__init__.py` |
| `unified_delivery2/ai-governance-runtime/ai_governance/cli.py` | `58188d6355cc35f647d7e62b40f6cbf0a08db03f47af8aff070fbf32b2b86a98` | content in package at `group-e-independent-implementation/governance-runtime/ai_governance/cli.py` |
| `unified_delivery2/ai-governance-runtime/ai_governance/demo.py` | `81a0bc7e2bcd964f4f19d74a303299629ea5352fac8c2e3a46d149da030bbc28` | content in package at `group-e-independent-implementation/governance-runtime/ai_governance/demo.py` |
| `unified_delivery2/ai-governance-runtime/ai_governance/enforcement/__init__.py` | `d68150a61f7c7f46984d1d974544f90b94bc2744649e0efaa10e73b2ff46776f` | content in package at `group-e-independent-implementation/governance-runtime/ai_governance/enforcement/__init__.py` |
| `unified_delivery2/ai-governance-runtime/ai_governance/enforcement/engine.py` | `9b1497015d2f163df2aa8429de627232fe90ca478f8e4baf3c48d75d4727d241` | content in package at `group-e-independent-implementation/governance-runtime/ai_governance/enforcement/engine.py` |
| `unified_delivery2/ai-governance-runtime/ai_governance/enforcement/types.py` | `c41ef5ea0f01da118264bd4984b01207a6907fdc9af90b04a3ce1b4abfccb676` | content in package at `group-e-independent-implementation/governance-runtime/ai_governance/enforcement/types.py` |
| `unified_delivery2/ai-governance-runtime/ai_governance/policy/__init__.py` | `a4e77f6be00306596b9c2fcdb2755815ec96b42cb02d0a97eecee6ccaaf68050` | content in package at `group-e-independent-implementation/governance-runtime/ai_governance/policy/__init__.py` |
| `unified_delivery2/ai-governance-runtime/ai_governance/policy/evaluator.py` | `57fff2a52dcdfdde6d7200a875b7e34f0eeb07f6e3ef4c4f243bf3f6f243bbb6` | content in package at `group-e-independent-implementation/governance-runtime/ai_governance/policy/evaluator.py` |
| `unified_delivery2/ai-governance-runtime/ai_governance/policy/schema.py` | `eebb2ce209195d0852dbc55101aee77085509bdec140249f1a850b4599ff73fc` | content in package at `group-e-independent-implementation/governance-runtime/ai_governance/policy/schema.py` |
| `unified_delivery2/ai-governance-runtime/ai_governance/policy/types.py` | `c1fece78da04ed0a5f7f2fe75513efe1bfdb3bbcaf365f7cdb0c3ca4c43afa87` | content in package at `group-e-independent-implementation/governance-runtime/ai_governance/policy/types.py` |
| `unified_delivery2/ai-governance-runtime/ai_governance/receipt/__init__.py` | `581a58043af92c9248ed3b66a29b5e3e97d327aa025acb6e0b75205344f2db56` | content in package at `group-e-independent-implementation/governance-runtime/ai_governance/receipt/__init__.py` |
| `unified_delivery2/ai-governance-runtime/ai_governance/receipt/chain.py` | `0e186a7839d91741a0ef932bc68ce3f70432f3b08a05468a5b30a196b150fefb` | content in package at `group-e-independent-implementation/governance-runtime/ai_governance/receipt/chain.py` |
| `unified_delivery2/ai-governance-runtime/ai_governance/receipt/engine.py` | `bcb8c4ec78ce97c8f1a2b8f4574aa5d41a8156ccaaa3dff41a40df015c3cd749` | content in package at `group-e-independent-implementation/governance-runtime/ai_governance/receipt/engine.py` |
| `unified_delivery2/ai-governance-runtime/ai_governance/receipt/types.py` | `798842c3544f4d66531ea694a75c5054381f21f95ce608e2444063bfe8216581` | content in package at `group-e-independent-implementation/governance-runtime/ai_governance/receipt/types.py` |
| `unified_delivery2/ai-governance-runtime/ai_governance/replay/__init__.py` | `5e24e811c748a1bd4ae11280468be7254ac13a04a66cc51ad962b80dcd1e56c5` | content in package at `group-e-independent-implementation/governance-runtime/ai_governance/replay/__init__.py` |
| `unified_delivery2/ai-governance-runtime/ai_governance/replay/engine.py` | `f60eb8e281b98eb1516702170471aa80909051bfb8c02f3116d143bd4990b221` | content in package at `group-e-independent-implementation/governance-runtime/ai_governance/replay/engine.py` |
| `unified_delivery2/ai-governance-runtime/ai_governance/replay/types.py` | `f5f109936aab9bad5bb12ca22ea30fd2c541ea27302aedb3fd2ff4705d1f4706` | content in package at `group-e-independent-implementation/governance-runtime/ai_governance/replay/types.py` |
| `unified_delivery2/ai-governance-runtime/ai_governance/sdk.py` | `b590d0476368908c137c5486aeeeb8f754d492f0a491f1366ba12f966453ebac` | content in package at `group-e-independent-implementation/governance-runtime/ai_governance/sdk.py` |
| `unified_delivery2/ai-governance-runtime/api/main.py` | `5aef9e0a9daf254273589789ebcc5bb3a2d6541954201b5a373eb3c57f3f999c` | content in package at `group-e-independent-implementation/governance-runtime/api/main.py` |
| `unified_delivery2/ai-governance-runtime/benchmarks/__init__.py` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | content in package at `group-e-independent-implementation/governance-runtime/benchmarks/__init__.py` |
| `unified_delivery2/ai-governance-runtime/benchmarks/test_latency.py` | `1c268f31a292f39a2164741ca115cb190a3509100ac93cdebe766eb0e7d1c11c` | content in package at `group-e-independent-implementation/governance-runtime/benchmarks/test_latency.py` |
| `unified_delivery2/ai-governance-runtime/docs/API_SPEC.md` | `837d141e25ecd9253e834acb9c858732708d27897258f02baf8e6a839290a9cd` | content in package at `group-e-independent-implementation/governance-runtime/docs/API_SPEC.md` |
| `unified_delivery2/ai-governance-runtime/docs/ARCHITECTURE.md` | `fe407301a4ec9f02c21388500d86174e2bcbfddc76c1244fbf8982556cae9d37` | content in package at `group-e-independent-implementation/governance-runtime/docs/ARCHITECTURE.md` |
| `unified_delivery2/ai-governance-runtime/docs/PROTOCOL.md` | `86e3598349efe41d2a5c7718457a5a6eb655cb4ddf1379905b7765426afae049` | content in package at `group-e-independent-implementation/governance-runtime/docs/PROTOCOL.md` |
| `unified_delivery2/ai-governance-runtime/pyproject.toml` | `73d63c3478615ce96aa9f2d2e9e8de912b232f6bb69e094b478a5cb263a68b35` | content in package at `group-e-independent-implementation/governance-runtime/pyproject.toml` |
| `unified_delivery2/ai-governance-runtime/requirements.txt` | `6327fdb539d7c4ecd7190d44b186cbab8441c9995b0e2ad66bc65dc2c0c52ea4` | content in package at `group-e-independent-implementation/governance-runtime/requirements.txt` |
| `unified_delivery2/ai-governance-runtime/setup.py` | `adb6f72a49c2243ad55d0872cff02f0324312d5694637759aa88678f3d4b4cab` | content in package at `group-e-independent-implementation/governance-runtime/setup.py` |
| `unified_delivery2/ai-governance-runtime/tests/test_enforcement.py` | `81d65b68ffde7962831e4b4dd8da9859a175aa0a04b65987283fa3ac61a62e74` | content in package at `group-e-independent-implementation/governance-runtime/tests/test_enforcement.py` |
| `unified_delivery2/ai-governance-runtime/tests/test_integration.py` | `9a91372db31b693dde95d9b990bccc70c011a0cdd7850c23b0fad7bc40885957` | content in package at `group-e-independent-implementation/governance-runtime/tests/test_integration.py` |
| `unified_delivery2/ai-governance-runtime/tests/test_policy.py` | `5a702fff591dc513c0c6bdec25cc4c54add590ad7f164fabb6dd6d07ad7446bb` | content in package at `group-e-independent-implementation/governance-runtime/tests/test_policy.py` |
| `unified_delivery2/ai-governance-runtime/tests/test_receipt.py` | `39c7bc022813923fd24a51cc62470f9b425ad2930928101de47c6bed54c90e84` | content in package at `group-e-independent-implementation/governance-runtime/tests/test_receipt.py` |
| `unified_delivery2/ai-governance-runtime/tests/test_replay.py` | `c87b919574015b3888a2b1e529dcdb99f96dcb1579396400f4732ea3b34bd139` | content in package at `group-e-independent-implementation/governance-runtime/tests/test_replay.py` |
| `unified_delivery2/asin_governance_bridge.py` | `f308c67b387917df3101bd1d99799b87d0ab98c4efbb62e5e07ba985b0aa16ec` | content in package at `group-c-communication-and-transmission/asin_governance_bridge.py` |
| `unified_delivery2/asin_ncea_v2.0_hardened.py` | `03ed06171912c009dcaf4eaaaad57dd7bd20d3e88db21a7e7e7d449c4be55bb1` | content in package at `group-b-cryptographic-architecture/asin_ncea_v2.0_hardened.py` |
| `unified_delivery2/test_bridge.py` | `6999d866ac1533740f49dd6c68b2bec1a54555782bcd660d84d0a75ec12b1662` | content in package at `group-c-communication-and-transmission/test_bridge.py` |

#### SUPERSEDED_VERSION (18)

| File | SHA-256 | Evidence |
|---|---|---|
| `HHC_wallet_ledger.json` | `ce9b0c10feb251775f7d9612f0696e6d0918a1acdb113c0a3174bb10a8909bd1` | published from the parse-output folder instead: package `group-d-identity-and-verification/HHC_wallet_ledger.json` is byte-identical to the gpumesh parse-output copy (hash db6835f6e97c…); the zip-carried version (this hash) differs by one byte and was not the version published |
| `parsed_project/ai_governance/cli.py` | `c0978c82b1e7381eb4509080aa99378621291953faa8b35c9444424e21249b65` | parse report lists parsed_project/ as a duplicate copy of project/; the project/ version of this path is published at `group-e-independent-implementation/governance-runtime/ai_governance/cli.py` (hash 58188d6355cc…) |
| `parsed_project/ai_governance/demo.py` | `71797b30c5b3ecb85e441191ddba556a7b38251b4790a0bdf4005b77a0d856ca` | parse report lists parsed_project/ as a duplicate copy of project/; the project/ version of this path is published at `group-e-independent-implementation/governance-runtime/ai_governance/demo.py` (hash 81a0bc7e2bcd…) |
| `parsed_project/ai_governance/enforcement/engine.py` | `1e78b928ee8424553310f1ddbf6ec56027f6d666806551091768cde7c8022a5c` | parse report lists parsed_project/ as a duplicate copy of project/; the project/ version of this path is published at `group-e-independent-implementation/governance-runtime/ai_governance/enforcement/engine.py` (hash 9b1497015d2f…) |
| `parsed_project/ai_governance/policy/evaluator.py` | `7b78fa1e3e5777a6e53b8e8e73134f0ecd1dc10a324997c7b9a31bd9221a78ed` | parse report lists parsed_project/ as a duplicate copy of project/; the project/ version of this path is published at `group-e-independent-implementation/governance-runtime/ai_governance/policy/evaluator.py` (hash 57fff2a52dcd…) |
| `parsed_project/ai_governance/policy/schema.py` | `8bc26fdb89b0bff09c02790a1b03459102ab40a6753048020bdc2e7a4ff5a45f` | parse report lists parsed_project/ as a duplicate copy of project/; the project/ version of this path is published at `group-e-independent-implementation/governance-runtime/ai_governance/policy/schema.py` (hash eebb2ce20919…) |
| `parsed_project/ai_governance/receipt/chain.py` | `7d4a4750be4876f8e0216059e8dd0091571b0f2410cf7275c8b16cc0c0af2ac0` | parse report lists parsed_project/ as a duplicate copy of project/; the project/ version of this path is published at `group-e-independent-implementation/governance-runtime/ai_governance/receipt/chain.py` (hash 0e186a7839d9…) |
| `parsed_project/ai_governance/receipt/engine.py` | `6c824d339a1d85d38f25235746b9759b60eeac90d5422f592397b5b7507dcb54` | parse report lists parsed_project/ as a duplicate copy of project/; the project/ version of this path is published at `group-e-independent-implementation/governance-runtime/ai_governance/receipt/engine.py` (hash bcb8c4ec78ce…) |
| `parsed_project/ai_governance/replay/engine.py` | `9a6592c3c8d849271b69d989d2153d1dd75958ed1397cf5b9247225ced3d9d22` | parse report lists parsed_project/ as a duplicate copy of project/; the project/ version of this path is published at `group-e-independent-implementation/governance-runtime/ai_governance/replay/engine.py` (hash f60eb8e281b9…) |
| `parsed_project/ai_governance/sdk.py` | `01259dea8d4acebaa854f45bbbc7b33d7cd2b205a0542716939aa47ae5c7014a` | parse report lists parsed_project/ as a duplicate copy of project/; the project/ version of this path is published at `group-e-independent-implementation/governance-runtime/ai_governance/sdk.py` (hash b590d0476368…) |
| `parsed_project/benchmarks/__init__.py` | `01ba4719c80b6fe911b091a7c05124b64eeece964e09c058ef8f9805daca546b` | parse report lists parsed_project/ as a duplicate copy of project/; the project/ version of this path is published at `group-e-independent-implementation/governance-runtime/benchmarks/__init__.py` (hash e3b0c44298fc…) |
| `parsed_project/benchmarks/test_latency.py` | `be1bafb00884afa59ff9b88ff9a123577156d508972a282b7c03ade38cad2128` | parse report lists parsed_project/ as a duplicate copy of project/; the project/ version of this path is published at `group-e-independent-implementation/governance-runtime/benchmarks/test_latency.py` (hash 1c268f31a292…) |
| `parsed_project/tests/test_enforcement.py` | `be6ac50996bc280d36c971632a8093ad543f19d2edd4c2867a710e3a2db5b54f` | parse report lists parsed_project/ as a duplicate copy of project/; the project/ version of this path is published at `group-e-independent-implementation/governance-runtime/tests/test_enforcement.py` (hash 81d65b68ffde…) |
| `parsed_project/tests/test_integration.py` | `edd0669921ffa74c41b77f9c2cab1a3930ebc99694a8fb08e24f4019058f37a2` | parse report lists parsed_project/ as a duplicate copy of project/; the project/ version of this path is published at `group-e-independent-implementation/governance-runtime/tests/test_integration.py` (hash 9a91372db31b…) |
| `parsed_project/tests/test_policy.py` | `775e0a811be079ddb410052cf1342dd5e60f02416c36f27a0f8c1965f0a584cd` | parse report lists parsed_project/ as a duplicate copy of project/; the project/ version of this path is published at `group-e-independent-implementation/governance-runtime/tests/test_policy.py` (hash 5a702fff591d…) |
| `parsed_project/tests/test_receipt.py` | `e2a760486337f90de458277cb97a690963507ab919c68c2b1029eed59d0a265e` | parse report lists parsed_project/ as a duplicate copy of project/; the project/ version of this path is published at `group-e-independent-implementation/governance-runtime/tests/test_receipt.py` (hash 39c7bc022813…) |
| `parsed_project/tests/test_replay.py` | `9c89be2fe0d7832a81552a4d0e3bed57aeb4154200eea77b3526e854fb21b42b` | parse report lists parsed_project/ as a duplicate copy of project/; the project/ version of this path is published at `group-e-independent-implementation/governance-runtime/tests/test_replay.py` (hash c87b91957401…) |
| `project/api/static/index.html` | `b63e11f88522414698b714d8a474f58686f81a2698915b7a6c552d8e18717c23` | staged delivery carries a different version at this path; that version is published at `group-e-independent-implementation/governance-runtime/api/static/index.html` |

#### EXCLUDED_FOREIGN_PROJECT (14)

| File | SHA-256 | Evidence |
|---|---|---|
| `t81_CONTRIBUTING.md` | `34b7f2ca19cf610e5b8d789839fc2f5e39a2e49320126d0329b48fa488be8d69` | T81 ecosystem audit bundle-in: t81_fix_manifest.json records ecosystem "T81", auditor "Ryan (T81 ecosystem audit)", 26 repos (t81-*, ternary*, trinity*) — none of them this runtime; these are that audit's repo-hygiene templates, not ASIN-NCEA material |
| `t81_LICENSES/Apache-2.0.txt` | `c3b03c98b156e93d8779347f64fd53b0f603e949153636b0d84108fd23c7d133` | T81 ecosystem audit bundle-in: t81_fix_manifest.json records ecosystem "T81", auditor "Ryan (T81 ecosystem audit)", 26 repos (t81-*, ternary*, trinity*) — none of them this runtime; these are that audit's repo-hygiene templates, not ASIN-NCEA material |
| `t81_LICENSES/MIT.txt` | `002c2696d92b5c8cf956c11072baa58eaf9f6ade995c031ea635c6a1ee342ad1` | T81 ecosystem audit bundle-in: t81_fix_manifest.json records ecosystem "T81", auditor "Ryan (T81 ecosystem audit)", 26 repos (t81-*, ternary*, trinity*) — none of them this runtime; these are that audit's repo-hygiene templates, not ASIN-NCEA material |
| `t81_SECURITY.md` | `0fb798de742e22bebfb4531c10c6068da49fd457973ffeda6258b6325a8b7758` | T81 ecosystem audit bundle-in: t81_fix_manifest.json records ecosystem "T81", auditor "Ryan (T81 ecosystem audit)", 26 repos (t81-*, ternary*, trinity*) — none of them this runtime; these are that audit's repo-hygiene templates, not ASIN-NCEA material |
| `t81_ci_template.yml` | `f04a395af37f7cce2ea4ac5e6aca5e5fc8b341c068ba5fc7f62ad378fa32532c` | T81 ecosystem audit bundle-in: t81_fix_manifest.json records ecosystem "T81", auditor "Ryan (T81 ecosystem audit)", 26 repos (t81-*, ternary*, trinity*) — none of them this runtime; these are that audit's repo-hygiene templates, not ASIN-NCEA material |
| `t81_fix_manifest.json` | `5e5b9de2acd713e6e68cbc68c41c6a479f831b9bd0e74d1e70470d9ad59935cc` | T81 ecosystem audit bundle-in: t81_fix_manifest.json records ecosystem "T81", auditor "Ryan (T81 ecosystem audit)", 26 repos (t81-*, ternary*, trinity*) — none of them this runtime; these are that audit's repo-hygiene templates, not ASIN-NCEA material |
| `t81_release_readiness_checklist.md` | `6c17359e10a2efd1f68756f1c466fae8a453a8d20dd65e121c25eddc73e6fc7a` | T81 ecosystem audit bundle-in: t81_fix_manifest.json records ecosystem "T81", auditor "Ryan (T81 ecosystem audit)", 26 repos (t81-*, ternary*, trinity*) — none of them this runtime; these are that audit's repo-hygiene templates, not ASIN-NCEA material |
| `unified_delivery2/t81_CONTRIBUTING.md` | `34b7f2ca19cf610e5b8d789839fc2f5e39a2e49320126d0329b48fa488be8d69` | T81 ecosystem audit bundle-in: t81_fix_manifest.json records ecosystem "T81", auditor "Ryan (T81 ecosystem audit)", 26 repos (t81-*, ternary*, trinity*) — none of them this runtime; these are that audit's repo-hygiene templates, not ASIN-NCEA material |
| `unified_delivery2/t81_LICENSES/Apache-2.0.txt` | `c3b03c98b156e93d8779347f64fd53b0f603e949153636b0d84108fd23c7d133` | T81 ecosystem audit bundle-in: t81_fix_manifest.json records ecosystem "T81", auditor "Ryan (T81 ecosystem audit)", 26 repos (t81-*, ternary*, trinity*) — none of them this runtime; these are that audit's repo-hygiene templates, not ASIN-NCEA material |
| `unified_delivery2/t81_LICENSES/MIT.txt` | `002c2696d92b5c8cf956c11072baa58eaf9f6ade995c031ea635c6a1ee342ad1` | T81 ecosystem audit bundle-in: t81_fix_manifest.json records ecosystem "T81", auditor "Ryan (T81 ecosystem audit)", 26 repos (t81-*, ternary*, trinity*) — none of them this runtime; these are that audit's repo-hygiene templates, not ASIN-NCEA material |
| `unified_delivery2/t81_SECURITY.md` | `0fb798de742e22bebfb4531c10c6068da49fd457973ffeda6258b6325a8b7758` | T81 ecosystem audit bundle-in: t81_fix_manifest.json records ecosystem "T81", auditor "Ryan (T81 ecosystem audit)", 26 repos (t81-*, ternary*, trinity*) — none of them this runtime; these are that audit's repo-hygiene templates, not ASIN-NCEA material |
| `unified_delivery2/t81_ci_template.yml` | `f04a395af37f7cce2ea4ac5e6aca5e5fc8b341c068ba5fc7f62ad378fa32532c` | T81 ecosystem audit bundle-in: t81_fix_manifest.json records ecosystem "T81", auditor "Ryan (T81 ecosystem audit)", 26 repos (t81-*, ternary*, trinity*) — none of them this runtime; these are that audit's repo-hygiene templates, not ASIN-NCEA material |
| `unified_delivery2/t81_fix_manifest.json` | `5e5b9de2acd713e6e68cbc68c41c6a479f831b9bd0e74d1e70470d9ad59935cc` | T81 ecosystem audit bundle-in: t81_fix_manifest.json records ecosystem "T81", auditor "Ryan (T81 ecosystem audit)", 26 repos (t81-*, ternary*, trinity*) — none of them this runtime; these are that audit's repo-hygiene templates, not ASIN-NCEA material |
| `unified_delivery2/t81_release_readiness_checklist.md` | `6c17359e10a2efd1f68756f1c466fae8a453a8d20dd65e121c25eddc73e6fc7a` | T81 ecosystem audit bundle-in: t81_fix_manifest.json records ecosystem "T81", auditor "Ryan (T81 ecosystem audit)", 26 repos (t81-*, ternary*, trinity*) — none of them this runtime; these are that audit's repo-hygiene templates, not ASIN-NCEA material |

#### EXCLUDED_ARCHIVE (4)

| File | SHA-256 | Evidence |
|---|---|---|
| `ai-gov-runtime.zip` | `250f1a1908bea04e57a80d6d7afef3733dd4cdfc945bdf1e069b8c74c5b0d097` | nested delivery archive; hash matches parse SHA256SUMS.txt; README §6 |
| `ai-governance-runtime.zip` | `4878a0c6cab5155a508a36d0ef89fd6ad56db09979aff66bf27ddbe6c3c01360` | nested delivery archive; hash matches parse SHA256SUMS.txt; README §6 |
| `parsed-governance-runtime.zip` | `ef7b0f0717615088de302efd498d6c5cc98a5274fa16d4c65ea553c0dc85b161` | nested delivery archive; hash matches parse SHA256SUMS.txt; README §6 |
| `unified_delivery.zip` | `d2ec6ab2c52c744015ae6e4f90fec0d553f3f97e9f5683b9f2a3b4761b878f8b` | nested delivery archive; hash matches parse SHA256SUMS.txt; README §6 |

#### EXCLUDED_CACHE (4)

| File | SHA-256 | Evidence |
|---|---|---|
| `.pytest_cache/v/cache/lastfailed` | `44136fa355b3678a1146ad16f7e8649e94fb4fc21fe77e8310c060f61caaff8a` | pytest run-state residue; the packaged .pytest_cache copies are the staged project/ tree's, with different run-state bytes |
| `.pytest_cache/v/cache/nodeids` | `3511198073f6ad90428e47c56ce891c9b2be5f9ac9d19f4979267091329c23d3` | pytest run-state residue; the packaged .pytest_cache copies are the staged project/ tree's, with different run-state bytes |
| `__pycache__/asin_governance_bridge.cpython-312.pyc` | `7f511cdbc7e0bacce2f0b4578204c288b0fde9ab589636af547bb2ce5d8314c4` | README §6: __pycache__/ build residue excluded |
| `__pycache__/test_bridge.cpython-312-pytest-9.1.1.pyc` | `a2f53589fd254842267f8dd884afb4b7a882159918bb93b7dee61860306297e8` | README §6: __pycache__/ build residue excluded |

#### EXCLUDED_DUPLICATE (2)

| File | SHA-256 | Evidence |
|---|---|---|
| `dashboard-site/index.html` | `b63e11f88522414698b714d8a474f58686f81a2698915b7a6c552d8e18717c23` | member of duplicate hash group b63e11f88522… (3 copies of the dashboard HTML in corpus); README §6: duplicate copies excluded, one canonical copy each — the canonical lineage is published in its staged, updated form at `group-e-independent-implementation/governance-runtime/api/static/index.html` |
| `unified_delivery2/ai-governance-runtime/api/static/index.html` | `b63e11f88522414698b714d8a474f58686f81a2698915b7a6c552d8e18717c23` | README §6: unified_delivery2/ tree excluded as a duplicate container; member of duplicate hash group b63e11f88522… (3 copies in corpus) |

#### EXCLUDED_PRIVATE_KEY (1)

| File | SHA-256 | Evidence |
|---|---|---|
| `ASIN_NCEA_identity.pem` | `7ea77575ec5f47e66d791fbe24425ee940a9b1808363eab3ca7d88929ab92a4b` | hash matches parse SHA256SUMS.txt; package README §6 exclusion |

#### UNRESOLVED (1)

| File | SHA-256 | Evidence |
|---|---|---|
| `install.sh` | `b9555010bc8d8e72107c2c32f94b2834cbaca227187d437a2812db4718ec0963` | present in the parse corpus and in the staged delivery with the identical hash; no located record states why it was not packaged |

## 3. How this maps to V1's headline (35 / closed 5 / unresolved 30)

V1's delta (140 − 105 = 35) netted two unlike corpora: it implicitly
treated all 105 package files as drawn from the parse corpus. The join
shows otherwise — only 45 of the package's 104 manifest contents (by
unique hash) derive from the parse corpus; 59 entries came from the
other assembly sources (chronology, Codex, harness snapshots, the staged
delivery's newer modules, assembly-authored docs). The instance-level
truth is: **44 parse-corpus instances were not published**. V1 closed 5
of them (1 private key + 4 archives). The true instance remainder after
V1 was therefore 39, not 30. V2 closes 38 of those 39 with per-file
evidence (§2). **The remainder is now 1 file.**

## 4. The one unresolved file

- **`install.sh`** — SHA-256 `b9555010bc8d8e72107c2c32f94b2834cbaca227187d437a2812db4718ec0963`.
  The runtime's one-shot installer script. It is present in the parse
  corpus and in the staged delivery with the identical hash. No located
  record — package README, PROVENANCE.md, assembly receipts, or parse
  report — states why it was not packaged. It stays UNRESOLVED by name;
  no reason has been invented for it.

## 5. Search record for `kimi_governance_inventory.json` (not found)

Routes tried 2026-12-22 (Lane D dig):

1. **Local corpus, filename:** full-workspace `find` for
   `*governance*inventory*` and `*inventory*.json` — 0 hits for the file.
   Content grep for the string `kimi_governance_inventory` across
   `gpumesh-src`, `runlab`, and `record` — hits only in the parse report
   and in V1/receipts that cite it.
2. **Inside archives:** member listings of 60+ Drive-sweep zips
   (`record/drive-zips-2026-12-18/raw/listings/`) — 0 hits. The four
   nested zips inside the parse corpus are delivery archives, not parse
   outputs. The staged delivery trees for Drive copies (1), (3), (4) of
   the governance zip — no inventory file in any of them.
3. **Google Drive:** name searches `inventory`, `kimi_governance`, and
   governance-JSON — 0 files. Drive holds the delivery zips (1)/(3)/(4)
   only; the parse outputs (`parse_report.md`, `tree.txt`,
   `SHA256SUMS.txt`) survive in the gpumesh-src parse archive, and the
   inventory JSON is not among them.
4. **The parse archive itself (route that closed the question):** the
   source zip was located locally (two byte-identical copies, hash in
   §1) and its full member listing recomputed — the equivalent per-file
   inventory, from primary evidence.

Conclusion: the inventory JSON remains **not located**; the
reconciliation no longer depends on it.

## Headline (for citation)

- Parse corpus: **140** files — recovered and recomputed (140 / 1,490,448 B / 46 dup groups, all matching the 2026-07-07 parse report)
- Published (content in package): **96** instances
- Not published: **44** instances — **43 closed with per-file evidence, 1 UNRESOLVED (`install.sh`, named)**
- V1 remainder 30 (netted) → true instance remainder 39 → **now 1**
- `kimi_governance_inventory.json`: **not found** (search record §5); superseded as evidence by the recovered source corpus
