# Experiment 001 — Harness V3: T4 GPU Run (Real Live Deployment)

Run: 2026-12-22 23:26 CST · Colab Tesla T4 · verified and published same night
Notebook: https://colab.research.google.com/drive/1tH2EgsQl8sIU57UHoMAeSneEvBXPVUwU
Module under test: `asin_ncea_v2.0_hardened.py` from the public ASIN-NCEA
experimental reference package, sha256
`03ed06171912c009dcaf4eaaaad57dd7bd20d3e88db21a7e7e7d449c4be55bb1`
(verified against the package `MANIFEST.sha256` in the local recompute below).

## Stack

- Device: Tesla T4 (Google Colab)
- GPU path: CuPy, cupy-cuda13x 14.3.0 (`GPU_MODE=True`)
- CPU path (same notebook): the module's own NumPy fallback (`GPU_MODE=False`)
- Local recompute: this project's harness `venv-real` environment, same
  manifest-verified module file, NumPy CPU route

## Fixed input

- seed (as recorded for the run): `be7f4ac1c957c1df492918a19884fc47aa1f49ce0cfcaa49d7836c7c88960214`
  — this value is the double-SHA256 of `b'exp001-fixed-seed-2026-12-22'`
  (SHA256 of the SHA256 digest). Measured note, not smoothed: the seed is not
  an operative input to any of the three reproduced computations —
  `superposition_key` and `_process_chunk` take no seed, and
  `encrypt_harmonic` derives its seed internally from the system_id
  (`harmonic_seed(system_id)` =
  `9d42107dc18fe04ba63be2743ef60ea2693796f71b3c105063f8dbe4d74ed559`).
  A manual `init_chacha` route seeded with the recorded seed does **not**
  reproduce the ciphertext; the module's own route does (below).
- chunk = `bytes(range(64))`
- phi = `(0.1, 0.5, 1.0)` — applies to the direct `superposition_key` /
  `_process_chunk` calls. Inside `encrypt_harmonic`, phi is derived from the
  adaptive-state jitter; the reproduced ciphertext corresponds to
  `last_jitter_us = 0.0`, i.e. phi `(0.0, 0.0, 0.0)` on that route.
- plaintext = `b'EXP001-GPU-TEST-ASIN-NCEA-v2.0-0123456789'` (41 bytes,
  sha256 `9a70ce46fa0aa5629bf3213800c36de27a36932a8994028f70de7bf70bd54206`)
- system_id = `'ASIN-NCEA-EXP001'`

## Results — every hash, three ways

| Quantity | Colab GPU (CuPy/T4) | Colab CPU (NumPy, same notebook) | Local recompute (VERIFIER-1, CPU route) |
|---|---|---|---|
| `superposition_key` sha256 | `a26738fd6ad0f951bae18ce1a9a6193c58502a142e9ad073f6dc0b442809439f` | identical | `a26738fd6ad0f951bae18ce1a9a6193c58502a142e9ad073f6dc0b442809439f` **MATCH** |
| `superposition_key` first 8 bytes | [210, 211, 212, 212, 212, 211, 209, 207] | identical | [210, 211, 212, 212, 212, 211, 209, 207] **MATCH** |
| `_process_chunk(0, chunk, phi)` sha256 | `1a0580b86683a9b976cbd6f5c5c1d654802f4c955ab28397c543604ae6300a94` | identical | `1a0580b86683a9b976cbd6f5c5c1d654802f4c955ab28397c543604ae6300a94` **MATCH** |
| `_process_chunk` first 16 bytes (hex) | `d2d2d6d7d0d6d7c8c5c3ccc9b2b4bda1` | identical | `d2d2d6d7d0d6d7c8c5c3ccc9b2b4bda1` **MATCH** |
| `_process_chunk` byte sum | 6376 | identical | 6376 **MATCH** |
| `encrypt_harmonic` ciphertext sha256 | `bc6b7871f52e99dc486369b2e322f5b27dd45f0e226eac7a1be072bfc5e255e8` | identical | `bc6b7871f52e99dc486369b2e322f5b27dd45f0e226eac7a1be072bfc5e255e8` **MATCH** |
| Round-trip (`decrypt_harmonic` output == plaintext) | True (see correction) | identical | True **MATCH** |
| Decrypted bytes sha256 | `9a70ce46fa0aa5629bf3213800c36de27a36932a8994028f70de7bf70bd54206` | identical | `9a70ce46fa0aa5629bf3213800c36de27a36932a8994028f70de7bf70bd54206` **MATCH** |

Notebook-reported timing for the timed segment: GPU 0.01206 s vs CPU
0.02773 s. Timing is reported as measured in the notebook; the identity
result does not depend on it.

## Round-trip correction, at full size

The first Colab script reported the round-trip as **False**. That was a
defect in the test script, not in the module: `encrypt_harmonic` /
`decrypt_harmonic` return a 3-tuple `(bytes, duration_s, jitter_per_byte)`,
and the script compared the whole tuple to the plaintext bytes — False by
type, for any output. The unpacked follow-up on the GPU gave
`roundtrip True`, decrypted bytes equal to the plaintext, sha256
`9a70ce46fa0aa5629bf3213800c36de27a36932a8994028f70de7bf70bd54206`
(= the plaintext's own sha256). The local recompute confirms: round-trip
True, same sha256. The False stands in the run record as a script defect,
corrected here, not erased.

## Grading basis — stated distinction

This run was **not** graded against `fleet-agents/t4-expected.json`: that
baseline was built earlier from a different harness vector
(`exp001-pos-ktotal-vector-001`, system_id `ASIN_NC_0006_PoWP_Wallet_FINAL`).
The Colab run is graded against a same-input local recompute with the real
packaged module (script: `recompute_t4.py`, published with this file).

## Witness

Sovereign-1 (local seat, CP8-ACE-3B-Proof-v0.1 via Ollama), per mesh
assignment `work_439594674dd2` (ledger seq 1117), judged the result set
against the supplied evidence. Verbatim verdict:

> MATCH
>
> Reason: The GPU and CPU implementations produce identical hash outputs for every operation tested (superposition_key, _process_chunk, encrypt, decrypt, and module sha256). No discrepancies were observed.

Filed as mesh review `rev_dd97e6d9e9fd` (verdict confirm) on
`work_439594674dd2`, mesh ledger seq 1120.

## Scope — honest line

GPU≡CPU identity is proven **on this fixed input**: on the T4/CuPy path and
on the NumPy CPU path, the real packaged module produces byte-identical
`superposition_key`, `_process_chunk`, and `encrypt_harmonic` outputs, and
the round-trip closes. This is the execution the v2 harness graded
**NOT_RUN** (vector `exp001-env-gpu-cupy-path-001`: no GPU on the local
host); that grade is superseded by this run for this input. Identity on one
fixed input is evidence about cross-backend determinism of the construction
as implemented (float64 locked on both paths); it is not a proof of
security, and no wider input sweep is claimed here.
