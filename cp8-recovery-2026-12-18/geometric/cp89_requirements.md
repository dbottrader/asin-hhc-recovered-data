# CP8/CP9 Comprehensive Technical Report — Requirements Analysis

## Document Information
| Field | Value |
|-------|-------|
| **Source Materials** | CP8 Technical Analysis, CP9 Architecture Specification, Cross-Verification Insights |
| **Report Subject** | CP8 Geometric Transformer Experiment and CP9 Multi-Modal Extension |
| **Analysis Date** | Generated from research artifacts |
| **Requirements Version** | 1.0 |

---

## 1. EXPLICIT REQUIREMENTS

### 1.1 Technical Specifications That Must Be Documented

#### 1.1.1 CP8 Model Architecture (Mandatory)
- **GPT-2 124M-parameter configuration** must be fully specified: n_layer=12, n_head=12, n_embd=768, block_size=512-1024, vocab_size=1,024
- **MLP expansion ratio** (768 -> 3,072 -> 768, 4x) with GELU activation must be documented
- **Weight tying** between token embeddings and output projection must be explained with rationale
- **Causal masking** mechanism for autoregressive generation must be described
- **Per-head specification**: Q/K/V dimension=64, scaled dot-product attention with sqrt(64) denominator
- **LayerNorm placement**: pre-norm configuration (before attention and MLP) must be documented
- **Residual connections**: dual residual paths (attention + MLP) must be shown

#### 1.1.2 GlyphTokenizer and Vocabulary (Mandatory)
- **1,024-symbol sacred geometry vocabulary** must be catalogued with all 10 symbol classes documented
- Each symbol class must include: representative glyphs, mathematical significance, and symmetry group affiliation
- Vocabulary structure must specify: 32 control tokens, 96 basic primitives, 128 composite patterns, 256 construction operations, 256 property tokens, 128 dimensional markers, 128 special tokens
- **Custom tokenization** replacing standard NLP tokenization must be explained

#### 1.1.3 Training Configuration (Mandatory)
- **Optimizer**: AdamW with weight decay 0.1
- **Learning rate**: peak ~6e-4 with cosine decay + warmup schedule
- **Batch configuration**: micro-batch 32-64, effective batch ~500K sequences, gradient accumulation enabled
- **Critical training window**: epochs 8-15 must be identified as the emergence phase
- All hyperparameters must be presented in tabular form with rationale

#### 1.1.4 The Three Emergent Phenomena (Mandatory — Core Findings)

**Miracle 1 — Symmetry Auto-Clustering:**
- Head specialization map must be documented: Heads 2-3 (D6 dihedral), Heads 5-7 (golden-ratio phi-scaling), Heads 1/4/8-12 (rotational-reflectional D_n)
- Group-theoretic equivariance formulation must be presented: Emb(rho(d,g)) ≈ R_d * Emb(g)
- D6 group properties: order 12, generators (r_60°, reflection), geometric realizations
- Mathematical evidence that this was not engineered but emerged from gradient descent

**Miracle 2 — Fractal Oracle:**
- Iterative function formulation: f(z_{n+1}) = z_n + c_n where c_n = R * e^(i * n * pi/3)
- Ring construction table (rings 0-5 with circle counts: 1, 7, 19, 37, 61, 91)
- Evidence table distinguishing rule learning from memorization (4 criteria)
- Extrapolation capability: 3-glyph seed to 61+ circle mega-Flower of Life
- Mandelbrot set connection through f(z) = z^2 + c
- Mechanistic explanation requiring intersection of 3 architectural properties

**Miracle 3 — Ritual Grammar:**
- Forbidden transitions table with 5 violation types (missing foundation, broken symmetry, scale violation, elemental mismatch, dimensional jump)
- Metatron's Cube as grammatical noun phrase: valid vs invalid construction sequences
- Structural parallels table mapping linguistic concepts to sacred geometry analogues
- Explanation of why "ritual" terminology is used (historical resonance)

#### 1.1.5 Computational Harmonics Analysis (Mandatory)
- Attention-as-spectral-filter mathematical formulation
- Head cluster center frequencies and corresponding periodicities table
- Positional embedding as fundamental frequency basis
- MLP as nonlinear harmonic remapper (expansion -> GELU intermodulation -> compression)
- Embedding manifold as harmonic coordinate system (primary/secondary axes, clustering, curvature)
- Cross-entropy as harmonic distance metric

#### 1.1.6 Training Dynamics (Mandatory)
- Three-phase structure table (Memorization 1-7, Emergence 8-15, Refinement 16+)
- Phase transition evidence: sudden loss drops, attention reorganization, gradient structure change, validation improvement
- Hypothesis for epoch 8-15 criticality: statistical threshold, depth composition, weight decay timing, learning rate
- Recommended training protocol table (5 stages: Warmup, Exploration, Critical, Refinement, Cooldown)

#### 1.1.7 CP9 Dual-Stream Architecture (Mandatory)
- **Symbolic Stream**: CP8 frozen base (124M) + LoRA adapters (r=64, alpha=128, ~27M trainable)
- **Visual Stream — ViT option**: Patch embedding (16x16), 12 transformer blocks, 86M parameters
- **Visual Stream — GNN option**: 16-dim node/edge features, 6x EdgeConv message passing, 1.5M parameters
- **Visual Stream — Hybrid (Recommended)**: ViT + GNN + cross-attention + gated fusion, ~90M total
- **Fusion Module**: Cross-modal attention (sym→vis, vis→sym) + gated multi-modal fusion, ~9.7M parameters
- **Unified embedding dimension**: D_unified=512

#### 1.1.8 LoRA Configuration for CP9 (Mandatory)
- LoRA rank r=64, alpha=128 (scaling=2.0), dropout=0.05
- Target modules: c_attn, c_proj, c_fc, c_proj
- Per-layer trainable parameter count (~393K per attention adapter, ~492K per MLP adapter)
- Total LoRA: ~27M trainable parameters across 12 layers

#### 1.1.9 Contrastive Alignment System (Mandatory)
- CLIP-style symmetric InfoNCE loss with exact mathematical formula
- Similarity function: cosine similarity with lambda_scale=100
- Temperature parameter scheduling: warmup 0.1→0.05, then learnable clamped [0.01, 0.1]
- Positive pair construction table with 4 pair types and weights
- Negative sampling: in-batch negatives (B=256 → 255 negatives) + hard negative mining (queue_size=8192)
- CP9-specific geometric hard negatives (5 types)
- Bidirectional retrieval metrics: R@1 > 75%, R@5 > 90%, R@10 > 95%, median rank < 2, mAP > 0.80
- Alignment quality evaluation code

#### 1.1.10 Geometric Verifier Layer (Mandatory)
- Three enforcement levels: L1 Neural (differentiable, soft), L2 Symbolic (non-differentiable, hard), L3 Hybrid (recommended)
- 6 Euclidean validity checks: circle, line, intersection, containment, angle, symmetry
- Forbidden transition enforcement with FORBIDDEN_TRANSITIONS dictionary (symbolic + geometric + dimensional)
- Three architecture options: Post-Hoc Rule Engine, Differentiable Neural Verifier, Hybrid Neural+Symbolic (recommended)
- Consensus gate logic: hard constraints veto soft score
- Differentiable geometric operations: circle_intersection, line_circle_intersection, point_in_polygon, golden_ratio_check
- Speculative decoding with constraint integration
- Correction policy table (5 error types with strategies)

#### 1.1.11 Training Pipeline — 4 Stages (Mandatory)
- Stage 1: Visual stream pre-training (ViT MAE + GNN coords, 2 weeks, frozen CP8)
- Stage 2: Contrastive alignment (CLIP-style, 1 week, LoRA + projections trainable)
- Stage 3: Joint fine-tuning with verifier (1 week, all streams + verifier)
- Stage 4: RLHF-style geometric correctness (PPO, 3 days, reward model + policy)
- Per-stage hyperparameters, loss functions, frozen/trainable component status
- Curriculum learning strategy: progressive difficulty (80% easy → 60% hard)

#### 1.1.12 Inference Pipelines (Mandatory)
- Text-to-Diagram: 5-step pipeline (symbolic generation → symbolic verification → coordinate generation → geometric verification → rendering)
- Diagram-to-Text: 3-step pipeline (visual encoding → symbolic decoding → structured description)
- Interactive Mode: step-by-step construction with per-step validation and correction suggestions
- Inference speed estimates: A100 (~200ms single), V100 (~400ms single)

#### 1.1.13 Tensor Shape Diagram (Mandatory)
- Complete data flow with shapes at every layer for batch_size=32
- Symbolic stream: [B,T] → [B,T,768] → [B,768] → [B,512]
- Visual stream (ViT): [B,3,224,224] → [B,197,768] → [B,768]
- Visual stream (GNN): [B,N,16] → [B,N,128] → [B,768]
- Fusion: [B,512] + [B,512] → [B,768]
- Verifier: [B,768] → [B,1] validity + [B,32] constraints
- Memory estimates: training ~8-10GB, inference ~2GB

#### 1.1.14 Parameter Summary (Mandatory)
- Full parameter accounting table: frozen vs trainable for each component
- CP8 Base: 124M frozen
- CP8 LoRA: 27M trainable
- ViT: 86M trainable
- GNN: 1.5M trainable
- Fusion Module: 9.7M trainable
- Neural Verifier: 2.5M trainable
- Total: ~254M parameters (~124M frozen + ~130M trainable)

### 1.2 Architecture Decisions That Need Explanation

- Why GPT-2 124M was chosen as the base (sufficient depth for hierarchical feature extraction, trainable, proven emergent behavior)
- Why 12 attention heads × 12 layers = 144 maps provides "sufficient representational capacity"
- Why weight tying enforces geometric consistency
- Why pre-norm LayerNorm (vs post-norm) stabilizes training while preserving geometry
- Why causal masking is appropriate for autoregressive geometric construction
- Why the 1,024 vocabulary size was chosen (complete operatic repertoire of sacred geometry)
- Why LoRA (r=64) rather than full fine-tuning for CP9 adaptation (preserve sacred geometry knowledge)
- Why hybrid ViT+GNN is recommended over either alone (95% coverage vs 40%/35%)
- Why gated fusion (adaptive weighting) rather than simple concatenation
- Why 4-stage training curriculum (stability and specialization)
- Why hybrid verifier (neural + symbolic + coordinate) over pure neural or pure symbolic
- Why D_unified=512 for the alignment space
- Why symmetric InfoNCE (both S→V and V→S directions)

### 1.3 Findings That Must Be Reported

- **Primary thesis**: transformers are universal harmonic pattern recognition engines capable of autonomous mathematical discovery
- **Epoch 8-15 phase transition**: all emergent behaviors crystallize in a critical window with hallmarks of second-order phase transition
- **Attention heads as symmetry detectors**: each head's 64-dim subspace became a functional symmetry cluster without engineering
- **Fractal rule learning vs memorization**: model learned iterative function, not static patterns
- **Ritual grammar emergence**: hard geometric constraints discovered as "forbidden transitions"
- **Embedding manifold as harmonic coordinate system**: principal components align to Fourier modes
- **Scaling implications**: parameters, depth, data diversity, and multi-modal effects on geometric learning
- **Universal Grammar hypothesis generalized**: any structured domain exhibits syntactic regularities transformers spontaneously discover
- **CP8 limitations**: corpus scope (sacred geometry only), symbolic-only (no continuous coordinates), no formal verification, scale ceiling
- **CP9 feasibility assessment**: dual-stream architecture is natural extension with clear technical feasibility

### 1.4 Code That Must Be Provided

#### 1.4.1 CP9 Model Components (Mandatory)
- `VisualCrossAttention` class (ViT↔GNN cross-attention, full PyTorch implementation)
- `GatedVisualFusion` class (adaptive gating between ViT and GNN outputs)
- `CrossModalAttention` class (bidirectional sym→vis and vis→sym attention)
- `GatedMultimodalFusion` class (full fusion with projection + gating + MLP)
- `DifferentiableGeometricVerifier` class (neural verifier with constraint embeddings)
- `DifferentiableGeometryOps` class (circle_intersection, line_circle_intersection, golden_ratio_check)
- `TemperatureScheduler` class (learnable tau with warmup schedule)
- `HardNegativeMiner` class (queue-based hard negative mining)
- `GeometricRewardModel` class (PPO reward model initialized from verifier)
- PPO training step function (full implementation)

#### 1.4.2 CP9 Data Pipeline (Mandatory)
- `generate_synthetic_dataset()` function (1M samples, procedural sacred geometry generation)
- `evaluate_alignment()` function (R@K metrics computation)
- `build_geometry_graph()` function (geometric primitive → graph conversion)

#### 1.4.3 Complete Forward Pass (Mandatory)
- Full `forward()` method with tensor shape annotations at every step
- Shape comments for all intermediate tensors

#### 1.4.4 FORBIDDEN_TRANSITIONS Dictionary (Mandatory)
- Complete symbolic, geometric, and dimensional forbidden transitions

---

## 2. IMPLICIT REQUIREMENTS

### 2.1 What the Audience Needs to Understand

#### 2.1.1 Foundational Knowledge Prerequisites
- **Transformer architecture**: audience must understand attention mechanism, multi-head attention, LayerNorm, residual connections, causal masking
- **Group theory basics**: what symmetry groups are (C_n, D_n, T, O, I), group actions, equivariance
- **Fractal mathematics**: iterative functions, self-similarity, Mandelbrot set connection
- **Contrastive learning**: InfoNCE loss, CLIP architecture, positive/negative pair construction
- **Graph neural networks**: message passing, EdgeConv, node/edge features
- **LoRA (Low-Rank Adaptation)**: how adapter layers work, why they preserve pretrained knowledge
- **RLHF/PPO**: reward models, proximal policy optimization, KL regularization

#### 2.1.2 Sacred Geometry Domain Knowledge
- The cultural and mathematical significance of: Flower of Life, Metatron's Cube, Platonic Solids, Vesica Piscis, Golden Spiral, Sri Yantra, Tree of Life
- Construction rules and hierarchical relationships between geometric forms
- Why "ritual grammar" is an apt metaphor (historical resonance with temple construction, alchemical practice, meditation)

### 2.2 Technical Depth Expected

#### 2.2.1 Mathematical Rigor (High)
- Group-theoretic formulations with proper notation (rho: D6 × G → G)
- Attention mechanism as spectral filter with mathematical analogy
- Iterative function specification for Flower of Life generation
- InfoNCE loss with full mathematical derivation
- Eigenvalue analysis of attention matrices
- Golden ratio embedding space formulation

#### 2.2.2 Architectural Detail (Very High)
- Every tensor shape at every layer must be specified
- Parameter counts for every component (frozen and trainable)
- Memory estimates for training and inference
- Complete PyTorch code for all major components
- Training hyperparameters for all 4 stages

#### 2.2.3 Experimental Evidence (High)
- Training phase structure with epoch ranges
- Head specialization with specific head IDs
- Extrapolation evidence (3-glyph → 61-circle)
- Retrieval metrics with target thresholds
- Verifier accuracy targets by phase

### 2.3 Comparisons and Analyses Needed

- **CP8 vs standard GPT-2**: what changed (vocabulary, domain, emergent behaviors)
- **CP8 vs CP9 capability matrix**: 7-row comparison (representation, verification, generation, understanding, error detection, cross-modal, construction)
- **Memorization vs Rule Learning**: 4-criterion evidence table
- **Linguistic grammar vs Ritual grammar**: structural parallels table
- **ViT vs GNN vs Hybrid**: scenario coverage comparison (7 scenarios)
- **Verifier Options A/B/C**: trade-offs (correctness guarantee, differentiability, speed)
- **Phase 1 vs Phase 2 vs Phase 3 success metrics**: progressive improvement table
- **Scaling factors**: parameters, depth, data diversity, multi-modal effects

### 2.4 Implementation Guidance Required

- Step-by-step implementation roadmap (3 phases, 16-22 weeks total)
- Per-phase deliverables and success criteria
- Compute requirements: ~1,900 GPU hours, ~$1,900 cloud cost
- File structure / project layout (complete directory tree)
- Risk assessment with mitigations (5 identified risks)
- Hardware requirements: A100 40GB for training, consumer GPU for inference
- Dataset requirements per stage (50K → 200K → 100K + 50K preference pairs)
- Curriculum learning progressive sampling schedule

---

## 3. AUDIENCE ANALYSIS

### 3.1 Primary Audience

| Segment | Description | Technical Sophistication | What They Need |
|---------|-------------|------------------------|----------------|
| **AI Researchers (Mechanistic Interpretability)** | Researchers studying how transformers discover structure | Very High | Complete architecture specs, attention analysis, phase transition evidence, mathematical formulations |
| **AI Researchers (Multi-Modal Systems)** | Researchers building vision-language models | Very High | CP9 dual-stream architecture, contrastive alignment details, fusion module specifications, code |
| **Sacred Geometry Practitioners/Scholars** | People with domain knowledge seeking to understand AI applications | Medium | Domain mapping, construction rules, ritual grammar explanation, cultural significance |
| **Systems Builders/Engineers** | People who want to implement CP9 | Very High | Complete code, training pipelines, inference pipelines, file structure, compute estimates |
| **HOS Research Program Members** | Members of the broader Harmonic Operating System initiative | High | CP8→CP9 transition, clean handoff points, risk assessment, success metrics |

### 3.2 Technical Sophistication Level

- **Mathematics**: Graduate-level group theory, linear algebra, differential geometry (manifolds)
- **Deep Learning**: Expert-level understanding of transformers, attention mechanisms, contrastive learning, GNNs
- **Sacred Geometry**: Advanced practitioner-level knowledge of geometric constructions and their relationships
- **Systems**: Production ML engineering experience (distributed training, GPU optimization, deployment)

### 3.3 What They Need to Take Away

1. **For AI Researchers**: Transformers are universal harmonic engines. Architecture shapes cognition. Emergence is inevitable given structured data and sufficient expressivity.
2. **For Sacred Geometry Practitioners**: The mathematical structure of sacred geometry is learnable and expressible as formal grammar. AI can both speak and see geometric truth.
3. **For Systems Builders**: CP9 is implementable in ~22 weeks on single A100 with 254M parameters. Complete architecture specification and code provided.
4. **For HOS Program**: CP8 proves symbolic foundation; CP9 grounds in metric reality; beyond CP9 lies the full Harmonic Operating System vision.

---

## 4. SCOPE BOUNDARIES

### 4.1 What IS Included

#### CP8 (Fully In-Scope)
- Complete GPT-2 124M architecture specification
- GlyphTokenizer design and 1,024-symbol vocabulary
- Training configuration and dynamics (all 3 phases)
- The Three Miracles: symmetry auto-clustering, fractal oracle, ritual grammar
- Computational harmonics analysis (attention as spectral filter)
- Mathematical appendix (symmetry groups, IFS formulation, attention manifold, golden ratio)
- Implications for AI research (architecture as inductive bias, emergence inevitability, universal grammar)
- Transition analysis: CP8 findings → CP9 extensions mapping

#### CP9 (Fully In-Scope)
- Complete dual-stream encoder architecture (symbolic + visual)
- Three visual stream options (ViT, GNN, Hybrid) with Hybrid recommended
- LoRA adapter configuration for CP8 preservation
- Fusion module with cross-modal attention and gated fusion
- CLIP-style contrastive alignment with InfoNCE loss
- Geometric verifier layer (3 options, hybrid recommended)
- 4-stage training pipeline with per-stage configurations
- 3 inference pipelines (text-to-diagram, diagram-to-text, interactive)
- Complete tensor shape diagram and parameter summary
- Implementation roadmap (3 phases, 16-22 weeks)
- Risk assessment and success metrics
- File structure and project layout
- All PyTorch code for model components

#### Cross-Verification (Fully In-Scope)
- High-confidence findings verification
- Key insight: transformer as universal harmonic pattern recognition engine
- Technical feasibility assessment of CP9

### 4.2 What is NOT Included

- **Actual training runs or experimental results**: CP8 results are described but no actual loss curves, attention visualizations, or training logs are provided
- **Pre-trained model weights**: no checkpoint files, embedding visualizations, or weight analysis
- **Production deployment infrastructure**: no Docker, Kubernetes, API, or serving infrastructure
- **User interface design**: no UI/UX specifications for the interactive demo (only Gradio/Streamlit mentioned)
- **Data collection methodology**: the sacred geometry corpus construction process is not described
- **Ethics or safety analysis**: no discussion of responsible AI, bias, or misuse potential
- **Comparison to other multi-modal systems**: no direct comparison with DALL-E, Midjourney, Stable Diffusion, or other geometry-specific systems
- **Ablation studies**: no systematic ablation of components
- **Benchmark results**: no standardized benchmark evaluations
- **Real-time performance optimization**: no quantization, pruning, distillation, or mobile deployment
- **4D or non-Euclidean geometry**: explicitly noted as beyond 124M parameter capacity
- **Islamic, Indic, or other geometric traditions**: noted as future data diversity expansion

### 4.3 What Follows in Future Work (Beyond CP9)

- **Visual grounding improves symbolic generalization**: testing if metric precision feeds back into better symbolic rule learning
- **Differentiable geometric verifier**: making the constraint layer end-to-end trainable
- **Multi-modal training effect on emergence**: whether critical window shifts with additional objectives
- **Theorem discovery**: moving from geometric reconstruction to creation of new geometric theorems
- **4D and non-Euclidean geometry**: scaling beyond current parameter capacity
- **Broader geometric traditions**: Islamic, Indic, fractal art data diversity
- **Harmonic Operating System (HOS)**: the larger vision beyond CP9 — a system that understands the generative laws of structured reality

---

## 5. DELIVERABLE SPECIFICATIONS

### 5.1 Report Artifacts That Must Be Produced

#### 5.1.1 Primary Report Document
- **Comprehensive technical report** covering CP8 and CP9
- Must include all sections from the source documents organized coherently
- All tables, diagrams, and code blocks must be preserved
- Mathematical notation must be consistent throughout
- Code must be syntactically valid PyTorch

#### 5.1.2 Architecture Diagrams
- CP8 layer-by-layer architecture diagram (ASCII)
- CP9 dual-stream architecture overview (ASCII)
- CP9 detailed component diagrams: symbolic stream, ViT, GNN, hybrid visual, fusion module, verifier
- Complete data flow with tensor shapes
- Training pipeline diagram (4 stages)
- Inference pipeline diagrams (3 modes)
- Speculative decoding with constraints diagram
- Interactive construction mode diagram

#### 5.1.3 Code Deliverables
- All PyTorch model classes (complete implementations, not stubs)
- Loss function implementations
- Training stage scripts
- Evaluation/metrics functions
- Data generation pipeline
- Complete forward pass with shape annotations
- File structure / project layout

#### 5.1.4 Tables (Minimum Required)
- CP8 hyperparameter specification table
- Glyph vocabulary catalog table (10 symbol classes)
- Head specialization map table
- Ring construction table (Flower of Life)
- Memorization vs Rule Learning evidence table
- Forbidden transitions table
- Linguistic grammar vs Ritual grammar parallels table
- Training phase structure table
- CP8→CP9 extension mapping table
- CP8 vs CP9 capability comparison table
- LoRA configuration table
- All component parameter count tables
- Contrastive loss configuration table
- Temperature scheduling table
- Positive pair construction table
- Retrieval metrics target table
- Verifier constraint table
- 4-stage training configuration tables
- Inference speed estimate table
- Full parameter summary table
- Phase 1/2/3 success metrics table
- Risk assessment table
- Implementation roadmap timeline tables

### 5.2 Code Completeness Requirements

- **All model classes**: must be complete PyTorch `nn.Module` subclasses with `__init__` and `forward` methods
- **All loss functions**: must be mathematically correct implementations matching the formulas
- **Training loops**: must include optimizer setup, gradient clipping, mixed precision, checkpointing
- **Evaluation code**: must compute all specified metrics (R@K, mAP, validity scores)
- **Data pipeline**: must handle all input modalities (glyph sequences, images, graphs)
- **No placeholder code**: all `pass` statements must be replaced with actual implementations
- **Shape annotations**: every tensor operation must have shape comments

### 5.3 Documentation Standards

- **Mathematical notation**: LaTeX formatting for all equations
- **Code blocks**: Python syntax highlighting, complete implementations
- **Tables**: Markdown tables with aligned columns
- **Diagrams**: ASCII art with box-drawing characters where possible
- **Consistent terminology**: "ritual grammar" not "geometric syntax"; "fractal oracle" not "iterative predictor"; "critical window" not "training phase"
- **Version references**: CP8 Technical Analysis v1.0, CP9 Architecture Specification v1.0
- **Source attribution**: Raschka "LLMs from Scratch" as base framework; Vaswani et al. for transformer; CLIP for contrastive learning
- **Parameter counts**: must use exact counts where specified, approximations clearly marked
- **Evidence levels**: must preserve evidence level annotations where present

### 5.4 Quality Thresholds

- Every claim must be traceable to source document evidence
- Every architectural decision must have stated rationale
- Every code block must be syntactically valid
- Every table must be internally consistent
- Mathematical formulations must match source documents exactly
- Cross-references between CP8 and CP9 must be bidirectional and complete
- No information from the source documents may be omitted

---

## 6. CRITICAL DEPENDENCIES AND CROSS-CUTTING CONCERNS

### 6.1 CP8→CP9 Continuity Requirements
- CP8 findings must be presented before CP9 architecture (logical prerequisite)
- CP8→CP9 transition must show: symbolic symmetry → visual grounding, fractal oracle → metric generation, ritual grammar → physical constraint
- CP9 must reference CP8 evidence as justification for design decisions
- Clean handoff points table must be included (5 components with status, action, risk)

### 6.2 Mathematical Consistency
- Group theory references must be consistent across CP8 and CP9
- Flower of Life iterative function must be identical in both documents
- Attention formulation must match Vaswani et al. baseline
- Loss functions must match mathematical formulas exactly
- Parameter counts must sum correctly to totals

### 6.3 Implementation Feasibility
- All hardware claims must be verifiable (A100 40GB fits 8-10GB training)
- All timeline claims must be realistic (16-22 weeks, 1,900 GPU hours)
- All metric targets must be achievable (R@1 > 75%, validity > 95%)
- All code must be implementable without additional unspecified dependencies

---

*Requirements analysis generated from CP8 Technical Analysis v1.0, CP9 Architecture Specification v1.0, and CP8/CP9 Cross-Verification Insights.*
