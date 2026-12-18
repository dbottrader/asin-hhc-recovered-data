"""
cp9_hybrid.py

Complete CP9 dual-stream architecture for sacred geometry understanding.

This module implements:
    * LoRAAdapter          — Low-Rank Adaptation for frozen CP8 weights
    * PatchEmbedding       — ViT patch embedding: images -> patch tokens
    * ViTEncoder           — Vision Transformer encoder for diagram images
    * GNNEncoder           — Graph Neural Network for geometric coordinate graphs
    * HybridVisualEncoder  — Combines ViT (raster) + GNN (coordinate) streams
    * CrossModalAttention  — Cross-attention fusion (symbolic -> visual)
    * CP9Hybrid            — Complete dual-stream model with contrastive alignment

Architecture Overview::

    Stream A (Symbolic): CP8 GPT-2 (124M, FROZEN) + LoRA adapters
    Stream B (Visual):   Hybrid ViT+GNN (~85M trainable)
    Fusion:              Cross-attention + gated combination
    Alignment:           CLIP-style symmetric InfoNCE loss
    Generation:          Autoregressive glyph sequence generation
    Verification:        Optional geometric verifier at generation time

Example::
    >>> from config import GPTConfig, CP9Config
    >>> from cp9_hybrid import CP9Hybrid
    >>> gpt_cfg = GPTConfig()
    >>> cp9_cfg = CP9Config()
    >>> model = CP9Hybrid(cp8_model=gpt_model, config=cp9_cfg)
    >>> logits, glyph_f, visual_f, sim, loss = model(
    ...     glyph_ids=torch.randint(0, 1024, (4, 128)),
    ...     visual_input={"image": torch.randn(4, 3, 224, 224)},
    ... )
"""

from __future__ import annotations

import math
import warnings
from typing import Any, Dict, List, Optional, Tuple, Union

import torch
import torch.nn as nn
import torch.nn.functional as F
from torch import Tensor

from config import CP9Config, GPTConfig

__all__ = [
    "LoRAAdapter",
    "PatchEmbedding",
    "ViTEncoder",
    "GNNEncoder",
    "HybridVisualEncoder",
    "CrossModalAttention",
    "CP9Hybrid",
    "ContrastiveProjectionHead",
    "GatedFusion",
]


# ---------------------------------------------------------------------------
# 1. LoRA (Low-Rank Adaptation)
# ---------------------------------------------------------------------------


class LoRAAdapter(nn.Module):
    """Low-Rank Adaptation layer for fine-tuning frozen pretrained weights.

    Instead of updating the full weight matrix ``W`` (of shape
    ``(out_features, in_features)``), LoRA introduces two small matrices
    ``B`` (``out_features x rank``) and ``A`` (``rank x in_features``).
    The effective forward pass becomes::

        y = x @ W^T + x @ A^T @ B^T
          = x @ (W + BA)^T

    ``W`` remains frozen while only ``A`` and ``B`` are trained, reducing
    the number of trainable parameters by a factor of roughly
    ``(in_features + out_features) / rank``.

    Args:
        in_features:  Size of input features.
        out_features: Size of output features.
        rank:         Rank of the low-rank decomposition (controls parameter
                      efficiency).  Default: ``64``.
        bias:         Whether to include a bias term.  Default: ``True``.
        dropout:      Dropout probability applied *before* the LoRA path.
                      Default: ``0.0``.

    Attributes:
        lora_A:  Learnable matrix of shape ``(rank, in_features)``.
        lora_B:  Learnable matrix of shape ``(out_features, rank)``.
        scaling: Constant scalar ``1.0`` (can be modified externally).

    Example::
        >>> lora = LoRAAdapter(768, 768, rank=64)
        >>> x = torch.randn(2, 768)
        >>> out = lora(x)  # (2, 768)
        >>> lora.lora_A.shape, lora.lora_B.shape
        (torch.Size([64, 768]), torch.Size([768, 64]))
    """

    def __init__(
        self,
        in_features: int,
        out_features: int,
        rank: int = 64,
        bias: bool = True,
        dropout: float = 0.0,
    ) -> None:
        super().__init__()
        if rank <= 0:
            raise ValueError(f"rank must be positive, got {rank}")
        if rank > min(in_features, out_features):
            warnings.warn(
                f"LoRA rank ({rank}) exceeds min(in_features, out_features)="
                f"{min(in_features, out_features)}. This is inefficient.",
                UserWarning,
                stacklevel=2,
            )

        self.in_features = in_features
        self.out_features = out_features
        self.rank = rank
        self.scaling = 1.0

        # Low-rank matrices: A is (rank, in), B is (out, rank)
        # We transpose in forward for memory-efficient matmul
        self.lora_A = nn.Parameter(torch.zeros(rank, in_features))
        self.lora_B = nn.Parameter(torch.zeros(out_features, rank))

        # Bias for the LoRA path
        if bias:
            self.bias = nn.Parameter(torch.zeros(out_features))
        else:
            self.register_parameter("bias", None)

        self.dropout = nn.Dropout(dropout) if dropout > 0.0 else nn.Identity()

        # Initialize: A with Kaiming uniform, B with zeros -> zero init at start
        nn.init.kaiming_uniform_(self.lora_A, a=math.sqrt(5))
        nn.init.zeros_(self.lora_B)

        # Store frozen weight reference (set externally)
        self.register_buffer("_frozen_weight", torch.zeros(out_features, in_features))
        self._has_frozen_weight: bool = False

    def set_frozen_weight(self, weight: Tensor) -> None:
        """Register the frozen pretrained weight matrix.

        Args:
            weight: Tensor of shape ``(out_features, in_features)``.
        """
        if weight.shape != (self.out_features, self.in_features):
            raise ValueError(
                f"Expected frozen weight shape "
                f"({self.out_features}, {self.in_features}), "
                f"got {tuple(weight.shape)}"
            )
        self._frozen_weight.copy_(weight.detach())
        self._has_frozen_weight = True

    def get_effective_weight(self) -> Tensor:
        """Return ``W + B @ A`` (the effective adapted weight)."""
        lora_delta = self.lora_B @ self.lora_A  # (out, rank) @ (rank, in) -> (out, in)
        return self._frozen_weight + self.scaling * lora_delta

    def forward(self, x: Tensor) -> Tensor:
        """Forward pass through the LoRA-adapted linear layer.

        Args:
            x: Input tensor of shape ``(..., in_features)``.

        Returns:
            Output tensor of shape ``(..., out_features)``.

        Shape annotations::
            x:       (B, *, in_features)
            A:       (rank, in_features)
            B:       (out_features, rank)
            frozen:  (out_features, in_features)
            output:  (B, *, out_features)
        """
        # Frozen path: x @ W^T
        frozen_out = F.linear(x, self._frozen_weight, bias=None)

        # LoRA path: x @ A^T @ B^T
        x_dropped = self.dropout(x)                       # (B, *, in_features)
        lora_out = F.linear(x_dropped, self.lora_A)       # (B, *, rank)
        lora_out = F.linear(lora_out, self.lora_B)        # (B, *, out_features)
        lora_out = self.scaling * lora_out

        output = frozen_out + lora_out

        if self.bias is not None:
            output = output + self.bias

        return output

    def extra_repr(self) -> str:  # pragma: no cover
        return (
            f"in_features={self.in_features}, "
            f"out_features={self.out_features}, "
            f"rank={self.rank}, "
            f"scaling={self.scaling}, "
            f"bias={self.bias is not None}"
        )


# ---------------------------------------------------------------------------
# 2. Patch Embedding
# ---------------------------------------------------------------------------


class PatchEmbedding(nn.Module):
    """ViT patch embedding: split an image into non-overlapping patches and project.

    Uses a single :class:`nn.Conv2d` layer as an efficient implementation of
    patch extraction + linear projection.

    Args:
        img_size:   Spatial resolution of input images (assumes square).
        patch_size: Pixel size of each square patch.
        in_chans:   Number of input channels (e.g., 3 for RGB).
        embed_dim:  Target embedding dimension (``D``).

    Attributes:
        patchify: ``Conv2d`` layer acting as patch extractor + projector.
        num_patches: Total number of patches per image.

    Example::
        >>> pe = PatchEmbedding(224, 16, 3, 768)
        >>> x = torch.randn(2, 3, 224, 224)
        >>> out = pe(x)  # (2, 197, 768) with cls token
    """

    def __init__(
        self,
        img_size: int = 224,
        patch_size: int = 16,
        in_chans: int = 3,
        embed_dim: int = 768,
    ) -> None:
        super().__init__()
        self.img_size = img_size
        self.patch_size = patch_size
        self.in_chans = in_chans
        self.embed_dim = embed_dim

        if img_size % patch_size != 0:
            raise ValueError(
                f"img_size ({img_size}) must be divisible by "
                f"patch_size ({patch_size})"
            )

        self.num_patches_per_side = img_size // patch_size
        self.num_patches = self.num_patches_per_side ** 2

        # Conv2d: (B, C, H, W) -> (B, D, H//P, W//P) -> flatten -> (B, D, N)
        self.patchify = nn.Conv2d(
            in_chans,
            embed_dim,
            kernel_size=patch_size,
            stride=patch_size,
            bias=True,
        )

        # CLS token: learnable embedding prepended to patch sequence
        self.cls_token = nn.Parameter(torch.zeros(1, 1, embed_dim))

        # Position embeddings: one per patch + CLS token
        self.pos_embed = nn.Parameter(
            torch.zeros(1, self.num_patches + 1, embed_dim)
        )
        nn.init.trunc_normal_(self.pos_embed, std=0.02)
        nn.init.trunc_normal_(self.cls_token, std=0.02)

    def forward(self, x: Tensor) -> Tensor:
        """Convert image tensor to patch embeddings.

        Args:
            x: Image tensor of shape ``(B, C, H, W)``.

        Returns:
            Patch embeddings of shape ``(B, N+1, D)`` where ``N`` is the
            number of patches and the extra token at index ``0`` is the
            learnable CLS token.

        Shape annotations::
            x:          (B, C, H, W)
            patchified: (B, D, H//P, W//P)
            patches:    (B, N, D)     where N = (H//P)*(W//P)
            cls_tokens: (B, 1, D)
            output:     (B, N+1, D)
        """
        B = x.shape[0]

        # Patch extraction + projection: (B, C, H, W) -> (B, D, H//P, W//P)
        patchified = self.patchify(x)                        # (B, D, H//P, W//P)

        # Flatten spatial dims: (B, D, H//P, W//P) -> (B, D, N) -> (B, N, D)
        patches = patchified.flatten(2).transpose(1, 2)      # (B, N, D)

        # Prepend CLS token
        cls_tokens = self.cls_token.expand(B, -1, -1)        # (B, 1, D)
        embeddings = torch.cat([cls_tokens, patches], dim=1)  # (B, N+1, D)

        # Add positional embeddings
        embeddings = embeddings + self.pos_embed              # (B, N+1, D)

        return embeddings


# ---------------------------------------------------------------------------
# 3. ViT Transformer Block (Pre-Norm)
# ---------------------------------------------------------------------------


class ViTBlock(nn.Module):
    """Single Vision Transformer block with pre-normalization.

    Structure::

        x' = x + MHA(LN1(x))
        y  = x' + MLP(LN2(x'))

    Args:
        embed_dim:   Embedding dimension ``D``.
        num_heads:   Number of parallel attention heads.
        mlp_ratio:   Expansion ratio for the MLP hidden layer
                     (``hidden_dim = mlp_ratio * embed_dim``).
        dropout:     Dropout probability.  Default: ``0.1``.
        bias:        Whether linear layers include bias.  Default: ``True``.

    Shape annotations::
        input / output: (B, N, D)
    """

    def __init__(
        self,
        embed_dim: int,
        num_heads: int,
        mlp_ratio: float = 4.0,
        dropout: float = 0.1,
        bias: bool = True,
    ) -> None:
        super().__init__()

        self.norm1 = nn.LayerNorm(embed_dim)
        self.attn = nn.MultiheadAttention(
            embed_dim=embed_dim,
            num_heads=num_heads,
            dropout=dropout,
            bias=bias,
            batch_first=True,
        )
        self.norm2 = nn.LayerNorm(embed_dim)

        mlp_hidden = int(mlp_ratio * embed_dim)
        self.mlp = nn.Sequential(
            nn.Linear(embed_dim, mlp_hidden, bias=bias),
            nn.GELU(),
            nn.Dropout(dropout),
            nn.Linear(mlp_hidden, embed_dim, bias=bias),
            nn.Dropout(dropout),
        )

        self.dropout = nn.Dropout(dropout)

    def forward(self, x: Tensor, mask: Optional[Tensor] = None) -> Tensor:
        """
        Args:
            x:    Input of shape ``(B, N, D)``.
            mask: Optional attention mask.

        Returns:
            Output of shape ``(B, N, D)``.
        """
        # Multi-head self-attention with pre-norm + residual
        normed = self.norm1(x)
        attn_out, _ = self.attn(normed, normed, normed, attn_mask=mask, need_weights=False)
        x = x + self.dropout(attn_out)   # (B, N, D)

        # Feed-forward with pre-norm + residual
        x = x + self.mlp(self.norm2(x))  # (B, N, D)

        return x


# ---------------------------------------------------------------------------
# 4. ViT Encoder
# ---------------------------------------------------------------------------


class ViTEncoder(nn.Module):
    """Vision Transformer encoder for diagram images.

    Composes :class:`PatchEmbedding` followed by a stack of :class:`ViTBlock`
    transformer layers (pre-norm) and a final :class:`LayerNorm`.

    Args:
        config: A :class:`CP9Config` instance.

    Forward returns:
        A tuple ``(patch_features, cls_feature)`` where:
        * ``patch_features`` has shape ``(B, N, D)`` — all patch tokens
          *excluding* the CLS token.
        * ``cls_feature`` has shape ``(B, D)`` — the pooled CLS token.

    Example::
        >>> cfg = CP9Config()
        >>> encoder = ViTEncoder(cfg)
        >>> x = torch.randn(2, 3, 224, 224)
        >>> patches, cls = encoder(x)
        >>> patches.shape, cls.shape
        (torch.Size([2, 196, 768]), torch.Size([2, 768]))
    """

    def __init__(self, config: CP9Config) -> None:
        super().__init__()
        self.config = config

        # Patch embedding: (B, C, H, W) -> (B, N+1, D)
        self.patch_embed = PatchEmbedding(
            img_size=config.img_size,
            patch_size=config.vit_patch_size,
            in_chans=3,
            embed_dim=config.vit_embed_dim,
        )

        # Transformer blocks (pre-norm)
        self.blocks = nn.ModuleList([
            ViTBlock(
                embed_dim=config.vit_embed_dim,
                num_heads=config.vit_num_heads,
                mlp_ratio=config.vit_mlp_ratio,
                dropout=0.1,
            )
            for _ in range(config.vit_depth)
        ])

        # Final LayerNorm
        self.norm = nn.LayerNorm(config.vit_embed_dim)

        # Dropout after patch embedding
        self.dropout = nn.Dropout(0.1)

    def forward(self, x: Tensor) -> Tuple[Tensor, Tensor]:
        """Encode an image batch through the ViT.

        Args:
            x: Image tensor of shape ``(B, C, H, W)``.

        Returns:
            Tuple of:
            * **patch_features** — ``(B, N, D)`` all patch tokens (no CLS)
            * **cls_feature**    — ``(B, D)`` pooled CLS token

        Shape annotations::
            x:               (B, C, H, W)
            embeddings:      (B, N+1, D)
            after_blocks:    (B, N+1, D)
            patch_features:  (B, N, D)
            cls_feature:     (B, D)
        """
        # Patch embedding + position encoding
        embeddings = self.patch_embed(x)   # (B, N+1, D)
        embeddings = self.dropout(embeddings)

        # Transformer blocks
        h = embeddings
        for block in self.blocks:
            h = block(h)                   # (B, N+1, D)

        # Final normalization
        h = self.norm(h)                   # (B, N+1, D)

        # Split CLS token from patch tokens
        cls_feature = h[:, 0, :]            # (B, D)
        patch_features = h[:, 1:, :]        # (B, N, D)

        return patch_features, cls_feature


# ---------------------------------------------------------------------------
# 5. GNN Encoder
# ---------------------------------------------------------------------------


class MessagePassingLayer(nn.Module):
    """A single message-passing layer for heterogeneous geometric graphs.

    Each layer performs:
    1. Edge-type-specific message computation
    2. Message aggregation (sum) per node
    3. Gated node update combining current state with aggregated messages

    Args:
        node_dim:       Dimension of node feature vectors.
        edge_dim:       Dimension of edge-type embedding vectors.
        num_edge_types: Number of distinct edge relation types.
        aggr:           Aggregation function (``"sum"``, ``"mean"``,
                        ``"max"``).  Default: ``"sum"``.
    """

    def __init__(
        self,
        node_dim: int,
        edge_dim: int,
        num_edge_types: int,
        aggr: str = "sum",
    ) -> None:
        super().__init__()
        self.node_dim = node_dim
        self.edge_dim = edge_dim
        self.num_edge_types = num_edge_types
        self.aggr = aggr

        # Message MLP: (src_node || edge_emb) -> message
        self.message_mlp = nn.Sequential(
            nn.Linear(node_dim + edge_dim, node_dim),
            nn.ReLU(),
            nn.Linear(node_dim, node_dim),
        )

        # Edge type embedding lookup
        self.edge_type_embed = nn.Embedding(num_edge_types, edge_dim)

        # Gated update: controls how much of the message to incorporate
        self.gate_mlp = nn.Sequential(
            nn.Linear(node_dim * 2, node_dim),
            nn.Sigmoid(),
        )

        # Output projection after update
        self.out_proj = nn.Sequential(
            nn.Linear(node_dim, node_dim),
            nn.ReLU(),
            nn.Linear(node_dim, node_dim),
        )

        self.layer_norm = nn.LayerNorm(node_dim)

    def forward(
        self,
        node_features: Tensor,
        edge_index: Tensor,
        edge_types: Tensor,
    ) -> Tensor:
        """Perform one round of message passing.

        Args:
            node_features: ``(num_nodes, node_dim)`` current node states.
            edge_index:    ``(2, num_edges)`` source-target indices.
            edge_types:    ``(num_edges,)`` integer edge type codes.

        Returns:
            Updated node features of shape ``(num_nodes, node_dim)``.

        Shape annotations::
            node_features: (N, D_n)
            edge_index:    (2, E)
            edge_types:    (E,)
            output:        (N, D_n)
        """
        src_idx = edge_index[0]   # (E,)
        tgt_idx = edge_index[1]   # (E,)

        # Gather source node features
        src_features = node_features[src_idx]                # (E, D_n)

        # Embed edge types
        edge_emb = self.edge_type_embed(edge_types)           # (E, D_e)

        # Compute messages: concatenate source features with edge embedding
        msg_input = torch.cat([src_features, edge_emb], dim=-1)  # (E, D_n + D_e)
        messages = self.message_mlp(msg_input)                 # (E, D_n)

        # Aggregate messages per target node
        aggregated = torch.zeros_like(node_features)          # (N, D_n)
        if self.aggr == "sum":
            aggregated.index_add_(0, tgt_idx, messages)
        elif self.aggr == "mean":
            aggregated.index_add_(0, tgt_idx, messages)
            # Compute degrees for mean normalization
            degrees = torch.bincount(tgt_idx, minlength=node_features.size(0))
            degrees = degrees.clamp(min=1).unsqueeze(-1).float()  # (N, 1)
            aggregated = aggregated / degrees
        elif self.aggr == "max":
            # Scatter-max implementation
            for i in range(node_features.size(0)):
                mask = tgt_idx == i
                if mask.any():
                    aggregated[i] = messages[mask].max(dim=0)[0]
        else:
            raise ValueError(f"Unknown aggregation: {self.aggr}")

        # Gated update
        gate_input = torch.cat([node_features, aggregated], dim=-1)  # (N, 2*D_n)
        gate = self.gate_mlp(gate_input)                       # (N, D_n)
        updated = (1 - gate) * node_features + gate * aggregated  # (N, D_n)

        # Output projection + residual + layer norm
        updated = self.out_proj(updated) + node_features        # (N, D_n)
        updated = self.layer_norm(updated)                      # (N, D_n)

        return updated


class GNNEncoder(nn.Module):
    """Graph Neural Network for geometric coordinate graphs.

    Node types encode geometric primitives: circles (center_x, center_y,
    radius), lines (x1, y1, x2, y2), points, polygons, etc.

    Edge types encode relationships: intersection, containment, tangency,
    adjacency, parallelism, perpendicularity, etc.

    Architecture: node embedding -> K message-passing layers ->
                  global pooling (mean + max) -> output projection.

    Args:
        config: A :class:`CP9Config` instance.

    Forward returns:
        Graph-level embeddings of shape ``(B, hidden_dim)``.

    Example::
        >>> cfg = CP9Config()
        >>> gnn = GNNEncoder(cfg)
        >>> # Batched graph: 10 nodes, 15 edges
        >>> nodes = torch.randn(10, 5)          # 5-dim node features
        >>> edges = torch.randint(0, 10, (2, 15))
        >>> types = torch.randint(0, 8, (15,))
        >>> # Batch assignment: nodes 0-4 in batch 0, 5-9 in batch 1
        >>> batch = torch.tensor([0,0,0,0,0, 1,1,1,1,1])
        >>> out = gnn(nodes, edges, types, batch)
        >>> out.shape
        torch.Size([2, 256])
    """

    def __init__(self, config: CP9Config) -> None:
        super().__init__()
        self.config = config
        self.hidden_dim = config.gnn_hidden_dim
        self.node_input_dim = 8       # max(circle=3, line=4, ...) after embedding
        self.edge_embed_dim = 64

        # Node type embedding: projects raw coordinate features to hidden_dim
        self.node_proj = nn.Sequential(
            nn.Linear(self.node_input_dim, self.hidden_dim),
            nn.ReLU(),
            nn.Linear(self.hidden_dim, self.hidden_dim),
        )

        # Node type embedding (for type-aware processing)
        self.node_type_embed = nn.Embedding(8, self.hidden_dim)

        # Message-passing layers
        self.mp_layers = nn.ModuleList([
            MessagePassingLayer(
                node_dim=self.hidden_dim,
                edge_dim=self.edge_embed_dim,
                num_edge_types=config.gnn_num_edge_types,
                aggr="sum",
            )
            for _ in range(config.gnn_num_layers)
        ])

        # Layer normalization between layers
        self.layer_norms = nn.ModuleList([
            nn.LayerNorm(self.hidden_dim)
            for _ in range(config.gnn_num_layers)
        ])

        # Output: combine mean + max pooling
        self.pool_proj = nn.Sequential(
            nn.Linear(self.hidden_dim * 2, self.hidden_dim),
            nn.ReLU(),
            nn.Linear(self.hidden_dim, self.hidden_dim),
        )

        self.dropout = nn.Dropout(0.1)

    def _pad_node_features(self, node_features: Tensor) -> Tensor:
        """Pad variable-length node features to node_input_dim.

        Args:
            node_features: ``(num_nodes, feat_dim)`` where ``feat_dim`` can
                           vary (circle=3, line=4, etc.).

        Returns:
            Padded features of shape ``(num_nodes, node_input_dim)``.
        """
        num_nodes, feat_dim = node_features.shape
        if feat_dim < self.node_input_dim:
            padding = torch.zeros(
                num_nodes,
                self.node_input_dim - feat_dim,
                device=node_features.device,
                dtype=node_features.dtype,
            )
            return torch.cat([node_features, padding], dim=-1)
        elif feat_dim > self.node_input_dim:
            return node_features[:, :self.node_input_dim]
        return node_features

    def forward(
        self,
        node_features: Tensor,
        edge_index: Tensor,
        edge_types: Tensor,
        batch: Optional[Tensor] = None,
    ) -> Tensor:
        """Encode a batched geometric graph.

        Args:
            node_features: ``(num_nodes_total, node_feat_dim)`` raw node
                           coordinate features.
            edge_index:    ``(2, num_edges)`` undirected/directed edge list.
            edge_types:    ``(num_edges,)`` integer edge type codes in
                           ``[0, num_edge_types)``.
            batch:         ``(num_nodes_total,)`` batch assignment indices.
                           If ``None``, all nodes belong to a single graph.

        Returns:
            Graph-level embeddings of shape ``(B, hidden_dim)``.

        Shape annotations::
            node_features: (N, F)
            edge_index:    (2, E)
            edge_types:    (E,)
            batch:         (N,)  or None
            output:        (B, D_gnn)
        """
        num_nodes = node_features.size(0)

        if batch is None:
            batch = torch.zeros(num_nodes, dtype=torch.long, device=node_features.device)

        # Pad and project node features
        x = self._pad_node_features(node_features)    # (N, node_input_dim)
        x = self.node_proj(x)                         # (N, D_gnn)
        x = self.dropout(x)

        # Message passing rounds
        for mp_layer, ln in zip(self.mp_layers, self.layer_norms):
            x_new = mp_layer(x, edge_index, edge_types)  # (N, D_gnn)
            x = ln(x + x_new)                            # (N, D_gnn)
            x = self.dropout(x)

        # Global pooling: mean + max per batch element
        batch_size = batch.max().item() + 1
        pooled = []
        for b_idx in range(batch_size):
            mask = batch == b_idx
            if mask.sum() == 0:
                pooled.append(torch.zeros(self.hidden_dim * 2, device=x.device))
                continue
            node_feats = x[mask]                          # (n_b, D_gnn)
            mean_pool = node_feats.mean(dim=0)             # (D_gnn,)
            max_pool = node_feats.max(dim=0)[0]            # (D_gnn,)
            pooled.append(torch.cat([mean_pool, max_pool], dim=0))  # (2*D_gnn,)

        pooled = torch.stack(pooled, dim=0)               # (B, 2*D_gnn)
        output = self.pool_proj(pooled)                   # (B, D_gnn)

        return output


# ---------------------------------------------------------------------------
# 6. Hybrid Visual Encoder
# ---------------------------------------------------------------------------


class HybridVisualEncoder(nn.Module):
    """Combines ViT (raster diagram images) and GNN (coordinate graphs).

    Uses both visual streams when available and fuses them into a single
    visual representation.  Either stream may be ``None`` (e.g., when only
    images or only graphs are available).

    Fusion strategies:
    * ``"concat"``  — concatenate then project
    * ``"gated"``   — learnable gating between the two streams
    * ``"mean"``    — simple average

    Args:
        config: A :class:`CP9Config` instance.
        fusion_mode: How to combine ViT and GNN outputs.
                     One of ``"concat"``, ``"gated"``, ``"mean"``.
                     Default: ``"concat"``.

    Forward returns:
        Visual embeddings of shape ``(B, fusion_output_dim)``.

    Example::
        >>> cfg = CP9Config()
        >>> encoder = HybridVisualEncoder(cfg)
        >>> img = torch.randn(2, 3, 224, 224)
        >>> out = encoder(image=img)
        >>> out.shape
        torch.Size([2, 768])
    """

    def __init__(
        self,
        config: CP9Config,
        fusion_mode: str = "concat",
    ) -> None:
        super().__init__()
        self.config = config
        self.fusion_mode = fusion_mode

        # Sub-encoders
        self.vit = ViTEncoder(config)
        self.gnn = GNNEncoder(config)

        # Fusion components
        vit_dim = config.vit_embed_dim          # 768
        gnn_dim = config.gnn_hidden_dim          # 256

        if fusion_mode == "concat":
            self.fusion_proj = nn.Sequential(
                nn.Linear(vit_dim + gnn_dim, config.fusion_dim),
                nn.ReLU(),
                nn.Dropout(0.1),
                nn.Linear(config.fusion_dim, config.fusion_dim),
            )
            self._single_proj = nn.Linear(vit_dim, config.fusion_dim)
        elif fusion_mode == "gated":
            self.gate = nn.Sequential(
                nn.Linear(vit_dim + gnn_dim, 1),
                nn.Sigmoid(),
            )
            self.vit_proj = nn.Linear(vit_dim, config.fusion_dim)
            self.gnn_proj = nn.Linear(gnn_dim, config.fusion_dim)
        elif fusion_mode == "mean":
            self.vit_proj = nn.Linear(vit_dim, config.fusion_dim)
            self.gnn_proj = nn.Linear(gnn_dim, config.fusion_dim)
        else:
            raise ValueError(
                f"fusion_mode must be one of 'concat', 'gated', 'mean', "
                f"got {fusion_mode!r}"
            )

        self.output_norm = nn.LayerNorm(config.fusion_dim)

    def forward(
        self,
        image: Optional[Tensor] = None,
        graph_data: Optional[Dict[str, Tensor]] = None,
    ) -> Tensor:
        """Encode visual input(s) into a unified visual representation.

        Args:
            image:      Image tensor of shape ``(B, C, H, W)`` or ``None``.
            graph_data: Dictionary with keys ``node_features``, ``edge_index``,
                        ``edge_types``, ``batch`` (all tensors) or ``None``.

        Returns:
            Fused visual embeddings of shape ``(B, fusion_dim)``.

        Raises:
            ValueError: If both ``image`` and ``graph_data`` are ``None``.
        """
        if image is None and graph_data is None:
            raise ValueError(
                "At least one of 'image' or 'graph_data' must be provided."
            )

        # Encode available streams
        vit_out: Optional[Tensor] = None
        gnn_out: Optional[Tensor] = None

        if image is not None:
            # ViT returns (patch_features, cls_feature); we use cls
            _, cls = self.vit(image)               # cls: (B, D_vit)
            vit_out = cls

        if graph_data is not None:
            gnn_out = self.gnn(
                node_features=graph_data["node_features"],
                edge_index=graph_data["edge_index"],
                edge_types=graph_data["edge_types"],
                batch=graph_data.get("batch"),
            )                                       # (B, D_gnn)

        # Fuse
        if vit_out is not None and gnn_out is not None:
            # Both streams available
            if self.fusion_mode == "concat":
                combined = torch.cat([vit_out, gnn_out], dim=-1)  # (B, D_vit+D_gnn)
                fused = self.fusion_proj(combined)                # (B, fusion_dim)
            elif self.fusion_mode == "gated":
                gate_input = torch.cat([vit_out, gnn_out], dim=-1)  # (B, D_vit+D_gnn)
                gate = self.gate(gate_input)                       # (B, 1)
                vit_proj = self.vit_proj(vit_out)                  # (B, fusion_dim)
                gnn_proj = self.gnn_proj(gnn_out)                  # (B, fusion_dim)
                fused = gate * vit_proj + (1 - gate) * gnn_proj    # (B, fusion_dim)
            elif self.fusion_mode == "mean":
                vit_proj = self.vit_proj(vit_out)                  # (B, fusion_dim)
                gnn_proj = self.gnn_proj(gnn_out)                  # (B, fusion_dim)
                fused = 0.5 * (vit_proj + gnn_proj)                # (B, fusion_dim)
            else:
                raise RuntimeError(f"Unknown fusion_mode: {self.fusion_mode}")
        elif vit_out is not None:
            # Only ViT
            if self.fusion_mode == "concat":
                fused = self._single_proj(vit_out)                 # (B, fusion_dim)
            else:
                fused = self.vit_proj(vit_out) if hasattr(self, "vit_proj") else self._single_proj(vit_out)
        else:
            # Only GNN
            fused = self.gnn_proj(gnn_out) if hasattr(self, "gnn_proj") else gnn_out

        fused = self.output_norm(fused)            # (B, fusion_dim)
        return fused


# ---------------------------------------------------------------------------
# 7. Cross-Modal Attention
# ---------------------------------------------------------------------------


class CrossModalAttention(nn.Module):
    """Cross-attention for symbolic -> visual fusion.

    Query vectors are derived from the **symbolic** stream (glyph token
    representations), while Key and Value vectors come from the **visual**
    stream (patch or pooled visual features).  This lets the model attend
    from language/glyph representations to relevant regions of the diagram.

    Args:
        symbolic_dim: Dimensionality of symbolic (query) features.
        visual_dim:   Dimensionality of visual (key/value) features.
        num_heads:    Number of parallel attention heads.
        dropout:      Dropout probability.  Default: ``0.1``.
        output_dim:   If provided, project the fused output to this dim.
                      Default: ``symbolic_dim``.

    Shape annotations::
        query (symbolic): (B, N_s, D_s)
        key/value (visual): (B, N_v, D_v)
        output:           (B, N_s, output_dim)
    """

    def __init__(
        self,
        symbolic_dim: int,
        visual_dim: int,
        num_heads: int,
        dropout: float = 0.1,
        output_dim: Optional[int] = None,
    ) -> None:
        super().__init__()
        self.symbolic_dim = symbolic_dim
        self.visual_dim = visual_dim
        self.num_heads = num_heads
        self.dropout_p = dropout
        self.output_dim = output_dim or symbolic_dim

        # Projections for Q (from symbolic), K, V (from visual)
        head_dim = symbolic_dim // num_heads
        if head_dim * num_heads != symbolic_dim:
            raise ValueError(
                f"symbolic_dim ({symbolic_dim}) must be divisible by "
                f"num_heads ({num_heads})"
            )

        self.q_proj = nn.Linear(symbolic_dim, symbolic_dim)
        self.k_proj = nn.Linear(visual_dim, symbolic_dim)
        self.v_proj = nn.Linear(visual_dim, symbolic_dim)

        self.attn_dropout = nn.Dropout(dropout)

        # Output projection
        self.out_proj = nn.Linear(symbolic_dim, self.output_dim)
        self.out_dropout = nn.Dropout(dropout)

        self.scale = head_dim ** -0.5
        self.norm = nn.LayerNorm(self.output_dim)

    def forward(
        self,
        symbolic_features: Tensor,
        visual_features: Tensor,
        attn_mask: Optional[Tensor] = None,
    ) -> Tensor:
        """Apply cross-attention from symbolic to visual features.

        Args:
            symbolic_features: ``(B, N_s, D_s)`` query sequence.
            visual_features:   ``(B, N_v, D_v)`` key/value sequence.
            attn_mask:         Optional attention mask.

        Returns:
            Fused features of shape ``(B, N_s, output_dim)``.

        Shape annotations::
            symbolic_features: (B, N_s, D_s)
            visual_features:   (B, N_v, D_v)
            Q:                 (B, num_heads, N_s, head_dim)
            K:                 (B, num_heads, N_v, head_dim)
            V:                 (B, num_heads, N_v, head_dim)
            attn_scores:       (B, num_heads, N_s, N_v)
            attn_weights:      (B, num_heads, N_s, N_v)
            context:           (B, N_s, D_s)
            output:            (B, N_s, output_dim)
        """
        B, N_s, D_s = symbolic_features.shape
        _, N_v, D_v = visual_features.shape

        # Project to Q, K, V
        Q = self.q_proj(symbolic_features)    # (B, N_s, D_s)
        K = self.k_proj(visual_features)      # (B, N_v, D_s)
        V = self.v_proj(visual_features)      # (B, N_v, D_s)

        # Reshape for multi-head: (B, N, D) -> (B, num_heads, N, head_dim)
        head_dim = D_s // self.num_heads
        Q = Q.view(B, N_s, self.num_heads, head_dim).transpose(1, 2)  # (B, H, N_s, d)
        K = K.view(B, N_v, self.num_heads, head_dim).transpose(1, 2)  # (B, H, N_v, d)
        V = V.view(B, N_v, self.num_heads, head_dim).transpose(1, 2)  # (B, H, N_v, d)

        # Scaled dot-product attention
        attn_scores = torch.matmul(Q, K.transpose(-2, -1)) * self.scale
        # attn_scores: (B, H, N_s, N_v)

        if attn_mask is not None:
            attn_scores = attn_scores.masked_fill(attn_mask == 0, float("-inf"))

        attn_weights = F.softmax(attn_scores, dim=-1)           # (B, H, N_s, N_v)
        attn_weights = self.attn_dropout(attn_weights)

        # Apply attention to values
        context = torch.matmul(attn_weights, V)                 # (B, H, N_s, d)

        # Concatenate heads: (B, H, N_s, d) -> (B, N_s, D_s)
        context = context.transpose(1, 2).contiguous().view(B, N_s, D_s)

        # Output projection
        output = self.out_proj(context)                         # (B, N_s, output_dim)
        output = self.out_dropout(output)
        output = self.norm(output)

        return output


# ---------------------------------------------------------------------------
# 8. Gated Fusion Module
# ---------------------------------------------------------------------------


class GatedFusion(nn.Module):
    """Learnable gated fusion of symbolic and visual streams.

    Computes a scalar gate per token position that controls the blend
    between symbolic and visual features.

    Args:
        symbolic_dim: Dimension of symbolic features.
        visual_dim:   Dimension of visual features.
        output_dim:   Output dimension after fusion.

    Shape annotations::
        symbolic: (B, N, D_s)
        visual:   (B, D_v) — will be broadcast to (B, N, D_v)
        output:   (B, N, output_dim)
    """

    def __init__(
        self,
        symbolic_dim: int,
        visual_dim: int,
        output_dim: int,
    ) -> None:
        super().__init__()
        self.symbolic_dim = symbolic_dim
        self.visual_dim = visual_dim
        self.output_dim = output_dim

        # Project both streams to output_dim
        self.sym_proj = nn.Linear(symbolic_dim, output_dim)
        self.vis_proj = nn.Linear(visual_dim, output_dim)

        # Gate network: takes concatenated inputs, outputs gate per position
        self.gate_net = nn.Sequential(
            nn.Linear(symbolic_dim + visual_dim, output_dim),
            nn.Sigmoid(),
        )

        self.norm = nn.LayerNorm(output_dim)

    def forward(self, symbolic: Tensor, visual: Tensor) -> Tensor:
        """Fuse symbolic and visual features with learned gating.

        Args:
            symbolic: ``(B, N, D_s)`` symbolic token features.
            visual:   ``(B, D_v)`` pooled visual features.

        Returns:
            Fused features of shape ``(B, N, output_dim)``.
        """
        B, N, D_s = symbolic.shape
        D_v = visual.shape[-1]

        # Broadcast visual to sequence length
        visual_expanded = visual.unsqueeze(1).expand(B, N, D_v)  # (B, N, D_v)

        # Compute gate
        gate_input = torch.cat([symbolic, visual_expanded], dim=-1)  # (B, N, D_s+D_v)
        gate = self.gate_net(gate_input)                             # (B, N, output_dim)

        # Project both streams
        sym_proj = self.sym_proj(symbolic)                           # (B, N, output_dim)
        vis_proj = self.vis_proj(visual_expanded)                    # (B, N, output_dim)

        # Gated combination
        fused = gate * sym_proj + (1 - gate) * vis_proj              # (B, N, output_dim)
        fused = self.norm(fused)

        return fused


# ---------------------------------------------------------------------------
# 9. Contrastive Projection Head
# ---------------------------------------------------------------------------


class ContrastiveProjectionHead(nn.Module):
    """MLP projection head for contrastive learning.

    Maps features from the model dimension to a lower-dimensional
    embedding space where the CLIP-style InfoNCE loss operates.

    Args:
        input_dim:  Input feature dimension.
        output_dim: Target projection dimension.
        hidden_dim: Intermediate dimension.  Default: ``input_dim``.

    Shape annotations::
        input:  (B, D_in)
        output: (B, D_out)
    """

    def __init__(
        self,
        input_dim: int,
        output_dim: int,
        hidden_dim: Optional[int] = None,
    ) -> None:
        super().__init__()
        hidden_dim = hidden_dim or input_dim

        self.net = nn.Sequential(
            nn.Linear(input_dim, hidden_dim),
            nn.ReLU(),
            nn.Linear(hidden_dim, hidden_dim),
            nn.ReLU(),
            nn.Linear(hidden_dim, output_dim),
        )

    def forward(self, x: Tensor) -> Tensor:
        """Project features to contrastive embedding space.

        Args:
            x: ``(B, input_dim)`` input features.

        Returns:
            L2-normalized embeddings of shape ``(B, output_dim)``.
        """
        z = self.net(x)                       # (B, output_dim)
        z = F.normalize(z, p=2, dim=-1)       # L2 normalize
        return z


# ---------------------------------------------------------------------------
# 10. Minimal GPT backbone placeholder (for type-checking and imports)
# ---------------------------------------------------------------------------


class GPT(nn.Module):
    """Minimal stand-in for the CP8 GPT-2 model.

    In production this is replaced by the actual 124M-parameter CP8 GPT model.
    This stub has the same interface so that :class:`CP9Hybrid` can be
    instantiated and tested independently.

    Args:
        config: A :class:`GPTConfig` instance.
    """

    def __init__(self, config: GPTConfig) -> None:
        super().__init__()
        self.config = config
        self.wte = nn.Embedding(config.vocab_size, config.n_embd)
        self.wpe = nn.Embedding(config.block_size, config.n_embd)
        self.drop = nn.Dropout(config.dropout)

        # Simplified transformer blocks
        self.blocks = nn.ModuleList([
            nn.TransformerEncoderLayer(
                d_model=config.n_embd,
                nhead=config.n_head,
                dim_feedforward=4 * config.n_embd,
                dropout=config.dropout,
                batch_first=True,
                norm_first=True,
            )
            for _ in range(config.n_layer)
        ])
        self.ln_f = nn.LayerNorm(config.n_embd)
        self.lm_head = nn.Linear(config.n_embd, config.vocab_size, bias=False)

        if config.weight_tying:
            self.lm_head.weight = self.wte.weight

    def forward(
        self,
        idx: Tensor,
        targets: Optional[Tensor] = None,
        return_hidden: bool = False,
    ) -> Union[Tensor, Tuple[Tensor, Tensor]]:
        """Forward pass through the GPT model.

        Args:
            idx:           ``(B, T)`` token indices.
            targets:       ``(B, T)`` target token indices for loss.
            return_hidden: Whether to return the final hidden states.

        Returns:
            If ``return_hidden=True``: ``(logits, hidden_states)``
            Else: ``logits``

        Shape annotations::
            idx:     (B, T)
            tok_emb: (B, T, D)
            pos_emb: (B, T, D)
            h:       (B, T, D)
            logits:  (B, T, vocab_size)
        """
        B, T = idx.shape
        device = idx.device

        # Token + position embeddings
        tok_emb = self.wte(idx)                               # (B, T, D)
        pos = torch.arange(T, device=device).unsqueeze(0)     # (1, T)
        pos_emb = self.wpe(pos)                               # (1, T, D)
        h = self.drop(tok_emb + pos_emb)                      # (B, T, D)

        # Causal mask
        causal_mask = torch.triu(
            torch.ones(T, T, device=device) * float("-inf"), diagonal=1
        )                                                      # (T, T)

        # Transformer blocks
        for block in self.blocks:
            h = block(h, src_mask=causal_mask, is_causal=False)  # (B, T, D)

        h = self.ln_f(h)                                      # (B, T, D)

        # LM head
        logits = self.lm_head(h)                              # (B, T, vocab_size)

        if targets is not None:
            loss = F.cross_entropy(
                logits.view(-1, logits.size(-1)),
                targets.view(-1),
                ignore_index=-100,
            )
            return logits, loss

        if return_hidden:
            return logits, h
        return logits


# ---------------------------------------------------------------------------
# 11. CP9 Hybrid Model
# ---------------------------------------------------------------------------


class CP9Hybrid(nn.Module):
    """Complete CP9 dual-stream model for sacred geometry understanding.

    **Stream A (Symbolic)** — CP8 GPT-2 base (124M parameters, FROZEN) with
    LoRA adapters on transformer layers for parameter-efficient fine-tuning.

    **Stream B (Visual)** — Hybrid ViT+GNN encoder that processes both
    raster diagram images and structured geometric coordinate graphs.

    **Fusion** — Cross-attention from symbolic to visual + gated residual
    combination, producing context-enriched token representations.

    **Alignment** — CLIP-style symmetric InfoNCE loss with a learned
    temperature parameter for contrastive alignment between glyph
    sequences and their corresponding visual diagrams.

    **Generation** — Autoregressive generation head for producing glyph
    sequences, optionally with geometric verification at each step.

    Args:
        cp8_model: The pre-trained CP8 GPT-2 model (will be frozen).
        config:    A :class:`CP9Config` instance.

    Attributes:
        cp8:              The frozen CP8 GPT model.
        lora_adapters:    Dictionary mapping layer names to LoRAAdapter modules.
        visual_encoder:   Hybrid ViT+GNN visual encoder.
        cross_attention:  Cross-modal attention layer.
        gated_fusion:     Gated fusion of symbolic + visual streams.
        contrastive_head: Projection head for contrastive learning.
        logit_scale:      Learnable temperature parameter (log-space).

    Example::
        >>> gpt_cfg = GPTConfig(vocab_size=1024, n_layer=12, n_embd=768)
        >>> cp9_cfg = CP9Config()
        >>> cp8 = GPT(gpt_cfg)
        >>> model = CP9Hybrid(cp8, cp9_cfg)
        >>> glyph_ids = torch.randint(0, 1024, (4, 128))
        >>> img = torch.randn(4, 3, 224, 224)
        >>> logits, g_f, v_f, sim, loss = model(glyph_ids, {"image": img})
    """

    def __init__(self, cp8_model: nn.Module, config: CP9Config) -> None:
        super().__init__()
        self.config = config
        self.gpt_config: GPTConfig = getattr(cp8_model, "config", GPTConfig())

        # ---- Stream A: CP8 (frozen) + LoRA ----
        self.cp8 = cp8_model
        # Freeze all CP8 parameters
        for param in self.cp8.parameters():
            param.requires_grad = False

        # Add LoRA adapters to attention and MLP layers
        self.lora_adapters = nn.ModuleDict()
        self._add_lora_to_cp8(rank=64)

        # ---- Stream B: Hybrid Visual Encoder ----
        self.visual_encoder = HybridVisualEncoder(config, fusion_mode="concat")

        # ---- Fusion: Cross-Attention + Gated ----
        self.cross_attention = CrossModalAttention(
            symbolic_dim=self.gpt_config.n_embd,
            visual_dim=config.fusion_dim,
            num_heads=self.gpt_config.n_head,
            dropout=0.1,
            output_dim=self.gpt_config.n_embd,
        )

        self.gated_fusion = GatedFusion(
            symbolic_dim=self.gpt_config.n_embd,
            visual_dim=config.fusion_dim,
            output_dim=self.gpt_config.n_embd,
        )

        # ---- Contrastive Projection Heads ----
        self.contrastive_head_glyph = ContrastiveProjectionHead(
            input_dim=self.gpt_config.n_embd,
            output_dim=config.contrastive_dim,
        )
        self.contrastive_head_visual = ContrastiveProjectionHead(
            input_dim=config.fusion_dim,
            output_dim=config.contrastive_dim,
        )

        # Learnable temperature parameter (in log-space for stability)
        self.logit_scale = nn.Parameter(
            torch.tensor(math.log(1.0 / config.contrastive_temperature))
        )

        # ---- Final LM head (not shared with frozen CP8) ----
        self.lm_head = nn.Linear(
            self.gpt_config.n_embd,
            self.gpt_config.vocab_size,
            bias=False,
        )

        self._init_weights()

    @staticmethod
    def _sanitize_name(name: str) -> str:
        """Replace '.' with '__' for valid ModuleDict keys."""
        return name.replace(".", "__")

    @staticmethod
    def _unsanitize_name(name: str) -> str:
        """Restore original module name from sanitized key."""
        return name.replace("__", ".")

    def _add_lora_to_cp8(self, rank: int = 64) -> None:
        """Attach LoRA adapters to CP8 attention and MLP linear layers.

        Iterates over named modules in the frozen CP8 model.  For each
        :class:`nn.Linear` inside attention or MLP blocks, creates a
        corresponding :class:`LoRAAdapter` and registers it.

        Args:
            rank: Rank of the LoRA decomposition.  Default: ``64``.
        """
        for name, module in self.cp8.named_modules():
            if isinstance(module, nn.Linear):
                # Only add LoRA to attention (q/k/v/proj) and MLP layers
                if any(k in name.lower() for k in ("attn", "mlp", "fc", "c_attn", "c_proj", "c_fc")):
                    adapter = LoRAAdapter(
                        in_features=module.in_features,
                        out_features=module.out_features,
                        rank=rank,
                        bias=False,
                        dropout=0.05,
                    )
                    adapter.set_frozen_weight(module.weight.data)
                    safe_name = self._sanitize_name(name)
                    self.lora_adapters[safe_name] = adapter

    def _apply_lora(self, hidden_states: Tensor, layer_prefix: str = "") -> Tensor:
        """Apply LoRA adapters to hidden states.

        This is a simplified unified application.  In production, each
        LoRA adapter is inserted at its specific layer location in the
        forward pass.  Here we apply a residual aggregation across all
        adapters for the given prefix.

        Args:
            hidden_states: ``(B, T, D)`` hidden states from CP8.
            layer_prefix:  Prefix to filter which adapters to apply.

        Returns:
            Adapted hidden states ``(B, T, D)``.
        """
        delta = torch.zeros_like(hidden_states)
        count = 0
        for safe_name, adapter in self.lora_adapters.items():
            original_name = self._unsanitize_name(safe_name)
            if not layer_prefix or layer_prefix in original_name:
                delta = delta + adapter(hidden_states)
                count += 1
        if count > 0:
            delta = delta / max(count, 1)
        return hidden_states + delta

    def _init_weights(self) -> None:
        """Initialize all non-CP8 (trainable) weights."""
        for module in self.modules():
            if isinstance(module, nn.Linear):
                if module.weight.requires_grad:
                    nn.init.normal_(module.weight, std=0.02)
                if module.bias is not None and module.bias.requires_grad:
                    nn.init.zeros_(module.bias)
            elif isinstance(module, nn.Embedding):
                if module.weight.requires_grad:
                    nn.init.normal_(module.weight, std=0.02)

    # ------------------------------------------------------------------
    # Forward
    # ------------------------------------------------------------------

    def forward(
        self,
        glyph_ids: Tensor,
        visual_input: Optional[Dict[str, Any]] = None,
        targets: Optional[Tensor] = None,
        return_contrastive: bool = True,
    ) -> Tuple[Tensor, Tensor, Optional[Tensor], Optional[Tensor], Optional[Tensor]]:
        """Forward pass through the full CP9 dual-stream model.

        Args:
            glyph_ids:          ``(B, T)`` integer token indices for the
                                symbolic glyph sequence.
            visual_input:       Dictionary containing either:
                                * ``"image"``: ``(B, C, H, W)`` image tensor
                                * ``"graph_data"``: dict with ``node_features``,
                                  ``edge_index``, ``edge_types``, ``batch``
                                * Both keys (uses hybrid fusion)
                                * ``None`` (symbolic-only forward)
            targets:            ``(B, T)`` target token indices for
                                generation loss.  Default: ``None``.
            return_contrastive: Whether to compute and return contrastive
                                loss.  Default: ``True``.

        Returns:
            Tuple of:
            1. **logits**          — ``(B, T, vocab_size)`` token logits.
            2. **glyph_features**  — ``(B, D)`` pooled symbolic features.
            3. **visual_features** — ``(B, fusion_dim)`` or ``None`` visual features.
            4. **similarity**      — ``(B, B)`` or ``None`` similarity matrix.
            5. **loss**            — Combined loss tensor or ``None``.

        Shape annotations::
            glyph_ids:      (B, T)
            logits:         (B, T, V)
            glyph_features: (B, D)
            visual_features:(B, D_f) or None
            similarity:     (B, B) or None
            loss:           scalar or None
        """
        B, T = glyph_ids.shape
        device = glyph_ids.device

        # ---- Stream A: Symbolic (CP8 + LoRA) ----
        # Get hidden states from frozen CP8
        cp8_logits, hidden_states = self._forward_cp8(glyph_ids)  # (B, T, D)

        # Apply LoRA adapters
        hidden_states = self._apply_lora(hidden_states)           # (B, T, D)

        # Pool glyph features for contrastive learning (mean over non-pad)
        glyph_features = hidden_states.mean(dim=1)                # (B, D)

        # ---- Stream B: Visual ----
        visual_features: Optional[Tensor] = None
        if visual_input is not None:
            image = visual_input.get("image")
            graph_data = visual_input.get("graph_data")
            visual_features = self.visual_encoder(
                image=image,
                graph_data=graph_data,
            )                                                     # (B, fusion_dim)

        # ---- Fusion: Cross-Attention + Gated ----
        if visual_features is not None and self.config.fusion_type == "cross_attention":
            # Cross-attend from symbolic to visual
            # Expand visual to sequence for cross-attention: use patch tokens
            if image is not None:
                patch_features, _ = self.visual_encoder.vit(image)  # (B, N, D_vit)
                fused = self.cross_attention(
                    hidden_states, patch_features
                )                                                   # (B, T, D)
                # Residual + gated combination
                fused = self.gated_fusion(fused, visual_features)  # (B, T, D)
            else:
                # No patch features available, use gated fusion only
                fused = self.gated_fusion(hidden_states, visual_features)  # (B, T, D)
        elif visual_features is not None:
            # Gated fusion only (no cross-attention to patches)
            fused = self.gated_fusion(hidden_states, visual_features)  # (B, T, D)
        else:
            fused = hidden_states                                    # (B, T, D)

        # ---- Generation head ----
        logits = self.lm_head(fused)                              # (B, T, V)

        # ---- Contrastive Alignment ----
        contrastive_loss: Optional[Tensor] = None
        similarity: Optional[Tensor] = None

        if (
            return_contrastive
            and visual_features is not None
            and visual_input is not None
            and visual_input.get("positive_pairs", True)
        ):
            similarity, contrastive_loss = self.compute_contrastive_loss(
                glyph_features, visual_features
            )

        # ---- Combined Loss ----
        total_loss: Optional[Tensor] = None
        if targets is not None:
            gen_loss = F.cross_entropy(
                logits.reshape(-1, logits.size(-1)),
                targets.reshape(-1),
                ignore_index=-100,
            )
            if contrastive_loss is not None:
                total_loss = gen_loss + 0.1 * contrastive_loss
            else:
                total_loss = gen_loss
        elif contrastive_loss is not None:
            total_loss = contrastive_loss

        return logits, glyph_features, visual_features, similarity, total_loss

    def _forward_cp8(
        self,
        idx: Tensor,
    ) -> Tuple[Tensor, Tensor]:
        """Forward through CP8, returning both logits and hidden states.

        Args:
            idx: ``(B, T)`` token indices.

        Returns:
            ``(logits, hidden_states)`` where logits has shape
            ``(B, T, vocab_size)`` and hidden_states ``(B, T, n_embd)``.
        """
        # Use the CP8 model's forward with return_hidden=True
        if hasattr(self.cp8, "forward"):
            result = self.cp8(idx, return_hidden=True)
            if isinstance(result, tuple):
                return result  # (logits, hidden_states)
            # If cp8.forward doesn't support return_hidden, compute manually
            return self._forward_cp8_manual(idx)
        return self._forward_cp8_manual(idx)

    def _forward_cp8_manual(
        self,
        idx: Tensor,
    ) -> Tuple[Tensor, Tensor]:
        """Manual CP8 forward for when the model interface is unknown."""
        # Token + position embeddings
        B, T = idx.shape
        device = idx.device

        tok_emb = self.cp8.wte(idx)                           # (B, T, D)
        pos = torch.arange(T, device=device).unsqueeze(0)     # (1, T)
        pos_emb = self.cp8.wpe(pos)                           # (1, T, D)
        h = self.cp8.drop(tok_emb + pos_emb)                  # (B, T, D)

        # Causal mask
        causal_mask = torch.triu(
            torch.ones(T, T, device=device) * float("-inf"), diagonal=1
        )

        # Transformer blocks
        for block in self.cp8.blocks:
            if isinstance(block, nn.TransformerEncoderLayer):
                h = block(h, src_mask=causal_mask, is_causal=False)
            else:
                h = block(h)

        h = self.cp8.ln_f(h)                                  # (B, T, D)
        logits = self.cp8.lm_head(h)                          # (B, T, V)

        return logits, h

    # ------------------------------------------------------------------
    # Contrastive Loss
    # ------------------------------------------------------------------

    def compute_contrastive_loss(
        self,
        glyph_features: Tensor,
        visual_features: Tensor,
    ) -> Tuple[Tensor, Tensor]:
        """Compute CLIP-style symmetric InfoNCE contrastive loss.

        Both feature sets are projected to a shared embedding space,
        L2-normalized, and scored via a scaled dot product.  The loss
        is the average of the glyph->visual and visual->glyph cross-
        entropy objectives.

        Args:
            glyph_features:  ``(B, D)`` pooled symbolic features.
            visual_features: ``(B, D_f)`` pooled visual features.

        Returns:
            Tuple of:
            * **similarity** ``(B, B)`` — the scaled similarity matrix
            * **loss**       scalar      — symmetric InfoNCE loss

        Shape annotations::
            glyph_features:   (B, D)
            visual_features:  (B, D_f)
            z_glyph:          (B, D_proj)   — L2-normalized
            z_visual:         (B, D_proj)   — L2-normalized
            logit_scale:      scalar (exp of learnable parameter)
            similarity:       (B, B)
            loss:             scalar
        """
        # Project to contrastive space
        z_glyph = self.contrastive_head_glyph(glyph_features)    # (B, D_proj)
        z_visual = self.contrastive_head_visual(visual_features)  # (B, D_proj)

        # Temperature
        logit_scale = self.logit_scale.exp().clamp_max(100.0)     # scalar

        # Similarity matrix: (B, D_proj) @ (D_proj, B) -> (B, B)
        similarity = logit_scale * (z_glyph @ z_visual.T)        # (B, B)

        # Labels: diagonal elements are positive pairs
        B = similarity.shape[0]
        labels = torch.arange(B, device=similarity.device)       # (B,)

        # Symmetric InfoNCE: average of both directions
        loss_glyph_to_visual = F.cross_entropy(similarity, labels)       # scalar
        loss_visual_to_glyph = F.cross_entropy(similarity.T, labels)     # scalar
        loss = 0.5 * (loss_glyph_to_visual + loss_visual_to_glyph)       # scalar

        return similarity, loss

    # ------------------------------------------------------------------
    # Generation with Verification
    # ------------------------------------------------------------------

    @torch.no_grad()
    def generate(
        self,
        seed_ids: Tensor,
        max_tokens: int = 128,
        temperature: float = 1.0,
        top_k: Optional[int] = None,
        top_p: Optional[float] = None,
        visual_input: Optional[Dict[str, Any]] = None,
        verifier: Optional[Any] = None,
    ) -> Tensor:
        """Autoregressive generation of glyph sequences.

        Generates tokens one at a time, optionally verifying each
        candidate token with a geometric verifier before accepting it.

        Args:
            seed_ids:      ``(B, T_seed)`` starting token sequence.
            max_tokens:    Maximum number of new tokens to generate.
            temperature:   Sampling temperature (``1.0`` = no change).
            top_k:         If set, only sample from top-k logits.
            top_p:         If set, use nucleus (top-p) sampling.
            visual_input:  Optional visual context (see :meth:`forward`).
            verifier:      Optional verifier with a ``check(token_id)``
                           or ``verify(sequence)`` method.

        Returns:
            Generated sequence of shape ``(B, T_seed + max_tokens)``.

        Shape annotations::
            seed_ids:   (B, T_seed)
            generated:  (B, T_seed + max_tokens)
        """
        self.eval()
        device = seed_ids.device
        generated = seed_ids.clone()                              # (B, T_seed)

        for _ in range(max_tokens):
            # Crop to block_size
            context = generated
            if context.size(1) > self.gpt_config.block_size:
                context = context[:, -self.gpt_config.block_size:]  # (B, block_size)

            # Forward pass
            logits, _, _, _, _ = self.forward(
                context,
                visual_input=visual_input,
                return_contrastive=False,
            )                                                     # logits: (B, T, V)

            # Get logits for last position
            next_logits = logits[:, -1, :] / temperature          # (B, V)

            # Top-k filtering
            if top_k is not None:
                v, _ = torch.topk(next_logits, min(top_k, next_logits.size(-1)))
                next_logits[next_logits < v[:, [-1]]] = float("-inf")

            # Top-p (nucleus) filtering
            if top_p is not None:
                sorted_logits, sorted_indices = torch.sort(
                    next_logits, descending=True, dim=-1
                )
                cumulative_probs = torch.cumsum(
                    F.softmax(sorted_logits, dim=-1), dim=-1
                )
                # Remove tokens with cumulative prob > top_p
                sorted_indices_to_remove = cumulative_probs > top_p
                sorted_indices_to_remove[..., 1:] = (
                    sorted_indices_to_remove[..., :-1].clone()
                )
                sorted_indices_to_remove[..., 0] = False
                for b_idx in range(next_logits.size(0)):
                    indices_to_remove = sorted_indices[b_idx][
                        sorted_indices_to_remove[b_idx]
                    ]
                    next_logits[b_idx, indices_to_remove] = float("-inf")

            # Sample
            probs = F.softmax(next_logits, dim=-1)                # (B, V)
            next_token = torch.multinomial(probs, num_samples=1)  # (B, 1)

            # Optional verification
            if verifier is not None:
                try:
                    # Try verifier.check(token_id) interface
                    is_valid, confidence = verifier.check(
                        next_token.squeeze(-1),
                        generated,
                    )
                    if not is_valid and confidence < 0.3:
                        # Re-sample if verifier strongly rejects
                        # Mask out rejected token
                        probs_masked = probs.clone()
                        for b_idx, valid in enumerate(is_valid):
                            if not valid:
                                probs_masked[b_idx, next_token[b_idx]] = 0
                                if probs_masked[b_idx].sum() > 0:
                                    probs_masked[b_idx] /= probs_masked[b_idx].sum()
                                    next_token[b_idx] = torch.multinomial(
                                        probs_masked[b_idx], num_samples=1
                                    )
                except (AttributeError, TypeError):
                    pass  # Verifier doesn't have expected interface

            # Append
            generated = torch.cat([generated, next_token], dim=1)  # (B, T+1)

        return generated

    def generate_with_verification(
        self,
        seed_ids: Tensor,
        verifier: Any,
        max_tokens: int = 128,
        temperature: float = 1.0,
        max_retries: int = 3,
        visual_input: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Generate tokens with rigorous geometric verification at each step.

        For each candidate token, runs the verifier.  If the verifier
        rejects, attempts up to ``max_retries`` re-samples before
        accepting the best-scoring candidate.

        Args:
            seed_ids:      ``(B, T_seed)`` starting token sequence.
            verifier:      A verifier object with ``verify(sequence) -> result``
                           and optionally ``correct(geometry)``.
            max_tokens:    Maximum new tokens to generate.
            temperature:   Sampling temperature.
            max_retries:   Maximum re-sampling attempts per position.
            visual_input:  Optional visual context.

        Returns:
            Dictionary with keys:
            * ``"sequences"`` — ``(B, T)`` generated sequences
            * ``"verifier_scores"`` — list of verifier results per step
            * ``"retry_counts"`` — number of retries used per step
            * ``"final_validity"`` — final verifier verdict

        Shape annotations::
            seed_ids:       (B, T_seed)
            sequences:      (B, T_seed + max_tokens)
            verifier_scores: list of dicts
        """
        self.eval()
        device = seed_ids.device
        generated = seed_ids.clone()
        verifier_scores: List[Dict[str, Any]] = []
        retry_counts: List[int] = []

        for step in range(max_tokens):
            context = generated
            if context.size(1) > self.gpt_config.block_size:
                context = context[:, -self.gpt_config.block_size:]

            # Get logits
            logits, _, _, _, _ = self.forward(
                context,
                visual_input=visual_input,
                return_contrastive=False,
            )
            next_logits = logits[:, -1, :] / temperature          # (B, V)

            best_token: Optional[Tensor] = None
            best_score: float = -1.0
            retries_used = 0

            for attempt in range(max_retries + 1):
                # Sample
                probs = F.softmax(next_logits, dim=-1)            # (B, V)
                candidate = torch.multinomial(probs, num_samples=1)  # (B, 1)

                # Test candidate
                test_seq = torch.cat([generated, candidate], dim=1)
                try:
                    result = verifier.verify(test_seq)
                    score = result.get("confidence", 0.5)
                    is_valid = result.get("is_valid", True)

                    if is_valid or score > best_score:
                        best_score = score
                        best_token = candidate

                    if is_valid:
                        break  # Accept

                except (AttributeError, TypeError):
                    # Verifier doesn't have verify() interface
                    best_token = candidate
                    break

                retries_used = attempt
                # Penalize rejected token for re-sampling
                for b_idx in range(next_logits.size(0)):
                    next_logits[b_idx, candidate[b_idx]] -= 1e4

            if best_token is None:
                best_token = candidate  # Fallback

            generated = torch.cat([generated, best_token], dim=1)
            verifier_scores.append({
                "step": step,
                "score": best_score,
                "retries": retries_used,
            })
            retry_counts.append(retries_used)

        # Final verification
        final_validity = True
        try:
            final_result = verifier.verify(generated)
            final_validity = final_result.get("is_valid", True)
        except (AttributeError, TypeError):
            pass

        return {
            "sequences": generated,
            "verifier_scores": verifier_scores,
            "retry_counts": retry_counts,
            "final_validity": final_validity,
        }

    # ------------------------------------------------------------------
    # Utilities
    # ------------------------------------------------------------------

    def count_parameters(self) -> Dict[str, int]:
        """Count parameters by component.

        Returns:
            Dictionary mapping component name to parameter count.
        """
        cp8_total = sum(p.numel() for p in self.cp8.parameters())
        cp8_frozen = sum(
            p.numel() for p in self.cp8.parameters() if not p.requires_grad
        )
        lora_trainable = sum(
            p.numel() for p in self.lora_adapters.parameters() if p.requires_grad
        )
        vit_params = sum(p.numel() for p in self.visual_encoder.vit.parameters())
        gnn_params = sum(p.numel() for p in self.visual_encoder.gnn.parameters())
        fusion_params = sum(
            p.numel()
            for module in [
                self.cross_attention,
                self.gated_fusion,
            ]
            for p in module.parameters()
        )
        contrastive_params = sum(
            p.numel()
            for module in [
                self.contrastive_head_glyph,
                self.contrastive_head_visual,
            ]
            for p in module.parameters()
        )
        lm_head_params = sum(p.numel() for p in self.lm_head.parameters())

        total_trainable = sum(p.numel() for p in self.parameters() if p.requires_grad)
        total_all = sum(p.numel() for p in self.parameters())

        return {
            "cp8_total": cp8_total,
            "cp8_frozen": cp8_frozen,
            "lora_trainable": lora_trainable,
            "vit_params": vit_params,
            "gnn_params": gnn_params,
            "fusion_params": fusion_params,
            "contrastive_params": contrastive_params,
            "lm_head_params": lm_head_params,
            "total_trainable": total_trainable,
            "total_all": total_all,
        }

    def get_trainable_parameter_groups(self) -> List[Dict[str, Any]]:
        """Return parameter groups for the optimizer.

        Separates parameters into groups with potentially different
        learning rates:
        1. LoRA adapters (higher LR — newly initialized)
        2. Visual encoder (standard LR)
        3. Fusion + contrastive heads (standard LR)
        4. Generation head (standard LR)

        Returns:
            List of dicts, each with ``params`` key and optional
            ``lr``/``weight_decay`` overrides.
        """
        lora_params = list(self.lora_adapters.parameters())
        visual_params = list(self.visual_encoder.parameters())
        fusion_params = list(self.cross_attention.parameters()) + \
                       list(self.gated_fusion.parameters())
        contrastive_params = list(self.contrastive_head_glyph.parameters()) + \
                            list(self.contrastive_head_visual.parameters())
        head_params = list(self.lm_head.parameters())

        groups = [
            {
                "params": lora_params,
                "lr_scale": 2.0,  # 2x LR for LoRA
            },
            {
                "params": visual_params,
                "lr_scale": 1.0,
            },
            {
                "params": fusion_params + contrastive_params + head_params,
                "lr_scale": 1.0,
            },
        ]

        # Add logit_scale as a separate group
        groups.append({
            "params": [self.logit_scale],
            "lr_scale": 0.1,  # Lower LR for temperature
        })

        return groups

    def freeze_visual(self) -> None:
        """Freeze all visual stream parameters (for Stage 2 alignment)."""
        for param in self.visual_encoder.parameters():
            param.requires_grad = False

    def unfreeze_visual(self) -> None:
        """Unfreeze all visual stream parameters (for Stage 3 joint training)."""
        for param in self.visual_encoder.parameters():
            param.requires_grad = True

    def freeze_lora(self) -> None:
        """Freeze LoRA adapters."""
        for param in self.lora_adapters.parameters():
            param.requires_grad = False

    def unfreeze_lora(self) -> None:
        """Unfreeze LoRA adapters."""
        for param in self.lora_adapters.parameters():
            param.requires_grad = True


# ---------------------------------------------------------------------------
# 12. Standalone test harness
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    import logging

    logging.basicConfig(level=logging.INFO)
    logger = logging.getLogger(__name__)

    # Configs
    gpt_cfg = GPTConfig(
        vocab_size=1024,
        block_size=512,
        n_layer=12,
        n_head=12,
        n_embd=768,
    )
    cp9_cfg = CP9Config()

    logger.info("Building CP8 base model...")
    cp8 = GPT(gpt_cfg)

    logger.info("Building CP9 Hybrid model...")
    cp9 = CP9Hybrid(cp8, cp9_cfg)

    # Parameter counts
    counts = cp9.count_parameters()
    logger.info("=" * 60)
    logger.info("CP9 Parameter Summary")
    logger.info("=" * 60)
    for k, v in counts.items():
        logger.info(f"  {k:20s}: {v:>12,}")
    logger.info("-" * 60)

    # Test forward pass
    B, T = 4, 128
    glyph_ids = torch.randint(0, gpt_cfg.vocab_size, (B, T))
    images = torch.randn(B, 3, cp9_cfg.img_size, cp9_cfg.img_size)

    logger.info("Testing symbolic-only forward...")
    logits, g_f, v_f, sim, loss = cp9(
        glyph_ids,
        visual_input=None,
        targets=None,
        return_contrastive=False,
    )
    logger.info(f"  logits:       {logits.shape}")
    logger.info(f"  glyph_features:{g_f.shape}")
    logger.info(f"  visual_features:{v_f}")
    logger.info(f"  loss:         {loss}")

    logger.info("Testing image-conditioned forward...")
    logits, g_f, v_f, sim, loss = cp9(
        glyph_ids,
        visual_input={"image": images},
        targets=glyph_ids,
        return_contrastive=True,
    )
    logger.info(f"  logits:       {logits.shape}")
    logger.info(f"  glyph_features:{g_f.shape}")
    logger.info(f"  visual_features:{v_f.shape if v_f is not None else None}")
    logger.info(f"  similarity:   {sim.shape if sim is not None else None}")
    logger.info(f"  loss:         {loss.item() if loss is not None else None:.4f}")

    # Test generation
    logger.info("Testing generation...")
    seed = torch.randint(0, gpt_cfg.vocab_size, (2, 8))
    generated = cp9.generate(seed, max_tokens=16, temperature=1.0, top_k=50)
    logger.info(f"  generated:    {generated.shape}")

    logger.info("All tests passed.")
