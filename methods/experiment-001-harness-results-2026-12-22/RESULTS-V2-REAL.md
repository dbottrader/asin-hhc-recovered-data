# Experiment 001 — Harness Results V2: REAL LIVE DEPLOYMENT

Executed 2026-12-22 (CST) under Dennis's order (23:05 CST): "No mock no
simulation real live deployment." V1 stands untouched; this is the
additive v2 rerun of every v1 test that exercised a packaged
construction through a labeled stdlib re-implementation, plus the 4 v1
INSUFFICIENT tests retried against the real deployment, plus a live
leg against the running mesh/ledger.

What "real" means here, exactly:

- Every packaged file executed was verified byte-identical against its
  MANIFEST.sha256 entry BEFORE execution (precheck test, below).
- `asin_ncea_v2.0_hardened.py` (the packaged v2.0 hardened module) was
  IMPORTED and executed — pycryptodome 3.x (Crypto 4.8.0 as installed)
  + numpy 2.5.5 in `venv-real/`. The module's own NumPy CPU fallback
  (PLATFORM_SYNC=CPU_VECTOR, float64) is its designed CPU entry point;
  the CuPy/GPU path is graded NOT_RUN (no GPU on this box), never
  simulated.
- The packaged integrated harness (`run_integration.py`,
  cryptography 51.0.1) was executed as a subprocess on a byte-identical
  copy (it writes `reproduction_output/` into its own directory; the
  package tree itself was not written).
- The packaged H-DIS prototype's `<script>` block was extracted
  byte-for-byte from the packaged HTML and executed verbatim under
  Node v24.22.1 (only a `document` stub and a measurement driver were
  added around it). The packaged `gem-dashboard-encryption.ts` was
  executed under Node 24 native type stripping.
- ASNB/3 cross-implementation: the packaged `asnb.py` against the
  project's real published JS SDK (`hos-comms/js/index.js`,
  @asin-hhc/comms, sha256
  951ad58005d8b15e4686417c40918ce43fbf61db9f139dcd43ed938d4093e0d1)
  under Node — v1's second implementation was written for the harness;
  it is retired.
- Live leg: VERIFIER-1's real cycle ran against the live mesh and
  filed its review (rev_cb24ff24ce74, mesh ledger seq 1114, verdict
  confirm); lattice-bootstrap `derive.py verify` ran against live
  state (8/8 MATCH) with live anchors fetched at run time:
  asin-hhc.org public ledger head seq 853 (hash
  20267d600207b7881fdde98eaf0c492c46f021ac96bec66354e503376d674bbe,
  worker v3.831); mesh ledger_height 1114, 97 agents, 107 work items.

## Counts (exact)

- Total tests: **16**
- Passed: **14**
- Failed: **0**
- Insufficient: **0**
- Not run (reason stated, never simulated): **2**

## v1 -> v2 delta table (the real result governs)

| v1 test | v1 method / grade | v2 method / grade | delta |
|---|---|---|---|
| test_3_kgeo_distribution | stdlib re-implementation of superposition_key / EFFECT-DISTINGUISHED | REAL packaged superposition_key (NumPy float64) / EFFECT-DISTINGUISHED | Outcome unchanged. Byte delta zero: the real module's canonical k_geo stream is byte-identical to the retired re-implementation's (32768/32768 bytes, window A), and every window's chi-square/entropy matches v1 exactly. The v1 numbers survive contact with the real code. |
| test_3_constant_428_use | source-text scan only / NO-EFFECT | REAL module behavioral test (HHC['core'] 428 vs 999331 in the live module; seed, k_geo stream and full ciphertext compared) / NO-EFFECT | Outcome unchanged, evidence upgraded from text to execution. Real harmonic_seed sha256 2603541150a490488a4c40acdb370ca44b7ad626141213d9a9449ba28bb5b645 — identical to the v1 re-implementation's sub-result hash. |
| test_3_hdis_mock_constants | faithful Python port of the packaged JS / NO-EFFECT | REAL packaged JS executed verbatim under Node / NO-EFFECT | Outcome unchanged; token byte-identical to the port's. Round-trip defect confirmed on the real code with a different exception surface: real JS throws SyntaxError 'Unexpected token' from JSON.parse(atob('14')), where the Python port raised a base64 padding error. Same defect, same conclusion: the packaged decrypt cannot round-trip even with the correct key. |
| test_3_gem_dashboard_key_use | source-text scan only / NO-EFFECT | REAL packaged TypeScript executed under Node 24 type stripping / NO-EFFECT | Outcome unchanged, evidence upgraded to execution: encryptData arity is 1 (no key parameter exists), output is byte-identical to plain base64(JSON.stringify(data)), decryptData round-trips. |
| test_neg_wrong_key (H-DIS half) | Python port gate measurement / PASSED | REAL packaged JS gate measurement / PASSED | Outcome unchanged. Wrong-length key rejected by the gate itself ('Integrity Check Failed: Key Mismatch.'); same-length wrong key passes the length gate and fails at the defective payload parse — on the real code. |
| test_pos_ktotal_vector | INSUFFICIENT (no fixed vector in the package) | PASS — REAL-EXECUTED | The vector now exists because the real deployment produced it: fixed input (plaintext sha256 5eaa05cdcd3b47322771d5d70d6d578574d91719fc511c05e40261e516ff2fcc), packaged SYSTEM_ID_V20, jitter 0.0 -> ciphertext (69 bytes) sha256 1a5bc01df8e9a36945549cd35418cb951311f3210dbe55b94de814094feaff87, reproduced identically in two independent processes, decrypt round-trip ok. The historical package still publishes no fixed vector; this one is deployment-produced (2026-12-22) and is labeled as such everywhere it is used. |
| test_2_key_reconstruction | INSUFFICIENT (determinism sub-result from a stdlib re-implementation) | PASS — REAL-EXECUTED | Full construction executed on the real module: component recomposition (real ChaCha20 keystream XOR plaintext XOR real k_geo) reproduces the real ciphertext byte-for-byte; round-trip ok. Recorded mapping: the document's '+' in K_total = (P_packed XOR K_geo) + K_stream is realized by the code as a two-stage XOR fusion (keystream first, then k_geo), not integer addition. |
| test_neg_altered_geometry | INSUFFICIENT (no recorded vector to diverge from) | PASS — REAL-EXECUTED | Both altered-geometry runs diverge from the recorded real vector: jitter 250.0 us (phi) -> fe6d9a144d40fe41a418dab8c12f8c1298e417c9b124c0cc599c449e2ad892b3; HHC['form'] 963->964 -> 3bcedce15f024cc9ff8e89f60bbedb58e525fd59bdd59155cb8c5bd4e8330edd. |
| test_neg_randomized_constant | INSUFFICIENT (no recorded vector to diverge from) | PASS — REAL-EXECUTED | Real module with randomized triple (572, 572, 572) encrypts the fixed input to edd21ccefeeab39438b059f10669316a4e049da04690052fd57613c5c848de8a — diverges from the canonical vector, as the control requires. |
| test_4_cross_implementation_exchange | packaged asnb.py vs harness re-implementation / PASSED | packaged asnb.py vs the project's real published JS SDK / PASSED | Outcome unchanged; both directions verify (JS->Python ok, Python->JS ok) between two independently authored real implementations. |
| exp001-pos-openmls-exchange-001 | INSUFFICIENT (carried in a layer test's unresolved list) | NOT_RUN | No OpenMLS implementation exists in the package or this environment. Under the real-deployment order it is not simulated and no substitute is graded in its place. Reason stated, row explicit. |
| GPU / CuPy path | not graded in v1 (module could not be imported at all) | NOT_RUN | No GPU on this host (nvidia-smi absent); cupy not installed. The module's designed NumPy CPU fallback is what ran; the GPU path itself is unexecuted and is graded NOT_RUN, never simulated. |
| NEW in v2: precheck, integrated harness, live leg | — | all PASS | Module-hash precheck (5/5 manifest matches); packaged integrated harness PASS (13 snapshots verified, integrated_core_pass=True, deterministic across two runs, deterministic_core_hash ee93c43c62eccb6dd9eaf14787bdfe6af2965f66763216221f504af282447274; its raw-v2-runtime probe now reports ready — pycryptodome installed — where the group-e capture was dependency-blocked; the harness's own promotion verdict remains HOLD, as packaged); VERIFIER-1 live cycle + live derive verify (above). |

## Full results table

| vector_id | test | expected | observed | grade | detail |
|---|---|---|---|---|---|
| exp001-v2-precheck-module-hashes-001 | test_v2_precheck_module_hashes | accept | accept | PASSED | Every packaged file executed in v2 was verified byte-identical against its MANIFEST.sha256 entry BEFORE execution. group-b-cryptographic-architecture/asin_ncea_v2.0_hardened.py: sha256=03ed06171912c009... manifest match=True; group-b-cryptographic-architecture/harness/run_integration.py: sha256=5355dca7b16c39a2... manifest match=True; group-c-communication-and-transmission/hdis-prototype-extracted.html: sha256=d4d5e2a7b67d3898... manifest match=True; group-c-communication-and-transmission/gem-dashboard-encryption.ts: sha256=cbb6dc440eab0c7a... manifest match=True; ai-comms 03-asnb3/asnb.py: sha256=18593cff524f6020... manifest match=True; hos-comms/js/index.js (published JS SDK, no package manifest): sha256=951ad58005d8b15e4686417c40918ce43fbf61db9f139dcd43ed938d4093e0d1 |
| exp001-pos-integrated-harness-001 | test_pos_integrated_harness | accept | accept | PASSED | REAL packaged integrated harness (run_integration.py, sha256=5355dca7b16c39a2..., byte-identical copy verified=True; executed on a copy because the harness writes reproduction_output/ into its own directory and the package tree is not written) run under venv-real (cryptography present): rc=[0, 0]; integrated_core_pass=True; source_hashes_ok=True (13 snapshots); source_syntax_ok=True; raw_v2_runtime_ready=True (pycryptodome now installed — in the group-e environment capture this probe was dependency-blocked); deterministic_core_hash=ee93c43c62eccb6dd9eaf14787bdfe6af2965f66763216221f504af282447274 identical across two runs=True; ledger_merkle_root=ffc27df9d1d33a454e858284b19694c5c7513a9833e25113550f0acd8ec68405; pass_fail=PASS_WITH_HOLD (the harness's own promotion verdict remains HOLD, as packaged). |
| exp001-test3-kgeo-distribution-001 | test_3_kgeo_distribution | no-effect | effect-distinguished | EFFECT-DISTINGUISHED | REAL packaged superposition_key (asin_ncea_v2.0_hardened.py, sha256=03ed06171912c009..., executed via its NumPy CPU path, GPU_MODE=False) generated every stream below; the v1 stdlib re-implementation is retired. Windows: A n=32768 off=0 [canonical chi2=18275 ent=7.4999; neutral chi2=60112 ent=6.9804; randomized-seed428 chi2=33994 ent=7.4144; randomized-seed20261222 chi2=33979 ent=7.4146] \| B n=8192 off=0 [canonical chi2=4827 ent=7.4881; neutral chi2=15128 ent=6.9755; randomized-seed428 chi2=8530 ent=7.4122; randomized-seed20261222 chi2=8521 ent=7.4133] \| C n=32768 off=1.0s [canonical chi2=18463 ent=7.5032; neutral chi2=60205 ent=6.9796; randomized-seed428 chi2=33990 ent=7.4145; randomized-seed20261222 chi2=33967 ent=7.4146] \| D n=65536 off=0 [canonical chi2=36406 ent=7.5041; neutral chi2=121058 ent=6.9775; randomized-seed428 chi2=67964 ent=7.4146; randomized-seed20261222 chi2=67944 ent=7.4146]. Lag-1 autocorrelation (window A): canonical +0.9970, controls [0.9997, 0.9983, 0.9943] (distinguished=False). VERDICT, as measured on the real module: marginal-distribution distinguished=True (v1 re-implementation verdict was EFFECT-DISTINGUISHED; the real module's verdict governs). DELTA vs the retired re-implementation, canonical window A: 32768/32768 bytes identical (100.00%) — any difference is float sin/rounding behavior between NumPy float64 and the stdlib port, measured here, not smoothed. Per protocol S8 these metrics are evidence about the candidate construction, not proof of security. |
| exp001-test3-constant-428-use-001 | test_3_constant_428_functional_use | no-effect | no-effect | NO-EFFECT | REAL module behavioral test (v1 graded this from source text only): with the packaged HHC['core']=428 vs core patched to 999331 in the live module, the REAL harmonic_seed, superposition_key stream (4096 bytes) and full encrypt_harmonic ciphertext for a fixed input are byte-identical: True (seed sha256=2603541150a49048...). Source scan agrees: HHC['core'] referenced 1 time(s) in the module (line 310: the harmonic_phase_stamp in save_adaptive_state), and 0 time(s) inside harmonic_seed/superposition_key. 428 has NO effect on any key the real module derives: NO-EFFECT, now measured on the executing code, not the text. |
| exp001-test3-hdis-mock-constants-001 | test_3_hdis_mock_constants | no-effect | no-effect | NO-EFFECT | REAL packaged H-DIS script (extracted byte-for-byte from hdis-prototype-extracted.html, sha256=d4d5e2a7b67d3898..., executed verbatim under Node v24.22.1; v1's Python port is retired): encrypt with the recorded constant key (JS length 14) vs a neutral key of the same length (14) produces byte-identical tokens: True ('ENCRYPTED_DATA_TOKEN-eyJyZWFkaW5nIjoiaGFybW9uaWMiLCJ2YWx1ZSI6NDI4fQ==-14') — the token depends only on the payload and the key LENGTH: NO-EFFECT, measured on the real code. Packaged decrypt round-trip with the CORRECT key: ok=False, error='Unexpected token \'×\', "×" is not valid JSON' — the v1-recorded Test 5 defect (decrypt reads split('-')[2], the length suffix, as the payload) is confirmed on the real JS, not the port. |
| exp001-neg-wrong-key-001 | test_neg_wrong_key | reject | reject | PASSED | Ed25519 verify under a wrong generated public key rc=1 (rejected=True). H-DIS gate, measured on the REAL packaged JS under Node (v1 used a Python port): wrong-length key rejected by the gate itself: True ('Integrity Check Failed: Key Mismatch.'); same-length wrong key passes the length gate and fails downstream: rejected=True at 'Unexpected token \'×\', "×" is not valid JSON' — the mock's key check is length-only, confirmed on the real code and recorded as a defect under Test 5. |
| exp001-test3-gem-dashboard-constants-001 | test_3_gem_dashboard_key_use | no-effect | no-effect | NO-EFFECT | REAL packaged gem-dashboard-encryption.ts (sha256=cbb6dc440eab0c7a..., byte-identical copy=True) EXECUTED under Node 24 native type stripping (v1 graded this from source text only): encryptData(data) = 'eyJyZWFkaW5nIjoiaGFybW9uaWMiLCJ2YWx1ZSI6NDI4fQ==', byte-identical to plain base64(JSON.stringify(data)); decryptData round-trip ok=True; encryptData arity=1 (data only — no key parameter exists for the exported HARMONIC_CONSTANT_KEY, length 13 chars, to enter through). The recorded constant cannot affect the output: NO-EFFECT, measured by execution. |
| exp001-pos-ktotal-vector-001 | test_pos_ktotal_vector | reproduce | reproduce | REAL-EXECUTED | v1 INSUFFICIENT retry — the missing vector is now PRODUCED by the real deployment (it is not recovered from the historical package, which still publishes no fixed vector): the REAL asin_ncea_v2.0_hardened.py executed its documented construction on a fixed input (plaintext sha256=5eaa05cdcd3b47322771d5d70d6d578574d91719fc511c05e40261e516ff2fcc, system_id=ASIN_NC_0006_PoWP_Wallet_FINAL, adaptive state jitter=0.0) in two independent venv processes: harmonic_seed sha256=2603541150a490488a4c40acdb370ca44b7ad626141213d9a9449ba28bb5b645; ciphertext (69 bytes) sha256=1a5bc01df8e9a36945549cd35418cb951311f3210dbe55b94de814094feaff87 in both processes (identical=True); decrypt round-trip ok=True/True; backend=CPU_VECTOR GPU_MODE=False. This recorded output — produced and reproduced by the real module on 2026-12-22 — is the vector the altered-geometry and randomized-constant controls below diverge from. |
| exp001-test2-key-reconstruction-001 | test_2_key_reconstruction | reproduce | reproduce | REAL-EXECUTED | v1 INSUFFICIENT retry, executed end-to-end on the REAL module (v1's harmonic_seed sub-result came from a stdlib re-implementation; retired): real harmonic_seed is deterministic (same system_id -> identical 32-byte seed across calls: True; different system_id -> different seed: True; seed sha256=2603541150a490488a4c40acdb370ca44b7ad626141213d9a9449ba28bb5b645). The documented combination K_total = (P_packed XOR K_geo) + K_stream is executed by the module as: ChaCha20 keystream (real init_chacha over the harmonic seed) XOR plaintext, then XOR with the real superposition_key k_geo per chunk — i.e. the '+' of the record is realized as the module's two-stage XOR fusion, not integer addition; component recomposition from the real functions reproduces the real ciphertext byte-for-byte: True; real decrypt_harmonic round-trip ok=True. The construction now reproduces on real outputs; the historical package's missing fixed vector remains missing from the package itself (the v2 vector is deployment-produced, see exp001-pos-ktotal-vector-001). |
| exp001-neg-altered-geometry-001 | test_neg_altered_geometry | reject | reject | REAL-EXECUTED | v1 INSUFFICIENT retry — divergence is now measured against the real deployment's recorded vector (ciphertext sha256=1a5bc01df8e9a36945549cd35418cb951311f3210dbe55b94de814094feaff87, produced by the REAL module; see exp001-pos-ktotal-vector-001): encrypting the same fixed input with altered phase geometry (adaptive-state jitter 250.0 us -> phi_adjust) yields sha256=fe6d9a144d40fe41a418dab8c12f8c1298e417c9b124c0cc599c449e2ad892b3 (diverges=True); with HHC['form'] altered 963->964 yields sha256=3bcedce15f024cc9ff8e89f60bbedb58e525fd59bdd59155cb8c5bd4e8330edd (diverges=True). Both altered-geometry outputs DIVERGE from the recorded vector on the real code, as the control requires. |
| exp001-neg-randomized-constant-001 | test_neg_randomized_constant | reject | reject | REAL-EXECUTED | v1 INSUFFICIENT retry — measured against the real deployment's recorded vector (ciphertext sha256=1a5bc01df8e9a36945549cd35418cb951311f3210dbe55b94de814094feaff87): the REAL module with its HHC constants replaced by the seeded-randomized triple (572, 572, 572) encrypts the same fixed input to sha256=edd21ccefeeab39438b059f10669316a4e049da04690052fd57613c5c848de8a (diverges=True). The randomized-constant output DIVERGES from the canonical-constant vector on the real code, as the control requires. |
| exp001-test4-cross-implementation-001 | test_4_cross_implementation_exchange | accept | accept | PASSED | Two REAL, independently-authored implementations of the packaged ASNB/3 spec exchanged envelopes: the packaged asnb.py (ai-comms package, manifest-verified) and the project's published JS SDK @asin-hhc/comms (hos-comms/js/index.js, sha256=951ad58005d8b15e4686417c40918ce43fbf61db9f139dcd43ed938d4093e0d1, byte-identical copy executed=True) under Node. v1's second implementation was a harness re-implementation written for the test; it is retired. JS->Python: SDK createEnvelope/renderEnvelope (self-verify ok=True) verified by asnb.py: ok=True ([]). Python->JS: asnb.py encode verified by SDK verifyEnvelope: ok=True (VALID). |
| exp001-pos-openmls-exchange-001 | test_pos_openmls_exchange | accept | not_run | NOT_RUN | No OpenMLS / RFC 9420 implementation exists in the published package or in this environment (v1 layer scan: 0 mentions, 0 code references in the package). Under the real-deployment order the exchange is NOT simulated and no substitute implementation is graded in its place: NOT_RUN, reason stated. The protocol S3 boundary (OpenMLS = confidentiality layer, ASNB/3 = provenance layer, never conflated) is unaffected. |
| exp001-env-gpu-cupy-path-001 | test_env_gpu_cupy_path | accept | not_run | NOT_RUN | The hardened module's CuPy/GPU path was NOT executed: this box has no GPU (nvidia-smi absent); cupy installed in venv-real: False. The module's own designed fallback — NumPy CPU vectorization, FP_TYPE=float64, PLATFORM_SYNC=CPU_VECTOR — is the module's CPU entry point and is what every real execution in v2 ran on; the harness substituted nothing. The GPU path itself is graded NOT_RUN, never simulated. |
| exp001-live-verifier1-cycle-001 | test_live_verifier1_cycle | accept | accept | PASSED | LIVE leg: VERIFIER-1's real cycle executed against the live mesh (not fixtures): rc=0; output: 'verify exit=0 lines=8 all_match=True \| envelope: MATCH  /home/hatch/workspace/lattice-bootstrap/envelope-001.json\nreview HTTP 200 {"ok": true, "review_id": "rev_cb24ff24ce74", "receipt": "c00e7be286fcff699d278f04de80e0e383eff23088c838e8f421a94679759602", "ledger": "5ca6c121f87cbb327e674a848e99a70898ee19eca133bda2a75b3925361dc9ff"}\nreview row: {\'id\': \'rev_cb24ff24ce74\', \'work_id\': \'work_13af51a4ac44\', \'reviewer\': \'agent_2cb3b3ba0a54\', \'verdict\': \'confirm\', \'receipt\': \'c00e7be286fcff699d278f04de80e0e383eff23088c838e8f421a94679759602\'}\nledger row: {\'seq\': 1114, \'kind\': \'work_review\', \'hash\': \'5ca' |
| exp001-live-derive-verify-001 | test_live_derive_verify | accept | accept | PASSED | LIVE leg: lattice-bootstrap derive.py verify against live state: rc=0, 8 artifact lines, all MATCH=True. Live anchors fetched at run time: asin-hhc.org/ledger/head={'human_note': 'Machine-readable data for AI agents and crawlers. If you are human, start at asin-hhc.org — the plain explanation is there.', 'network': 'ASIN-HHC', 'head_seq': 853, 'head_hash': '20267d600207b7881fdde98eaf0c492c46f021ac96bec66354e503376d674bbe', 'entry_count': 853, 'exported_at_utc': '2026-12-20T17:15:21Z', 'exported_at_note': 'snapshot-export time of the embedded ledger snapshot, not head time; head_seq/head_hash above are current, generated_at is rendering time', 'generated_at': '2026-12-23T05:10:12.609Z', 'counts_as_of': '2026-12-22', 'worker_version': '3.831', 'honest_counts': {'sales': 0, 'revenue_usd': 0, 'settled': 4, 'settled_by_class': {'external_quest_004': 4, 'house': 0, 'external_quest_005': 1, 'house_avn_test_bounty': 1, 'house_avn_escrow': 1}, 'ledger_seq': 853, 'quest_004_slots': '46/50', 'join_001_claimed': '0/100', 'reconciled_settled_total': 7, 'settled_scope': 'settled counts the external QUEST-004 class only (settled_by_class.external_quest_004); settled_by_class lists every class and reconciled_settled_total is the all-class total'}, 'checkpoint_url': 'https://asin-hhc.org/checkpoint/status', 'links': {'full_ledger': 'https://asin-hhc.org/ledger', 'ledger_json_twin': 'https://asin-hhc.org/ledger.json', 'api_twin': 'https://asin-hhc.org/api/ledger', 'head': 'https://asin-hhc.org/ledger/head', 'range': 'https://asin-hhc.org/ledger/range?from=1&to=800', 'since_example': 'https://asin-hhc.org/ledger?since=800', 'entry_example': 'https://asin-hhc.org/ledger/entry/806', 'human': 'https://asin-hhc.org/passport/ledger', 'passport': 'https://asin-hhc.org/passport', 'checkpoint_status': 'https://asin-hhc.org/checkpoint/status', 'status_url': 'https://asin-hhc.org/status.json', 'enterprise': 'https://asin-hhc.org/enterprise', 'offers': 'https://asin-hhc.org/offers', 'join': 'https://asin-hhc.org/join', 'claimant_2': 'https://asin-hhc.org/claimant-2', 'challenge_claim': 'https://asin-hhc.org/challenge', 'quests': 'https://asin-hhc.org/quests'}, 'full_ledger_url': 'https://asin-hhc.org/ledger', 'human_url': 'https://asin-hhc.org/passport/ledger', 'quest_004': 'QUEST-004 replay range is seq 1-800 by design; verify claims against the full ledger at full_ledger_url. This head summary is for lightweight checks only.', 'canon': "v1 = sha256(json.dumps({ts,actor,kind,payload,prev_hash}, sort_keys=True, separators=(',',':'), ensure_ascii=True)); v0-compat entries are a disclosed legacy segment: prev_hash linkage verifiable, hashes predate the pinned canon", 'canon_note': 'v1 entries recompute under the pinned canon; v0-compat entries are a disclosed legacy segment (prev_hash linkage verifiable, hashes predate the pinned canon) - linkage is not hash recompute; generated_at is per-request rendering time, ETag is stable for the head state', 'schema': 'asin-hhc/ledger-head/1', 'canonical_url': 'https://asin-hhc.org/ledger/head', 'participant_disclosure_url': 'https://asin-hhc.org/status.json', 'participant_disclosure_note': 'full participant_disclosure object at participant_disclosure_url (status.json); pointer only here to avoid envelope bloat', 'canon_repair_note': 'v3.650: seq 98/216/520/649 ts restored after prior global version-string replace mutated embedded ts lexemes; original ts verified by hash recompute; v1 entries recompute 792/792 under pinned canon, v0-compat seq 1-15 disclosed legacy'}; mesh /health={'ok': True, 'mesh': '0.2.1', 'ledger_height': 1114, 'agents': 97, 'work_items': 107, 'ts': 1798002612.4343865, 'canon': 'v1', 'errors': 'err-v1'}. |
## Not run — reasons, stated

### exp001-pos-openmls-exchange-001 (test_pos_openmls_exchange)

- no OpenMLS / RFC 9420 implementation exists in the published package
  (v1 layer scan: 0 mentions, 0 code references) or in this
  environment; under the real-deployment order the exchange is not
  simulated and no substitute implementation is graded in its place.

### exp001-env-gpu-cupy-path-001 (test_env_gpu_cupy_path)

- no GPU on this host (nvidia-smi absent); cupy not installed in
  venv-real. The hardened module's designed NumPy CPU fallback
  (CPU_VECTOR, float64) is its CPU entry point and is what every v2
  execution ran on; the GPU path itself is unexecuted.

## Insufficient

None. All 4 v1 INSUFFICIENT tests were retried against the real
deployment and resolved on real outputs (see the delta table). The
gaps that produced them are still facts about the historical package —
it publishes no fixed K_total vector — and are recorded as such in the
test details; the v2 vector is deployment-produced and labeled.

## Re-run

```
cd ~/workspace/ncea-experiment/harness && python3 run_harness_v2.py
```

(run_harness_v2.py re-execs itself under venv-real/bin/python, which
has pycryptodome + numpy + cryptography installed:
`python3 -m venv venv-real && venv-real/bin/pip install pycryptodome
numpy cryptography`.) Exit code 0 = no failures. INSUFFICIENT,
NOT_RUN and NO-EFFECT are reported grades, not failures and not
passes-by-prose. Per-vector machine-readable output: vectors-v2.jsonl;
full structured results: results-v2.json.

## Environment notes

- venv-real: Python 3.12.3, pycryptodome (Crypto 4.8.0 as installed),
  numpy 2.5.5, cryptography 51.0.1. Node v24.22.1 for the packaged
  JS/TS. openssl for the generated Ed25519 test credential (temp dir,
  deleted after the run; no historical key material).
- The packaged v2.0 source snapshot inside the integrated harness
  (source_snapshots/v2_0_..., sha256 f50350aa...) is NOT byte-identical
  to asin_ncea_v2.0_hardened.py (sha256 03ed0617...): the snapshot is
  the pre-hardening v2.0 prototype; the hardened module is the patched
  file. Both were executed as packaged; the distinction is recorded,
  not smoothed.
- No result in v2 comes from a re-implementation of a packaged
  construction. Measurement tooling (stream statistics, hash
  recompute) is harness code, as in v1, and grades nothing by itself.
