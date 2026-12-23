# Local-build run 2026-12-22T165307Z

PASS 23 · FAIL 0 · NOT_RUN 0
Honest counts: local ledger seq 1000 (live counts: asin-hhc.org/status.json, not hardcoded)

- **PASS** aead-harness — PASS Ed25519 receipt verify | PASS Ed25519 tampered receipt rejected | {"pass":12,"fail":0,"total":12,"ct_sha256":"ef39a5787a85234d5593628aff4e2aa2572dedd756e429efefdf65befb24add9","tag_hex":"044ab0e687d666f871e5604d3aaccff8"}
- **PASS** cp8-math-verifier — PASS complete ring reflection-closed  | PASS partial ring can break reflection closure  | 34/34 PASS
- **PASS** cp8-ace-spec-verifier — PASS S-1 verification cannot modify in place (hand-back required) |  | 33/33 PASS
- **PASS** holbrook-spec-verifier —  ], |  "bounds": "algebra/predicates only; CP8 learning REPORTED not established" | }
- **PASS** ingest-gate-real —   "checks": [] |  } | }
- **PASS** ingest-gate-refuses-invented-5632 —   ] |  } | }
- **PASS** verifiable-work-bridge — ok 11 - webhook POST /verify accepts valid chain | ok 12 - webhook POST /verify refuses tamper 422 | PASS 12/12
- **PASS** claim-rung-self-test — PASS method-unknown bound dropped ['independent_replay: method-unknown without NOT ESTABLISHED bound'] | PASS rule weakened ['rule weakened: never-combine / no-receipt-no-promotion missing'] | SELF-TEST PASS 11/11
- **PASS** hhc-token-self-test —   counts-drift: GAP honest_counts drift: {'sales': 1, 'settled': 1, 'ledger_seq': 806, 'quest_004_slots': '49/50', 'join_001_claimed': '0/100'} |   quests-diverge: GAP quests.json contract mentions diverge: ['0x0000000000000000000000000000000000000001'] | self-test 9/9 PASS
- **PASS** erc8004-registration-self-test — PASS signature kid mismatch ["JWKS keys with kid 'other-1': 0 != 1"] | PASS inactive registration ['registration active False is not true'] | SELF-TEST PASS 13/13
- **PASS** ace-guards-self-test — Ran 44 tests in 0.014s |  | OK
- **PASS** continuity-guard-self-test — Ran 12 tests in 31.366s |  | OK
- **PASS** mesh-8220-health — {"ok": true, "mesh": "0.2.1", "ledger_height": 1051, "agents": 93, "work_items": 85, "ts": 1797958364.8963883, "canon": "v1", "errors": "err-v1"}
- **PASS** hhc-8221-health — {"ok": true, "mesh": "0.2.1", "ledger_height": 1051, "agents": 93, "work_items": 85, "ts": 1797958364.900404, "canon": "v1", "errors": "err-v1"}
- **PASS** gateway-8230-status — {   "platform": "ASIN-HHC Unified",   "gateway": "0.1.0",   "ts": 1797958364.9023292,   "components": [     {       "key": "social",       "label": "moltbook-api (identity + social)",       "ok": true
- **PASS** ledger-since-800 — seqs 801..1000
- **PASS** seat-forward-compile — 
- **PASS** seat-forward-watermark — /home/hatch/workspace/record/seat-forward-watermark.json 504484B 
- **PASS** room-agent-compile — 
- **PASS** room-agent-state — /home/hatch/workspace/room-agent/state.json 785B 
- **PASS** agent-mesh-v02-pytest — ........................................................................ [ 66%] | ....................................                                     [100%] | 108 passed, 43 deselected in 18.31s
- **PASS** mesh-beacon-pytest — ......                                                                   [100%] | 6 passed in 0.56s
- **PASS** local-model-weights — /home/hatch/workspace/local-models/dsv4pro-qwen35-9b-heretic/DeepSeek-V4-Pro-Qwen3.5-9B-UNCENSORED-heretic-Q4_K_M.gguf 6115694112B (inference NOT_RUN: no server asserted)
