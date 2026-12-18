# CP8 recovered evidence index
**Recovery date:** 2026-12-18  
**Steward / project architect:** Dennis M. Christie  
**Status:** Recovery sweep completed against accessible Project Library files.

## 1. Recovered archives

The ZIPs in this package are preserved copies of the recovered Library artifacts. Their contents were not silently merged or rewritten.

| Archive | Bytes | SHA-256 |
|---|---:|---|
| `01_ACE_ASIN_HHC_CP8_RECOVERY_20260726.zip` | 73,302,531 | `89b62fd8e33c58de40a8e8c569e26b71b53b9f761b303915bb41822fe9b45b05` |
| `02_Kimi_Agent_Transformer_Geometry_Milestone.zip` | 7,302,862 | `32062e1e4e1c46c63d9bb09285a42770731b2b1aa8976f98670b7ae248ddb1d8` |
| `03_ASIN_HHC_CP8_Architecture_E0.zip` | 10,006 | computed in package manifest |
| `04_CP8_HARMONYOS_REPRO_BUILD_v2_0_HANDOFF.zip` | 18,900 | computed in package manifest |

## 2. Recovery package: corpus and micro checkpoint

The ACE recovery ZIP contains:
- `corpus/ace_cp8_recovery_train.txt` — 31,527,046 bytes
- `corpus/openai_project_recovery_redacted.jsonl` — 32,376,956 bytes
- `corpus/gemini_gems_redacted.txt` — 63,914 bytes
- `corpus/kimi_session_metadata.json` — 16,347 bytes
- `corpus/curated_ace_cp8_instructions.jsonl` — 3,782 bytes
- `scripts/train_recovery_micro.py`
- `scripts/verify_recovery_micro.py`
- model config, model status, verification JSON, training log, and SafeTensors weights.

The corpus manifest declares source hashes. Those hashes were recomputed against the extracted files and matched the declared values.

### Micro checkpoint identity

`CP8-ACE-Recovery-Micro-v0.1` is a newly trained byte-level model, not the historical geometric CP8 model:
- 14,356,224 parameters
- vocabulary 256 (byte-level)
- context 192
- 8 layers / 8 heads / width 384
- 80 training steps, batch size 4, learning rate 0.0003, seed 428
- logged training loss: 5.468018 at step 1; 3.022550 at step 80
- checkpoint SHA-256: `11297bcb6bd88f3f1436be063efd30711b01258c849e6b1f40cdcb4f71795305`

The checkpoint verifier was executed during this recovery. It successfully loaded the checkpoint, restored tied weights, and completed a finite forward pass with logits shape `[1, 15, 256]`. This verifies file/model compatibility and execution, not model quality or the geometric claims.

The recovery package itself explicitly says the historical 124M CP8 checkpoint was not recovered.

## 3. Geometric transformer implementation package

The Transformer Geometry Milestone ZIP contains:
- `cp9_system/cp8_model.py` — 938 lines
- `cp9_system/train_cp8.py` — 957 lines
- `cp9_system/config.py` — 800 lines
- `cp9_system/visualize_attention.py` — 1,365 lines
- CP8/CP9 research report, analysis documents, rendered figures, and test-output images.

It contains no `.safetensors`, `.pt`, `.pth`, `.ckpt`, `.npz`, or `.npy` model checkpoint/data tensors. The ZIP has source and visualization outputs, not a trained 124M checkpoint.

### Critical evidence qualification

The included `visualize_attention.py` self-test explicitly creates random synthetic attention matrices with NumPy Dirichlet draws. Its `head_specialization.png` test data assigns random values to D6, D5, golden-ratio, and radial labels. Those self-test plots cannot serve as measurements from a trained CP8 model.

The CP8 model source also provides a synthetic-data fallback. `GlyphDataset(data=None)` creates random integer tokens; `create_synthetic_dataset()` generates patterned synthetic sequences. The training script can use synthetic fallback data when real data is absent. The report describes a 100,000-sequence generated dataset, but the actual dataset, run-specific seed receipt, training logs, checkpoint, and attention tensors are not present in this archive.

The report and code are recovered research artifacts. Their presence does not establish that the reported training run occurred or that its findings were measured.

## 4. Architecture E0 package

The Architecture E0 package explicitly identifies itself as a documented reconstruction target. It states that it does not include:
- trained weights
- canonical tokenizer
- training dataset
- optimizer state
- training logs
- benchmark results
- independent reproduction receipt.

It is therefore consistent with the historical 124M checkpoint remaining unrecovered.

## 5. Separate HarmonyOS reproducible-build package

The HarmonyOS v2.0 handoff package contains a small source scaffold and hash/Merkle verifier. Its own forensic report states that it was newly generated from a specification and is not the original unseen build. Its passing checks establish integrity of that generated package only.

## 6. What is and is not recovered

| Item | Finding |
|---|---|
| CP8 project recovery corpus | Recovered; source hashes matched manifest |
| Newly trained ACE recovery micro model | Recovered; checkpoint verifier executed successfully |
| CP8/CP9 geometric model source | Recovered |
| CP8 training and visualization source | Recovered |
| CP8/CP9 research report and figures | Recovered |
| Historical 124M geometric CP8 checkpoint | Not found in the recovered archives |
| Original 100,000-sequence training dataset | Not found as a stored dataset; only generation code/specification |
| Historical optimizer state and full training logs | Not found |
| Raw attention tensors/activation traces from claimed emergence run | Not found |
| Original v1.3 Resonance Engine HTML raw bytes | Indexed HTML is readable in Project Library, but raw-byte materialization is denied for that Project file in this execution; exact byte hash not computed |

## 7. Required next evidence to establish geometric claims

To validate symmetry-head specialization, golden-ratio patterns, fractal extrapolation, or context-lock behavior, the historical run would need at minimum:
1. exact trained checkpoint and SHA-256;
2. exact tokenizer vocabulary and hash;
3. exact training corpus or deterministic generator plus source and seed;
4. full training config, optimizer state, software versions, and run seed;
5. step/epoch training and validation logs;
6. raw attention/activation tensors for named layers/heads and evaluated inputs;
7. scripts and inputs used to compute symmetry, phi, entropy, and extrapolation metrics;
8. held-out controls and independent rerun receipts.

Until those artifacts are found or recreated, the geometric claims remain reported hypotheses, not independently reproduced findings.

## 8. Privacy and release boundary

The recovery corpus is redacted but its own source manifest says manual privacy review is still required before public release. Keep the recovery ZIP private until a human review confirms that no sensitive personal information, private correspondence, credentials, or third-party restricted material remains.
