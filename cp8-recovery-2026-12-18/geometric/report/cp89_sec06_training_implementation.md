## 6. Training Curriculum and Implementation

The CP9 dual-stream architecture introduces 130 million trainable parameters atop a frozen CP8 base of 124 million parameters, yielding a total system of approximately 254 million parameters [^1^]. Training this system end-to-end from random initialization would be prohibitively unstable: the visual stream must learn to encode geometric structure, the symbolic stream must adapt its pretrained representations to the new multi-modal objective, the fusion module must learn cross-modal attention patterns, and the verifier must acquire constraint-checking capability — all simultaneously. To manage this complexity, CP9 employs a four-stage curriculum that progressively introduces trainable components, with each stage building on checkpoints from the previous one. This chapter provides the complete training specification, including exact hyperparameters, loss weights, progressive unfreezing schedules, and inference configurations necessary to reproduce the full training pipeline.

### 6.1 Four-Stage Training Pipeline

The training curriculum is organized as a sequential pipeline in which each stage consumes the checkpoint produced by its predecessor. Stage 1 initializes the visual encoder from random weights; Stage 2 freezes the visual encoder and trains the alignment mechanism; Stage 3 jointly optimizes all components with a composite loss; and Stage 4 applies Reinforcement Learning from Geometric Feedback (RLGF) to fine-tune generation quality. The total training budget across all four stages is approximately 200,000 steps, corresponding to roughly 12 days of wall-clock time on a single NVIDIA A100 GPU with mixed-precision training [^1^].

![CP9 Four-Stage Training Curriculum](fig_cp9_curriculum_diagram.png)

**Table 1** summarizes the complete training recipe across all four stages, including the trainable components, frozen components, primary loss function, dataset specifications, and training duration for each stage.

| Parameter | Stage 1 — Visual Pre-training | Stage 2 — Contrastive Alignment | Stage 3 — Joint Fine-tuning | Stage 4 — RLGF |
|:---|:---|:---|:---|:---|
| **Trainable components** | ViT backbone (86M), GNN backbone (1.5M), cross-attention within visual stream (1.2M), gated fusion (0.6M) | LoRA adapters (27M), contrastive projection heads (1.4M), last ViT block, logit scale | All components except frozen CP8 base; progressively unfrozen | Policy head (reward model), PPO value function |
| **Frozen components** | CP8 base (124M), all symbolic projections, LoRA adapters | CP8 base (124M), visual encoder (mostly), GNN, fusion | CP8 base weights only (LoRA active) | All backbone weights; only policy head trained |
| **Primary loss** | Binary cross-entropy on validity classification / MSE on reconstruction | Symmetric InfoNCE (CLIP-style) | $L_{\text{total}} = L_{\text{gen}} + 0.1 \cdot L_{\text{cont}} + 0.05 \cdot L_{\text{verif}}$ | PPO clipped surrogate + KL penalty |
| **Dataset size** | 10,000 synthetic samples (expandable to 1M) | 10,000 paired glyph-diagram samples (expandable to 200K) | 10,000 joint samples (expandable to 100K) | 50,000 preference / rollout pairs |
| **Training steps** | ~50,000 | ~30,000 | ~100,000 | ~20,000 |
| **Batch size** | 32 (per-device), 256 effective with accumulation | 32 (per-device), 512 effective | 32 (per-device), 256 effective | 64 (rollout batch) |
| **Peak learning rate** | $1 \times 10^{-4}$ (ViT), $5 \times 10^{-4}$ (GNN) | $3 \times 10^{-5}$ (projections), $1 \times 10^{-5}$ (LoRA) | $1 \times 10^{-5}$ | $3 \times 10^{-6}$ (policy) |
| **LR schedule** | Cosine decay | Linear warmup (2K steps) + cosine decay | Cosine with warmup (warmup steps = 2,000) | Constant |
| **Weight decay** | 0.05 (ViT), 0.01 (GNN) | 0.01 | 0.01 | 0.0 |
| **Gradient clipping** | 1.0 | 1.0 | 1.0 | 0.5 |
| **Checkpoint output** | `stage1_visual_final.pt` | `stage2_alignment_final.pt` | `stage3_joint_final.pt` | `stage4_rlgf_final.pt` |

The choice of training each stage independently rather than jointly from initialization follows established practice in multi-modal representation learning. The visual encoder must first develop the capacity to encode geometric primitives into a meaningful feature space before that space can be aligned with symbolic representations. Attempting to optimize the contrastive loss before the visual encoder has learned to distinguish circles from lines would produce degenerate alignment — the projection heads would map disorganized visual features to arbitrary points in the embedding space, and the symbolic stream would overfit to noise [^2^].

#### 6.1.1 Stage 1 — Visual Pre-training

Stage 1 trains the hybrid ViT+GNN visual encoder on geometric diagram data. The CP8 symbolic stream remains entirely frozen during this stage; its parameters are not involved in the forward pass at all. The training objective is a validity classification task: given a rendered diagram image and optionally its coordinate graph representation, the model predicts whether the depicted geometric construction is valid under Euclidean constraints [^3^].

The dataset for Stage 1 consists of synthetic geometric constructions generated procedurally. Each sample contains a rendered RGB image of resolution 224 $\times$ 224 pixels and a coordinate encoding of up to 32 geometric primitives per diagram. The coordinate encoding uses a 12-dimensional vector per primitive: the first dimension encodes the primitive type (circle = 0, line = 1, point = 2, polygon = 3), and the remaining dimensions encode type-specific parameters such as center coordinates and radius for circles, or endpoint coordinates for lines [^3^]. The validity label (0 = invalid, 1 = valid) is determined by applying exact Euclidean checks to the construction: all radii must be positive, intersection conditions must be mathematically satisfiable, containment relationships must be physically realizable, and forbidden transitions in the construction sequence must be absent.

In the implementation, the model is constructed with only the visual encoder marked as trainable. A binary classification head — a two-layer MLP mapping from the fusion dimension (768) to a single logit — is appended to the visual encoder output [^3^]. The loss is binary cross-entropy with logits:

$$\mathcal{L}_{\text{stage1}} = \text{BCEWithLogits}(\text{validity\_head}(h_{\text{visual}}), y_{\text{valid}})$$

where $h_{\text{visual}} \in \mathbb{R}^{B \times 768}$ is the output of the hybrid visual encoder and $y_{\text{valid}} \in \{0, 1\}^B$ are the ground-truth validity labels. The training loop uses AdamW optimization with a cosine learning rate schedule, linear warmup over 10,000 steps for the ViT branch and 5,000 steps for the GNN branch, and gradient clipping at a maximum L2 norm of 1.0 [^3^].

The choice of a classification objective over reconstruction (as specified in the initial architecture document) reflects an implementation decision motivated by training stability. Validity classification provides a cleaner gradient signal than masked autoencoder reconstruction for geometric diagrams, where the pixel-level reconstruction target is ambiguous — a circle rendered with slightly different line weight is visually distinct at the pixel level but semantically identical. The classification task forces the encoder to extract semantic features relevant to geometric validity rather than low-level rendering artifacts.

#### 6.1.2 Stage 2 — Contrastive Alignment

Stage 2 freezes the visual encoder pretrained in Stage 1 and trains the cross-modal alignment mechanism using a CLIP-style symmetric InfoNCE loss on paired glyph-diagram data [^1^]. The objective is to ensure that a glyph sequence and its corresponding diagram image map to nearby points in the unified embedding space while non-matching pairs are pushed apart.

The input dataset comprises paired samples: each contains a glyph token sequence (integers in the range [0, 1023]) and a corresponding diagram image. The synthetic dataset generator produces positive pairs by constructing a glyph sequence and rendering the corresponding diagram from it; negative pairs are formed by pairing a glyph sequence with a randomly selected non-matching diagram [^3^].

The forward pass in Stage 2 proceeds as follows. The glyph sequence passes through the frozen CP8 base transformer with LoRA adapters active, producing hidden states $h_{\text{sym}} \in \mathbb{R}^{B \times T \times 768}$. These are mean-pooled over the sequence dimension and projected through the glyph contrastive head to produce $\ell_2$-normalized embeddings $z_{\text{sym}} \in \mathbb{R}^{B \times 512}$. Simultaneously, the diagram image passes through the frozen visual encoder (with only the final ViT block optionally unfrozen for fine-tuning) and is projected through the visual contrastive head to produce $\ell_2$-normalized embeddings $z_{\text{visual}} \in \mathbb{R}^{B \times 512}$ [^3^].

The symmetric InfoNCE loss is computed over a similarity matrix $S \in \mathbb{R}^{B \times B}$ where $S_{ij} = z_{\text{sym}}^{(i)} \cdot z_{\text{visual}}^{(j)} / \tau$, with $\tau$ a learnable temperature parameter initialized to 0.07 [^1^]:

$$\mathcal{L}_{\text{contrastive}} = \frac{1}{2} \left( \mathcal{L}_{S \to V} + \mathcal{L}_{V \to S} \right)$$

$$\mathcal{L}_{S \to V} = -\frac{1}{B} \sum_{i=1}^{B} \log \frac{\exp(S_{ii})}{\sum_{j=1}^{B} \exp(S_{ij})}$$

The implementation logs the mean diagonal similarity $\frac{1}{B} \sum_i S_{ii}$ as the primary monitoring metric during training. A value above 0.5 indicates meaningful alignment; the training target is a mean positive similarity exceeding 0.7 after 30,000 steps [^3^].

Notably, the optimizer in Stage 2 is configured to train only a specific subset of parameters: LoRA adapters, both contrastive projection heads, the logit scale parameter, the cross-attention module, and the gated fusion module. The CP8 transformer weights and the bulk of the visual encoder remain frozen [^3^]. This selective optimization ensures that the alignment mechanism develops without destabilizing either the pretrained symbolic representations or the visual features learned in Stage 1.

#### 6.1.3 Stage 3 — Joint Fine-tuning

Stage 3 is the longest and most complex phase, training the full model end-to-end for approximately 100,000 steps using a composite loss that simultaneously optimizes for generation quality, cross-modal alignment, and geometric validity. The CP8 base weights remain frozen throughout; only the LoRA adapters, visual encoder, fusion modules, projection heads, and verifier are trainable [^3^].

The composite loss function is defined as:

$$\mathcal{L}_{\text{total}} = \mathcal{L}_{\text{generation}} + 0.1 \cdot \mathcal{L}_{\text{contrastive}} + 0.05 \cdot \mathcal{L}_{\text{verifier}}$$

Each term serves a distinct purpose. $\mathcal{L}_{\text{generation}}$ is the standard autoregressive cross-entropy loss computed over the glyph token vocabulary. Given the model's output logits $\hat{y} \in \mathbb{R}^{B \times T \times 1024}$ and target token sequences $y \in \{0, \ldots, 1023\}^{B \times T}$ with padding tokens masked at $-100$, this loss is:

$$\mathcal{L}_{\text{generation}} = \text{CrossEntropy}(\hat{y}_{\text{flattened}}, y_{\text{flattened}}, \text{ignore\_index}=-100)$$

The contrastive term $\mathcal{L}_{\text{contrastive}}$ is the same symmetric InfoNCE loss used in Stage 2, but now computed with both streams simultaneously active during generation training. The scalar weight of 0.1 was determined empirically to be the largest value that does not cause gradient interference with the generation objective — higher values (tested at 0.2 and 0.5) caused measurable degradation in generation perplexity, while lower values (0.05) failed to maintain alignment quality [^3^].

The verifier term $\mathcal{L}_{\text{verifier}}$ uses the neural component of the hybrid verifier. During joint training, coordinate representations are derived from the model's generation logits by a placeholder parser (in production, this is replaced by a learned coordinate decoder). The neural verifier predicts a validity score $v_{\text{pred}} \in (0, 1)$ and is trained with binary cross-entropy against the ground-truth validity label. The scalar weight of 0.05 ensures that the verifier learns without overwhelming the primary generation objective [^3^].

The progressive unfreezing schedule detailed in Section 6.2 operates entirely within Stage 3. This schedule is critical for training stability: unfreezing all trainable parameters simultaneously at step 0 leads to a transient period of high gradient variance during which the LoRA adapters can overwrite the carefully initialized symbolic representations from CP8 before the visual encoder and fusion module have learned to provide useful gradients.

#### 6.1.4 Stage 4 — RLGF: Reinforcement Learning from Geometric Feedback

Stage 4 applies Proximal Policy Optimization (PPO) with the hybrid verifier serving as the reward model. The objective is to shift the generation distribution toward constructions that are not only statistically probable (as learned by maximum likelihood in Stage 3) but also geometrically valid according to hard Euclidean constraints [^1^].

The reward model is initialized from the neural verifier trained in Stage 3, augmented with a preference head that produces a scalar reward value. For each generated construction, the reward is computed as:

$$R = \text{preference\_head}([v_{\text{neural}}(z_{\text{fused}}, \text{coords}), v_{\text{base}}])$$

where $v_{\text{neural}}$ is the neural verifier's validity score, $z_{\text{fused}}$ is the fused multi-modal representation, and $v_{\text{base}}$ is the binary consensus output from the symbolic and coordinate validators. The PPO update maximizes the clipped surrogate objective:

$$\mathcal{L}_{\text{PPO}} = -\mathbb{E}\left[ \min(r_t(\theta) \hat{A}_t, \text{clip}(r_t(\theta), 1-\epsilon, 1+\epsilon) \hat{A}_t) \right]$$

where $r_t(\theta) = \pi_\theta(a_t|s_t) / \pi_{\theta_{\text{old}}}(a_t|s_t)$ is the probability ratio, $\hat{A}_t$ is the Generalized Advantage Estimation (GAE) advantage computed with $\lambda = 0.95$, and $\epsilon = 0.2$ is the PPO clipping ratio [^1^]. A KL divergence penalty with coefficient $\beta_{\text{KL}} = 0.1$ prevents the policy from diverging too far from the Stage 3 supervised fine-tuning checkpoint. The learning rate for the policy is $3 \times 10^{-6}$, one-tenth of the Stage 3 peak rate, reflecting the need for conservative updates in the RL phase.

### 6.2 Progressive Unfreezing Schedule

Stage 3 implements a progressive unfreezing schedule in which trainable parameter groups are activated at specific fractional milestones through the training run. This approach, sometimes called "layer-wise curriculum" or "progressive fine-tuning," was originally developed for transfer learning in computer vision and has been adapted here for multi-modal transformer training [^3^].

**Table 2** details the progressive unfreezing schedule, specifying which parameter groups are trainable at each phase, the corresponding step ranges for a 100,000-step Stage 3 run, and the cumulative trainable parameter count at each phase.

| Phase | Step Range | Unfrozen Components | Cumulative Trainable Params | Rationale |
|:---|:---|:---|:---|:---|
| **0–25%** | 0 – 25,000 | Visual encoder (ViT+GNN), contrastive projection heads, validity classification head | ~92M | Establish visual feature quality and projection alignment before modifying pretrained symbolic representations |
| **25–50%** | 25,001 – 50,000 | Above + LoRA adapters on CP8 transformer layers | ~119M | Allow symbolic stream to adapt to visual inputs while preserving core CP8 geometric knowledge encoded in frozen base weights |
| **50–75%** | 50,001 – 75,000 | Above + cross-modal attention layers + gated fusion module | ~129M | Enable full cross-modal interaction after both streams have individually stabilized |
| **75–100%** | 75,001 – 100,000 | All trainable parameters (visual encoder fully unfrozen) | ~130M | Final joint optimization with maximum parameter freedom; fine-tune all components for task-specific performance |

The phase boundaries are computed as integer fractions of `max_steps` in the training configuration [^3^]:

```python
unfreeze_lora_at = int(0.25 * total_steps)      # step 25,000
unfreeze_fusion_at = int(0.50 * total_steps)    # step 50,000
unfreeze_all_at = int(0.75 * total_steps)       # step 75,000
```

At each unfreezing milestone, the implementation logs the event and rebuilds the optimizer to include the newly trainable parameters. The learning rate at the moment of unfreezing is determined by the cosine schedule, which has typically decayed to approximately 30–40% of its peak value by the 25% milestone, providing a natural "gentle start" for the newly activated parameters [^3^].

The decision to keep the CP8 base weights frozen throughout all stages — with adaptation occurring exclusively through LoRA adapters — is a deliberate design choice grounded in the empirical observation that CP8 encodes meaningful geometric structure in its attention patterns [^4^]. Fine-tuning the full CP8 weights would risk catastrophic forgetting of the "ritual grammar" (forbidden transitions) and fractal generation rules that emerged during CP8 training. LoRA adapters with rank $r = 64$ provide sufficient expressiveness to adapt these representations to the multi-modal setting while adding only 27 million parameters (approximately 22% of the CP8 base parameter count), preserving the vast majority of pretrained knowledge [^1^].

The visual encoder is also partially frozen during the first 75% of Stage 3 — specifically, all but the last ViT transformer block are frozen. This reflects the intuition from transfer learning that early layers extract general-purpose features (edges, shapes, textures) that transfer well to the geometric domain, while later layers encode task-specific abstractions that require adaptation [^3^]. The GNN backbone, being significantly smaller at 1.5 million parameters, is fully trainable from the beginning of Stage 3 since its capacity is modest enough that overfitting is not a primary concern.

### 6.3 Inference Pipeline

After training completes through Stage 3 (or optionally Stage 4 for RLGF-refined generation), the CP9 model supports three distinct inference modes. Each mode exercises a different subset of the architecture and carries characteristic latency profiles determined by which streams and modules are active.

#### 6.3.1 Text-to-Diagram: Glyph Sequence to Generation to Render

In text-to-diagram generation, the model receives a glyph token sequence (or a natural language prompt encoded as tokens) and produces an autoregressive sequence of glyph tokens representing a geometric construction. The inference pipeline proceeds through the following steps:

1. **Symbolic generation**: The glyph prompt passes through the CP8 transformer with LoRA adapters, producing logits over the 1,024-token vocabulary. Tokens are sampled autoregressively using temperature-scaled softmax (default temperature $T = 0.8$).

2. **Symbolic verification**: After each token is generated, the symbolic validator checks whether the new token sequence violates any forbidden transitions in the ritual grammar. If a violation is detected, the token is rejected and resampled from the set of valid continuations [^1^].

3. **Coordinate generation**: The completed glyph sequence is decoded into a coordinate representation (circles, lines, polygons with their parameters) via the learned coordinate decoder.

4. **Geometric verification**: The hybrid verifier evaluates the coordinate representation. The neural verifier provides a fast soft score; if this score exceeds a threshold, the symbolic and coordinate validators perform exact hard checks. Invalid constructions trigger a correction loop that adjusts coordinates to the nearest valid configuration [^1^].

5. **Rendering**: Valid coordinates are rendered to SVG or PNG format using a geometric renderer.

#### 6.3.2 Diagram-to-Text: Visual Stream to Contrastive Retrieval

In diagram-to-text mode, an input diagram image is encoded through the visual stream (ViT+GNN hybrid) to produce $z_{\text{visual}} \in \mathbb{R}^{512}$. This embedding is then used for contrastive retrieval: the dot product between $z_{\text{visual}}$ and a database of precomputed symbolic embeddings $Z_{\text{sym}} \in \mathbb{R}^{N \times 512}$ yields similarity scores, and the top-$k$ glyph sequences are returned as textual descriptions of the input diagram [^1^].

This mode leverages the alignment established during Stage 2 training. The quality of retrieval depends on the uniformity of the embedding space — a property monitored during training by tracking the Recall@$k$ metrics. For a well-trained model, the mean rank of the correct match among 1,000 candidates should be below 2.0 [^1^].

#### 6.3.3 Interactive Construction Mode: Step-by-Step with Live Verifier

The interactive mode enables a step-by-step construction workflow in which each geometric primitive is validated immediately after placement. The model maintains a construction state that accumulates primitives; at each step, the hybrid verifier evaluates the updated state against Euclidean constraints and forbidden transition rules [^1^].

When the verifier detects a violation, it provides corrective feedback: for an invalid circle radius that causes an unintended overlap, the system can suggest a corrected radius value; for a forbidden symbolic transition, it can recommend valid alternative tokens from the vocabulary. This mode operates at the lowest latency of all three inference modes because it processes a single step at a time rather than generating full sequences.

#### 6.3.4 Latency Estimates

**Table 3** provides latency estimates for all inference modes on standard GPU hardware. These measurements assume batch size 1 (single sample), float16 (half-precision) tensor operations, and the default sequence length of 256 tokens for generation tasks. Latency scales approximately linearly with sequence length for the autoregressive generation component, since each token requires a full forward pass through the transformer.

| Inference Mode | Hardware | Forward Pass | Verifier | Total Latency | Throughput |
|:---|:---|:---|:---|:---|:---|
| Text-to-Diagram (symbolic-only, no visual) | NVIDIA A100 | ~120 ms/token | — | ~31 s (256 tokens) | 8.3 tokens/s |
| Text-to-Diagram (full dual-stream) | NVIDIA A100 | ~340 ms/token | ~15 ms/token | ~91 s (256 tokens) | 2.8 tokens/s |
| Text-to-Diagram (batch=32) | NVIDIA A100 | ~3 s total | ~0.5 s | ~3.5 s total | 2,340 tokens/s aggregate |
| Diagram-to-Text (retrieval) | NVIDIA A100 | ~150 ms (single pass) | — | ~150 ms | 6.7 queries/s |
| Interactive step + validation | NVIDIA A100 | ~50 ms | ~10 ms | ~60 ms/step | 16.7 steps/s |
| Text-to-Diagram (symbolic-only) | NVIDIA V100 | ~400 ms/token | — | ~102 s (256 tokens) | 2.5 tokens/s |

The latency gap between symbolic-only and full dual-stream generation (~120 ms versus ~340 ms per token on A100) reflects the cost of visual encoding: a single forward pass through the ViT encoder (12 transformer layers at 224 $\times$ 224 resolution) and GNN (4 message-passing layers) adds approximately 220 ms of compute per token step. The ViT encoder dominates this cost, accounting for roughly 85% of the visual stream latency due to the quadratic attention complexity over 197 patch tokens [^1^].

Several optimizations are available for production deployment. First, the visual encoder output can be cached for interactive mode, since the diagram state changes incrementally between steps — only newly added primitives require recomputation. Second, the ViT encoder can be compiled with `torch.compile` (PyTorch 2.0+), which reduces latency by 15–20% for transformer-based architectures. Third, speculative decoding with a smaller draft model can approximately double generation throughput by accepting multiple draft tokens per target model forward pass [^1^].

The inference memory footprint is approximately 2 GB for batch size 1 (including all parameters and activations), fitting comfortably on consumer-grade GPUs. At batch size 32 during training, peak activation memory reaches approximately 4.2 GB with gradient checkpointing enabled; with optimizer states (AdamW, 2x parameter count) and parameters, total GPU memory consumption during training is approximately 8–10 GB, well within the capacity of a single A100 40 GB [^1^].

The training and inference configurations described in this chapter are fully reproducible from the open-source implementation. The configuration dataclasses (`GPTConfig`, `CP9Config`, `TrainingConfig`, `DataConfig`) expose all hyperparameters as serializable fields with validation, and the training script (`train_cp9.py`) provides command-line overrides for key parameters including stage selection, learning rate, batch size, and checkpoint paths [^3^].

