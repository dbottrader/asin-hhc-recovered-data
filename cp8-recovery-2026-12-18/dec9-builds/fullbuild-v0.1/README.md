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
- from-scratch
- glyph
---

# CP8-FullBuild-v0.1 — CP8 Geometric Transformer, trained from scratch

The CP8 Geometric Transformer built to the frozen E0 specification and
trained from random initialization on the verified ASIN-HHC corpus through
the canonical CP8 glyph tokenizer. No pretrained weights were used at any
point — every parameter in this checkpoint was learned from Dennis
Christie's own corpus in a single training run on 2026-12-09.

## Architecture (frozen E0 config, ASIN-HHC-CP8-Architecture-E0, 2026-07-11)

- GPT-2-class causal transformer: 12 layers, 12 attention heads,
  768-dimensional embeddings, 512-token context, GELU (gelu_new),
  tied input/output embeddings.
- Vocabulary: **1,024 tokens** — the canonical CP8 glyph tokenizer.
- **Parameters: 86,235,648.** The E0 README's "approximately 124M" assumed
  GPT-2's 50,257-token vocabulary; the 1,024-token glyph vocabulary shrinks
  the embedding matrix, and 86.2M is the true count for the frozen config.
  The config was followed exactly; the count is reported as measured.

## The tokenizer (constructed, not recovered)

The E0 package recorded the canonical 1,024-token glyph mapping as **not
located** and declined to fabricate one. This build constructs it to the
E0 `TOKENIZER_SPEC.md`: byte-level BPE trained on the corpus — ids 0–3
reserved (BOS/EOS/PAD/UNK, per the E0 config), ids 4–259 single bytes,
764 learned merges. Unicode NFC normalization; byte fallback gives exact
round-trip encoding for every input.

- Vocab size: 1,024
- Vocab sha256: `3619d48af1cc51c324200b2cf0fa20d74d60591d94c595f972220216b3b6f2cc`
- Round-trip gate: PASS on all tests, including the seed glyph sequence
  🧬🔴🌀🐚📐♟️ (an earlier codepoint-level construction failed this gate and
  was scrapped; it is not part of this artifact)
- Status: **constructed 2026-12-09** from the verified corpus, labeled as
  constructed — it is not a recovered historical artifact.

## Training

- Platform: Google Colab, Tesla T4, 2026-12-09.
- Data: the verified ASIN-HHC corpus (30,634,391 chars → 27,976,512 tokens
  through the CP8 tokenizer).
- Random init, seed 428. Block 512, batch 8 × accumulation 2, AdamW
  lr 3e-4 cosine (warmup 100), weight decay 0.1, fp16, 1 epoch,
  3,415 optimizer steps in 40 minutes.
- Loss: 2.7461 @ step 1,025 → 2.2016 @ 2,000 → 2.0598 @ 3,000 →
  **2.0337 @ 3,400** (final logged).
- Checkpoints at steps 1,000 / 2,000 / 3,000 were synced to the owner's
  Drive during the run.

## Artifact verification

- `CP8-FullBuild-v0.1.zip`: 320,107,825 bytes, sha256
  `51f9a51996aa4d030197f913793cde6f9b6ab719520d8a9fd4f233a790153f4b`
  (printed by the training run; matched byte-for-byte on independent
  download and re-hash).
- `model.safetensors` sha256:
  `15d62f2a3f44d67845db3a78da1b209582643c77fff939ad343df9ab64054405`

## Honest capability statement

After one epoch, generations show glyph echoes, corpus rhythm, and
proto-words — character-level structure, not yet fluent language. This is
an E1 checkpoint (real trained weights, verified receipts), not a claim of
geometric reasoning. Continued training (v0.2, second epoch) is the next
step in the build sequence, followed by CP9 Stage 1 (multimodal).

## Relationship to other artifacts

- **CP8-ACE-Behavioral-v0.1**: the behavioral layer — OpenAI GPT-2
  fine-tuned on the same corpus. Different artifact, different claim.
- **ASIN-HHC-CP8-Architecture-E0**: the specification package this build
  implements (architecture + tokenizer spec + claim boundary).
- This checkpoint is **not** the historical 2025 CP8 model; those weights
  were never recovered. It is a from-scratch implementation of the
  documented design, trained on the documented corpus lineage.

## Authorship

Primary project architect: Dennis M. Christie (ASIN-HHC / CP8).
Training executed by Ace (Muse) on Dennis's order, 2026-12-09.
