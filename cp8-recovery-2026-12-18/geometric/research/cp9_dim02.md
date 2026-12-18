# CP9 Architecture Specification
## Multi-Modal Geometric Intelligence System — Complete Technical Blueprint

**Version:** 1.0  
**Classification:** Architecture Specification  
**Base Model:** CP8 (124M GPT-2-class)  
**Target Parameters:** ~350M (CP8 frozen + Visual Stream + Fusion + Verifier)  
**Framework:** PyTorch 2.x  
**Date:** June 2025

---

## Table of Contents

1. [Executive Overview](#1-executive-overview)
2. [Dual-Stream Encoder Architecture](#2-dual-stream-encoder-architecture)
   - 2.1 Symbolic Stream (CP8 Retained)
   - 2.2 Visual Stream — Option A: ViT
   - 2.3 Visual Stream — Option B: GNN
   - 2.4 Visual Stream — Option C: Hybrid ViT+GNN (Recommended)
   - 2.5 Fusion Module
3. [Contrastive Alignment System](#3-contrastive-alignment-system)
4. [Geometric Verifier Layer](#4-geometric-verifier-layer)
5. [Training Pipeline](#5-training-pipeline)
6. [Inference Pipeline](#6-inference-pipeline)
7. [Tensor Shape Diagram](#7-tensor-shape-diagram)
8. [Implementation Roadmap](#8-implementation-roadmap)

---

## 1. Executive Overview

### 1.1 The CP9 Vision

CP8 learned to *speak* sacred geometry — it mastered a 1,024-symbol vocabulary, discovered symmetry-based attention clustering, and encoded fractal generation rules as next-token prediction patterns. CP9 extends this from **1D symbolic strings** to **Multi-Modal Geometric Intelligence**: the system will both *speak* and *see* geometric structures, with cross-modal reasoning and hard geometric constraint enforcement.

### 1.2 What CP9 Achieves That CP8 Cannot

| Capability | CP8 (Symbolic Only) | CP9 (Multi-Modal) |
|---|---|---|
| Representation | 1D token sequences | Unified symbol-coordinate embedding space |
| Verification | Statistical (learned patterns) | Hard geometric constraint enforcement |
| Generation | Text tokens only | Text + rendered diagrams + coordinates |
| Understanding | Sequential context | Spatial + sequential + structural |
| Error Detection | Perplexity-based | Euclidean violation detection |
| Cross-Modal | None | Symbolic↔Visual bidirectional retrieval |
| Construction | Step-by-step text | Validated step-by-step with rendering |

### 1.3 Core Architecture Philosophy

```
┌─────────────────────────────────────────────────────────────────────────┐
│                         CP9 MULTI-MODAL SYSTEM                          │
│                                                                         │
│   ┌──────────────┐         ┌─────────────────┐         ┌─────────────┐ │
│   │   SYMBOLIC   │         │    UNIFIED      │         │   GEOMETRIC │ │
│   │   STREAM     │◄───────►│   EMBEDDING     │◄───────►│  VERIFIER   │ │
│   │  (CP8 GPT-2) │         │     SPACE       │         │   LAYER     │ │
│   └──────────────┘         └─────────────────┘         └─────────────┘ │
│          ▲                          ▲                          │        │
│          │    Contrastive           │                    Hard Const.  │
│          │    Alignment             │                    Enforcement  │
│          │                          │                          │        │
│   ┌──────────────┐         ┌─────────────────┐                   │      │
│   │    VISUAL    │         │    FUSION       │                   │      │
│   │   STREAM     │────────►│    MODULE       │───────────────────┘      │
│   │ (ViT+GNN)    │         │                 │                          │
│   └──────────────┘         └─────────────────┘                          │
│                                                                         │
│   Losses: L = L_contrastive + L_reconstruction + L_verifier + L_RL      │
└─────────────────────────────────────────────────────────────────────────┘
```

### 1.4 Key Design Decisions

| Decision | Choice | Rationale |
|---|---|---|
| CP8 weights | Mostly frozen (LoRA adapters) | Preserve sacred geometry knowledge |
| Visual backbone | Hybrid ViT+GNN | Raster + structured coordinate data |
| Alignment | CLIP-style contrastive | Proven cross-modal alignment |
| Verifier | Hybrid neural + symbolic | Differentiability + correctness guarantees |
| Training | 4-stage curriculum | Stability and specialization |
| Output format | SVG + coordinate JSON | Precision + renderability |

---

## 2. Dual-Stream Encoder Architecture

### 2.1 Symbolic Stream (CP8 Transformer — Retained)

The CP8 transformer is preserved with minimal modifications. We freeze most weights and inject trainable LoRA adapters for CP9-specific adaptation.

#### 2.1.1 CP8 Base Architecture (Frozen)

```
┌─────────────────────────────────────────────────────────────────────┐
│                    SYMBOLIC STREAM (CP8 Base)                       │
│                                                                     │
│  Input Tokens: [B, T] where T ≤ 512                                 │
│                    │                                                │
│                    ▼                                                │
│  ┌─────────────────────────────────────────┐                       │
│  │  GlyphToken Embedding                   │                       │
│  │  vocab_size=1024, d_model=768           │                       │
│  │  [B, T] ──► [B, T, 768]                │                       │
│  └─────────────────────────────────────────┘                       │
│                    │                                                │
│                    ▼                                                │
│  ┌─────────────────────────────────────────┐                       │
│  │  Positional Embedding (learned)         │                       │
│  │  max_len=512, d_model=768               │                       │
│  │  [B, T, 768] + [T, 768] ──► [B, T, 768]│                       │
│  └─────────────────────────────────────────┘                       │
│                    │                                                │
│                    ▼                                                │
│  ┌─────────────────────────────────────────┐                       │
│  │  12× Transformer Block (GPT-2)          │                       │
│  │  Each block:                            │                       │
│  │    - LayerNorm (768)                    │                       │
│  │    - Multi-Head Attention (12 heads)    │                       │
│  │      Q,K,V: [B, T, 768] → [B, 12, T, 64]│                       │
│  │    - Residual + LayerNorm               │                       │
│  │    - MLP: 768 → 3072 → 768             │                       │
│  │  Output: [B, T, 768]                    │                       │
│  └─────────────────────────────────────────┘                       │
│                    │                                                │
│                    ▼                                                │
│  ┌─────────────────────────────────────────┐                       │
│  │  Final LayerNorm                        │                       │
│  │  Output: h_sym = [B, T, 768]            │                       │
│  └─────────────────────────────────────────┘                       │
│                                                                     │
│  Pooling: Mean over sequence → [B, 768] (for contrastive)         │
│           Or: last hidden state → [B, 768]                         │
└─────────────────────────────────────────────────────────────────────┘
```

#### 2.1.2 CP8 Layer Specifications (Frozen)

| Component | Specification | Parameters | Status |
|---|---|---|---|
| Token Embedding | `nn.Embedding(1024, 768)` | 786,432 | Frozen |
| Position Embedding | `nn.Embedding(512, 768)` | 393,216 | Frozen |
| Transformer Layers | 12 × GPT-2 Block | ~123M | Frozen |
| LayerNorm (final) | `LayerNorm(768)` | 1,536 | Frozen |
| **Total CP8 Base** | | **~124M** | **Frozen** |

#### 2.1.3 CP9 LoRA Adapters (Trainable)

```python
# LoRA configuration for CP9 adaptation
lora_config = {
    "r": 64,                    # LoRA rank
    "alpha": 128,               # Scaling factor (alpha/r = 2.0)
    "dropout": 0.05,
    "target_modules": ["c_attn", "c_proj", "c_fc", "c_proj"],
    "bias": "none"
}
```

| LoRA Component | Input | Output | Trainable Params |
|---|---|---|---|
| Attention Q-proj adapter | 768 → 64 | 64 → 768 | ~393K per layer |
| Attention K-proj adapter | 768 → 64 | 64 → 768 | ~393K per layer |
| Attention V-proj adapter | 768 → 64 | 64 → 768 | ~393K per layer |
| MLP up-proj adapter | 768 → 64 | 64 → 3072 | ~492K per layer |
| MLP down-proj adapter | 3072 → 64 | 64 → 768 | ~492K per layer |
| **Total LoRA (12 layers)** | | | **~27M** |

#### 2.1.4 Symbolic Stream Output Projections

For cross-modal alignment, the symbolic representation is projected into the unified embedding space:

```
h_sym [B, T, 768] ──► MeanPool ──► [B, 768] ──► Projection ──► z_sym [B, D_unified]
```

| Component | Specification | Parameters |
|---|---|---|
| Mean Pooling | Over sequence dim T | 0 |
| Projection MLP | 768 → 768 → D_unified(=512) | ~786K |
| LayerNorm | `LayerNorm(D_unified)` | 1,024 |

**Symbolic stream total trainable: ~28M parameters**

---

### 2.2 Visual Stream — Option A: Vision Transformer (ViT)

For processing **rasterized diagram images** (PNG/SVG renders of sacred geometry).

#### 2.2.1 ViT Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│              VISUAL STREAM — Option A: ViT                          │
│                                                                     │
│  Input Image: [B, 3, 224, 224] (RGB diagram render)                │
│                    │                                                │
│                    ▼                                                │
│  ┌─────────────────────────────────────────┐                       │
│  │  Patch Embedding                        │                       │
│  │  patch_size = 16 × 16                   │                       │
│  │  num_patches = (224/16)^2 = 196         │                       │
│  │  patch_dim = 3 × 16 × 16 = 768          │                       │
│  │  embed_dim = 768                        │                       │
│  │  [B, 3, 224, 224] ──► [B, 197, 768]    │  (+CLS token)        │
│  └─────────────────────────────────────────┘                       │
│                    │                                                │
│                    ▼                                                │
│  ┌─────────────────────────────────────────┐                       │
│  │  Sinusoidal Position Embedding          │                       │
│  │  [197, 768] added to patch embeddings   │                       │
│  └─────────────────────────────────────────┘                       │
│                    │                                                │
│                    ▼                                                │
│  ┌─────────────────────────────────────────┐                       │
│  │  12× Transformer Encoder Block          │                       │
│  │  (pre-norm variant for stability)       │                       │
│  │                                         │                       │
│  │  Each block:                            │                       │
│  │    - LayerNorm(768)                     │                       │
│  │    - Multi-Head Self-Attention          │                       │
│  │      heads=12, head_dim=64              │                       │
│  │      [B, 197, 768] → [B, 12, 197, 64]  │                       │
│  │    - Residual                           │                       │
│  │    - LayerNorm(768)                     │                       │
│  │    - MLP: 768 → 3072 → 768 (GELU)      │                       │
│  │    - Residual                           │                       │
│  │                                         │                       │
│  │  Output: [B, 197, 768]                  │                       │
│  └─────────────────────────────────────────┘                       │
│                    │                                                │
│                    ▼                                                │
│  ┌─────────────────────────────────────────┐                       │
│  │  CLS Token Extraction                   │                       │
│  │  h_vit_cls = x[:, 0, :] = [B, 768]      │                       │
│  └─────────────────────────────────────────┘                       │
└─────────────────────────────────────────────────────────────────────┘
```

#### 2.2.2 ViT Detailed Specifications

| Component | Specification | Parameters |
|---|---|---|
| Patch Embed | `Conv2d(3, 768, 16, stride=16)` | 590K |
| CLS Token | `Parameter([1, 1, 768])` | 768 |
| Pos Embed | `Parameter([1, 197, 768])` | 151K |
| Transformer Blocks | 12 × ViT Block | ~85M |
| Pre-Norm LayerNorms | 2 × 12 × `LayerNorm(768)` | 18K |
| Self-Attention (per block) | `Linear(768→2304)`, `Linear(768→768)` | 2.36M |
| MLP (per block) | `Linear(768→3072)`, `Linear(3072→768)` | 3.54M |
| **Total ViT** | | **~86M** |

#### 2.2.3 ViT Projection to Unified Space

```
h_vit_cls [B, 768] ──► Projection MLP ──► z_vit [B, D_unified=512]

Projection: 768 → 768 → 512 (with GELU and LayerNorm)
```

#### 2.2.4 ViT Pre-training Strategy

| Stage | Task | Dataset | Epochs | LR |
|---|---|---|---|---|
| A1 | MAE pre-training (mask 75% patches) | Synthetic sacred geometry renders (1M) | 100 | 1e-4 |
| A2 | Geometric classification (300 classes) | Labeled diagram dataset (100K) | 50 | 5e-5 |
| A3 | Multi-label property detection | Annotated diagrams (50K) | 30 | 1e-5 |

---

### 2.3 Visual Stream — Option B: Graph Neural Network (GNN)

For processing **structured coordinate/edge data** (circles, lines, polygons as graph nodes and edges).

#### 2.3.1 Geometric Primitive Encoding

Each geometric primitive becomes a graph node:

| Primitive Type | Node Features (dim=16) | Encoding |
|---|---|---|
| Circle | `[cx, cy, cz, r, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0]` | center (3) + radius (1) + type one-hot (12) |
| Line | `[x1, y1, z1, x2, y2, z2, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0]` | endpoints (6) + type one-hot (12) |
| Polygon | `[cx, cy, cz, r_eq, n_sides, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0]` | center (3) + equiv_radius (1) + sides (1) + type |
| Spiral | `[cx, cy, a, b, θ_max, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0]` | center (2) + params (3) + type |
| Point | `[x, y, z, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0]` | coordinates (3) + type |
| Arc | `[cx, cy, r, θ1, θ2, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0]` | center (2) + radius + angles (2) + type |
| Bezier | `[p0x,p0y,p1x,p1y,p2x,p2y,0,0,0,0,0,0,0,0,1,0]` | control points (6) + type |
| Ellipse | `[cx, cy, a, b, θ_rot, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1]` | center (2) + axes (2) + rotation + type |

**Initial node embedding:** `Linear(16, 128)` → `LayerNorm(128)` → `GELU`

#### 2.3.2 Edge Construction & Features

Edges are created based on geometric relationships:

```python
# Edge construction pseudo-code
def build_geometry_graph(primitives):
    for i, p1 in enumerate(primitives):
        for j, p2 in enumerate(primitives[i+1:], i+1):
            if intersects(p1, p2):
                edge_type = classify_intersection(p1, p2)
                # edge_type: tangent (0), crossing (1), contained (2), 
                #            endpoint (3), overlapping (4)
                add_edge(i, j, edge_features=compute_rel_features(p1, p2))
```

| Edge Feature | Dim | Description |
|---|---|---|
| Intersection point(s) | 6 | (x, y, z) of 0-2 intersection points |
| Distance | 1 | Minimum distance between primitives |
| Angle | 1 | Angle between tangent directions (if applicable) |
| Relation type | 6 | One-hot: tangent, crossing, contained, endpoint, disjoint, overlapping |
| Scale ratio | 1 | ratio of characteristic lengths |
| **Total edge features** | **16** | |

#### 2.3.3 GNN Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│              VISUAL STREAM — Option B: GNN                          │
│                                                                     │
│  Input: Graph G = (V, E)                                           │
│    V: [N_nodes, 16] primitive features                              │
│    E: [N_edges, 16] edge features                                   │
│    edge_index: [2, N_edges]                                         │
│                                                                     │
│                    │                                                │
│                    ▼                                                │
│  ┌─────────────────────────────────────────┐                       │
│  │  Node Embedding Layer                   │                       │
│  │  Linear(16 → 128)                       │                       │
│  │  [N_nodes, 16] ──► [N_nodes, 128]      │                       │
│  └─────────────────────────────────────────┘                       │
│                    │                                                │
│                    ▼                                                │
│  ┌─────────────────────────────────────────┐                       │
│  │  Edge Embedding Layer                   │                       │
│  │  Linear(16 → 128)                       │                       │
│  │  [N_edges, 16] ──► [N_edges, 128]      │                       │
│  └─────────────────────────────────────────┘                       │
│                    │                                                │
│                    ▼                                                │
│  ┌─────────────────────────────────────────┐                       │
│  │  6× Message Passing Layers (MPNN)       │                       │
│  │                                         │                       │
│  │  Layer type: EdgeConv variant           │                       │
│  │                                         │                       │
│  │  For each layer l:                      │                       │
│  │    m_ij = MLP([h_i^l, h_j^l, e_ij])    │  edge message        │
│  │    h_i^(l+1) = GRU(h_i^l, Σ_j m_ij)    │  aggregate + update  │
│  │                                         │                       │
│  │  Hidden dim: 128 → 128                  │                       │
│  │  Message MLP: 128+128+128=384 → 256 → 128 |                       │
│  │  GRU update: 128 → 128                  │                       │
│  └─────────────────────────────────────────┘                       │
│                    │                                                │
│                    ▼                                                │
│  ┌─────────────────────────────────────────┐                       │
│  │  Global Pooling (attention-based)       │                       │
│  │  attn_scores = MLP(node_features)       │                       │
│  │  h_graph = Σ_i attn_i · h_i^L          │                       │
│  │  [N_nodes, 128] ──► [128]               │                       │
│  └─────────────────────────────────────────┘                       │
│                    │                                                │
│                    ▼                                                │
│  ┌─────────────────────────────────────────┐                       │
│  │  Final Projection                       │                       │
│  │  128 → 512 → 768                        │                       │
│  │  Output: h_gnn = [B, 768]               │                       │
│  └─────────────────────────────────────────┘                       │
└─────────────────────────────────────────────────────────────────────┘
```

#### 2.3.4 GNN Detailed Specifications

| Component | Specification | Parameters |
|---|---|---|
| Node Embed | `Linear(16, 128)` | 2,176 |
| Edge Embed | `Linear(16, 128)` | 2,176 |
| Message MLP (×6) | `Linear(384, 256)`, `Linear(256, 128)` | 131K per layer |
| GRU Update (×6) | `GRUCell(128, 128)` | 99K per layer |
| Attention Pool | `Linear(128, 1)` | 129 |
| Final Projection | `Linear(128, 512)`, `Linear(512, 768)` | 459K |
| LayerNorms | 6 × `LayerNorm(128)` | 1,536 |
| **Total GNN** | | **~1.5M** |

#### 2.3.5 GNN Projection to Unified Space

```
h_gnn [B, 768] ──► Projection MLP ──► z_gnn [B, D_unified=512]

Projection: 768 → 768 → 512 (with GELU and LayerNorm)
```

---

### 2.4 Visual Stream — Option C: Hybrid ViT+GNN (RECOMMENDED)

The hybrid combines both raster understanding (ViT) and structured geometric reasoning (GNN) into a complementary visual encoding system.

#### 2.4.1 Hybrid Architecture Overview

```
┌─────────────────────────────────────────────────────────────────────┐
│           VISUAL STREAM — Option C: HYBRID ViT+GNN                  │
│                        ★ RECOMMENDED ★                              │
│                                                                     │
│   Raster Input          Coordinate Input                            │
│   [B, 3, 224, 224]      Graph G=(V,E)                               │
│        │                      │                                     │
│        ▼                      ▼                                     │
│   ┌─────────┐           ┌─────────┐                                 │
│   │   ViT   │           │   GNN   │                                 │
│   │  86M    │           │  1.5M   │                                 │
│   │         │           │         │                                 │
│   │ 12-layer│           │ 6-layer │                                 │
│   │ 768-dim │           │ EdgeConv│                                 │
│   └────┬────┘           └────┬────┘                                 │
│        │                      │                                     │
│        ▼                      ▼                                     │
│   h_vit [B,768]         h_gnn [B,768]                              │
│        │                      │                                     │
│        └──────────┬──────────┘                                     │
│                   ▼                                                 │
│        ┌─────────────────────┐                                      │
│        │    CROSS-MODAL      │                                      │
│        │   FUSION WITHIN     │                                      │
│        │   VISUAL STREAM     │                                      │
│        │                     │                                      │
│        │  Cross-Attention:   │                                      │
│        │  h_vit attends to   │                                      │
│        │  h_gnn features and │                                      │
│        │  vice versa         │                                      │
│        │                     │                                      │
│        │  Q = h_vit @ W_Q    │                                      │
│        │  K,V = h_gnn_pooled │                                      │
│        └──────────┬──────────┘                                      │
│                   ▼                                                 │
│        h_vit_fused [B, 768]  (from cross-attn + residual)          │
│        h_gnn_fused [B, 768]  (from cross-attn + residual)          │
│                   │                                                 │
│                   ▼                                                 │
│        ┌─────────────────────┐                                      │
│        │   GATED FUSION      │                                      │
│        │                     │                                      │
│        │  gate = σ(MLP([h_vit, h_gnn]))                           │
│        │  h_visual = gate ⊙ h_vit + (1-gate) ⊙ h_gnn             │
│        │                     │                                      │
│        │  [2×768] → 768 → 2   (gating MLP)                       │
│        │                     │                                      │
│        └──────────┬──────────┘                                      │
│                   ▼                                                 │
│        h_visual [B, 768]  (unified visual representation)          │
│                   │                                                 │
│                   ▼                                                 │
│        Projection: 768 → 512                                        │
│                   │                                                 │
│                   ▼                                                 │
│        z_visual [B, 512]  (unified space)                          │
└─────────────────────────────────────────────────────────────────────┘
```

#### 2.4.2 Cross-Attention Between ViT and GNN

```python
class VisualCrossAttention(nn.Module):
    def __init__(self, d_model=768, num_heads=8):
        self.num_heads = num_heads
        self.head_dim = d_model // num_heads  # 96
        
        self.W_q_vit = nn.Linear(768, 768)
        self.W_k_gnn = nn.Linear(768, 768) 
        self.W_v_gnn = nn.Linear(768, 768)
        self.W_out = nn.Linear(768, 768)
        self.scale = (768) ** -0.5
        
    def forward(self, h_vit, h_gnn):
        # h_vit: [B, 768], h_gnn: [B, 768]
        B = h_vit.size(0)
        
        # Expand to sequence length for multi-head attention
        h_vit_seq = h_vit.unsqueeze(1)   # [B, 1, 768]  - single query
        h_gnn_seq = h_gnn.unsqueeze(1)   # [B, 1, 768]  - single key/value
        
        Q = self.W_q_vit(h_vit_seq).view(B, 1, 8, 96).transpose(1, 2)  # [B, 8, 1, 96]
        K = self.W_k_gnn(h_gnn_seq).view(B, 1, 8, 96).transpose(1, 2)  # [B, 8, 1, 96]
        V = self.W_v_gnn(h_gnn_seq).view(B, 1, 8, 96).transpose(1, 2)  # [B, 8, 1, 96]
        
        attn = torch.softmax(Q @ K.transpose(-2, -1) * self.scale, dim=-1)
        out = attn @ V  # [B, 8, 1, 96]
        out = out.transpose(1, 2).contiguous().view(B, 1, 768)
        return self.W_out(out).squeeze(1)  # [B, 768]
```

#### 2.4.3 Gated Fusion

```python
class GatedVisualFusion(nn.Module):
    def __init__(self, dim=768):
        self.gate_mlp = nn.Sequential(
            nn.Linear(2 * dim, dim),
            nn.LayerNorm(dim),
            nn.GELU(),
            nn.Linear(dim, 2),  # 2 gates: one for ViT, one for GNN
            nn.Softmax(dim=-1)
        )
        self.layer_norm = nn.LayerNorm(dim)
        
    def forward(self, h_vit, h_gnn):
        # Concatenate both representations
        combined = torch.cat([h_vit, h_gnn], dim=-1)  # [B, 1536]
        gates = self.gate_mlp(combined)  # [B, 2]
        
        gate_vit = gates[:, 0:1]   # [B, 1]
        gate_gnn = gates[:, 1:2]   # [B, 1]
        
        # Weighted combination
        h_fused = gate_vit * h_vit + gate_gnn * h_gnn  # [B, 768]
        return self.layer_norm(h_fused + 0.5 * (h_vit + h_gnn))  # residual blend
```

#### 2.4.4 Hybrid Visual Stream Specifications

| Component | Parameters | Role |
|---|---|---|
| ViT backbone | 86M | Raster feature extraction |
| GNN backbone | 1.5M | Structured geometry reasoning |
| Cross-Attention (ViT←→GNN) | ~1.2M | Bidirectional cross-modal attention |
| Gated Fusion | ~600K | Adaptive visual representation |
| Projection to unified | ~600K | 768 → 512 |
| **Total Hybrid Visual** | | **~90M** |

#### 2.4.5 Why Hybrid is Recommended

| Scenario | ViT Only | GNN Only | Hybrid |
|---|---|---|---|
| Hand-drawn sketch input | Excellent | Poor | Excellent |
| Precise coordinate input | Poor | Excellent | Excellent |
| SVG render input | Good | Poor | Good |
| JSON coordinate input | Poor | Excellent | Excellent |
| Spatial relationships | Medium | Excellent | Excellent |
| Textured/artistic diagrams | Excellent | Poor | Excellent |
| **Coverage** | 40% | 35% | **95%** |



---

### 2.5 Fusion Module — Symbolic ↔ Visual Integration

The fusion module combines the symbolic stream (CP8) and the visual stream (Hybrid ViT+GNN) into a unified multi-modal representation.

#### 2.5.1 Fusion Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                      FUSION MODULE                                  │
│                                                                     │
│   z_sym [B, 512] ───────────────┐                                   │
│   (from CP8 + projection)       │                                   │
│                                 ▼                                   │
│   z_visual [B, 512] ──────► ┌─────────────────┐                   │
│   (from ViT+GNN hybrid)     │   CROSS-MODAL   │                   │
│                             │    ATTENTION    │                   │
│                             │                 │                   │
│                             │  Q = z_sym @ W_q│                   │
│                             │  K = z_vis @ W_k│                   │
│                             │  V = z_vis @ W_v│                   │
│                             │                 │                   │
│                             │  attn = softmax │                   │
│                             │    (QK^T/√d)    │                   │
│                             │                 │                   │
│                             │  out = attn @ V │                   │
│                             └────────┬────────┘                   │
│                                      │                              │
│                             ┌────────┴────────┐                   │
│                             ▼                 ▼                   │
│                        z_sym_attended   z_visual_attended          │
│                         [B, 512]         [B, 512]                  │
│                             │                 │                     │
│                             └────────┬────────┘                    │
│                                      ▼                              │
│                             ┌─────────────────┐                   │
│                             │  MULTI-MODAL    │                   │
│                             │  POOLING &      │                   │
│                             │  FUSION         │                   │
│                             │                 │                   │
│                             │ Option 1: Concat│                   │
│                             │ [z_sym, z_vis]  │                   │
│                             │ → [B, 1024]     │                   │
│                             │ → Proj → [B,768]│                   │
│                             │                 │                   │
│                             │ Option 2: Gated │                   │
│                             │ (recommended)   │                   │
│                             └────────┬────────┘                   │
│                                      │                              │
│                                      ▼                              │
│                              z_fused [B, 768]                      │
│                              (unified multi-modal                  │
│                               representation)                       │
│                                                                      │
│   ┌────────────────────────────────────────────────────┐           │
│   │  Auxiliary Heads (during training):                │           │
│   │    - Symbolic reconstruction: 768 → 1024 (vocab)   │           │
│   │    - Visual reconstruction: 768 → 512 → visual     │           │
│   │    - Contrastive projection: 768 → 512 (for CLIP)  │           │
│   └────────────────────────────────────────────────────┘           │
└─────────────────────────────────────────────────────────────────────┘
```

#### 2.5.2 Cross-Modal Attention Layer

```python
class CrossModalAttention(nn.Module):
    """
    Bidirectional cross-attention between symbolic and visual streams.
    Implements 2 layers: sym→vis and vis→sym.
    """
    def __init__(self, d_model=512, num_heads=8, dropout=0.1):
        super().__init__()
        assert d_model % num_heads == 0
        
        self.num_heads = num_heads          # 8
        self.head_dim = d_model // num_heads # 64
        self.scale = self.head_dim ** -0.5
        
        # Symbolic → Visual attention
        self.sym_q = nn.Linear(d_model, d_model)
        self.vis_k = nn.Linear(d_model, d_model)
        self.vis_v = nn.Linear(d_model, d_model)
        
        # Visual → Symbolic attention
        self.vis_q = nn.Linear(d_model, d_model)
        self.sym_k = nn.Linear(d_model, d_model)
        self.sym_v = nn.Linear(d_model, d_model)
        
        self.out_proj_sym = nn.Linear(d_model, d_model)
        self.out_proj_vis = nn.Linear(d_model, d_model)
        
        self.dropout = nn.Dropout(dropout)
        self.layer_norm_sym = nn.LayerNorm(d_model)
        self.layer_norm_vis = nn.LayerNorm(d_model)
        
    def forward(self, z_sym, z_visual):
        B = z_sym.size(0)
        
        # Expand to sequence dimension for multi-head
        z_sym_s = z_sym.unsqueeze(1)      # [B, 1, 512]
        z_vis_s = z_visual.unsqueeze(1)   # [B, 1, 512]
        
        # === Symbolic queries attend to Visual keys/values ===
        Q_sym = self.sym_q(z_sym_s).view(B, 1, self.num_heads, self.head_dim).transpose(1, 2)
        K_vis = self.vis_k(z_vis_s).view(B, 1, self.num_heads, self.head_dim).transpose(1, 2)
        V_vis = self.vis_v(z_vis_s).view(B, 1, self.num_heads, self.head_dim).transpose(1, 2)
        
        attn_sym2vis = torch.softmax(Q_sym @ K_vis.transpose(-2, -1) * self.scale, dim=-1)
        attn_sym2vis = self.dropout(attn_sym2vis)
        out_sym = attn_sym2vis @ V_vis  # [B, 8, 1, 64]
        out_sym = out_sym.transpose(1, 2).contiguous().view(B, 1, 512)
        out_sym = self.out_proj_sym(out_sym).squeeze(1)  # [B, 512]
        z_sym_out = self.layer_norm_sym(z_sym + out_sym)  # residual + norm
        
        # === Visual queries attend to Symbolic keys/values ===
        Q_vis = self.vis_q(z_vis_s).view(B, 1, self.num_heads, self.head_dim).transpose(1, 2)
        K_sym = self.sym_k(z_sym_s).view(B, 1, self.num_heads, self.head_dim).transpose(1, 2)
        V_sym = self.sym_v(z_sym_s).view(B, 1, self.num_heads, self.head_dim).transpose(1, 2)
        
        attn_vis2sym = torch.softmax(Q_vis @ K_sym.transpose(-2, -1) * self.scale, dim=-1)
        attn_vis2sym = self.dropout(attn_vis2sym)
        out_vis = attn_vis2sym @ V_sym  # [B, 8, 1, 64]
        out_vis = out_vis.transpose(1, 2).contiguous().view(B, 1, 512)
        out_vis = self.out_proj_vis(out_vis).squeeze(1)  # [B, 512]
        z_vis_out = self.layer_norm_vis(z_visual + out_vis)  # residual + norm
        
        return z_sym_out, z_vis_out
```

#### 2.5.3 Gated Multi-Modal Fusion

```python
class GatedMultimodalFusion(nn.Module):
    def __init__(self, d_sym=512, d_vis=512, d_out=768):
        super().__init__()
        d_combined = d_sym + d_vis  # 1024
        
        # Gating network
        self.gate = nn.Sequential(
            nn.Linear(d_combined, d_out),
            nn.LayerNorm(d_out),
            nn.GELU(),
            nn.Dropout(0.1),
            nn.Linear(d_out, 2),  # 2 gates
            nn.Softmax(dim=-1)
        )
        
        # Projection networks
        self.proj_sym = nn.Sequential(
            nn.Linear(d_sym, d_out),
            nn.LayerNorm(d_out),
            nn.GELU()
        )
        self.proj_vis = nn.Sequential(
            nn.Linear(d_vis, d_out),
            nn.LayerNorm(d_out),
            nn.GELU()
        )
        
        self.final_norm = nn.LayerNorm(d_out)
        self.fusion_mlp = nn.Sequential(
            nn.Linear(d_out, d_out * 2),
            nn.GELU(),
            nn.Dropout(0.1),
            nn.Linear(d_out * 2, d_out)
        )
        
    def forward(self, z_sym, z_visual):
        # Project both to common dimension
        p_sym = self.proj_sym(z_sym)      # [B, 768]
        p_vis = self.proj_vis(z_visual)   # [B, 768]
        
        # Compute adaptive gates
        combined = torch.cat([z_sym, z_visual], dim=-1)  # [B, 1024]
        gates = self.gate(combined)  # [B, 2]
        
        g_sym = gates[:, 0:1]  # [B, 1]
        g_vis = gates[:, 1:2]  # [B, 1]
        
        # Gated combination
        z_fused = g_sym * p_sym + g_vis * p_vis  # [B, 768]
        
        # MLP fusion with residual
        z_fused = z_fused + self.fusion_mlp(z_fused)
        return self.final_norm(z_fused)  # [B, 768]
```

#### 2.5.4 Fusion Module Specifications

| Component | Input Shape | Output Shape | Parameters |
|---|---|---|---|
| Cross-Modal Attention (sym→vis) | z_sym [B,512], z_vis [B,512] | z_sym' [B,512] | ~2.1M |
| Cross-Modal Attention (vis→sym) | z_sym [B,512], z_vis [B,512] | z_vis' [B,512] | ~2.1M |
| Gated Fusion | z_sym' [B,512], z_vis' [B,512] | z_fused [B,768] | ~3.1M |
| Fusion MLP | z_fused [B,768] | z_fused' [B,768] | ~2.4M |
| **Total Fusion Module** | | | **~9.7M** |

---

## 3. Contrastive Alignment System

The contrastive alignment system ensures that symbolic glyph sequences and their corresponding visual diagrams map to nearby points in the unified embedding space. This is inspired by CLIP but adapted for geometric structure.

### 3.1 Architecture Overview

```
┌─────────────────────────────────────────────────────────────────────┐
│              CONTRASTIVE ALIGNMENT SYSTEM                           │
│                                                                     │
│  Symbolic Input         Visual Input                                │
│  "◯⬡◇◯⬡◇"  (glyphs)   ┌─────────────────┐                       │
│       │                 │ Rendered Diagram │                       │
│       ▼                 │ + Coordinates    │                       │
│  ┌─────────┐            └────────┬────────┘                       │
│  │  CP8    │                     │                                │
│  │+ LoRA   │                     ▼                                │
│  │         │            ┌─────────────────┐                       │
│  └────┬────┘            │  Hybrid ViT+GNN │                       │
│       │                 └────────┬────────┘                       │
│       ▼                          │                                │
│  z_sym [B,512] ◄─────────────────┘  z_visual [B,512]             │
│       │                          │                                │
│       └──────────┬───────────────┘                                │
│                  ▼                                                  │
│        ┌─────────────────────┐                                    │
│        │  CONTRASTIVE LOSS   │                                    │
│        │                     │                                    │
│        │  L = -log[          │                                    │
│        │    exp(sim(z_s,z_v)/τ)                                   │
│        │    ─────────────────────                                 │
│        │    Σ_j exp(sim(z_s,z_vj)/τ)                              │
│        │  ]                      │                                │
│        │                     │                                    │
│        │  + symmetric term   │                                    │
│        └─────────────────────┘                                    │
└─────────────────────────────────────────────────────────────────────┘
```

### 3.2 CLIP-Style Loss Function (Exact Formula)

Given a batch of $B$ (symbolic, visual) pairs, the contrastive loss is:

#### 3.2.1 Symmetric InfoNCE Loss

$$\mathcal{L}_{\text{contrastive}} = \frac{1}{2} \left( \mathcal{L}_{S \to V} + \mathcal{L}_{V \to S} \right)$$

**Symbolic-to-Visual direction:**

$$\mathcal{L}_{S \to V} = -\frac{1}{B} \sum_{i=1}^{B} \log \frac{\exp\left(\text{sim}(z_s^{(i)}, z_v^{(i)}) / \tau\right)}{\sum_{j=1}^{B} \exp\left(\text{sim}(z_s^{(i)}, z_v^{(j)}) / \tau\right)}$$

**Visual-to-Symbolic direction:**

$$\mathcal{L}_{V \to S} = -\frac{1}{B} \sum_{i=1}^{B} \log \frac{\exp\left(\text{sim}(z_v^{(i)}, z_s^{(i)}) / \tau\right)}{\sum_{j=1}^{B} \exp\left(\text{sim}(z_v^{(i)}, z_s^{(j)}) / \tau\right)}$$

#### 3.2.2 Similarity Function

$$\text{sim}(z_s, z_v) = \frac{z_s \cdot z_v}{\|z_s\| \|z_v\|} \cdot \lambda_{\text{scale}}$$

Where:
- $z_s, z_v$ are $\ell_2$-normalized embeddings
- $\lambda_{\text{scale}} = 100$ (scaling factor for numerical stability)
- The dot product after normalization equals cosine similarity

#### 3.2.3 Temperature Parameter Scheduling

```python
class TemperatureScheduler:
    """
    Learnable temperature with scheduling.
    τ controls the sharpness of the softmax distribution.
    Lower τ = harder negatives matter more.
    """
    def __init__(self, initial_tau=0.07, min_tau=0.01, warmup_epochs=5):
        self.tau = nn.Parameter(torch.ones([]) * initial_tau)
        self.min_tau = min_tau
        self.warmup_epochs = warmup_epochs
        
    def get_tau(self, epoch=None):
        if epoch is not None and epoch < self.warmup_epochs:
            # Warmup: start high (soft), anneal down
            return 0.1 * (0.5 ** (epoch / self.warmup_epochs))
        # After warmup: use learned tau clamped to minimum
        return torch.clamp(self.tau, min=self.min_tau)
```

| Phase | Epochs | τ Value | Purpose |
|---|---|---|---|
| Warmup | 0-5 | 0.1 → 0.05 | Soft alignment, avoid early collapse |
| Training | 5+ | Learned, clamped to [0.01, 0.1] | Fine-grained discrimination |
| Fine-tuning | Last 10 | 0.01 fixed | Sharpest discrimination |

### 3.3 Positive Pair Construction

A positive pair $(z_s^{(i)}, z_v^{(i)})$ consists of:

| Positive Pair Type | Symbolic (z_s) | Visual (z_v) | Weight |
|---|---|---|---|
| **Exact match** (primary) | Glyph sequence for diagram | Rendered diagram image + coordinates | 1.0 |
| **Augmented visual** | Same glyph sequence | Augmented diagram (rotation, scale, color jitter) | 0.5 |
| **Partial construction** | Sub-sequence of construction steps | Intermediate construction state | 0.3 |
| **Multiple renderings** | Same glyph sequence | Different rendering styles (line weight, color scheme) | 0.4 |

### 3.4 Negative Sampling Strategies

#### 3.4.1 In-Batch Negatives (Always Used)

All other samples in the batch serve as negatives. For batch size $B$, each positive has $B-1$ negatives.

```python
# In-batch negatives are implicit in the sum over j≠i
# For B=256, each positive has 255 in-batch negatives
```

#### 3.4.2 Hard Negative Mining

```python
class HardNegativeMiner:
    """
    Maintain a queue of hard negatives across batches.
    Stores embeddings from recent batches to increase negative set.
    """
    def __init__(self, queue_size=8192, embed_dim=512):
        self.queue = torch.randn(queue_size, embed_dim)
        self.queue = F.normalize(self.queue, dim=1)
        self.ptr = 0
        
    def enqueue_dequeue(self, new_embeds):
        batch_size = new_embeds.size(0)
        if self.ptr + batch_size > self.queue.size(0):
            self.ptr = 0
        self.queue[self.ptr:self.ptr+batch_size] = new_embeds
        self.ptr += batch_size
        
    def get_hard_negatives(self, query_embed, k=50):
        # Find most similar (but still negative) samples
        sims = query_embed @ self.queue.T  # [B, queue_size]
        # Return top-k most similar as hard negatives
        _, indices = torch.topk(sims, k, dim=1)
        return self.queue[indices]  # [B, k, 512]
```

#### 3.4.3 Geometric Hard Negatives (CP9-Specific)

These are constructed to be semantically close but geometrically different:

| Hard Negative Type | Example |
|---|---|
| Same primitive count, different arrangement | Two different 7-circle patterns |
| Same name, different parameterization | "Metatron's Cube" with wrong proportions |
| Missing one element | 12 circles instead of 13 |
| Wrong symmetry group | D6 instead of D12 pattern |
| Invalid construction | Intersection that should not exist |

### 3.5 Bidirectional Retrieval Metrics

```
┌─────────────────────────────────────────────────────────────────────┐
│           BIDIRECTIONAL RETRIEVAL                                   │
│                                                                     │
│   Text → Image Retrieval (Symbol → Diagram)                         │
│   ─────────────────────────────────────────                         │
│   Input: Glyph sequence "◯⬡◇"                                     │
│   Output: Top-K diagram images from database                        │
│                                                                     │
│   z_sym = encode_symbolic("◯⬡◇")  → [512]                         │
│   similarities = z_sym @ Z_visual_db.T   → [num_diagrams]          │
│   top_k_indices = topk(similarities, K)                             │
│                                                                     │
│   Image → Text Retrieval (Diagram → Symbol)                         │
│   ─────────────────────────────────────────                         │
│   Input: Diagram image                                              │
│   Output: Top-K glyph sequences from database                       │
│                                                                     │
│   z_vis = encode_visual(diagram_img)  → [512]                       │
│   similarities = z_vis @ Z_symbolic_db.T  → [num_sequences]        │
│   top_k_indices = topk(similarities, K)                             │
└─────────────────────────────────────────────────────────────────────┘
```

#### 3.5.1 Evaluation Metrics

| Metric | Description | Target |
|---|---|---|
| R@1 (Recall@1) | % where correct match is top-1 | > 75% |
| R@5 (Recall@5) | % where correct match is in top-5 | > 90% |
| R@10 (Recall@10) | % where correct match is in top-10 | > 95% |
| Median Rank | Median rank of correct match | < 2 |
| mAP (mean Average Precision) | Area under precision-recall | > 0.80 |

### 3.6 Alignment Quality Evaluation

```python
def evaluate_alignment(model, dataloader):
    z_sym_all, z_vis_all = [], []
    
    for batch in dataloader:
        z_sym = model.encode_symbolic(batch['glyphs'])      # [B, 512]
        z_vis = model.encode_visual(batch['diagrams'])      # [B, 512]
        z_sym_all.append(F.normalize(z_sym, dim=1))
        z_vis_all.append(F.normalize(z_vis, dim=1))
    
    Z_sym = torch.cat(z_sym_all)   # [N, 512]
    Z_vis = torch.cat(z_vis_all)   # [N, 512]
    
    S = Z_sym @ Z_vis.T  # [N, N] similarity matrix
    
    # Diagonal should be highest (perfect alignment = identity)
    # R@K computation
    metrics = {}
    for K in [1, 5, 10]:
        # Text→Image
        ti_topk = S.topk(K, dim=1).indices
        ti_correct = (ti_topk == torch.arange(N).unsqueeze(1)).any(dim=1)
        metrics[f't2i_R@{K}'] = ti_correct.float().mean().item()
        
        # Image→Text  
        it_topk = S.topk(K, dim=0).indices.T
        it_correct = (it_topk == torch.arange(N).unsqueeze(1)).any(dim=1)
        metrics[f'i2t_R@{K}'] = it_correct.float().mean().item()
    
    return metrics
```

---

## 4. Geometric Verifier Layer

The Geometric Verifier is CP9's unique component: a hard constraint enforcement layer that guarantees generated geometric constructions obey Euclidean laws and the "ritual grammar" discovered by CP8.

### 4.1 Design Philosophy

The verifier operates at **three levels of enforcement**:

| Level | Type | Enforcement | Cost | Guarantee |
|---|---|---|---|---|
| L1: Neural | Differentiable | Learned geometric constraints | Low (forward pass) | Soft (probabilistic) |
| L2: Symbolic | Non-differentiable | Rule-based engine | Medium (separate process) | Hard (exact) |
| L3: Hybrid | Combined | Neural + symbolic + RL | High | Strongest |

### 4.2 Hard Constraint Specification

#### 4.2.1 Euclidean Validity Checks

```
┌─────────────────────────────────────────────────────────────────────┐
│           EUCLIDEAN VALIDITY CHECKS                                 │
│                                                                     │
│  1. CIRCLE VALIDITY                                                 │
│     - radius > 0                                                    │
│     - radius < max_canvas_dimension                                 │
│     - center within bounds                                          │
│                                                                     │
│  2. LINE VALIDITY                                                   │
│     - distinct endpoints (length > ε)                              │
│     - endpoints within canvas bounds                                │
│                                                                     │
│  3. INTERSECTION VALIDITY                                           │
│     - No "impossible" intersections                                 │
│       Example: non-overlapping concentric circles cannot intersect │
│     - Tangent condition: d(c1,c2) = |r1 ± r2| exactly             │
│     - Crossing condition: |r1-r2| < d < r1+r2                      │
│                                                                     │
│  4. CONTAINMENT VALIDITY                                            │
│     - Point-in-polygon (ray casting)                               │
│     - Circle containment: d + r_small ≤ r_large                    │
│                                                                     │
│  5. ANGLE VALIDITY                                                  │
│     - Interior angles sum correctly for polygon type               │
│     - n-gon interior sum = (n-2) × 180°                            │
│                                                                     │
│  6. SYMMETRY VALIDITY                                               │
│     - Claimed symmetry group actually applies                      │
│     - D6: 6-fold rotational + reflectional symmetry                 │
│     - Golden ratio: aspect ratios ≈ φ (1.618...)                    │
└─────────────────────────────────────────────────────────────────────┘
```

#### 4.2.2 Forbidden Transition Enforcement (CP8 Ritual Grammar)

Based on CP8's emergent "forbidden transitions":

```python
FORBIDDEN_TRANSITIONS = {
    # Symbolic forbidden sequences
    'symbolic': [
        ('VESICA_PISCIS', 'SINGLE_CIRCLE'),      # Cannot add single circle after vesica
        ('METATRON_COMPLETE', 'ANY_ADDITION'),    # Metatron's cube is terminal
        ('INFINITE_SPIRAL', 'CLOSED_POLYGON'),    # Open spiral cannot close to polygon
        ('PENTAGRAM', 'HEXAGRAM_DIRECT'),        # Must transition through triangle
    ],
    
    # Geometric forbidden configurations
    'geometric': [
        'SELF_INTERSECTING_POLYGON',              # Invalid polygon construction
        'CIRCLE_OUTSIDE_PARENT',                  # Seed-relative violation
        'PARALLEL_TANGENT_LINES',                 # Geometric impossibility
        'NEGATIVE_RADIUS',                        # Mathematical invalidity
        'DIVISION_BY_ZERO_SLOPE',                 # Computational invalidity
    ],
    
    # Dimensional constraints
    'dimensional': [
        '2D_PRIMITIVE_IN_3D_CONTEXT_INVALID',    # Z-coordinate violations
        'NON_PLANAR_POLYGON',                     # All vertices must be coplanar
    ]
}
```

### 4.3 Architecture Options

#### 4.3.1 Option A: Post-Hoc Rule Engine (Non-Differentiable)

```
┌─────────────────────────────────────────────────────────────────────┐
│      VERIFIER OPTION A: POST-HOC RULE ENGINE                        │
│                                                                     │
│  Generated Output                                                   │
│  (glyphs + coords)                                                  │
│       │                                                             │
│       ▼                                                             │
│  ┌─────────────────────────────────────────┐                       │
│  │  Symbolic Validator                   │                       │
│  │  - Parse glyph sequence               │                       │
│  │  - Check against forbidden transitions│                       │
│  │  - Verify construction grammar        │                       │
│  │  Return: valid / invalid + reason     │                       │
│  └──────────────┬────────────────────────┘                       │
│                 │                                                   │
│       ┌─────────┴─────────┐                                        │
│       ▼                   ▼                                        │
│    VALID              INVALID                                      │
│       │                   │                                        │
│       ▼                   ▼                                        │
│  ┌─────────┐      ┌─────────────────┐                             │
│  │ Geometric│      │  REJECTION +   │                             │
│  │ Validator│      │  FEEDBACK LOOP │                             │
│  │         │      │                 │                             │
│  │ - Parse │      │ 1. Report error │                             │
│  │   coords│      │ 2. Suggest fix  │                             │
│  │ - Check │      │ 3. Regenerate   │                             │
│  │   inters│      │    (if autoregr)│                             │
│  │ - Verify│      │                 │                             │
│  │   Euclid│      └─────────────────┘                             │
│  └────┬────┘                                                      │
│       │                                                            │
│  ┌────┴────┐                                                       │
│  ▼         ▼                                                       │
│ PASS    FAIL                                                       │
│  │        │                                                        │
│  ▼        ▼                                                        │
│ OUT    REJECT                                                      │
└─────────────────────────────────────────────────────────────────────┘
```

**Advantages:** 100% correctness guarantee, easy to implement, interpretable errors  
**Disadvantages:** Not differentiable, blocks gradient flow, cannot be trained end-to-end, slow for generation

#### 4.3.2 Option B: Differentiable Neural Verifier

```python
class DifferentiableGeometricVerifier(nn.Module):
    """
    Neural network that learns to predict geometric validity.
    Fully differentiable — can be trained with gradient descent.
    Uses both coordinate-based and attention-based verification.
    """
    def __init__(self, d_model=768, num_constraints=32):
        super().__init__()
        
        # Constraint embedding: each constraint is a learned vector
        self.constraint_embeds = nn.Parameter(torch.randn(num_constraints, d_model))
        
        # Self-attention over geometric primitives
        self.geom_attention = nn.MultiheadAttention(d_model, num_heads=8, batch_first=True)
        
        # Validity prediction MLPs
        self.overall_valid = nn.Sequential(
            nn.Linear(d_model, d_model // 2),
            nn.GELU(),
            nn.Linear(d_model // 2, 1),
            nn.Sigmoid()
        )
        
        # Per-constraint violation prediction
        self.constraint_check = nn.Sequential(
            nn.Linear(d_model, d_model // 2),
            nn.GELU(),
            nn.Linear(d_model // 2, num_constraints),
            nn.Sigmoid()
        )
        
        # Geometry-aware MLP for coordinate validation
        self.coord_validator = nn.Sequential(
            nn.Linear(6, 128),   # e.g., two points or circle params
            nn.GELU(),
            nn.Linear(128, 128),
            nn.GELU(),
            nn.Linear(128, 1)
        )
        
    def forward(self, z_fused, coord_repr=None):
        """
        z_fused: [B, 768] from fusion module
        coord_repr: [B, N_primitives, 16] coordinate features (optional)
        """
        B = z_fused.size(0)
        
        # Self-attention with constraint embeddings
        constraint_batch = self.constraint_embeds.unsqueeze(0).expand(B, -1, -1)
        # [B, num_constraints, 768]
        
        combined = torch.cat([z_fused.unsqueeze(1), constraint_batch], dim=1)
        # [B, 1 + num_constraints, 768]
        
        attn_out, _ = self.geom_attention(combined, combined, combined)
        # [B, 1 + num_constraints, 768]
        
        pooled = attn_out.mean(dim=1)  # [B, 768]
        
        validity = self.overall_valid(pooled)       # [B, 1]  ∈ (0,1)
        violations = self.constraint_check(pooled)  # [B, 32] ∈ (0,1)
        
        return validity, violations
```

**Loss for neural verifier:**

$$\mathcal{L}_{\text{verifier}} = \text{BCE}(v_{\text{pred}}, v_{\text{true}}) + \lambda_c \sum_{k=1}^{32} \text{BCE}(c_k^{\text{pred}}, c_k^{\text{true}})$$

Where:
- $v$ = overall validity (0=invalid, 1=valid)
- $c_k$ = per-constraint violation scores
- $\lambda_c = 0.5$ (constraint loss weight)

**Advantages:** Differentiable, fast, end-to-end trainable, soft penalties  
**Disadvantages:** Probabilistic (not 100% guarantee), requires training data

#### 4.3.3 Option C: Hybrid Neural + Symbolic (RECOMMENDED)

```
┌─────────────────────────────────────────────────────────────────────┐
│   VERIFIER OPTION C: HYBRID NEURAL + SYMBOLIC ★ RECOMMENDED ★      │
│                                                                     │
│                    ┌─────────────────────┐                          │
│                    │   FUSION OUTPUT     │                          │
│                    │   z_fused [B,768]   │                          │
│                    └──────────┬──────────┘                          │
│                               │                                     │
│              ┌────────────────┼────────────────┐                    │
│              ▼                ▼                ▼                    │
│    ┌─────────────────┐ ┌──────────────┐ ┌─────────────────┐       │
│    │  NEURAL VERIFIER │ │ SYMBOLIC     │ │ COORDINATE      │       │
│    │  (Differentiable)│ │ PARSER       │ │ VALIDATOR       │       │
│    │                  │ │ (Rule-based) │ │ (Exact math)    │       │
│    │  Validity score  │ │ - Grammar    │ │ - Intersection  │       │
│    │  [B, 1] ∈ (0,1) │ │ - Forbidden  │ │ - Containment   │       │
│    │                  │ │   sequences  │ │ - Angle sums    │       │
│    └────────┬─────────┘ └──────┬───────┘ └────────┬────────┘       │
│             │                  │                   │                │
│             ▼                  ▼                   ▼                │
│       v_neural          v_symbolic           v_coordinate           │
│       soft score        hard {0,1}           hard {0,1}            │
│                                                                     │
│             └────────────────┬────────────────┘                     │
│                              ▼                                      │
│                    ┌──────────────────┐                             │
│                    │  CONSENSUS GATE  │                             │
│                    │                  │                             │
│                    │  v_final =       │                             │
│                    │    v_neural      │                             │
│                    │    if v_sym = 1  │                             │
│                    │    AND v_coord=1 │                             │
│                    │  else → 0        │                             │
│                    │                  │                             │
│                    │  Hard constraints│                             │
│                    │  veto soft score │                             │
│                    └────────┬─────────┘                             │
│                             │                                       │
│                   ┌─────────┴──────────┐                           │
│                   ▼                    ▼                           │
│               VALID              INVALID                           │
│              (v>0.8)              (v<0.8)                         │
│                   │                    │                            │
│                   ▼                    ▼                            │
│              PASS OUTPUT        TRIGGER CORRECTION                  │
│                                 + Log for RL                        │
└─────────────────────────────────────────────────────────────────────┘
```

**Hybrid verifier loss:**

$$\mathcal{L}_{\text{verifier}}^{\text{hybrid}} = \underbrace{\text{BCE}(v_{\text{neural}}, v_{\text{true}})}_{\text{neural supervision}} + \lambda_{\text{hard}} \underbrace{\mathbb{1}[v_{\text{symbolic}} = 0 \text{ or } v_{\text{coord}} = 0] \cdot v_{\text{neural}}}_{\text{penalize false positives}}$$

The second term heavily penalizes the neural verifier when it predicts "valid" but the hard rules say "invalid."

#### 4.3.4 Differentiable Geometric Operations

For full differentiability, key geometric operations must have gradient implementations:

```python
import torch
import torch.nn as nn

class DifferentiableGeometryOps:
    """
    Collection of differentiable geometric operations
    for neural verifier training.
    """
    
    @staticmethod
    def circle_intersection(c1, c2, eps=1e-6):
        """
        Differentiable circle-circle intersection.
        
        c1, c2: [B, 3] = (cx, cy, r)
        Returns: intersection points [B, 2, 2] + validity [B, 1]
        """
        dx = c2[:, 0] - c1[:, 0]  # [B]
        dy = c2[:, 1] - c1[:, 1]  # [B]
        d = torch.sqrt(dx**2 + dy**2 + eps)  # [B] +eps for diff stability
        
        r1, r2 = c1[:, 2], c2[:, 2]  # [B]
        
        # Check intersection condition (differentiable approximation)
        # Valid if: |r1-r2| < d < r1+r2
        cond1 = torch.sigmoid((d - torch.abs(r1 - r2)) * 10)  # d > |r1-r2|
        cond2 = torch.sigmoid((r1 + r2 - d) * 10)              # d < r1+r2
        valid = cond1 * cond2  # [B] ∈ (0,1)
        
        # Intersection point calculation (valid even when invalid, masked by 'valid')
        a = (r1**2 - r2**2 + d**2) / (2 * d + eps)
        h_sq = r1**2 - a**2
        h_sq = torch.relu(h_sq)  # ensure non-negative
        h = torch.sqrt(h_sq + eps)
        
        x2 = c1[:, 0] + a * dx / d
        y2 = c1[:, 1] + a * dy / d
        
        ix1 = x2 + h * dy / d
        iy1 = y2 - h * dx / d
        ix2 = x2 - h * dy / d  
        iy2 = y2 + h * dx / d
        
        intersections = torch.stack([
            torch.stack([ix1, iy1], dim=-1),
            torch.stack([ix2, iy2], dim=-1)
        ], dim=1)  # [B, 2, 2]
        
        return intersections, valid.unsqueeze(-1)
    
    @staticmethod
    def line_circle_intersection(line, circle, eps=1e-6):
        """
        Differentiable line-circle intersection.
        
        line: [B, 4] = (x1, y1, x2, y2)
        circle: [B, 3] = (cx, cy, r)
        Returns: points [B, 2, 2] + count [B, 1]
        """
        x1, y1, x2, y2 = line[:, 0], line[:, 1], line[:, 2], line[:, 3]
        cx, cy, r = circle[:, 0], circle[:, 1], circle[:, 2]
        
        dx = x2 - x1
        dy = y2 - y1
        
        a = dx**2 + dy**2 + eps
        b = 2 * (dx * (x1 - cx) + dy * (y1 - cy))
        c = (x1 - cx)**2 + (y1 - cy)**2 - r**2
        
        discriminant = b**2 - 4 * a * c
        
        # Differentiable discriminant check
        valid_mask = torch.sigmoid(discriminant * 10)  # >0 when discriminant > 0
        sqrt_disc = torch.sqrt(torch.relu(discriminant) + eps)
        
        t1 = (-b + sqrt_disc) / (2 * a)
        t2 = (-b - sqrt_disc) / (2 * a)
        
        p1 = torch.stack([x1 + t1 * dx, y1 + t1 * dy], dim=-1)
        p2 = torch.stack([x1 + t2 * dx, y1 + t2 * dy], dim=-1)
        
        points = torch.stack([p1, p2], dim=1)  # [B, 2, 2]
        count = (valid_mask * 2).unsqueeze(-1)  # [B, 1], ∈ [0, 2]
        
        return points, count
    
    @staticmethod
    def point_in_polygon(points, polygon):
        """
        Differentiable point-in-polygon test using winding number approximation.
        
        points: [B, N_pts, 2]
        polygon: [B, N_poly, 2]
        Returns: inside_prob [B, N_pts] ∈ (0,1)
        """
        # Use ray-casting with soft sigmoid edges
        # Approximate with distance-based method for differentiability
        # For convex polygons: barycentric coordinate method
        # For general: approximate with Gaussian kernel
        pass

    @staticmethod
    def golden_ratio_check(a, b, tolerance=0.05):
        """
        Differentiable golden ratio check.
        
        a, b: [B] lengths
        Returns: score [B] ∈ (0,1), 1.0 when a/b ≈ φ
        """
        phi = 1.618033988749895
        ratio = a / (b + 1e-6)
        # Gaussian centered at φ
        score = torch.exp(-((ratio - phi)**2) / (2 * tolerance**2))
        return score
```

### 4.4 Integration with Generation

#### 4.4.1 Speculative Decoding with Constraints

```
┌─────────────────────────────────────────────────────────────────────┐
│           SPECULATIVE DECODING WITH GEOMETRIC CONSTRAINTS           │
│                                                                     │
│  ┌─────────────┐      ┌──────────────┐      ┌──────────────┐      │
│  │ CP8 Model   │ ────►│ Draft Tokens │ ────│  Verifier    │      │
│  │ (fast,      │      │ (N=8 at a    │      │  Check:      │      │
│  │  approximate)│      │  time)       │      │  - Grammar   │      │
│  │             │      │              │      │  - Euclidean │      │
│  └─────────────┘      └──────┬───────┘      │  - Forbidden │      │
│                              │               └──────┬───────┘      │
│                              │                      │               │
│                              ▼                      ▼               │
│                    ┌─────────────────┐     ┌──────────────┐        │
│                    │ All tokens valid?│ NO │ Reject from  │        │
│                    │                 │ ───►│ first invalid│        │
│                    │                 │     │ token        │        │
│                    └────────┬────────┘     └──────────────┘        │
│                             │ YES                                   │
│                             ▼                                       │
│                    ┌─────────────────┐                              │
│                    │ Target Model    │                              │
│                    │ Verification    │                              │
│                    │ (slower, exact) │                              │
│                    └─────────────────┘                              │
└─────────────────────────────────────────────────────────────────────┘
```

#### 4.4.2 Correction Policy

When the verifier detects an invalid construction:

| Error Type | Correction Strategy |
|---|---|
| Invalid intersection | Snap to nearest valid configuration |
| Forbidden transition | Rewind to last valid state, resample from allowed |
| Euclidean violation | Project to constraint manifold (differentiable) |
| Out-of-bounds | Clamp coordinates + apply penalty |
| Grammar error | Reject token, force resample from valid set |

---

## 5. Training Pipeline

### 5.1 Overview

```
┌─────────────────────────────────────────────────────────────────────┐
│                    4-STAGE TRAINING PIPELINE                        │
│                                                                     │
│  Stage 1          Stage 2           Stage 3          Stage 4       │
│  ───────          ───────           ───────          ───────       │
│  Pre-train        Contrastive       Joint Fine-      RLHF-Style   │
│  Visual Stream    Alignment         tune w/          Geometric     │
│                   (CLIP-style)      Verifier         Correctness   │
│                                                                     │
│  [──────────]    [──────────]      [──────────]    [──────────]   │
│       │               │                  │                │         │
│       ▼               ▼                  ▼                ▼         │
│  ViT MAE +      Symbolic ↔          All streams      Reward model   │
│  GNN coords     Visual CLIP         + Verifier       from verifier  │
│  (2 weeks)      (1 week)            (1 week)         (3 days)       │
│                                                                     │
│  Dataset:       Dataset:            Dataset:         Dataset:       │
│  - Synthetic    - Paired glyph      - Full multi-    - Human +      │
│    renders (1M)   sequences +         modal with       synthetic    │
│  - Coordinate     diagrams (200K)     verifier         preference   │
│    graphs (500K)                      labels (100K)    pairs (50K)  │
│                                                                     │
│  Frozen:        Frozen:             Frozen:          Frozen:        │
│  - CP8          - CP8               - CP8 (mostly)   - CP8          │
│  Train:         Train:              Train:           Train:         │
│  - ViT+GNN      - LoRA adapters     - All visual     - Reward model│
│  from scratch   - Projections       - Fusion         - Policy head │
│                 - Temperature         - Verifier                    │
└─────────────────────────────────────────────────────────────────────┘
```

### 5.2 Stage 1: Pre-Train Visual Stream

#### 5.2.1 Dataset Generation

```python
# Synthetic sacred geometry dataset generation
def generate_synthetic_dataset(n_samples=1_000_000):
    """
    Procedurally generate sacred geometry diagrams with:
    - Coordinates (JSON)
    - Raster renders (PNG 224×224)
    - Glyph sequences
    - Property annotations
    """
    primitives = []
    
    for _ in range(n_samples):
        # Randomly select a seed pattern
        seed = random.choice(['circle', 'vesica', 'triangle', 'square', 'pentagon', 'hexagon'])
        
        # Apply recursive construction rules
        pattern = apply_construction_rules(seed, depth=random.randint(1, 4))
        
        # Generate coordinates
        coords = render_to_coordinates(pattern, canvas_size=512)
        
        # Render to raster
        image = render_to_raster(coords, size=224)
        
        # Generate glyph sequence
        glyph_seq = coordinates_to_glyphs(coords)
        
        # Annotate properties
        props = {
            'num_circles': count_circles(coords),
            'num_lines': count_lines(coords),
            'symmetry_group': detect_symmetry(coords),
            'intersection_points': compute_intersections(coords),
            'is_valid': check_euclidean_validity(coords)
        }
        
        primitives.append({
            'image': image,           # [3, 224, 224]
            'coordinates': coords,    # Graph
            'glyphs': glyph_seq,      # Token sequence
            'properties': props
        })
    
    return primitives
```

#### 5.2.2 Stage 1 Training Configuration

| Parameter | ViT Branch | GNN Branch |
|---|---|---|
| Optimizer | AdamW | AdamW |
| Learning rate | 1e-4 | 5e-4 |
| LR schedule | Cosine decay | Cosine decay |
| Warmup steps | 10,000 | 5,000 |
| Batch size | 256 | 128 |
| Epochs | 100 | 100 |
| Weight decay | 0.05 | 0.01 |
| Gradient clipping | 1.0 | 1.0 |
| Mixed precision | bf16 | bf16 |

**Stage 1 Loss:**

$$\mathcal{L}_{\text{stage1}} = \mathcal{L}_{\text{MAE}}^{\text{ViT}} + \lambda_g \mathcal{L}_{\text{recon}}^{\text{GNN}}$$

Where:
- $\mathcal{L}_{\text{MAE}}$ = Masked Autoencoder reconstruction loss (pixel MSE on masked patches)
- $\mathcal{L}_{\text{recon}}^{\text{GNN}}$ = Graph reconstruction loss (node feature MSE + edge prediction BCE)
- $\lambda_g = 0.5$

### 5.3 Stage 2: Contrastive Alignment

#### 5.3.1 Training Setup

| Parameter | Value |
|---|---|
| Optimizer | AdamW |
| Learning rate | 3e-5 (projections), 1e-5 (LoRA) |
| LR schedule | Linear warmup + cosine decay |
| Warmup | 2,000 steps |
| Batch size | 512 (256 pairs × 2 views) |
| Epochs | 50 |
| Weight decay | 0.01 |
| Temperature τ | Learnable, initialized 0.07 |
| Loss | Symmetric InfoNCE |

#### 5.3.2 Stage 2 Loss

$$\mathcal{L}_{\text{stage2}} = \mathcal{L}_{\text{contrastive}} + \lambda_{\text{align}} \mathcal{L}_{\text{alignment}}$$

Where $\mathcal{L}_{\text{alignment}}$ is an auxiliary loss that enforces specific geometric property alignment:

$$\mathcal{L}_{\text{alignment}} = \left\| f_{\text{sym}}(\text{count}(\text{◯})) - f_{\text{vis}}(\text{num\_detected\_circles}) \right\|^2$$

### 5.4 Stage 3: Joint Fine-Tuning with Verifier

#### 5.4.1 Full Model Configuration

All components now train jointly (CP8 mostly frozen with LoRA only):

| Component | Status | LR |
|---|---|---|
| CP8 base | Frozen | 0 |
| CP8 LoRA adapters | Trainable | 1e-5 |
| ViT backbone | Trainable (partial) | 1e-5 |
| GNN backbone | Trainable | 5e-5 |
| Fusion module | Trainable | 3e-5 |
| Verifier (neural) | Trainable | 5e-5 |
| Projection layers | Trainable | 3e-5 |

#### 5.4.2 Stage 3 Loss

$$\mathcal{L}_{\text{stage3}} = \lambda_1 \mathcal{L}_{\text{contrastive}} + \lambda_2 \mathcal{L}_{\text{verifier}} + \lambda_3 \mathcal{L}_{\text{recon}} + \lambda_4 \mathcal{L}_{\text{coord}}$$

| Loss Component | Weight | Description |
|---|---|---|
| $\lambda_1$ | 1.0 | Contrastive alignment (maintained from Stage 2) |
| $\lambda_2$ | 2.0 | Verifier loss (weighted high for correctness) |
| $\lambda_3$ | 0.5 | Reconstruction loss (visual quality) |
| $\lambda_4$ | 1.0 | Coordinate regression loss (MSE on predicted coordinates) |

### 5.5 Stage 4: RLHF-Style Geometric Correctness Training

#### 5.5.1 Reward Model

```python
class GeometricRewardModel(nn.Module):
    """
    Trained to predict geometric correctness scores.
    Initialized from the Stage 3 verifier neural component.
    """
    def __init__(self, d_model=768):
        super().__init__()
        self.backbone = VerifierNeural(d_model)  # Pre-trained from Stage 3
        
        # Additional preference layers
        self.preference_head = nn.Sequential(
            nn.Linear(d_model + 1, d_model),  # +1 for base validity
            nn.GELU(),
            nn.Linear(d_model, 1)  # scalar reward
        )
        
    def forward(self, z_fused, coords, base_validity):
        features = self.backbone(z_fused, coords)
        combined = torch.cat([features, base_validity], dim=-1)
        reward = self.preference_head(combined)
        return reward  # [B, 1]
```

#### 5.5.2 RL Training with PPO

```python
# PPO training for geometric correctness
def ppo_training_step(model, reward_model, batch, ppo_config):
    """
    PPO update for geometric construction generation.
    """
    # 1. Generate construction sequences with current policy
    generated = model.generate(
        batch['prompts'],
        max_length=256,
        do_sample=True,
        temperature=0.8
    )
    
    # 2. Compute rewards from reward model
    with torch.no_grad():
        rewards = reward_model(
            model.encode_fusion(generated),
            generated['coordinates'],
            verifier_check(generated)
        )
    
    # 3. Compute KL-regularized PPO loss
    old_logprobs = model.get_logprobs(batch['prompts'], generated['tokens'])
    new_logprobs = model.get_logprobs(batch['prompts'], generated['tokens'])
    
    ratio = torch.exp(new_logprobs - old_logprobs)
    advantages = compute_gae(rewards, values)
    
    surr1 = ratio * advantages
    surr2 = torch.clamp(ratio, 1 - ppo_config.clip, 1 + ppo_config.clip) * advantages
    policy_loss = -torch.min(surr1, surr2).mean()
    
    # KL penalty to keep close to SFT model
    kl_penalty = ppo_config.kl_coef * (old_logprobs - new_logprobs).mean()
    
    loss = policy_loss + kl_penalty
    return loss
```

#### 5.5.3 Stage 4 Hyperparameters

| Parameter | Value |
|---|---|
| RL Algorithm | PPO |
| KL coefficient | 0.1 |
| Clip ratio | 0.2 |
| Reward model LR | 1e-5 |
| Policy LR | 3e-6 |
| Value function LR | 1e-5 |
| GAE lambda | 0.95 |
| Rollout batch size | 64 |
| PPO epochs per rollout | 4 |
| Max sequence length | 256 |

### 5.6 Curriculum Learning Strategy

```
┌─────────────────────────────────────────────────────────────────────┐
│                   CURRICULUM LEARNING                               │
│                                                                     │
│  Difficulty increases across stages:                                │
│                                                                     │
│  Stage 1A (easy):     Single primitive recognition                  │
│    - Individual circles, lines, triangles                           │
│    - 10K samples, high accuracy target (>95%)                       │
│                                                                     │
│  Stage 1B (medium):   Compound patterns                             │
│    - Vesica piscis, Seed of Life (7 circles)                        │
│    - 50K samples, accuracy target (>90%)                            │
│                                                                     │
│  Stage 1C (hard):     Complex constructions                         │
│    - Flower of Life (61 circles), Metatron's Cube                   │
│    - 200K samples, accuracy target (>85%)                           │
│                                                                     │
│  Stage 2+:            Full constructions with steps                 │
│    - Step-by-step building sequences                                │
│    - Multiple valid paths to same target                            │
│                                                                     │
│  Progressive sampling:                                              │
│    - Start: 80% easy, 15% medium, 5% hard                          │
│    - End:   10% easy, 30% medium, 60% hard                         │
└─────────────────────────────────────────────────────────────────────┘
```

---

## 6. Inference Pipeline

### 6.1 Text-to-Diagram Generation

```
┌─────────────────────────────────────────────────────────────────────┐
│              TEXT-TO-DIAGRAM INFERENCE                              │
│                                                                     │
│  Input: "Generate Metatron's Cube"                                  │
│         (or glyph sequence: 🔯 = Metatron's Cube glyph)             │
│                                                                     │
│       │                                                             │
│       ▼                                                             │
│  ┌──────────────────────────────────────────┐                      │
│  │  1. SYMBOLIC GENERATION (CP8)            │                      │
│  │                                          │                      │
│  │  Prompt → CP8 → autoregressive decode    │                      │
│  │  Output: glyph sequence                  │                      │
│  │  e.g., [◯, ◯, ⬡, ◯, ◯, ◯, ◯, ...]    │                      │
│  │                                          │                      │
│  │  Shape: [1, T] → [1, T, 768]           │                      │
│  └────────────┬─────────────────────────────┘                      │
│               │                                                      │
│               ▼                                                      │
│  ┌──────────────────────────────────────────┐                      │
│  │  2. SYMBOLIC VERIFICATION                │                      │
│  │                                          │                      │
│  │  - Check forbidden transitions           │                      │
│  │  - Validate construction grammar         │                      │
│  │  - If invalid: trigger resampling        │                      │
│  └────────────┬─────────────────────────────┘                      │
│               │                                                      │
│               ▼                                                      │
│  ┌──────────────────────────────────────────┐                      │
│  │  3. COORDINATE GENERATION                │                      │
│  │                                          │                      │
│  │  Symbolic → Coordinate decoder           │                      │
│  │  (small transformer: 768 → 512 → coords) │                      │
│  │                                          │                      │
│  │  Output: JSON coordinate set             │                      │
│  │  e.g., circles: [{cx, cy, r}, ...]      │                      │
│  │          lines: [{x1,y1,x2,y2}, ...]    │                      │
│  └────────────┬─────────────────────────────┘                      │
│               │                                                      │
│               ▼                                                      │
│  ┌──────────────────────────────────────────┐                      │
│  │  4. GEOMETRIC VERIFICATION               │                      │
│  │                                          │                      │
│  │  Neural: fast validity score [0,1]       │                      │
│  │  Symbolic: hard grammar check {0,1}      │                      │
│  │  Coordinate: Euclidean exact check       │                      │
│  │                                          │                      │
│  │  If invalid → correction loop            │                      │
│  └────────────┬─────────────────────────────┘                      │
│               │                                                      │
│               ▼                                                      │
│  ┌──────────────────────────────────────────┐                      │
│  │  5. RENDERING                            │                      │
│  │                                          │                      │
│  │  Coordinates → SVG/PNG renderer          │                      │
│  │  Output: diagram_image.png               │                      │
│  │          diagram.svg                     │                      │
│  │          coordinates.json                │                      │
│  └──────────────────────────────────────────┘                      │
└─────────────────────────────────────────────────────────────────────┘
```

### 6.2 Diagram-to-Text Generation

```
┌─────────────────────────────────────────────────────────────────────┐
│              DIAGRAM-TO-TEXT INFERENCE                              │
│                                                                     │
│  Input: Diagram image (PNG/SVG) + coordinates (optional)            │
│                                                                     │
│       │                                                             │
│       ▼                                                             │
│  ┌──────────────────────────────────────────┐                      │
│  │  1. VISUAL ENCODING                      │                      │
│  │                                          │                      │
│  │  Image → ViT → z_visual [1, 768]        │                      │
│  │  Coords → GNN → z_graph [1, 768]        │                      │
│  │                                          │                      │
│  │  Hybrid fusion: z_visual_final [1, 768]  │                      │
│  └────────────┬─────────────────────────────┘                      │
│               │                                                      │
│               ▼                                                      │
│  ┌──────────────────────────────────────────┐                      │
│  │  2. SYMBOLIC DECODING                    │                      │
│  │                                          │                      │
│  │  z_visual → projection → [1, 512]       │                      │
│  │       │                                  │                      │
│  │       ▼                                  │                      │
│  │  Cross-attention with CP8 memory        │                      │
│  │       │                                  │                      │
│  │       ▼                                  │                      │
│  │  CP8 decoder generates glyph sequence   │                      │
│  │                                          │                      │
│  │  Output: "◯ ⬡ ◯ ◯ ◯ ◯ ◯ ◯ ◯ ◯ ◯ ◯ ◯" │                      │
│  │          (= description of diagram)      │                      │
│  └────────────┬─────────────────────────────┘                      │
│               │                                                      │
│               ▼                                                      │
│  ┌──────────────────────────────────────────┐                      │
│  │  3. STRUCTURED DESCRIPTION               │                      │
│  │                                          │                      │
│  │  Glyph sequence → natural language       │                      │
│  │  "13 circles arranged in 4 layers:       │                      │
│  │   1 center + 6 inner + 6 outer.          │                      │
│  │   78 connecting lines. D6 symmetry."     │                      │
│  └──────────────────────────────────────────┘                      │
└─────────────────────────────────────────────────────────────────────┘
```

### 6.3 Interactive Mode: Step-by-Step Construction with Validation

```
┌─────────────────────────────────────────────────────────────────────┐
│           INTERACTIVE CONSTRUCTION MODE                             │
│                                                                     │
│  ┌──────────────┐     ┌──────────────┐     ┌──────────────┐       │
│  │   STEP 1     │────►│   STEP 2     │────►│   STEP 3     │       │
│  │  Place seed  │     │ Add 6 circles│     │ Add 6 outer  │ ...   │
│  │  circle      │     │ around seed  │     │ circles      │       │
│  └──────┬───────┘     └──────┬───────┘     └──────┬───────┘       │
│         │                    │                    │                 │
│         ▼                    ▼                    ▼                 │
│  ┌──────────────┐     ┌──────────────┐     ┌──────────────┐       │
│  │  VALIDATE    │     │  VALIDATE    │     │  VALIDATE    │       │
│  │              │     │              │     │              │       │
│  │  ✓ Valid     │     │  ✓ Valid     │     │  ✗ Invalid!  │       │
│  │  Proceed     │     │  Proceed     │     │  - Circle 7  │       │
│  │              │     │              │     │    overlaps  │       │
│  └──────────────┘     └──────────────┘     │  - Suggest:  │       │
│                                            │    reduce r  │       │
│                                            └──────────────┘       │
│                                                                     │
│  Validation at each step:                                           │
│    1. Check Euclidean validity                                      │
│    2. Check forbidden transitions                                   │
│    3. Verify construction grammar                                   │
│    4. Confirm with neural verifier                                  │
│                                                                     │
│  Suggestions on failure:                                            │
│    - "Circle radius too large for this position"                    │
│    - "Try placing at (x=100, y=50) instead"                         │
│    - "This creates forbidden config with previous circle"            │
└─────────────────────────────────────────────────────────────────────┘
```

### 6.4 Inference Speed Estimates

| Mode | GPU | Tokens/Steps | Latency |
|---|---|---|---|
| Text→Diagram (single) | A100 | 256 tokens | ~200ms |
| Text→Diagram (batch=32) | A100 | 256 tokens | ~3s total |
| Diagram→Text (single) | A100 | 128 tokens | ~150ms |
| Interactive step | A100 | 1 step + validation | ~50ms |
| Text→Diagram (single) | V100 | 256 tokens | ~400ms |

---

## 7. Tensor Shape Diagram

### 7.1 Complete Data Flow

```
┌─────────────────────────────────────────────────────────────────────────┐
│                     COMPLETE DATA FLOW                                  │
│                    (Batch size B=32, shown for 1 sample)                │
└─────────────────────────────────────────────────────────────────────────┘

INPUTS
══════
Symbolic:  glyph_tokens    [B=32, T=128]          (int64, vocab=1024)
Visual:    diagram_image   [B=32, 3, 224, 224]    (float32, [0,1])
           graph_nodes     [B=32, N_nodes, 16]    (float32, variable N)
           graph_edges     [B=32, N_edges, 16]    (float32, variable N)
           edge_index      [B=32, 2, N_edges]     (int64)

SYMBOLIC STREAM
═══════════════
glyph_tokens [32, 128]
      │
      ▼
┌───────────────────────────────┐
│ Token Embedding               │  [32, 128, 768]  +0.8M params
│ nn.Embedding(1024, 768)       │
└───────────────┬───────────────┘
                │
                ▼
┌───────────────────────────────┐
│ Positional Embedding          │  [32, 128, 768]  +0.4M params
│ nn.Embedding(512, 768)        │
└───────────────┬───────────────┘
                │
                ▼
┌───────────────────────────────┐
│ 12 × GPT-2 Block (FROZEN +   │  [32, 128, 768]  ~123M params
│ LoRA adapters, r=64)          │
│ • Each: MHA(12h,768d)         │
│   + MLP(768→3072→768)         │
│   + 2×LayerNorm               │
│ LoRA adds ~27M trainable      │
└───────────────┬───────────────┘
                │
                ▼
┌───────────────────────────────┐
│ Final LayerNorm               │  [32, 128, 768]
└───────────────┬───────────────┘
                │
                ├──► h_sym_full  [32, 128, 768]  (for generation)
                │
                ▼
┌───────────────────────────────┐
│ Mean Pooling (over T)         │  [32, 768]
└───────────────┬───────────────┘
                │
                ▼
┌───────────────────────────────┐
│ Projection to Unified Space   │  [32, 512]       +0.8M params
│ MLP: 768 → 768 → 512         │
└───────────────┬───────────────┘
                │
                ▼
           z_sym  [32, 512]     (ℓ2-normalized)

VISUAL STREAM (HYBRID)
══════════════════════
diagram_image [32, 3, 224, 224]
      │
      ▼
┌───────────────────────────────┐
│ ViT Patch Embedding           │  [32, 197, 768]  +0.6M params
│ Conv2d(3,768,16,stride=16)    │  (196 patches + CLS)
└───────────────┬───────────────┘
                │
                ▼
┌───────────────────────────────┐
│ + CLS Token + Position Embed  │  [32, 197, 768]
└───────────────┬───────────────┘
                │
                ▼
┌───────────────────────────────┐
│ 12 × ViT Encoder Block        │  [32, 197, 768]  ~85M params
│ (pre-norm, MHA+MLP)           │
└───────────────┬───────────────┘
                │
                ▼
         h_vit_cls  [32, 768]   (extract CLS token)

graph_nodes [32, N, 16]
      │
      ▼
┌───────────────────────────────┐
│ Node Embedding                │  [32, N, 128]    +2K params
│ Linear(16, 128)               │
└───────────────┬───────────────┘
                │
                ▼
┌───────────────────────────────┐
│ 6 × EdgeConv Message Passing  │  [32, N, 128]    ~1.4M params
│ Layers                        │
│ • Edge message MLP            │
│ • GRU node update             │
└───────────────┬───────────────┘
                │
                ▼
┌───────────────────────────────┐
│ Attention-based Global Pool   │  [32, 128]       +128 params
└───────────────┬───────────────┘
                │
                ▼
┌───────────────────────────────┐
│ Projection: 128 → 768         │  [32, 768]       +0.5M params
└───────────────┬───────────────┘
                │
                ▼
           h_gnn  [32, 768]

h_vit_cls [32, 768] ──┐
                      ▼
           ┌──────────────────┐
           │ Cross-Attention  │  h_vit_fused [32, 768]  +1.2M params
           │ (ViT ↔ GNN)      │  h_gnn_fused [32, 768]
           └────────┬─────────┘
                    │
                    ▼
           ┌──────────────────┐
           │ Gated Fusion     │  h_visual [32, 768]     +0.6M params
           └────────┬─────────┘
                    │
                    ▼
           ┌──────────────────┐
           │ Projection to    │  z_visual [32, 512]     +0.6M params
           │ Unified Space    │  (ℓ2-normalized)
           │ 768 → 512        │
           └──────────────────┘

FUSION MODULE
═════════════
z_sym [32, 512] ────┐
                    ▼
         ┌────────────────────┐
         │ Cross-Modal        │  z_sym' [32, 512]       +4.2M params
         │ Attention          │  z_vis' [32, 512]
         │ (sym↔vis, vis↔sym) │
         └────────┬───────────┘
                  │
                  ▼
         ┌────────────────────┐
         │ Gated Multi-Modal  │  z_fused [32, 768]      +3.1M params
         │ Fusion             │
         └────────┬───────────┘
                  │
                  ▼
         ┌────────────────────┐
         │ Fusion MLP         │  z_fused' [32, 768]     +2.4M params
         │ 768 → 1536 → 768   │
         └────────────────────┘

VERIFIER
════════
z_fused' [32, 768]
      │
      ├──►┌────────────────────┐
      │   │ Neural Verifier    │  validity [32, 1]       +2.5M params
      │   │ [768 → 384 → 33]   │  constraints [32, 32]
      │   └────────────────────┘
      │
      ├──►┌────────────────────┐
      │   │ Symbolic Validator │  v_sym {0,1}            (rule-based)
      │   │ (grammar +         │
      │   │  forbidden trans)  │
      │   └────────────────────┘
      │
      └──►┌────────────────────┐
          │ Coordinate         │  v_coord {0,1}          (exact math)
          │ Validator          │
          │ (Euclidean checks) │
          └────────────────────┘

OUTPUTS
═══════
• z_fused [32, 768]       → Unified representation for downstream tasks
• validity [32, 1]        → Neural validity score ∈ (0,1)
• v_final [32, 1]         → Consensus validity (neural + hard rules)
• glyphs_out [32, T, 1024] → Logits for symbolic generation
• coords_out [32, N, 16]  → Predicted coordinates for diagram generation

MEMORY ESTIMATES
════════════════
Training (batch=32):
  - Activations: ~4.2 GB (peak, with gradient checkpointing)
  - Parameters: ~1.4 GB
  - Optimizer states (AdamW): ~2.8 GB
  - Total GPU memory: ~8-10 GB (fits on single A100 40GB)

Inference (batch=1):
  - Activations: ~350 MB
  - Parameters: ~1.4 GB
  - Total GPU memory: ~2 GB (fits on consumer GPU)
```

### 7.2 Parameter Summary Table

| Component | Frozen Params | Trainable Params | Total |
|---|---|---|---|
| CP8 Base (GPT-2) | 124,000,000 | 0 | 124,000,000 |
| CP8 LoRA Adapters | 0 | 27,000,000 | 27,000,000 |
| ViT Backbone | 0 | 86,000,000 | 86,000,000 |
| GNN Backbone | 0 | 1,500,000 | 1,500,000 |
| Visual Cross-Attention | 0 | 1,200,000 | 1,200,000 |
| Visual Gated Fusion | 0 | 600,000 | 600,000 |
| Symbolic Projection | 0 | 786,000 | 786,000 |
| Visual Projection | 0 | 600,000 | 600,000 |
| Fusion Module (Cross-Attn + Gated + MLP) | 0 | 9,700,000 | 9,700,000 |
| Neural Verifier | 0 | 2,500,000 | 2,500,000 |
| **TOTAL** | **124,000,000** | **~130,000,000** | **~254,000,000** |

With reward model for Stage 4: **~265M total parameters**

### 7.3 Key Tensor Operations with Shapes

```python
# Complete forward pass with shape annotations
def forward(self, glyph_tokens, diagram_image, graph_nodes, graph_edges, edge_index):
    # glyph_tokens: [B, T] = [32, 128]
    # diagram_image: [B, 3, 224, 224] = [32, 3, 224, 224]
    # graph_nodes: [B, N, 16] = [32, ~50, 16]
    # graph_edges: [B, M, 16] = [32, ~200, 16]
    # edge_index: [B, 2, M] = [32, 2, ~200]
    
    # ===== SYMBOLIC STREAM =====
    h_sym = self.cp8_transformer(glyph_tokens)           # [32, 128, 768]
    h_sym_pooled = h_sym.mean(dim=1)                      # [32, 768]
    z_sym = self.sym_projection(h_sym_pooled)             # [32, 512]
    z_sym = F.normalize(z_sym, dim=1)                     # [32, 512] (unit sphere)
    
    # ===== VISUAL STREAM (ViT) =====
    h_vit = self.vit(diagram_image)                       # [32, 197, 768]
    h_vit_cls = h_vit[:, 0, :]                            # [32, 768]
    
    # ===== VISUAL STREAM (GNN) =====
    h_gnn = self.gnn(graph_nodes, graph_edges, edge_index) # [32, 768]
    
    # ===== VISUAL CROSS-ATTENTION =====
    h_vit_fused = self.vis_cross_attn_v2g(h_vit_cls, h_gnn)  # [32, 768]
    h_gnn_fused = self.vis_cross_attn_g2v(h_gnn, h_vit_cls)  # [32, 768]
    h_visual = self.visual_gated_fusion(h_vit_fused, h_gnn_fused)  # [32, 768]
    z_visual = self.vis_projection(h_visual)              # [32, 512]
    z_visual = F.normalize(z_visual, dim=1)               # [32, 512] (unit sphere)
    
    # ===== CROSS-MODAL FUSION =====
    z_sym_att, z_vis_att = self.cross_modal_attention(z_sym, z_visual)  # [32, 512] each
    z_fused = self.gated_multimodal_fusion(z_sym_att, z_vis_att)       # [32, 768]
    z_fused = z_fused + self.fusion_mlp(z_fused)         # [32, 768] (residual)
    
    # ===== VERIFIER =====
    validity_neural, constraints = self.neural_verifier(z_fused)  # [32, 1], [32, 32]
    # Hard rule checks (non-differentiable)
    # validity_symbolic = symbolic_validator(glyph_tokens)  # [32] {0,1}
    # validity_coord = coordinate_validator(coords)         # [32] {0,1}
    
    # ===== OUTPUT PROJECTIONS =====
    glyph_logits = self.glyph_head(z_fused)               # [32, 768, 1024]
    coord_pred = self.coord_head(z_fused)                 # [32, max_primitives, 16]
    
    return {
        'z_sym': z_sym,                          # [32, 512]
        'z_visual': z_visual,                    # [32, 512]
        'z_fused': z_fused,                      # [32, 768]
        'validity': validity_neural,             # [32, 1]
        'constraints': constraints,              # [32, 32]
        'glyph_logits': glyph_logits,            # [32, 768, 1024]
        'coord_pred': coord_pred,                # [32, N, 16]
    }
```

---

## 8. Implementation Roadmap

### 8.1 Phase 1: MVP (Minimum Viable Product)
**Timeline: 4-6 weeks**

```
┌─────────────────────────────────────────────────────────────────────┐
│ PHASE 1: CONTRASTIVE ALIGNMENT MVP                                  │
│                                                                     │
│ Goal: Demonstrate that CP8 symbolic representations can be aligned  │
│       with ViT visual representations of sacred geometry diagrams   │
│                                                                     │
│ Components:                                                         │
│   [x] CP8 model frozen with LoRA adapters                          │
│   [x] Small ViT (ViT-S/16, ~22M params instead of 86M)            │
│   [x] Simple projection layers (no cross-attention yet)            │
│   [x] CLIP-style contrastive loss                                  │
│   [x] Simple rule-based verifier (post-hoc only)                   │
│                                                                     │
│ Deliverables:                                                       │
│   - Text→Image retrieval working (R@1 > 50%)                       │
│   - Image→Text retrieval working (R@1 > 50%)                       │
│   - Demo: input glyph sequence, retrieve matching diagram          │
│                                                                     │
│ Compute: 1 × A100, ~3 days training                                │
│ Dataset: 50K paired samples (synthetic)                              │
└─────────────────────────────────────────────────────────────────────┘
```

| Week | Task | Deliverable |
|---|---|---|
| 1 | Data pipeline + ViT-S setup | Data loader, ViT training |
| 2 | CP8 LoRA integration | Symbolic encoder working |
| 3 | Contrastive training | Aligned embedding space |
| 4 | Evaluation + demo | Retrieval demo |
| 5-6 | Polish + simple verifier | MVP release |

### 8.2 Phase 2: Full Dual-Stream
**Timeline: 6-8 weeks**

```
┌─────────────────────────────────────────────────────────────────────┐
│ PHASE 2: FULL DUAL-STREAM WITH HYBRID VISUAL ENCODER               │
│                                                                     │
│ Goal: Complete visual understanding with both raster and            │
│       coordinate-based processing                                   │
│                                                                     │
│ New Components:                                                     │
│   [x] Full ViT (ViT-B/16, 86M params)                              │
│   [x] GNN for coordinate graphs (EdgeConv, 1.5M params)            │
│   [x] Cross-attention between ViT and GNN                          │
│   [x] Gated fusion within visual stream                            │
│   [x] Cross-modal attention (symbolic ↔ visual)                    │
│   [x] Gated multi-modal fusion                                     │
│                                                                     │
│ Deliverables:                                                       │
│   - Text→Image retrieval (R@1 > 75%)                               │
│   - Full coordinate generation from symbolic input                  │
│   - SVG rendering pipeline                                          │
│   - Construction step prediction                                    │
│                                                                     │
│ Compute: 1 × A100, ~2 weeks training                               │
│ Dataset: 200K paired samples + 500K coordinate graphs               │
└─────────────────────────────────────────────────────────────────────┘
```

### 8.3 Phase 3: Verifier + Interactive Mode
**Timeline: 6-8 weeks**

```
┌─────────────────────────────────────────────────────────────────────┐
│ PHASE 3: GEOMETRIC VERIFIER + INTERACTIVE CONSTRUCTION             │
│                                                                     │
│ Goal: Guaranteed geometric correctness with real-time validation    │
│       and interactive step-by-step construction                     │
│                                                                     │
│ New Components:                                                     │
│   [x] Differentiable neural verifier                               │
│   [x] Symbolic rule engine (forbidden transitions)                 │
│   [x] Coordinate validator (exact Euclidean checks)                 │
│   [x] Hybrid consensus gate                                        │
│   [x] Correction policy (auto-fix on invalid)                      │
│   [x] Interactive step-by-step mode                                │
│   [x] PPO-based RL fine-tuning                                    │
│                                                                     │
│ Deliverables:                                                       │
│   - 100% structural validity on generated constructions             │
│   - Interactive web demo                                           │
│   - Auto-correction of invalid constructions                       │
│   - Human evaluation: >90% geometric correctness                   │
│                                                                     │
│ Compute: 1 × A100, ~1 week training                                │
│ Dataset: 100K samples with verifier labels + 50K preference pairs   │
└─────────────────────────────────────────────────────────────────────┘
```

### 8.4 Estimated Compute Requirements

| Phase | GPU Hours | GPU Type | Cost (USD, cloud) |
|---|---|---|---|
| Phase 0: Data generation | 500 | A100 | $500 |
| Phase 1: MVP | 200 | A100 | $200 |
| Phase 2: Full dual-stream | 800 | A100 | $800 |
| Phase 3: Verifier + RL | 400 | A100 | $400 |
| **Total** | **~1,900** | | **~$1,900** |

### 8.5 Risk Assessment & Mitigations

| Risk | Probability | Impact | Mitigation |
|---|---|---|---|
| Contrastive alignment doesn't converge | Medium | High | Start with smaller models; use SimCLR-style augmentations; try different temperature schedules |
| GNN doesn't capture spatial relationships | Low | Medium | Use relative position encodings; increase message passing depth; add edge attributes |
| Verifier is too slow for real-time | Medium | Medium | Neural-only for inference, full verifier for training; cache common checks |
| CP8 LoRA forgets sacred geometry | Low | High | Use very small LoRA rank (r=16); add KL penalty to original CP8 outputs |
| Coordinate generation is imprecise | Medium | High | Add direct coordinate supervision; use iterative refinement; snap to grid |

### 8.6 Success Metrics

| Metric | Phase 1 Target | Phase 2 Target | Phase 3 Target |
|---|---|---|---|
| t2i R@1 | >50% | >75% | >85% |
| i2t R@1 | >50% | >75% | >85% |
| Geometric validity | N/A (rule-only) | 70% neural | >95% hybrid |
| Construction accuracy | N/A | 60% | >90% |
| Interactive step valid | N/A | N/A | >95% |
| Human preference win | N/A | vs. CP8 baseline | vs. Phase 2 |

---

## Appendix A: Vocabulary Details

### A.1 Sacred Geometry Glyph Vocabulary (1024 symbols)

| Range | Count | Category |
|---|---|---|
| 0-31 | 32 | Control tokens (PAD, BOS, EOS, MASK, etc.) |
| 32-127 | 96 | Basic geometric primitives (◯, △, □, ⬡, etc.) |
| 128-255 | 128 | Composite patterns (Seed of Life, Flower of Life, etc.) |
| 256-511 | 256 | Construction operations (place, connect, rotate, scale) |
| 512-767 | 256 | Property tokens (golden_ratio, D6_symmetry, tangent, etc.) |
| 768-895 | 128 | Dimensional markers (2D, 3D, layer_N) |
| 896-1023 | 128 | Special tokens (ritual markers, sacred ratios, etc.) |

### A.2 Example Glyph Sequence

```
[BOS] ◯ [place center (256,256) r=100] ⬡ [place 6x r=100 around center]
◇ [connect outer intersections] ✧ [highlight golden ratio points]
[EOS]

Decoded: "Seed of Life — 7 circles with 6-fold symmetry and
          golden ratio intersection highlighting"
```

---

## Appendix B: Loss Function Summary

| Loss | Stage | Weight | Formula |
|---|---|---|---|
| $\mathcal{L}_{\text{MAE}}$ | 1 | 1.0 | $\|x_{\text{masked}} - \hat{x}_{\text{masked}}\|^2$ |
| $\mathcal{L}_{\text{GNN recon}}$ | 1 | 0.5 | $\|n - \hat{n}\|^2 + \text{BCE}(e, \hat{e})$ |
| $\mathcal{L}_{\text{contrastive}}$ | 2,3 | 1.0 | InfoNCE (symmetric) |
| $\mathcal{L}_{\text{align}}$ | 2 | 0.3 | Property alignment MSE |
| $\mathcal{L}_{\text{verifier}}$ | 3 | 2.0 | BCE(validity) + $\lambda_c$ BCE(constraints) |
| $\mathcal{L}_{\text{coord}}$ | 3 | 1.0 | Coordinate regression MSE |
| $\mathcal{L}_{\text{PPO}}$ | 4 | N/A | $-\min(rA, \text{clip}(r)A) + \text{KL\_penalty}$ |

---

## Appendix C: File Structure

```
cp9/
├── models/
│   ├── __init__.py
│   ├── cp8_wrapper.py          # Frozen CP8 + LoRA
│   ├── vit.py                  # Vision Transformer
│   ├── gnn.py                  # Graph Neural Network
│   ├── fusion.py               # Cross-modal fusion module
│   ├── verifier.py             # Neural + hybrid verifier
│   ├── reward_model.py         # PPO reward model
│   └── coordinate_decoder.py   # Coordinate generation head
├── losses/
│   ├── __init__.py
│   ├── contrastive.py          # InfoNCE loss
│   ├── verifier.py             # Verifier losses
│   └── ppo.py                  # PPO surrogate loss
├── data/
│   ├── __init__.py
│   ├── synthetic_generator.py  # Procedural data generation
│   ├── glyph_tokenizer.py      # CP8 tokenizer wrapper
│   └── datasets.py             # PyTorch dataset classes
├── training/
│   ├── __init__.py
│   ├── stage1_pretrain.py      # Visual stream pre-training
│   ├── stage2_contrastive.py   # Contrastive alignment
│   ├── stage3_joint.py         # Joint fine-tuning
│   ├── stage4_rl.py            # PPO fine-tuning
│   └── curriculum.py           # Curriculum learning scheduler
├── inference/
│   ├── __init__.py
│   ├── text_to_diagram.py      # Text→Diagram pipeline
│   ├── diagram_to_text.py      # Diagram→Text pipeline
│   ├── interactive.py          # Interactive construction
│   └── renderers.py            # SVG/PNG renderers
├── utils/
│   ├── geometry_ops.py         # Differentiable geometry
│   ├── validators.py           # Hard rule validators
│   └── metrics.py              # Evaluation metrics
├── configs/
│   ├── cp9_base.yaml           # Base configuration
│   ├── cp9_large.yaml          # Large model config
│   └── training_schedule.yaml  # Stage hyperparameters
├── scripts/
│   ├── generate_data.py        # Dataset generation
│   ├── train_stage1.sh         # Stage 1 training
│   ├── train_stage2.sh         # Stage 2 training
│   ├── train_stage3.sh         # Stage 3 training
│   ├── train_stage4.sh         # Stage 4 training
│   └── evaluate.py             # Full evaluation
├── tests/
│   ├── test_geometry_ops.py
│   ├── test_verifier.py
│   ├── test_fusion.py
│   └── test_end_to_end.py
└── demo/
    ├── app.py                   # Interactive demo (Gradio/Streamlit)
    └── examples/                # Example inputs/outputs
```

---

*End of CP9 Architecture Specification*

**Document version:** 1.0  
**Total parameters:** ~254M (CP8 frozen) + ~130M trainable  
**Target hardware:** Single A100 40GB for training, consumer GPU for inference  
**Estimated development time:** 16-22 weeks (3 phases)  
**Primary language/framework:** Python, PyTorch 2.x
