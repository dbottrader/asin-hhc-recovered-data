# CP8 synthetic training data reconstruction

This package recreates the procedural train/validation tensors defined by the archived CP8 source:

- `cp9_system/cp8_model.py:create_synthetic_dataset`
- `cp9_system/train_cp8.py:load_datasets`

## Dataset

- Training: 100,000 sequences × 512 tokens; seed 42.
- Validation: 10,000 sequences × 512 tokens; seed 43.
- Vocabulary range: integer IDs 0–1023.
- Generator patterns: repeating blocks, arithmetic progressions with wraparound, mirrored halves, and uniform random sequences.

The archived training loader passes seeds 42 and 43. The helper's default seed is 1337, which is not the seed used by that loader.

## Load in PyTorch

```python
import torch

train_tokens = torch.load(
    "cp8_train_synthetic_seed42_512x1024.pt",
    map_location="cpu",
    weights_only=True,
)
val_tokens = torch.load(
    "cp8_validation_synthetic_seed43_512x1024.pt",
    map_location="cpu",
    weights_only=True,
)
```

The tensors are shaped `[sequence_count, 512]`. The archived `GlyphDataset` expects a flat stream when passed as a tensor, so to reproduce its original concatenated-stream behavior use:

```python
from cp8_model import GlyphDataset
train_ds = GlyphDataset(data=train_tokens.reshape(-1), block_size=512, vocab_size=1024)
val_ds = GlyphDataset(data=val_tokens.reshape(-1), block_size=512, vocab_size=1024)
```

## Provenance and limits

**Status: RECONSTRUCTED_FROM_SOURCE_CODE_NOT_RECOVERED_ORIGINAL_BYTES.** The archived loader constructs these tensors in memory when both real train and validation files are absent. No saved historical corpus file was found in the indexed Project Library inventory. This package is a deterministic reconstruction of the archived generator on PyTorch 2.10.0 CPU, not proof that a historical training run consumed these exact serialized bytes.

A 100-sequence comparison for each seed (42 and 43) matched the archived `create_synthetic_dataset` implementation exactly. Full-size output hashes and sizes are recorded in `RECONSTRUCTION_MANIFEST.json`.

Important distinction: the generator implements generic repeating, arithmetic, mirrored, and random integer-token patterns. It does not itself encode Flower-of-Life coordinates, ANU-28 glyph semantics, D6 labels, golden-ratio labels, or other explicit geometric construction rules.
