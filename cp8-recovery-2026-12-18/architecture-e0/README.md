---
language:
- en
license: mit
library_name: transformers
pipeline_tag: text-generation
tags:
- asin-hhc
- cp8
- geometric-intelligence
- gpt2
- architecture
- untrained
- research-preview
---

# ASIN-HHC CP8 Geometric Transformer — Architecture E0

## Release status

| Field | Status |
|---|---|
| Artifact type | Model architecture and reconstruction package |
| Evidence tier | E0 — documented specification |
| Trained weights | **Not included** |
| Canonical tokenizer | **Not included** |
| Inference readiness | **Not inference-ready** |
| Independent reproduction | Not completed |
| Primary project architect | Dennis M. Christie (CP8) |
| Release date | 2026-07-11 |

> **Claim boundary:** This repository does not claim that a trained CP8 checkpoint is present. It publishes a transparent, machine-readable reconstruction target derived from the currently available CP8 architecture documentation.

## Model description

CP8 is specified as a GPT-2-class autoregressive transformer intended to process structured geometric or glyph-token sequences. The available architecture report describes the following target configuration:

- 12 transformer layers
- 12 attention heads
- 768-dimensional token embeddings
- 512-token context window
- 1,024-token target vocabulary
- GELU-family activation
- tied input/output embeddings
- approximately 124 million parameters

The included `config.json` encodes this target using the Hugging Face `GPT2LMHeadModel` configuration format.

## What is included

- `config.json` — CP8 target architecture
- `generation_config.json` — conservative generation defaults for future checkpoints
- `build_untrained_reference.py` — creates a randomly initialized reference model from the architecture
- `MODEL_STATUS.json` — machine-readable evidence and readiness state
- `TOKENIZER_SPEC.md` — tokenizer requirements and missing-gate statement
- `CLAIM_BOUNDARY.md` — explicit limits on claims
- `PROVENANCE.json` — authorship, source, and release metadata
- `requirements.txt` — reconstruction dependencies
- `MANIFEST.sha256` — integrity hashes
- `LICENSE` — MIT license for the included code and documentation

## What is not included

This E0 release contains no:

- trained or fine-tuned model weights
- `.safetensors`, `.bin`, `.pt`, `.pth`, `.gguf`, or LoRA adapter checkpoint
- canonical 1,024-token glyph mapping
- training dataset
- optimizer state
- training logs
- benchmark results
- independent reproduction receipt

## Intended use

This package is intended for:

1. Reconstructing the proposed CP8 architecture.
2. Designing and reviewing the canonical glyph tokenizer.
3. Preparing a reproducible training pipeline.
4. Establishing provenance and evidence gates before publishing weights.
5. Comparing future checkpoints against a frozen architecture target.

## Out-of-scope use

Do not cite this repository as evidence that CP8 has been trained, independently validated, benchmarked, or shown to possess emergent geometric reasoning. Those claims require checkpoint files, training receipts, datasets, evaluation code, and reproducible results.

## Reconstruction

Install dependencies:

```bash
pip install -r requirements.txt
```

Create a randomly initialized reference checkpoint:

```bash
python build_untrained_reference.py
```

The script writes an **untrained** SafeTensors checkpoint to `cp8-reference-init/`. That checkpoint is only an implementation check and must not be described as the trained CP8 model.

## Promotion gates

### E1 candidate requirements

A future checkpoint release should include:

- canonical tokenizer files and vocabulary mapping
- training dataset or a legally shareable dataset manifest
- deterministic training configuration
- random seeds and environment lock
- SafeTensors weights
- training and validation loss curves
- held-out evaluation
- SHA-256 manifest
- model card revision documenting the exact checkpoint
- immutable execution receipt

### E2 and above

Higher promotion requires reproducible execution and independent review under the ASIN-HHC / Weaver evidence framework.

## Governance principles

- Capability does not imply authority.
- No receipt means no promotion.
- Replay supersedes narration.
- Specification is not implementation.
- Registry inclusion is not proof.
- AI review is not independent human reproduction.
- Symbolic or mythic interpretation has no runtime authority.
- Reality retains veto.

## Authorship and collaboration boundary

Dennis M. Christie (CP8) is identified as the primary project architect for this release. Contributions by collaborators, researchers, tools, and AI systems must be credited at the artifact level. Inclusion in the broader ASIN-HHC ecosystem does not automatically imply authorship of model weights, datasets, evaluations, or source files.

## Citation

```bibtex
@misc{christie_cp8_architecture_e0_2026,
  author       = {Dennis M. Christie},
  title        = {ASIN-HHC CP8 Geometric Transformer: Architecture E0},
  year         = {2026},
  month        = {7},
  note         = {Untrained architecture and reconstruction package; no model weights included}
}
```
