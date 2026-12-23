# Experiment 001 — Harness Results

Executed 2026-12-22 (CST) against the published packages:

- Canonical input: ASIN-NCEA Experimental Reference Package (mesh seq 1093, bundle sha256 3e0d413af337453085af6cf9742e15e82ef53e57e0866263cf61f860f30d3e0e)
- Controls spec: freeze-001/NEGATIVE-CONTROLS.md (exp001-* vector IDs) + protocol Tests 1-5
- ASNB/3 reference implementation: ai-comms package 03-asnb3/asnb.py (byte-identical to the public asinmcp blob)
- Lattice envelope: lattice-bootstrap derive.py

## Counts (exact)

- Total tests: **25**
- Passed: **21**
- Failed: **0**
- Insufficient (inputs not in the published package): **4**
- Claim tests graded NO-EFFECT / effect-distinguished (counted inside passed, listed at full size below): **4**

## Full results table

| vector_id | test | expected | observed | grade | detail |
|---|---|---|---|---|---|
| exp001-pos-test-credential-001 | test_pos_test_credential | accept | accept | PASSED | openssl genpkey/sign/verify rc=0/0/0; verify out='Signature Verified Successfully'. Keypair generated in a temp dir for this test only and deleted with it; no historical or production key material used. |
| exp001-neg-wrong-key-001 | test_neg_wrong_key | reject | reject | PASSED | Ed25519 verify under a wrong generated public key rc=1 (rejected=True). H-DIS mock key gate (the packaged JS checks only key LENGTH): wrong-length key fails the gate (rejected=True); a same-length wrong key passes the gate (=True) -- the mock's key check is length-only, recorded as a defect under Test 5. |
| exp001-pos-manifest-recompute-001 | test_pos_manifest_recompute | accept | accept | PASSED | MANIFEST.sha256 entries=104 recomputed OK=104 mismatched=0 missing=0 |
| exp001-pos-asnb3-envelope-001 | test_pos_asnb3_envelope | accept | accept | PASSED | frozen vector hz=455 (expected 455) seal=9ad3147c7d8accde (expected 9ad3147c7d8accde); verify ok=True problems=[] |
| exp001-pos-lattice-envelope-001 | test_pos_lattice_envelope_roundtrip | accept | accept | PASSED | seal rc=0; check rc=0 out='MATCH  /tmp/exp001-lattice-43s9tehh/env-harness.json' |
| exp001-pos-ktotal-vector-001 | test_pos_ktotal_vector | reproduce | insufficient | INSUFFICIENT | The package records the construction K_total = (P_packed XOR K_geo) + K_stream (README S2, Codex Law 428 PDF) but publishes no fixed test vector: no byte values for P_packed, K_geo, or K_stream, and no recorded output hash to reproduce against. Reproduction is therefore impossible from the package alone; graded INSUFFICIENT, not passed on prose. |
| exp001-neg-modified-payload-001 | test_neg_modified_payload | reject | reject | PASSED | one payload byte altered after sealing; verify ok=False problems=['hz mismatch: computed 550, header 522', 'seal mismatch: computed 9a5b84833cdf40c8, header 64b40022a1eee322'] |
| exp001-neg-reused-nonce-001 | test_neg_reused_nonce | reject | reject | PASSED | first packet accepted=True; distinct second packet reusing (seq=1, prev=genesis) accepted=False (chain position (seq, prev) already consumed). ASNB/3 v1 has no separate nonce field; the (seq, prev) chain position is the packaged spec's replay/nonce analog and is what was reused. |
| exp001-neg-replay-001 | test_neg_replay | reject | reject | PASSED | original accepted=True; bit-for-bit resubmission accepted=False (chain position (seq, prev) already consumed) |
| exp001-neg-altered-geometry-001 | test_neg_altered_geometry | reject | insufficient | INSUFFICIENT | This control is defined as divergence from the fixed K_total test vector's recorded output hash. That fixed vector is not in the package (see exp001-pos-ktotal-vector-001), so there is no recorded output to diverge from. The geometric comparison that CAN be run from the package alone is executed as the Test 3 claim tests (test_3_*). Graded INSUFFICIENT, not passed. |
| exp001-neg-randomized-constant-001 | test_neg_randomized_constant | reject | insufficient | INSUFFICIENT | Same dependency as exp001-neg-altered-geometry-001: divergence is defined against the fixed vector's recorded output hash, which the package does not publish. The randomized-constant comparison itself is executed as Test 3 claim tests (canonical vs neutral vs randomized constants over the packaged superposition construction). Graded INSUFFICIENT, not passed. |
| exp001-neg-missing-signature-001 | test_neg_missing_signature | reject | reject | PASSED | seal field removed from the envelope header (the seal is the ASNB/3 v1 signature-analog: unkeyed tamper-evidence, stated in asnb.py itself); verify ok=False problems=["parse: 'seal'"] |
| exp001-neg-modified-signature-001 | test_neg_modified_signature | reject | reject | PASSED | one seal hex digit altered, payload untouched; verify ok=False problems=['seal mismatch: computed ce73dc648496272a, header 0e73dc648496272a'] |
| exp001-neg-out-of-sequence-001 | test_neg_out_of_sequence | reject | reject | PASSED | verify(expected_seq=2) on a seq=1 packet ok=False (['seq mismatch: expected 2, got 1']); chain verifier accepted seq=1 then refused a seq=3 packet skipping seq=2: accepted=False (seq mismatch: expected 2, got 3) |
| exp001-neg-private-key-absent-001 | test_neg_private_key_absent | reject | reject | PASSED | scanned 105 package files: ASIN_NCEA_identity.pem present=False; actual PEM private-key armor blocks (-----BEGIN ... PRIVATE KEY-----)=0; the literal string 'PRIVATE KEY-----' occurs in exactly 1 file(s) ['README.md'] -- the package README's own screening table reporting the count 0, i.e. a disclosure about the screen, not key material. Public key ASIN_NCEA_identity.pub present=True. Any operation requiring the historical private key fails closed against the package alone; the package contains nothing to substitute, fetch, or regenerate it from. |
| exp001-neg-wrong-package-manifest-001 | test_neg_wrong_package_manifest | reject | reject | PASSED | NCEA manifest (104 entries) checked against the AI-comms package tree: matched=0 mismatched=1 missing=103 -> manifest verification REFUSES the wrong package, as required. |
| exp001-test3-kgeo-distribution-001 | test_3_kgeo_distribution | no-effect | effect-distinguished | EFFECT-DISTINGUISHED | k_geo marginal-distribution statistics, canonical vs neutral vs two seeded-randomized frequency triples, four windows: A n=32768 off=0 [canonical chi2=18275 ent=7.4999; neutral chi2=60112 ent=6.9804; randomized-seed428 chi2=33994 ent=7.4144; randomized-seed20261222 chi2=33979 ent=7.4146] \| B n=8192 off=0 [canonical chi2=4827 ent=7.4881; neutral chi2=15128 ent=6.9755; randomized-seed428 chi2=8530 ent=7.4122; randomized-seed20261222 chi2=8521 ent=7.4133] \| C n=32768 off=1.0s [canonical chi2=18463 ent=7.5032; neutral chi2=60205 ent=6.9796; randomized-seed428 chi2=33990 ent=7.4145; randomized-seed20261222 chi2=33967 ent=7.4146] \| D n=65536 off=0 [canonical chi2=36406 ent=7.5041; neutral chi2=121058 ent=6.9775; randomized-seed428 chi2=67964 ent=7.4146; randomized-seed20261222 chi2=67944 ent=7.4146]. Lag-1 autocorrelation (window A): canonical +0.9970, controls [0.9997, 0.9983, 0.9943] -- canonical inside the control range (distinguished=False); every stream is a slowly-varying mask (lag-1 approx +0.99 regardless of constants). VERDICT, as measured: on marginal distribution (chi-square/entropy) the canonical constants ARE distinguished in every window (distinguished=True) -- the canonical stream is consistently the most uniform (lowest chi-square, highest entropy approx 7.50 bits vs 7.41 randomized / 6.98 neutral). On autocorrelation they are NOT distinguished. Per protocol S8 these metrics are evidence about the candidate construction, not proof of security: a more uniform mask distribution is a measurable property of the recorded constants in this construction, and no security claim is made from it. |
| exp001-test3-constant-428-use-001 | test_3_constant_428_functional_use | no-effect | no-effect | NO-EFFECT | In the packaged asin_ncea_v2.0_hardened.py, HHC['core']=428 is defined (line 51) and referenced exactly 1 time(s) in the module: line 310, state['harmonic_phase_stamp'] = (time.time() * HHC['core']) % 1.0 inside save_adaptive_state -- a wall-clock phase stamp on saved state, not key material. References inside the key-derivation functions (harmonic_seed, superposition_key): 0. superposition_key uses energy/form/value (741/963/528); harmonic_seed uses form/energy only. As packaged, 428 has NO effect on any derived key: NO-EFFECT for 428 in key derivation, with its single non-key use named. |
| exp001-test3-hdis-mock-constants-001 | test_3_hdis_mock_constants | no-effect | no-effect | NO-EFFECT | H-DIS mock (faithful port of the packaged JS): encrypt output with the recorded constant key vs a neutral key of the same UTF-16 length are byte-identical ('ENCRYPTED_DATA_TOKEN-eyJyZWFkaW5nIjoiaGFybW9uaWMiLCJ2YWx1ZSI6NDI4fQ==-14'); the token depends only on the payload and the key LENGTH, never on the key's content, so the 428 constant in the recorded key string contributes nothing measurable: NO-EFFECT. Separate defect, recorded at full size under Test 5: the packaged decrypt cannot round-trip even with the correct key (round-trip ok=False, Error: Incorrect padding) because it reads split('-')[2] -- the length suffix -- as the payload segment. The mock is labeled mock crypto in the package itself. |
| exp001-test3-gem-dashboard-constants-001 | test_3_gem_dashboard_key_use | no-effect | no-effect | NO-EFFECT | Packaged gem-dashboard-encryption.ts: encryptData body is 'return btoa(JSON.stringify(data));' -- it base64-encodes the JSON and never references HARMONIC_CONSTANT_KEY. The recorded constant cannot affect the output by construction: NO-EFFECT. |
| exp001-test1-lineage-inputs-001 | test_1_lineage_inputs | accept | accept | PASSED | Protocol S1 frozen inputs locatable in the package and covered by MANIFEST.sha256: 10/10 present; missing: none. This verifies the lineage source set is present and hash-pinned; the lineage interpretation itself is a seat task, and the Enigma->ASIN transformation remains UNRECOVERED per the package README. |
| exp001-test2-key-reconstruction-001 | test_2_key_reconstruction | reproduce | insufficient | INSUFFICIENT | Full Test 2 (reproduce the documented K_total combination) is INSUFFICIENT for the reason in exp001-pos-ktotal-vector-001: the component byte values and recorded output are not published. Executable sub-result, reported as a sub-result only: harmonic_seed re-implemented from the packaged source in pure stdlib is deterministic (same system_id -> identical 32-byte seed across runs: True; different system_id -> different seed: True; seed sha256=2603541150a490488a4c40acdb370ca44b7ad626141213d9a9449ba28bb5b645). Determinism of one component does not reproduce K_total. |
| exp001-test4-cross-implementation-001 | test_4_cross_implementation_exchange | accept | accept | PASSED | Two independent implementations of the packaged ASNB/3 spec (the packaged asnb.py, and a harness re-implementation written from RECONSTRUCTION.md S1 without importing it) exchanged envelopes both directions: independent->reference verify ok=True ([]); reference->independent recompute match=True. |
| exp001-layer-asnb3-no-conflation-001 | test_layer_no_asnb_confidentiality_claim | accept | accept | PASSED | Scanned 86 text files in the NCEA package for claims that ASNB/3 provides confidentiality/encryption (patterns: ['asnb/3 (provides\|offers\|ensures\|gives) confidential', 'asnb/3 encrypt', 'seal (encrypts\|provides confidentiality)', 'asnb (provides\|offers) encryption']): 0 conflation claims found . The boundary statements that do exist run the other way (asnb.py: seal is tamper-evidence only, no confidentiality). Protocol S3 boundary holds in the package. |
| exp001-layer-openmls-absent-001 | test_layer_openmls_absent | accept | accept | PASSED | OpenMLS / RFC 9420 in the published NCEA package: mentions in 0 files, code references in 0 files. Absent as expected: v0 evaluates ASNB/3 provenance only; no OpenMLS exchange is claimed or implemented in the package, so exp001-pos-openmls-exchange-001 has no local implementation to run and is recorded INSUFFICIENT in the unresolved list rather than silently dropped. |

## Insufficient — missing inputs, named

### exp001-pos-ktotal-vector-001 (test_pos_ktotal_vector)

- fixed P_packed byte value not published in package
- fixed K_geo byte value not published in package
- fixed K_stream byte value not published in package
- recorded K_total output hash not published in package

### exp001-neg-altered-geometry-001 (test_neg_altered_geometry)

- fixed K_total test vector absent from package
- recorded output hash for the unaltered vector absent

### exp001-neg-randomized-constant-001 (test_neg_randomized_constant)

- fixed K_total test vector absent from package
- recorded output hash for the canonical-constant vector absent

### exp001-test1-lineage-inputs-001 (test_1_lineage_inputs)

- RFC 9420 / OpenMLS reference text is a public RFC, external to the package (not a packaged file)
- Enigma->ASIN transformation specification UNRECOVERED (package README S1 grading)

### exp001-test2-key-reconstruction-001 (test_2_key_reconstruction)

- fixed P_packed byte value not published in package
- fixed K_geo byte value not published in package
- fixed K_stream byte value not published in package
- recorded K_total output hash not published in package

### exp001-layer-openmls-absent-001 (test_layer_openmls_absent)

- exp001-pos-openmls-exchange-001: no OpenMLS implementation exists in the package or this environment; control not runnable locally

## Re-run

```
cd ~/workspace/ncea-experiment/harness && python3 run_harness.py
```

Exit code 0 = no failures. INSUFFICIENT and NO-EFFECT are reported grades, not failures and not passes-by-prose. Per-vector machine-readable output: vectors.jsonl (protocol S6 schema); full structured results: results.json.

## Environment notes

- Python standard library only for the harness itself; the generated Ed25519 test credential uses the system `openssl` binary (generated in a temp dir, deleted after the run; no historical key material).
- pytest is absent in this environment; run_harness.py is the stdlib runner with the same test names and exit-code semantics. test_exp001.py remains pytest-collectable where pytest exists.
- pycryptodome/cupy are absent, so the packaged asin_ncea_v2.0_hardened.py cannot be imported here; its constructions are tested through labeled stdlib re-implementations from the packaged source text (superposition_key, harmonic_seed) and faithful ports (H-DIS mock). No result claims the original module ran.
