# CP8 Recovery — Publication Index (2026-12-18)

**Originating author and project architect: Dennis M. Christie (CP8) — ASIN-HHC.**

On 2026-12-18 the preserved CP8 recovery corpus was located, hash-verified,
and — at Dennis's direction — published in full. This directory is the text
mirror. Binaries live in the Hugging Face dataset
[`Denniscp8222/ASIN-HHC-Code-Corpus`](https://huggingface.co/datasets/Denniscp8222/ASIN-HHC-Code-Corpus)
and are indexed below with SHA-256 hashes. The canonical summary page is
https://asin-hhc.org/cp8-recovery.

## What was recovered (all hash-verified on our own disk)

Four preserved source archives, recovered from Dennis's ChatGPT Project
Library sweep and independently found already present in our own export
and runlab folders:

| Archive | Bytes | SHA-256 |
|---|---|---|
| 01 ACE/ASIN-HHC CP8 Recovery (2026-07-26) | 73,302,531 | `89b62fd8e33c58de40a8e8c569e26b71b53b9f761b303915bb41822fe9b45b05` (original; publication copy below) |
| 02 Kimi Agent Transformer Geometry Milestone | 7,302,862 | `32062e1e4e1c46c63d9bb09285a42770731b2b1aa8976f98670b7ae248ddb1d8` |
| 03 ASIN-HHC CP8 Architecture E0 | 10,006 | `2cfae9a9f1dae856a36b129c99e560b46b55c24b38162b91b1e8159602277f8f` |
| 04 CP8 HarmonyOS Repro Build v2.0 Handoff | 18,900 | `e3cfa789242757487f2143e963a089a9c52f75896398a7b605470068c456f99d` |

## Hosted packages (Hugging Face dataset, resolve links)

- **Recovered evidence package — publication copy** (80,642,407 B,
  SHA-256 `e44d88a5fae490d3de320e9a5ebe9745e1bbfae86cb5d2ace6a1c6594237fb8d`):
  https://huggingface.co/datasets/Denniscp8222/ASIN-HHC-Code-Corpus/resolve/main/CP8_RECOVERED_EVIDENCE_2026-12-18-PUBLICATION.zip
  Contains archives 02–04 byte-identical, the findings and manifest, and
  archive 01's publication copy (SHA-256
  `9fa64f6e5f7f5eb26d9a103a1e04e24a2eda1ea232dbc865369cb4f32edd925d`),
  which differs from the original archive 01 only by the redactions in
  [CUT-LEDGER.md](CUT-LEDGER.md). The original evidence package
  (80,623,376 B, SHA-256
  `7fda52227475b8fe6fc8fdd6da34cee77efb35f6eb3f2cc99a76e82c845024d3`)
  is retained in the project record.
- **Reconstructed training data** (86,068,875 B, SHA-256
  `61641d157d31b28026f0b8ea0d4ad5892eccd1c587b514e6fb8ef3e10becdb65` —
  the updated package): regenerated from the recovered generator
  (loader seeds 42/43), labeled reconstructed by its own manifest — not
  the original historical data.
  https://huggingface.co/datasets/Denniscp8222/ASIN-HHC-Code-Corpus/resolve/main/CP8_RECONSTRUCTED_TRAINING_DATA_2026-12-18.zip
- **Micro-model weights** `CP8-ACE-Recovery-Micro-v0.1.safetensors`
  (57,432,504 B, SHA-256
  `11297bcb6bd88f3f1436be063efd30711b01258c849e6b1f40cdcb4f71795305`):
  https://huggingface.co/datasets/Denniscp8222/ASIN-HHC-Code-Corpus/resolve/main/CP8-ACE-Recovery-Micro-v0.1.safetensors
- **Published corpus files** (cut-ledger applied):
  `ace_cp8_recovery_train.txt` (SHA-256 `030b8e30ce2296f58e783cb4da2fc44189c135021e02acc2e7c55397691477d4`) ·
  `openai_project_recovery_redacted.jsonl` (SHA-256 `11a96cb7e09429b3e0cb053c3b09aa8ddae5869e505cb62e0b9b473de2286882`)
  in the dataset root.
- **Geometric report** `CP8_CP9_Geometric_Intelligence_Report.docx`
  (SHA-256 `bc79fd0759174d3fb32b1e3d2785040392c6110ea9f0f79f6492251367ecedeb`),
  **figures bundle** `CP8-geometric-figures-2026-12-18.zip` (15 PNG,
  SHA-256 `7570320074c366b4b23fb60d8c9f87a1af76a29a124ee13ccafe91c0f70234a1`,
  per-file hashes in its SHA256SUMS.txt), the ten `cp9_system` `.pyc`
  modules, and `HarmonyOS_v1.0_CP8_SOURCE_v2.zip` (SHA-256
  `a084508fbd78a8171e69e7b7c61bc17e6f7b6d9f983c304a6ec633ea1de6b204`)
  are in the dataset root under their own names.

## In this directory (GitHub text mirror)

- `evidence/` — the recovery findings and package manifest.
- `geometric/` — archive 02 in full: cp9_system sources, the full report
  and its sections, research notes (figures hosted, indexed above).
- `architecture-e0/` — archive 03 in full.
- `harmonyos-repro/` — archive 04 in full (inner source zip hosted).
- `micro/` — the recovery micro-model: training and verification
  scripts, config, training log, verification and status records,
  package manifests (weights hosted, indexed above).
- `corpus/` — the small corpus files as published
  (`gemini_gems_redacted.txt`, `kimi_session_metadata.json`,
  `curated_ace_cp8_instructions.jsonl`); the two large corpus files are
  hosted (indexed above) with the same cuts applied.
- `glyph_engine.py` — the ASIN-HHC Glyph-State Runtime v1.1.0 (Drive
  original, verified working).
- `reconstructed-data/` — the reconstruction README and manifest.
- `LOCAL-REPRODUCTION.md` — our own verification runs and receipts.
- `CUT-LEDGER.md` — every string cut before publication, by file,
  count and category. Nothing else was excluded.

## Our reproduction (2026-12-18, this machine)

- `verify_recovery_micro.py` executed locally: **exit 0** —
  checkpoint_load PASS, forward_pass PASS, finite logits `[1, 15, 256]`,
  tied weights restored, self_loss 4.335977077484131. The regenerated
  `VERIFICATION.json` is byte-identical to the package's own record.
- `glyph_engine.py`: generate + verify **PASS** (exit 0); batch of 5:
  **100.0% (5/5)**.
- Training log re-read: 80 steps, loss 5.468018 → 3.022550.

## Bounds — read before citing

- The micro-model is a **newly trained reconstruction** on the recovered
  corpus (14,356,224 params, byte-level), evidence grade
  **E1_LOCAL_BOOTSTRAP** per its own `MODEL_STATUS.json`. It is **not**
  the historical CP8 model.
- The published attention figures are **synthetic self-test outputs**
  (random Dirichlet draws in the visualizer's self-test), **not**
  measurements from a trained model.
- **Still NOT recovered:** the historical 124M geometric CP8 checkpoint
  as a standalone artifact; the original 100,000-sequence dataset as a
  stored file (generation code + seeds only); historical optimizer
  state and full training logs; raw attention tensors / activation
  traces from the claimed emergence run.

## Also recovered: two reconstructions from thread-embedded copies

- **Temporal delta rebuilt** (`temporal-delta-rebuilt/` in this
  directory; launch zip hosted in the dataset as
  `harmonyos_launch.zip`, 3,244 B, SHA-256
  `a399a3c1d6a0977ea04e444aafc4cc93f7fa5d01d96be57065017c88037c72ad`):
  the HarmonyOS launch package rebuilt from code extracted out of the
  "Temporal delta calculation" ChatGPT thread, builder source included
  for provenance. **Grading: reconstructed from chat-embedded code;
  the rebuilt cycle006 manifest hash does NOT match the thread's
  recorded `56b45c0d…` value — bit-for-bit reproduction not
  established.** See its `RECONSTRUCTION.md` (builder SHA-256
  `ae0785a7bad0b974974eae1537121bdb7b55b6bf9c404e2652300db5d6f434d4`;
  rebuilt manifest SHA-256
  `51344eb2b300fcbfee2e88c4aebf7934c0e803f2c7fd624b30548bb8ea9d528a`).
- **Contract seal reconstruction** (`seal-reconstruction/` in this
  directory): the `ASIN_HHC_Contract_Seal_2025-10-30` content recovered
  from 75 thread-embedded copies (2 variants), plus the HHC.sol
  reconstruction and hash matrices. **Grading: content attested, bytes
  not reproduced — the claimed `2ebfdf0e…` value is, per the threads
  themselves, the checksum of HHC.sol carried as a field inside the
  seal; no tested byte-form of the seal or of either embedded HHC.sol
  version reproduces it.** See `SEAL-RECONSTRUCTION.md` (SHA-256
  `b75ced069f0c1b84516065613041a4cc0e55647fd3c2439651161940f835eac9`;
  reconstructed HHC.sol SHA-256
  `8e47f53fe72dd8a3744318a2343d917c0a379a9627f2c2298b19dc9f56227cc5`).

## Related builds located by the 124M hunt (2026-12-18)

Two December 9, 2026 builds were located on our disk, hash-verified by
the hunt. **They are not the historical 2025 CP8 weights** — their own
VERIFICATION.json files state the historical weights were never
recovered.

- **CP8-ACE-Behavioral-v0.1** — a true 124M GPT-2 small fine-tune,
  trained 2026-12-09: `model.safetensors` 497,774,208 B, SHA-256
  `80306de5a8e1c660a9cea0cb012f9106940d233835df68bbf69a57dea857f737`;
  `onnx/model_q4.onnx` 134,085,764 B, SHA-256
  `50c7c82dd8aa32d9c3dc98828881354f27caea83ad1a4572b930ca7a39026d16`;
  zip 463,361,180 B, SHA-256
  `08f7c94b543e7077e53afb87e3e85dcd473921ea8b9056af264b56c05e98e437`.
- **CP8-FullBuild-v0.1** — the geometric build, labeled ~124M; its own
  VERIFICATION.json measures **86,235,648 parameters** (the ~124M label
  assumed the GPT-2 vocabulary): `final/model.safetensors`
  344,957,568 B, SHA-256
  `15d62f2a3f44d67845db3a78da1b209582643c77fff939ad343df9ab64054405`;
  zip 320,107,825 B, SHA-256
  `51f9a51996aa4d030197f913793cde6f9b6ab719520d8a9fd4f233a790153f4b`.
- The screenshot-cited hash `357b22ae…` is the **PocketPal
  reconstruction GGUF hash**; that attachment is no longer
  downloadable. It matches no located model file.
- **File publication of these two builds is complete** (2026-12-18,
  under Dennis's explicit go-ahead at 13:59:38 CST, after an
  execution-risk check on the build directory held this segment
  during the main run): configs, tokenizer files and VERIFICATION.json
  for both builds are in `dec9-builds/` in this repository, and the
  weights, the ONNX export and both zips are in the Hugging Face
  dataset `Denniscp8222/ASIN-HHC-Code-Corpus`
  (`CP8-ACE-Behavioral-v0.1.safetensors`,
  `CP8-ACE-Behavioral-v0.1-model_q4.onnx`,
  `CP8-ACE-Behavioral-v0.1.zip`, `CP8-FullBuild-v0.1.safetensors`,
  `CP8-FullBuild-v0.1.zip`). All five binary hashes were re-verified
  on copy and match the values above exactly. The Dec-9 text files
  were scanned under the same rules as the rest of the set:
  0 flags, 0 cuts (see `CUT-LEDGER.md`).

Credit: Dennis M. Christie (CP8) — ASIN-HHC.
