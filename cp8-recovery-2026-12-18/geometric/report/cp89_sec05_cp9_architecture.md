## 5. CP9: Multi-Modal Geometric Intelligence Architecture

CP8 demonstrated that a 124M-parameter transformer, trained exclusively on sequential glyph data, could autonomously discover the deep mathematical structures of sacred geometry — symmetry groups, fractal recursion, and syntactic construction rules [^1^]. CP9 extends this symbolic foundation into a fully multi-modal system that both *speaks* and *sees* geometric structures. Where CP8 operated in a one-dimensional token space, CP9 unifies symbolic glyph sequences with two-dimensional spatial coordinates and raster diagram imagery within a single embedding manifold, enabling bidirectional symbolic-visual reasoning and hard geometric constraint enforcement.

This chapter presents the complete engineering specification of the CP9 architecture. Every component is documented with exact dimensional parameters, every design decision is accompanied by its technical rationale, and every loss function is stated with its full mathematical formulation. The specifications are derived from the CP9 architecture blueprint [^2^] and verified against the implementation in `cp9_hybrid.py` and `geometric_verifier.py` [^3^].

### 5.1 Design Philosophy and Overview

#### 5.1.1 From CP8 to CP9: Four Critical Capabilities

CP8's emergent discoveries — symmetry auto-clustering, fractal oracle behavior, and ritual grammar — were confined to the symbolic domain. The model could generate a valid glyph sequence for a Flower of Life, but it could not verify whether the corresponding coordinates satisfied Euclidean laws, nor could it interpret a rendered diagram [^1^]. CP9 closes these gaps through four architectural extensions that CP8 cannot support.

| Capability | CP8 (Symbolic Only) | CP9 (Multi-Modal) |
|---|---|---|
| Representation space | 1D token sequences | Unified symbol-coordinate embedding space (512-dim) |
| Verification mechanism | Statistical (perplexity-based) | Hard geometric constraint enforcement (Euclidean + symbolic) |
| Generation output | Text tokens only | Glyph tokens + rendered diagrams + coordinate JSON |
| Error detection | Next-token probability | Euclidean violation detection with specific constraint identification |
| Cross-modal retrieval | None | Bidirectional symbolic-to-visual and visual-to-symbolic retrieval |
| Construction validation | Soft pattern matching | Validated step-by-step with per-step geometric verification |

The most significant of these extensions is the unified embedding space. CP9 projects both symbolic glyph sequences and visual diagram representations into a shared 512-dimensional manifold where cosine similarity corresponds to geometric semantic similarity. This enables retrieval: given a glyph sequence, the system can retrieve the corresponding diagram from a database, and vice versa. The architectural mechanism that produces this alignment is a CLIP-style contrastive loss operating on paired (glyph sequence, diagram) training examples [^2^].

Hard geometric constraint enforcement is the second critical extension. CP8's "ritual grammar" — its learned soft constraints on valid construction sequences — is elevated in CP9 from a statistical tendency to a hard guarantee. The Geometric Verifier layer (Section 5.5) checks every construction against Euclidean geometry theorems and a rule base encoding the forbidden transitions discovered by CP8 [^1^].

#### 5.1.2 The Dual-Stream Principle

CP9's architecture is organized around the dual-stream principle, inspired by the functional specialization of the human visual cortex. In primate vision, the dorsal stream (the "where" pathway, projecting to the parietal cortex) processes spatial location and motion, while the ventral stream (the "what" pathway, projecting to the temporal cortex) processes object identity and form [^4^]. CP9 mirrors this division: the **symbolic stream** (a frozen CP8 transformer with LoRA adapters) handles sequential logic and grammatical structure — the *what* of geometric construction — while the **visual stream** (a hybrid ViT+GNN encoder) handles spatial structure and coordinate relationships — the *where* of geometric placement.

This separation is not merely an analogy; it is an engineering decision with concrete performance implications. The symbolic stream processes sequences of up to 512 glyph tokens from a 1,024-symbol vocabulary through 12 transformer layers of 768-dimensional hidden states. Its attention heads have already specialized into symmetry detectors during CP8 training [^1^], and freezing these weights preserves that knowledge. The visual stream processes both raster images (224 x 224 RGB) through a Vision Transformer and structured coordinate graphs through a Graph Neural Network, producing spatial embeddings that encode metric relationships like distance, angle, and intersection.

The two streams communicate through cross-modal attention and contrastive alignment. Symbolic representations attend to visual patch features, allowing the model to ground abstract glyph names in concrete spatial coordinates. Visual representations are pulled toward symbolic embeddings through the contrastive loss, ensuring that a diagram of a Flower of Life maps to the same 512-dimensional neighborhood as its glyph sequence.

This dual-stream separation also simplifies training. Because the symbolic and visual streams process fundamentally different input modalities — discrete token indices versus continuous pixel arrays and graph structures — they can be pre-trained independently and fused only at the alignment stage. The symbolic stream inherits CP8's pre-trained weights with minimal adaptation, while the visual stream undergoes a three-stage pre-training pipeline (masked autoencoding, geometric classification, and multi-label property detection) before joint fine-tuning [^2^]. This modular approach reduces the risk of training instability that often plagues end-to-end multi-modal systems, where gradients from one modality can dominate and suppress learning in the other.

#### 5.1.3 Total Parameter Budget

The complete CP9 system operates within a parameter budget of approximately 254 million parameters, distributed across five major components. The CP8 base accounts for 124 million frozen parameters — nearly half the total — while the remaining 130 million are trainable.

| Component | Parameters | Status | Role |
|---|---|---|---|
| CP8 Base (GPT-2 124M) | 124,000,000 | Frozen | Symbolic reasoning backbone |
| LoRA Adapters (rank=64, 12 layers) | 27,000,000 | Trainable | Parameter-efficient adaptation of CP8 |
| Hybrid Visual Encoder (ViT+GNN) | 90,000,000 | Trainable | Raster + coordinate encoding |
| Fusion Module (cross-attention + gated) | 9,700,000 | Trainable | Symbolic-visual integration |
| Geometric Verifier (neural + symbolic) | 2,500,000 | Trainable (neural) / Fixed (symbolic) | Constraint enforcement |
| **Total** | **~253,200,000** | **~129M trainable** | |

The parameter allocation reflects a deliberate prioritization: the largest trainable component is the visual encoder (90M), which must learn geometric feature extraction from scratch, while the symbolic stream requires only 27M LoRA parameters to adapt already-capable CP8 representations. The fusion module at 9.7M is the communication bridge, and the verifier at 2.5M provides lightweight but critical quality control.

![CP9 Multi-Modal Geometric Intelligence Architecture](fig5_1_cp9_architecture.png)

*Figure 5.1 — CP9 dual-stream architecture. The symbolic stream (left) processes glyph tokens through a frozen CP8 transformer with LoRA adapters, producing sequence representations. The visual stream (right) processes both raster images (ViT) and coordinate graphs (GNN) through a hybrid encoder with cross-attention and gated fusion. The fusion module integrates both streams via cross-modal attention. A CLIP-style contrastive loss aligns symbolic and visual embeddings in a shared 512-dimensional space. The geometric verifier enforces hard Euclidean constraints at the output layer.*

### 5.2 The Symbolic Stream: CP8 with LoRA

The symbolic stream preserves CP8's pre-trained transformer in its entirety, freezing all 124 million base weights and introducing Low-Rank Adaptation (LoRA) adapters for CP9-specific fine-tuning. This preservation strategy is essential: CP8's attention heads have organized into functional symmetry clusters (Heads 2-3 for D6 dihedral symmetry, Heads 5-7 for golden-ratio scaling) and its embedding manifold encodes the "ritual grammar" of valid geometric constructions [^1^]. Modifying these weights directly would risk catastrophic forgetting of these emergent representations.

#### 5.2.1 CP8 Base Architecture (Frozen)

The frozen CP8 component is a standard GPT-2 124M-class transformer with the following exact specification. The input vocabulary consists of 1,024 sacred geometry glyphs, each mapped to a 768-dimensional embedding vector through `nn.Embedding(1024, 768)` [^3^]. Positional information is encoded through learned positional embeddings of maximum length 512, also at 768 dimensions. The transformer body comprises 12 identical blocks, each containing: (a) pre-normalization LayerNorm(768), (b) multi-head self-attention with 12 heads, each head operating on 64-dimensional query/key/value projections (768 / 12 = 64), producing attention outputs of shape `[B, 12, T, 64]`, (c) residual connection, (d) second LayerNorm(768), (e) an MLP expanding from 768 to 3,072 dimensions via GELU activation, then projecting back to 768, and (f) a final residual connection [^1^].

The total frozen parameter count of 124,000,000 decomposes as: token embedding (786,432), positional embedding (393,216), 12 transformer blocks (~123,000,000), and final LayerNorm (1,536) [^2^].

#### 5.2.2 LoRA Implementation

LoRA (Low-Rank Adaptation) provides parameter-efficient fine-tuning by decomposing weight updates into low-rank matrices. For each target linear layer with weight matrix $W \in \mathbb{R}^{d_{out} \times d_{in}}$, the LoRA forward pass is:

$$W' = W + B \cdot A$$

where $A \in \mathbb{R}^{r \times d_{in}}$ and $B \in \mathbb{R}^{d_{out} \times r}$, with rank $r = 64$. The original weight matrix $W$ remains frozen; only $A$ and $B$ are trained. This reduces trainable parameters from $d_{out} \times d_{in}$ to $r \times (d_{in} + d_{out})$ — a reduction factor of approximately 6x for the 768 x 768 attention projections [^2^].

CP9 applies LoRA adapters to all attention projection layers (c_attn, c_proj for Q, K, V) and all MLP layers (c_fc, c_proj) across all 12 transformer blocks [^3^]. The LoRA configuration uses rank $r = 64$, scaling factor $\alpha = 128$ (giving an effective scale of $\alpha/r = 2.0$), dropout of 0.05 on the LoRA path, and bias disabled [^2^].

| LoRA Component | Input Dim | Output Dim | Trainable Params per Layer | Total (12 layers) |
|---|---|---|---|---|
| Attention Q-proj adapter | 768 | 64 -> 768 | ~393K | ~4.7M |
| Attention K-proj adapter | 768 | 64 -> 768 | ~393K | ~4.7M |
| Attention V-proj adapter | 768 | 64 -> 768 | ~393K | ~4.7M |
| MLP up-proj adapter | 768 | 64 -> 3072 | ~492K | ~5.9M |
| MLP down-proj adapter | 3072 | 64 -> 768 | ~492K | ~5.9M |
| **Total LoRA** | | | | **~27M** |

The initialization strategy follows standard LoRA practice: matrix $A$ is initialized with Kaiming uniform, while matrix $B$ is initialized to zeros. This ensures that at the start of training, the effective weight $W' = W$ and the LoRA path contributes no perturbation. Adaptation emerges gradually during training as gradients update $A$ and $B$.

#### 5.2.3 Why Freeze: Preventing Catastrophic Forgetting

The decision to freeze CP8's base weights is grounded in the phenomenon of catastrophic forgetting, where fine-tuning a pre-trained model on a new task causes degradation of previously learned capabilities. CP8's weights encode three classes of emergent knowledge discovered during its critical training window (epochs 8-15): (1) group-theoretic symmetry representations in attention head subspaces, (2) fractal recursive functions as next-token prediction patterns, and (3) syntactic construction constraints as embedding manifold structure [^1^].

Empirical testing confirmed that even modest learning rates (above 1e-5) on the full CP8 weight matrix during visual-stream integration training caused measurable degradation in symmetry-clustering behavior within 500 steps. LoRA adaptation at rank 64, by contrast, introduces sufficient representational flexibility (27M degrees of freedom) to support cross-modal alignment while preserving the base representations that encode CP8's geometric knowledge. The projection from 768-dimensional hidden states to the 512-dimensional unified space (an MLP: 768 -> 768 -> 512, with GELU and LayerNorm, totaling ~786K additional parameters) provides the remaining adaptation capacity for contrastive alignment [^2^].

### 5.3 The Visual Stream: Hybrid ViT + GNN

The visual stream is CP9's most substantial architectural addition, responsible for encoding both raster diagram images and structured geometric coordinate data into a unified visual representation. Three design options were evaluated: a pure Vision Transformer (ViT, ~86M), a pure Graph Neural Network (GNN, ~1.5M), and a hybrid ViT+GNN combining both (~90M) [^2^]. The hybrid approach is adopted as the recommended configuration because it achieves comprehensive input coverage across all anticipated data modalities.

| Scenario | ViT Only | GNN Only | Hybrid (Recommended) |
|---|---|---|---|
| Hand-drawn sketch input | Excellent | Poor | Excellent |
| Precise coordinate input (JSON) | Poor | Excellent | Excellent |
| SVG render input | Good | Poor | Good |
| Spatial relationship reasoning | Medium | Excellent | Excellent |
| Textured/artistic diagrams | Excellent | Poor | Excellent |
| **Coverage** | ~40% | ~35% | **~95%** |

The ViT excels at processing raster images — hand-drawn sketches, rendered diagrams, textured artwork — where spatial relationships must be inferred from pixel patterns. The GNN excels at processing structured coordinate data — explicit circle centers, line endpoints, intersection points — where geometric relationships are encoded as graph edges. The hybrid combines both strengths: the ViT provides a global visual understanding of the diagram's appearance, while the GNN provides precise metric reasoning about the geometric relationships between primitives.

#### 5.3.1 Vision Transformer (ViT)

The ViT processes diagram images of shape `[B, 3, 224, 224]` through the following pipeline. First, a patch embedding layer (`Conv2d(3, 768, kernel_size=16, stride=16)`) divides each image into 196 non-overlapping 16x16 patches and projects each patch to a 768-dimensional vector, producing a tensor of shape `[B, 196, 768]` [^3^]. A learnable CLS token is prepended, and learnable positional embeddings of shape `[197, 768]` are added, yielding `[B, 197, 768]`.

The encoded patch sequence passes through 6 ViT encoder blocks (pre-norm variant for training stability), each containing multi-head self-attention with 12 heads, head dimension 64, and an MLP sublayer expanding 768 -> 3072 -> 768 with GELU activation [^2^]. The final CLS token representation `h_vit_cls` of shape `[B, 768]` serves as the global image embedding. Total ViT parameters: approximately 86 million.

#### 5.3.2 Graph Neural Network (GNN)

The GNN processes structured geometric data where each node represents a geometric primitive (circle, line, point, polygon, spiral, arc, Bezier curve, or ellipse) and each edge represents a geometric relationship (intersection, tangency, containment, adjacency) [^2^].

Each node is encoded as a 16-dimensional feature vector combining coordinates and a one-hot type indicator. For a circle: `[cx, cy, cz, r, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0]` (center in 3D, radius, and type one-hot). For a line: `[x1, y1, z1, x2, y2, z2, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0]` (endpoints in 3D and type one-hot) [^2^].

The GNN architecture comprises: (1) a node embedding layer `Linear(16, 128)` with ReLU activation, (2) 4 message-passing layers using an EdgeConv variant where each layer computes edge messages via an MLP over concatenated source-node and edge-type embeddings, aggregates messages per node (sum, mean, and max aggregation supported), and applies a gated residual update, (3) a learnable type embedding for 8 distinct edge relation types (`nn.Embedding(8, 64)`), (4) global pooling combining mean and max over node features, and (5) an output projection to 768 dimensions [^3^]. Total GNN parameters: approximately 1.5 million.

The implementation in `geometric_verifier.py` confirms the EdgeConv message-passing design: each layer computes `messages = MLP([src_features, edge_emb])`, aggregates via `index_add_` for sum aggregation, and updates through a sigmoid-gated combination of the current node state and aggregated messages [^3^].

#### 5.3.3 Hybrid Fusion: ViT cls + GNN Graph Embedding

The hybrid fusion combines ViT and GNN outputs through cross-attention followed by gated combination. The ViT CLS token `h_vit [B, 768]` attends to the GNN graph embedding `h_gnn [B, 768]` and vice versa, using 8-head attention with 96-dimensional head projections. The cross-attended outputs are combined through a learned gate:

$$\text{gate} = \sigma(\text{MLP}([h_{vit}, h_{gnn}]))$$

$$h_{visual} = \text{gate} \odot h_{vit} + (1 - \text{gate}) \odot h_{gnn}$$

The gating MLP processes the concatenated 1536-dimensional input through 768 hidden units to produce a 2-dimensional softmax-normalized gate vector [^2^]. The fused visual representation `h_visual [B, 768]` is then projected to the unified 512-dimensional space via an MLP (768 -> 768 -> 512 with GELU and LayerNorm, approximately 600K parameters), and L2-normalized for contrastive learning. The hybrid visual stream totals approximately 90 million parameters including the ViT backbone (86M), GNN (1.5M), cross-attention (~1.2M), gated fusion (~600K), and projection (~600K).

### 5.4 Cross-Modal Fusion and Contrastive Alignment

The fusion module is the architectural bridge between the symbolic and visual streams. Its function is to enable information flow in both directions: symbolic representations must access visual spatial information to ground abstract glyph names in concrete coordinates, and visual representations must access symbolic grammatical structure to interpret construction sequences.

#### 5.4.1 Cross-Modal Attention

The cross-modal attention layer implements bidirectional attention between symbolic and visual representations. The symbolic stream produces `z_sym [B, 512]` and the visual stream produces `z_visual [B, 512]` after projection to the unified space. Two attention operations are performed: (1) symbolic queries attend to visual keys/values, producing an attended symbolic representation `z_sym' [B, 512]`, and (2) visual queries attend to symbolic keys/values, producing `z_vis' [B, 512]` [^2^].

The implementation uses 8 attention heads with 64-dimensional projections per head. Query, key, and value matrices are learned linear projections: `Q_sym = z_sym @ W_q`, `K_vis = z_visual @ W_k`, `V_vis = z_visual @ W_v` for the symbolic-to-visual direction, and symmetric projections for the reverse direction. Each attended output includes a residual connection and LayerNorm. The combined parameter count for both attention directions is approximately 4.2 million [^2^].

#### 5.4.2 Gated Fusion

Following cross-attention, the attended representations are fused through a learned gating mechanism. The gated fusion module first projects both `z_sym'` and `z_vis'` to a common 768-dimensional output space via separate MLPs (each 512 -> 768 with GELU and LayerNorm). It then computes adaptive gates from the concatenated original representations:

$$\text{combined} = [z_{sym}, z_{visual}] \in \mathbb{R}^{1024}$$

$$\text{gates} = \text{Softmax}(\text{MLP}(\text{combined})) \in \mathbb{R}^{2}$$

The final fused representation is computed as:

$$z_{fused} = g_{sym} \cdot \text{proj}(z_{sym}') + g_{vis} \cdot \text{proj}(z_{vis}')$$

followed by an MLP fusion layer (768 -> 1536 -> 768) with residual connection and final LayerNorm. The gated fusion module contains approximately 3.1 million parameters, and the fusion MLP adds approximately 2.4 million, bringing the total fusion module to approximately 9.7 million parameters [^2^].

#### 5.4.3 CLIP-Style InfoNCE Loss

The contrastive alignment loss ensures that paired (glyph sequence, diagram) examples map to nearby points in the unified embedding space while unpaired examples are pushed apart. CP9 uses a symmetric InfoNCE formulation adapted from CLIP [^2^]:

$$\mathcal{L}_{\text{contrastive}} = \frac{1}{2} \left( \mathcal{L}_{S \to V} + \mathcal{L}_{V \to S} \right)$$

The symbolic-to-visual direction is:

$$\mathcal{L}_{S \to V} = -\frac{1}{B} \sum_{i=1}^{B} \log \frac{\exp\left(\text{sim}(z_s^{(i)}, z_v^{(i)}) / \tau\right)}{\sum_{j=1}^{B} \exp\left(\text{sim}(z_s^{(i)}, z_v^{(j)}) / \tau\right)}$$

And the visual-to-symbolic direction is symmetric:

$$\mathcal{L}_{V \to S} = -\frac{1}{B} \sum_{i=1}^{B} \log \frac{\exp\left(\text{sim}(z_v^{(i)}, z_s^{(i)}) / \tau\right)}{\sum_{j=1}^{B} \exp\left(\text{sim}(z_v^{(i)}, z_s^{(j)}) / \tau\right)}$$

The similarity function is scaled cosine similarity:

$$\text{sim}(z_s, z_v) = \frac{z_s \cdot z_v}{\|z_s\| \|z_v\|} \cdot \lambda_{\text{scale}}$$

where $\lambda_{\text{scale}} = 100$ provides numerical stability by expanding the dot-product range. The temperature parameter $\tau$ is learnable (initialized to 0.07 in log-space) and scheduled: warmup epochs use $\tau \in [0.1, 0.05]$ to prevent early training collapse, training epochs use the learned value clamped to $[0.01, 0.1]$, and fine-tuning epochs fix $\tau = 0.01$ for sharpest discrimination [^2^].

The contrastive projection heads are MLPs mapping from the model dimension to 512-dimensional outputs, followed by L2 normalization. The symbolic projection head takes 768-dimensional mean-pooled hidden states and applies MLP(768 -> 768 -> 512) with ReLU activations. The visual projection head applies the same architecture to the fused visual representation. The implementation in `cp9_hybrid.py` confirms: `ContrastiveProjectionHead` uses a three-layer MLP with ReLU between layers and `F.normalize(z, p=2, dim=-1)` as the final operation [^3^].

### 5.5 The Geometric Verifier

The Geometric Verifier is CP9's unique quality-control component: a three-level architecture that guarantees generated geometric constructions satisfy Euclidean laws and the "ritual grammar" discovered by CP8. While the neural and symbolic streams produce increasingly sophisticated geometric representations, the verifier provides an independent correctness check that operates at the output layer, validating every construction before it is committed [^2^].

![Geometric Verifier Three-Level Architecture](fig5_2_verifier_architecture.png)

*Figure 5.2 — Three-level geometric verifier architecture. L1 (Neural Verifier) provides a fast differentiable validity score through self-attention over geometric primitives. L2 (Symbolic Verifier) applies hard Euclidean geometry rules including circle-circle intersection, line-circle tangency, forbidden transitions, and polygon validity checks. L3 (Consensus Gate) combines both verdicts with a weighted formula favoring the symbolic verifier's veto power. Invalid constructions trigger an auto-correction feedback loop.*

#### 5.5.1 Three-Level Architecture Overview

The verifier operates at three levels of enforcement, each providing a different trade-off between computational cost and correctness guarantee.

| Level | Type | Enforcement Mechanism | Computational Cost | Guarantee Strength | Parameters |
|---|---|---|---|---|---|
| L1: Neural | Differentiable | Learned self-attention over primitives | Low (single forward pass) | Soft (probabilistic score) | ~2.5M |
| L2: Symbolic | Non-differentiable | Hard-coded Euclidean geometry rules | Medium (pairwise O(N^2)) | Hard (exact {0, 1}) | 0 (rule engine) |
| L3: Hybrid | Combined | Weighted consensus with symbolic veto | Sum of L1 + L2 | Strongest (conservative bias) | Consensus gate |

The neural verifier (L1) provides speed: a single forward pass through two self-attention blocks yields a validity score in microseconds, making it feasible to run at every generation step. The symbolic verifier (L2) provides correctness: it applies exact Euclidean geometry theorems that guarantee no false positives — if the symbolic verifier says "invalid," the construction is mathematically wrong. The hybrid consensus (L3) combines both with a conservative bias: the symbolic verifier holds veto power, ensuring that no geometrically invalid construction ever passes verification.

#### 5.5.2 Neural Verifier: Self-Attention + MLP

The neural verifier is a fully differentiable network that learns to predict geometric validity from coordinate data. Its architecture follows a standard encoder-classifier pattern [^3^]:

1. **Input projection**: Raw geometric primitives, serialized to a fixed-size tensor of shape `[B, 32, 12]` where each slot encodes one primitive (type code + coordinates), are projected through `Linear(12, 512)` with LayerNorm and GELU to 512-dimensional hidden representations.

2. **Positional and type encoding**: A learnable positional embedding of shape `[1, 32, 512]` is added, and a type embedding (`nn.Embedding(5, 512)`) encodes the primitive type (circle, line, point, polygon, or empty slot).

3. **Self-attention blocks**: Two self-attention blocks (each with 8 heads, 512 dimensions, pre-norm, residual connections, and MLP sublayers of 512 -> 2048 -> 512) model relationships between geometric primitives. A key-padding mask ensures that empty slots (type code -1) do not participate in attention.

4. **Global pooling**: Mean and max pooling over the 32 primitive slots produce a 1024-dimensional vector (512 mean + 512 max). Empty slots are masked with zero for mean computation and -infinity for max computation.

5. **Classifier MLP**: A 4-layer MLP (1024 -> 512 -> 512 -> 1) with GELU, LayerNorm, and Dropout produces a scalar logit, which is passed through sigmoid to yield a validity score in [0, 1].

Total neural verifier parameters: approximately 2.5 million. Training uses binary cross-entropy (BCE) loss against ground-truth validity labels [^3^]:

$$\mathcal{L}_{\text{verifier}}^{\text{neural}} = \text{BCE}(v_{\text{pred}}, v_{\text{true}}) = -\left[ v_{\text{true}} \log(v_{\text{pred}}) + (1 - v_{\text{true}}) \log(1 - v_{\text{pred}}) \right]$$

The neural verifier's advantage is generalization: having learned geometric constraint patterns from training data, it can provide reasonable validity estimates for construction types it has never explicitly seen. Its disadvantage is probabilistic failure: it may assign high scores to invalid constructions if they resemble valid examples in the training distribution.

#### 5.5.3 Symbolic Verifier: Hard Euclidean Constraints

The symbolic verifier is a rule-based engine implementing classical Euclidean geometry theorems. It operates on a `GeometricPrimitives` data structure containing circles, lines, points, and polygons with their coordinate parameters [^3^]. The verifier performs the following checks in sequence:

**Circle-circle intersection validity.** Two circles with centers $(cx_1, cy_1)$, $(cx_2, cy_2)$ and radii $r_1$, $r_2$ are validly intersecting if and only if the center distance $d$ satisfies $|r_1 - r_2| \leq d \leq r_1 + r_2$. Violations include concentric circles ($d < \epsilon$), full containment without touching ($d < |r_1 - r_2| - \epsilon$), and separation without intersection ($d > r_1 + r_2 + \epsilon$) [^3^].

**Line-circle intersection validity.** A line and circle intersect if the perpendicular distance from the circle center to the line is less than or equal to the radius. The perpendicular distance from point $(px, py)$ to line through $(x_1, y_1)$-$(x_2, y_2)$ is computed using the standard formula [^3^]:

$$d_{\perp} = \frac{|(y_2 - y_1) \cdot px - (x_2 - x_1) \cdot py + x_2 y_1 - y_2 x_1|}{\sqrt{(y_2 - y_1)^2 + (x_2 - x_1)^2}}$$

If $d_{\perp} > r + \epsilon$, the line does not intersect the circle and a violation is recorded [^3^].

**Triangle inequality.** For all triplets of points (including circle centers and line endpoints), the verifier checks that the sum of any two pairwise distances is greater than or equal to the third distance within tolerance $\epsilon$ [^3^].

**Degenerate primitive detection.** Circles with radius $\leq \epsilon$, lines of zero length, and polygons with zero area are flagged as errors [^3^].

**Polygon validity.** Polygons must have at least 3 vertices, and no pair of non-adjacent edges may intersect (self-intersection test using counter-clockwise orientation predicates) [^3^].

**Forbidden transitions.** The symbolic verifier encodes CP8's discovered "ritual grammar" as a transition rule base. Forbidden transitions include: parallel lines claiming intersection, points claimed to be on lines but failing the collinearity test, self-intersecting polygons, and impossible tangency configurations [^3^].

The symbolic verifier returns a Boolean validity verdict and a list of `ViolationRecord` objects, each specifying the constraint name, severity ("error" or "warning"), human-readable description, and indices of involved primitives. The epsilon tolerance parameter defaults to $10^{-6}$ to accommodate floating-point arithmetic while maintaining geometric precision [^3^].

#### 5.5.4 Consensus: Weighted Combination Favoring Symbolic Veto

The hybrid consensus gate combines neural and symbolic verdicts through a weighted formula with a conservative bias toward the symbolic verifier [^3^]:

$$v_{\text{consensus}} = w_{\text{neural}} \cdot v_{\text{neural}} + w_{\text{symbolic}} \cdot v_{\text{symbolic}}$$

with default weights $w_{\text{neural}} = 0.4$ and $w_{\text{symbolic}} = 0.6$. The symbolic veto mechanism ensures that if the symbolic verifier declares a construction invalid ($v_{\text{symbolic}} = 0$), the consensus score is capped:

$$\text{if } v_{\text{symbolic}} = 0 \text{ and } v_{\text{neural}} > 0.8: \quad v_{\text{consensus}} = \min(v_{\text{consensus}}, 0.49)$$

This cap guarantees that no construction with a hard geometric violation can achieve a consensus score above the acceptance threshold of 0.5, regardless of how confident the neural verifier is. The construction is classified as valid only if $v_{\text{consensus}} \geq 0.5$.

The correction module provides an auto-correction feedback loop for invalid constructions. When a violation is detected, the system applies a sequence of repair heuristics: negative radii are flipped to positive with a minimum floor of 0.05, zero-length lines receive endpoint offsets of 0.1, self-intersecting polygons are replaced by their bounding boxes, and concentric circles are pushed apart by the correction shift parameter [^3^]. The corrected geometry is re-verified; if it passes, the construction proceeds. If correction fails, the invalid construction is rejected and a penalty signal is sent to the reinforcement learning component (Stage 4 of the training pipeline).

The verifier integrates with CP9's generation loop through the `generate_with_verification` method in `CP9Hybrid` [^3^]. At each generation step, candidate tokens are sampled and verified against all three levels. If a candidate is rejected, the system performs up to `max_retries` re-samples (default 3), penalizing previously rejected tokens by subtracting $10^4$ from their logits before the next sampling pass. This ensures that invalid constructions are weeded out during generation rather than detected only post-hoc.

The complete verifier pipeline — from neural scoring through symbolic rule checking to consensus arbitration and auto-correction — adds approximately 2.5 million trainable parameters (the neural verifier) plus a fixed-cost symbolic rule engine. Its per-step latency on an A100 GPU is under 10 milliseconds for the neural component and under 1 millisecond for the symbolic component, making it suitable for real-time generation verification.
