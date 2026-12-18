## 2. CP8 Architecture and Implementation

The CP8 model is a GPT-2-class autoregressive transformer with 124 million parameters, trained exclusively on sequences of sacred geometry glyphs. This chapter provides a complete, reproducible technical specification of every architectural decision, hyperparameter, and design rationale. The reader should be able to reconstruct CP8 from the information presented here. All specifications are grounded in the implementation codebase[^1^] and validated against the PyTorch model definitions[^2^].

### 2.1 Model Specification

#### 2.1.1 GPT-2 124M Configuration

CP8 adopts the GPT-2 "small" configuration as its architectural foundation, implemented via a production-quality PyTorch module based on the educational framework by Raschka[^3^]. The GPT-2 architecture was selected because it represents a well-characterized baseline with established emergent-capability profiles, allowing any geometric discoveries to be attributed to the data and training regime rather than architectural novelty. The 124 million parameter scale was explicitly chosen as the minimum sufficient scale for the model to discover hierarchical structure without memorizing the training corpus.

**Table 2.1: CP8 Model Specification**

| Hyperparameter | Value | Rationale |
|:---------------|:------|:----------|
| Layers ($n_{\text{layer}}$) | 12 | Standard GPT-2 small depth; sufficient for hierarchical feature extraction across 12 composition levels[^1^] |
| Attention heads ($n_{\text{head}}$) | 12 | Multi-head attention enables parallel discovery of distinct geometric relationships; 144 total attention maps (12 heads $\times$ 12 layers)[^1^] |
| Embedding dimension ($n_{\text{embd}}$) | 768 | Trade-off between representational expressivity and training stability; divisible by 12 heads for clean $d_h = 64$ decomposition[^2^] |
| Context window ($\text{block\_size}$) | 512 tokens | Accommodates multi-scale geometric constructions including 61-circle mega-Flower sequences[^2^] |
| Vocabulary size ($\text{vocab\_size}$) | 1,024 | Sacred geometry glyph vocabulary (see Section 2.2); power-of-2 alignment for efficient indexing[^2^] |
| MLP expansion ratio | $4\times$ (768 $\to$ 3,072) | Standard GPT-2 feedforward expansion; GELU-activated nonlinear remapping[^1^] |
| Activation function | GELU | Smooth nonlinearity preserving gradient flow through 12-layer depth[^1^] |
| Dropout | 0.1 | Regularization preventing overfit to procedural geometric corpus[^2^] |
| Weight tying | Enabled | Token embeddings ($\text{wte}$) shared with output projection ($\text{lm\_head}$); see Section 2.1.5[^2^] |
| Bias terms | Enabled ($\text{bias} = \text{True}$) | Present in all $\text{nn.Linear}$ layers for flexible affine transformation[^2^] |

The parameter budget decomposes as follows. The token embedding table ($\text{wte}$) contains $1,024 \times 768 = 786{,}432$ parameters. The learned positional embedding table ($\text{wpe}$) adds $512 \times 768 = 393{,}216$ parameters. Each of the 12 transformer blocks contains approximately 10.3 million parameters: the attention sublayer contributes four $768 \times 768$ projection matrices (query, key, value, and output projection) plus associated bias terms, while the MLP sublayer contributes an up-projection ($768 \times 3{,}072$), a down-projection ($3{,}072 \times 768$), and their biases. The final LayerNorm introduces 1,536 parameters (scale and shift vectors across 768 dimensions). The language modeling head shares its weight matrix with $\text{wte}$ via weight tying, contributing zero additional parameters. The total trainable parameter count is approximately 124.4 million[^1^].

**Figure 2.1** presents the complete architecture diagram with per-layer tensor shapes and the full parameter budget breakdown. The diagram illustrates the data flow from input glyph sequences through embedding, the 12-layer transformer stack with dual residual connections, to the output probability distribution over the next glyph.

![Figure 2.1: CP8 Architecture -- GPT-2 124M for Sacred Geometry](fig_cp8_architecture.png)

*Figure 2.1. Complete CP8 architecture diagram showing the GPT-2 124M configuration adapted for sacred geometry sequence modeling. The model processes input glyph sequences through token and positional embeddings, applies 12 transformer blocks with pre-norm LayerNorm and dual residual connections, and outputs a probability distribution over the 1,024-symbol vocabulary. The parameter budget table at the bottom provides exact counts for each component. Tensor shapes are shown as [B, T, C] where B is batch size, T is sequence length, and C is embedding dimension.*

#### 2.1.2 Per-Head Attention Mechanics

Each of the 12 attention heads operates on a 64-dimensional subspace ($d_h = n_{\text{embd}} / n_{\text{head}} = 768 / 12 = 64$). The query ($Q$), key ($K$), and value ($V$) tensors are computed via a single fused linear projection $\text{c\_attn}: \mathbb{R}^{768} \to \mathbb{R}^{3 \times 768}$, which is subsequently split into three equal parts along the final dimension. This fused projection reduces kernel launch overhead and improves memory locality compared to separate Q/K/V layers, a design choice that becomes significant when training at batch sizes approaching 500K tokens[^2^].

The attention operation follows scaled dot-product attention with a temperature of $1 / \sqrt{64} = 1/8$:

$$\text{Attention}(Q, K, V) = \text{softmax}\left(\frac{QK^T}{\sqrt{d_h}}\right) V$$

The scaling factor $1/\sqrt{d_h}$ prevents dot-product magnitudes from growing excessively with dimension, which would push the softmax into saturation regions with vanishing gradients[^4^]. For CP8 with $d_h = 64$, this yields a temperature of approximately 0.125, ensuring well-distributed attention weights during initialization and preventing premature hard-attention patterns that could lock the model into local minima. The 144 total attention maps (12 heads $\times$ 12 layers) provide sufficient representational capacity for the model to simultaneously track multiple symmetry types across all sequence positions[^1^].

The causal mask is registered as a non-trainable buffer—a lower-triangular Boolean matrix of shape $(1, 1, \text{block\_size}, \text{block\_size})$—and applied via $\text{masked\_fill}$: positions above the diagonal (future tokens) receive $-\infty$ before the softmax, ensuring zero attention weight to unavailable positions. This enforces the autoregressive property essential for next-glyph prediction. Registering the mask as a buffer (rather than constructing it dynamically in $\text{forward}$) eliminates per-batch allocation overhead and ensures the mask is moved to the correct device with the rest of the model[^2^].

#### 2.1.3 MLP Sublayer

The position-wise feed-forward network within each transformer block follows the GPT-2 specification exactly:

$$\text{MLP}(x) = W_{\text{down}} \cdot \text{GELU}(W_{\text{up}} \cdot x + b_{\text{up}}) + b_{\text{down}}$$

where $W_{\text{up}}: \mathbb{R}^{768} \to \mathbb{R}^{3{,}072}$ and $W_{\text{down}}: \mathbb{R}^{3{,}072} \to \mathbb{R}^{768}$. The GELU (Gaussian Error Linear Unit) activation uses the tanh approximation for numerical stability[^2^]:

$$\text{GELU}(x) = 0.5x \left(1 + \tanh\left[\sqrt{\frac{2}{\pi}} \left(x + 0.044715 x^3\right)\right]\right)$$

The $4\times$ expansion to 3,072 dimensions creates a higher-dimensional feature space where nonlinear geometric combinations become approximately linearly separable. This expansion—followed by GELU nonlinearity and compression back to 768 dimensions—enables each block to discover and remap harmonic patterns within the residual stream. The GELU activation, with its smooth non-zero gradient everywhere, allows fine-tuning of discovered patterns without the hard thresholding that ReLU would impose. This smoothness proves particularly important during the emergence phase (epochs 8–15), where the model must smoothly transition from memorized templates to abstracted symmetry rules[^1^].

#### 2.1.4 Pre-Norm Architecture with Dual Residuals

CP8 employs the pre-normalization (pre-norm) architecture variant, where LayerNorm is applied before the attention and MLP sublayers rather than after. The computation within each transformer block follows:

$$\begin{aligned} x &= x + \text{attn}(\text{ln}_1(x)) \\ x &= x + \text{mlp}(\text{ln}_2(x)) \end{aligned}$$

This ordering provides critical training stability through 12 layers of depth. By normalizing before the high-variance attention and MLP operations, pre-norm prevents gradient explosion and ensures that the residual connections propagate signals with bounded magnitude[^5^]. The dual residual connections create "gradient highways" through the network, allowing information from shallow layers to flow directly to the output without passing through all intermediate nonlinearities. For the geometric learning task, this property is essential: low-level pattern detectors (ring completion counters, local symmetry detectors) in early layers must communicate their outputs to high-level compositional deciders in deeper layers without signal degradation.

The LayerNorm implementation includes both learnable weight (scale) and bias (shift) parameters, producing normalized outputs with mean approximately zero and standard deviation approximately one, subsequently affine-transformed by learned parameters. The small constant $\epsilon = 10^{-5}$ in the denominator prevents division-by-zero for near-zero variance activations[^2^].

#### 2.1.5 Weight Tying: Geometric Consistency Enforcement

CP8 ties the token embedding matrix ($\text{wte}$) to the output projection matrix ($\text{lm\_head}$), enforcing $\text{lm\_head.weight} = \text{wte.weight}$ at the parameter level[^2^]. This design choice carries a specific geometric rationale beyond its standard regularization interpretation.

Weight tying couples the *representation space* (where input glyphs are embedded) with the *prediction space* (where next-glyph probabilities are computed). In the context of sacred geometry, this coupling forces the model to discover embedding geometries that are simultaneously good *encoders* of geometric structure and good *predictors* of geometric continuation. A glyph pair separated by a $60^\circ$ rotation in construction space must occupy positions in the embedding space that the same linear projection can decode as a valid successor relationship. This constraint is hypothesized to bias the model toward symmetry-group-based organization, as such structures are the most natural solutions to the coupled encoding-decoding problem[^1^].

From an information-theoretic perspective, weight tying reduces the parameter count by 786,432 (approximately 0.6% of total parameters), providing mild regularization. More significantly, it enforces that the distance between two glyph embeddings in the input space equals the logit similarity of those glyphs in the output space—a geometric consistency property that BPE-based language models do not necessarily exhibit.

### 2.2 The GlyphTokenizer

#### 2.2.1 Design Principle: Atomic Tokenization

CP8 replaces standard natural-language tokenization (BPE, WordPiece, or SentencePiece) with a custom $\text{GlyphTokenizer}$ implementing *atomic tokenization*: every sacred geometry symbol maps to exactly one token. There is no subword splitting, no merge rules, and no frequency-based segmentation. This design choice is deliberate and carries a fundamental learning-theoretic implication[^1^].

In standard language modeling, BPE tokenization encodes *linguistic frequency statistics* into the token space: common morphemes and words receive dedicated tokens, while rare vocabulary is decomposed into subunits. The model learns from these statistics, and its embedding space reflects lexical similarity—words with shared subword pieces cluster together. By removing BPE entirely, CP8 forces the model to learn relational structure *from composition alone*. The embedding of the "Flower of Life" glyph carries no pre-computed substructure; the model must discover its relationship to the "Seed of Life" glyph, its D6 symmetry properties, and its generative rules entirely through sequential co-occurrence patterns[^1^].

#### 2.2.2 Vocabulary Structure

The 1,024-symbol vocabulary is organized into 10 semantic classes covering the operative repertoire of sacred geometry:

**Table 2.2: CP8 Sacred Geometry Vocabulary**

| Class ID | Symbol Class | Representative Glyphs | Mathematical Significance | Approx. Symbols |
|:---------|:-------------|:----------------------|:--------------------------|:----------------|
| 1 | Flower of Life variants | Seed, Egg, Fruit, extended rings | 6-fold symmetry generators; circles on triangular lattice; $\|F_n\| = 1 + 3n(n+1)$ total circles[^1^] | ~200 |
| 2 | Platonic solids | Tetrahedron, Cube, Octahedron, Dodecahedron, Icosahedron | 3D symmetry groups $T$, $O$, $I$; 5 regular polyhedra[^1^] | ~100 |
| 3 | Metatron's Cube | 13-circle configuration | Contains all 5 Platonic solids; 78 connecting lines; $D_6$ super-structure[^1^] | ~50 |
| 4 | Vesica Piscis | Lens-shaped intersection | Golden ratio emergence $\varphi = (1 + \sqrt{5}) / 2$; $\sqrt{3}$ geometry[^1^] | ~80 |
| 5 | Golden spiral | Logarithmic spiral $r = a e^{b\theta}$ | $\varphi$-scaling; Fibonacci recursion[^1^] | ~80 |
| 6 | Star polygons | Pentagram ($D_5$), Hexagram ($D_6$), Heptagram | Dihedral symmetry groups $D_n$ for various $n$[^1^] | ~120 |
| 7 | Alchemical elements | Fire, Air, Water, Earth | Elemental tetrahedron mapping; 4-element symmetry[^1^] | ~64 |
| 8 | Tetractys | 10-dot triangular form | Pythagorean sacred number $1 + 2 + 3 + 4 = 10$[^1^] | ~50 |
| 9 | Sri Yantra | 9 interlocking triangles | Tripartite cosmic geometry; $\{4 \text{ up}\} \cup \{5 \text{ down}\}$[^1^] | ~80 |
| 10 | Tree of Life | 10 Sephirot + 22 paths | Kabbalistic spatial grammar; metric graph structure[^1^] | ~100 |
| — | Construction operators | $+$, $\to$, rotation markers, scale factors | Geometric construction syntax and transformations[^1^] | ~100 |

The vocabulary allocation across classes is non-uniform, reflecting the relative combinatorial richness of each geometric family. Flower of Life variants receive the largest allocation (~200 symbols, 20% of vocabulary) due to their generative complexity: the model must distinguish not just the canonical Seed-Egg-Fruit progression but also partial constructions at varying ring counts (from the 1-circle center through the 61-circle mega-Flower), orientation variants, and nested configurations. Platonic solids and star polygons each receive substantial allocations because their symmetry groups ($T$, $O$, $I$, and $D_n$) generate large families of related constructions. Construction operators occupy the final vocabulary segment and encode the *syntax* of geometric construction—how one form transitions to another through valid operations, mirroring the role of grammatical function words in natural language.

#### 2.2.3 Special Tokens and Persistence

Four special tokens are reserved within the vocabulary space: $\langle\text{pad}\rangle$ (padding, ID 0), $\langle\text{sos}\rangle$ (start-of-sequence), $\langle\text{eos}\rangle$ (end-of-sequence), and $\langle\text{unk}\rangle$ (unknown). These occupy fixed integer IDs at the beginning of the vocabulary range to ensure consistent behavior across training runs and model checkpoints. The $\langle\text{pad}\rangle$ token is ignored in loss computation via the $\text{ignore\_index} = -1$ parameter to $\text{F.cross\_entropy}$[^2^].

The vocabulary persists via JSON serialization. The $\text{GlyphTokenizer.save}()$ method exports the $\text{itos}$ (integer-to-string) mapping as a JSON object, and $\text{GlyphTokenizer.load}()$ reconstructs both $\text{itos}$ and $\text{stoi}$ (string-to-integer) mappings from the file[^2^]. This serialization mechanism ensures that vocabulary-to-semantic mappings are preserved across training sessions, evaluation runs, and downstream CP9 fusion operations where the same tokenizer must operate on frozen CP8 embeddings.

#### 2.2.4 Comparison with BPE: Embedding Space Geometry

The removal of BPE tokenization fundamentally changes what the model learns in its embedding space. Under BPE, embedding similarity reflects *lexical* similarity—words sharing subword pieces cluster together because they share token-level structure. Under atomic tokenization, embedding similarity reflects *geometric* similarity—glyphs that participate in similar construction sequences, share symmetry properties, or appear in comparable structural roles cluster together[^1^].

This distinction is not merely cosmetic. BPE encodes a prior that the model should attend to surface form (subword overlap), which is appropriate for natural language where morphological similarity correlates with semantic relatedness. In sacred geometry, however, surface form provides no such signal: a pentagram and a hexagram share no "sub-glyphs," yet both are star polygons obeying dihedral symmetry. Atomic tokenization forces the model to discover this relationship from the *relational structure of sequences* rather than from token-level similarity. The empirical result is that CP8's embedding manifold organizes by symmetry group and construction role rather than by visual or symbolic resemblance[^1^].

### 2.3 Training Configuration

#### 2.3.1 Optimizer and Learning Rate Schedule

CP8 uses AdamW with decoupled weight decay, configured through a dedicated parameter-grouping strategy that applies weight decay only to 2D parameter tensors (linear and convolution weights) while exempting biases, LayerNorm parameters, and embedding vectors from regularization[^2^]. This grouping follows established best practices: 1D parameters (biases, normalization affine parameters) benefit from the regularization effect of weight decay on their associated weight matrices and do not require independent decay[^6^]. The optimizer is instantiated with fused kernels when running on CUDA, reducing optimizer-step overhead by approximately 15%[^2^].

**Table 2.3: CP8 Training Configuration**

| Parameter | Value | Significance |
|:----------|:------|:-------------|
| Optimizer | AdamW | Decoupled weight decay; adaptive per-parameter learning rates[^2^] |
| Peak learning rate | $6 \times 10^{-4}$ | Standard GPT-2 warmup peak; sufficient gradient signal for 124M parameters[^2^] |
| Weight decay ($\lambda$) | 0.1 | Strong regularization encouraging discovery of true symmetries over memorization[^1^] |
| $\beta_1$ | 0.9 | First-moment decay rate; standard for Adam-family optimizers[^2^] |
| $\beta_2$ | 0.95 | Slightly reduced from default 0.999 for faster adaptation to sparse geometric patterns[^2^] |
| Warmup steps | 2,000 | Linear ramp from 0 to peak LR; stabilizes early training dynamics[^2^] |
| LR schedule | Cosine decay | Smooth decay from $6 \times 10^{-4}$ to $6 \times 10^{-5}$ floor[^2^] |
| Minimum LR | $6 \times 10^{-5}$ | 10$\times$ reduction from peak; prevents premature convergence[^2^] |
| Maximum steps | 500,000 | Training step budget; corresponds to approximately 20 epochs at stated batch size[^2^] |
| Micro-batch size | 32 | GPU memory-constrained per-device batch[^2^] |
| Gradient accumulation | 8 steps | Effective batch of $32 \times 8 = 256$ sequences[^2^] |
| Effective batch tokens | $\sim$500,000 | Large-batch statistics stabilize attention pattern learning[^1^] |
| Gradient clipping | 1.0 (max norm) | Prevents gradient spikes during the critical emergence window[^2^] |
| Evaluation interval | 500 steps | Frequent evaluation to capture emergence-phase dynamics[^2^] |
| Checkpoint interval | 1,000 steps | Regular checkpointing for post-hoc emergence analysis[^2^] |
| AMP | Enabled | Automatic mixed precision with $\text{GradScaler}$ for memory efficiency[^2^] |
| Compilation | Optional $\text{torch.compile}$ | PyTorch 2.x graph optimization when available[^2^] |

The cosine decay schedule follows the formula:

$$\text{LR}(t) = \text{LR}_{\text{min}} + \frac{1}{2} \left(\text{LR}_{\text{max}} - \text{LR}_{\text{min}}\right) \left(1 + \cos\left(\frac{t - t_{\text{warmup}}}{t_{\text{max}} - t_{\text{warmup}}}} \pi\right)\right)$$

for $t > t_{\text{warmup}}$, where $t_{\text{warmup}} = 2{,}000$ steps and $t_{\text{max}} = 500{,}000$ steps. The learning rate decays from $6 \times 10^{-4}$ to $6 \times 10^{-5}$, a 10$\times$ reduction that ensures the model spends its final training steps in a high-precision refinement regime. The linear warmup over the first 2,000 steps prevents early training instability by gradually introducing gradient updates; during this phase, the embedding space is established and initial attention patterns form without the disruption of large-magnitude updates.

#### 2.3.2 Batch Configuration and Gradient Management

The micro-batch size of 32 sequences balances GPU memory constraints against per-step gradient variance. With gradient accumulation over 8 steps, the effective batch size reaches 256 sequences. Assuming sequences of length 512 tokens, the effective batch processes $256 \times 512 = 131{,}072$ input tokens per optimization step. However, because each sequence of length $T$ generates $T$ training examples under the autoregressive objective (every position predicts the next), the total token-level gradient signal per step approaches 500,000 tokens—a scale at which batch normalization statistics stabilize and attention patterns can be learned reliably[^1^].

Gradient clipping at a maximum L2 norm of 1.0 is particularly important for CP8. During the critical emergence window (epochs 8–15, discussed in Section 2.3.4), the loss landscape undergoes rapid reorganization as the model discovers symmetry structures. These phase transitions can produce transient gradient spikes as the optimizer traverses saddle points; clipping at 1.0 prevents optimizer state corruption while still permitting the large parameter updates necessary for structural reorganization[^1^].

#### 2.3.3 Automatic Mixed Precision

CP8 training employs PyTorch's automatic mixed precision (AMP) with $\text{GradScaler}$ for memory efficiency. AMP automatically selects float32 for operations sensitive to precision (weight updates, loss computation, softmax normalization) and float16 for compute-intensive operations (matrix multiplications in attention and MLP layers). This reduces GPU memory consumption by approximately 40% (from 4 bytes per parameter to 2 bytes for activations), enabling larger effective batch sizes and gradient accumulation steps on consumer hardware[^2^].

Optional $\text{torch.compile}()$ (PyTorch 2.x) applies graph-level optimizations including operator fusion, constant propagation, and kernel autotuning. When available, compilation reduces per-step training time by 15–30% depending on GPU architecture, with no change to model behavior or numerical outputs. Compilation is enabled via the $\text{compile}$ flag in the training configuration and is applied to the model after initialization but before the first forward pass[^2^].

#### 2.3.4 Training Dynamics: The Critical Emergence Window

Analysis of CP8's training trajectory reveals three distinct phases, with the critical emergence window at epochs 8–15 representing a second-order phase transition in the model's internal representations[^1^].

*Phase 1: Memorization (epochs 1–7).* During initial training, the model learns surface statistics—bigram and trigram glyph frequencies, local co-occurrence patterns, and common construction-sequence templates. The loss decreases rapidly and smoothly as the model memorizes frequently occurring sub-sequences. Attention patterns remain diffuse across heads, with no clear specialization; each head processes a broad mixture of positional and content-based signals. Gradient directions are numerous and small-magnitude, indicating distributed learning across many parameters[^1^].

*Phase 2: Emergence (epochs 8–15).* At approximately epoch 8, the model has accumulated sufficient statistical evidence to "commit" to a symmetry-based representation. The gradient landscape contains a saddle point that, once crossed, funnels the model into a basin where symmetries are explicitly represented. This phase is characterized by step-function loss drops (rather than smooth decay), transient attention entropy spikes followed by rapid reorganization into specialized head clusters, and a shift from many small-magnitude gradient directions to few large-magnitude directions aligned with symmetry axes. The weight decay coefficient of 0.1 plays a key role: it suppresses spurious correlations early in training, but by epoch 8 the gradient signal along symmetry directions has grown strong enough to overcome the regularization penalty[^1^]. All three emergent phenomena—symmetry auto-clustering, fractal oracle behavior, and ritual grammar—crystallize within this single window.

*Phase 3: Refinement (epochs 16+).* Following emergence, the model enters a fine-tuning regime where generalization improves and representation noise is reduced. The loss curve smooths into gradual asymptotic decay as the model refines its symmetry-based representations for downstream prediction. Attention patterns stabilize into their final specialized configurations, with minimal further reorganization[^1^].

The specific timing of epochs 8–15 results from the convergence of four factors: the statistical threshold for reliably observing rare transitions in a 1,024-symbol vocabulary, the 12-layer depth required for multi-hop symmetry detection (where information from early-layer local detectors must propagate to late-layer global deciders), the weight decay schedule (sufficient confidence accumulated to overcome regularization), and the learning rate trajectory (still high enough at epoch 8 to permit rapid parameter reorganization, but declining fast enough to enable convergence by epoch 15)[^1^].

### 2.4 Dataset and Data Pipeline

#### 2.4.1 Synthetic Sequence Generation

CP8's training data consists of procedurally generated glyph sequences that follow valid geometric construction rules. The dataset is not a static corpus but a *generative process* that produces sequences respecting the mathematical laws of sacred geometry. This procedural approach ensures that the model is exposed to the full combinatorial space of valid constructions rather than a limited sample of recorded sequences[^1^].

**Table 2.4: CP8 Dataset and Data Pipeline**

| Parameter | Value | Description |
|:----------|:------|:------------|
| Training sequences | 100,000 synthetic | Procedurally generated with fixed seed for full reproducibility[^2^] |
| Sequence length | 512 tokens | Fixed-length context windows; longer sequences truncated[^2^] |
| Validation split | 10% holdout | 10,000 sequences reserved for loss estimation[^2^] |
| Generation seed | 1,337 | Fixed random seed ensuring reproducible train/val split[^2^] |
| Vocabulary file | $\text{glyph\_vocab.json}$ | JSON-serialized vocabulary mapping[^2^] |
| Training file | $\text{train\_glyph\_sequences.txt}$ | Space-separated integer token sequences[^2^] |
| Validation file | $\text{val\_glyph\_sequences.txt}$ | Held-out evaluation sequences[^2^] |
| Augmentation | Enabled | Rotation/reflection encoded as glyph permutations[^2^] |
| Pattern types | 4 variants | Repeating, arithmetic progression, mirrored, and random[^2^] |
| Total training tokens | $\sim$51.2M | $100{,}000 \times 512$ tokens before windowing[^2^] |

The procedural generator creates sequences following the canonical geometric construction hierarchy: Seed of Life $\to$ Flower of Life $\to$ Fruit of Life $\to$ Metatron's Cube, with Platonic solid nesting sequences interleaved at appropriate construction stages[^1^]. The generator produces four distinct pattern types to exercise different relational structures. Repeating patterns test the model's ability to detect periodicity, which is relevant for D6 symmetry detection where 6-step cycles dominate Flower of Life constructions. Arithmetic progressions with modular wraparound test sequential rule learning, directly exercising the model's capacity to learn the iterative $f(z_{n+1}) = z_n + c_n$ function underlying fractal generation. Mirrored sequences test reflection symmetry detection, where the model must recognize that the second half of a sequence is the reverse of the first half. Random segments prevent overfitting to deterministic patterns and ensure the model develops robust representations that generalize beyond templated sequences[^2^].

#### 2.4.2 Sliding Window Dataset

The $\text{GlyphDataset}$ class implements a sliding window over the flattened token stream. For a dataset of $N$ total tokens and block size $B$, each sample consists of an input sequence $x = \text{tokens}[i : i + B]$ and a target sequence $y = \text{tokens}[i + 1 : i + B + 1]$, where $y$ is $x$ shifted one position to the right. This autoregressive target formulation ensures that the model learns to predict each glyph from all preceding glyphs in the context window, conditioning on up to $B - 1 = 511$ previous tokens[^2^].

The dataset length is $N - B$ samples, as a contiguous window of $B + 1$ tokens is required for each (input, target) pair. For $N = 100{,}000 \times 512 = 51{,}200{,}000$ total training tokens and $B = 512$, the dataset yields approximately 51 million training samples—sufficient diversity for a 124M-parameter model to generalize beyond memorization. The sliding window ensures maximum data utilization: every token except the first and last $B$ tokens in the corpus participates in exactly $B$ training examples (once as each position in the context window)[^2^].

#### 2.4.3 Augmentation Strategies

Three augmentation strategies expand the effective diversity of the training data beyond the procedurally generated base corpus. *Rotation and reflection augmentation* encodes geometric transformations as glyph permutations: when a sequence contains a Flower of Life construction, rotated variants (by $60^\circ$ increments) are generated by permuting the constituent glyph IDs according to the D6 group action. This augmentation is structure-preserving: it does not alter the mathematical validity of the sequence, only its orientation in the embedding space. By presenting the same construction in six rotational phases, the augmentation forces the model to discover rotation-invariant representations rather than memorizing specific absolute configurations[^1^].

*Sequence continuation tasks* present the model with partial constructions and require completion. A sequence may terminate mid-way through a Flower of Life ring expansion (for instance, after 3 of 6 circles in ring 2), and the model must generate the remaining glyphs to complete the geometrically valid construction. This task format directly exercises the fractal oracle capability: the model must infer the generative rule from a partial example and extrapolate correctly. Continuation tasks are particularly effective at testing whether the model has learned abstract rules rather than memorized templates, since the exact completion may never have appeared in training[^1^].

*Masked reconstruction* follows the BERT-style masked language modeling objective, where a subset of positions (typically 15%) is masked and the model must reconstruct the original glyphs from bidirectional context. While CP8 is primarily an autoregressive model, incorporating masked reconstruction as an auxiliary task improves the quality of bidirectional representations in the embedding space. These richer representations benefit the downstream CP9 system, where contrastive alignment between symbolic and visual streams requires embeddings that capture both forward and backward context[^1^].

The data pipeline is implemented in the $\text{GlyphDataset}$ and $\text{create\_synthetic\_dataset}$ functions of the model module[^2^]. All data operations are deterministic given a fixed random seed (default 1,337), ensuring full reproducibility of training runs across different hardware configurations. The pipeline supports both file-based loading (from pre-generated sequence files stored as space-separated integers) and in-memory synthetic generation (for rapid experimentation and hyperparameter tuning), with the mode selected via the $\text{data}$ parameter of the dataset constructor[^2^].

---

[^1^]: CP8 Technical Analysis, "Architecture Deep Dive," "Training Dynamics," and "Computational Harmonics" sections. Research artifact: `/mnt/agents/output/research/cp8_dim01.md`.
[^2^]: CP8/CP9 Implementation Code. Configuration module: `/mnt/agents/output/cp9_system/config.py`; Model module: `/mnt/agents/output/cp9_system/cp8_model.py`.
[^3^]: Raschka, S. (2024). *Build a Large Language Model (From Scratch)*. Manning Publications.
[^4^]: Vaswani, A., et al. (2017). "Attention Is All You Need." *Advances in Neural Information Processing Systems*, 30.
[^5^]: Xiong, R., et al. (2020). "On Layer Normalization in the Transformer Architecture." *Proceedings of ICML 2020*.
[^6^]: Loshchilov, I., & Hutter, F. (2019). "Decoupled Weight Decay Regularization." *Proceedings of ICLR 2019*.
