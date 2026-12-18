"""
Attention Visualization Toolkit
===============================
Comprehensive tools for extracting, analyzing, and visualizing transformer
attention patterns in the CP8/CP9 sacred geometry model.

Features:
    - Attention extraction via PyTorch forward hooks
    - Single-head and aggregated heatmap generation
    - Attention flow diagrams showing layer-to-layer propagation
    - Head specialization analysis (symmetry detection)
    - Generation-time attention animation

(c) CP8/CP9 Sacred Geometry Transformer System
"""

from __future__ import annotations

import io
import math
import warnings
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path
from typing import (
    Any, Callable, Dict, List, Optional, Tuple, Union,
)

import numpy as np

# Matplotlib imports with graceful fallback
try:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import FancyArrowPatch, Circle, Rectangle
    from matplotlib.colors import LinearSegmentedColormap
    import matplotlib.patheffects as pe
    _HAS_MPL = True
except ImportError:
    _HAS_MPL = False

try:
    import torch
    import torch.nn as nn
    _HAS_TORCH = True
except ImportError:
    _HAS_TORCH = False
    # Define dummy types for type hints when torch is absent
    class nn:  # type: ignore[no-redef]
        class Module:
            pass

# Optional: wandb integration
try:
    import wandb
    _HAS_WANDB = True
except ImportError:
    _HAS_WANDB = False


# ---------------------------------------------------------------------------
# Custom colormaps
# ---------------------------------------------------------------------------

def _create_sacred_colormap(name: str = "sacred") -> "LinearSegmentedColormap":
    """Create a custom colormap blending deep blue through violet to gold."""
    colors = [
        (0.0, 0.02, 0.08),   # Deep navy
        (0.05, 0.1, 0.3),    # Dark blue
        (0.2, 0.3, 0.6),     # Medium blue
        (0.4, 0.5, 0.8),     # Light blue
        (0.6, 0.4, 0.7),     # Violet
        (0.8, 0.6, 0.5),     # Rose gold
        (1.0, 0.85, 0.3),    # Gold
    ]
    return LinearSegmentedColormap.from_list(name, colors)


def _create_fire_colormap(name: str = "sacred_fire") -> "LinearSegmentedColormap":
    """Create a fire-themed colormap: dark -> red -> orange -> yellow -> white."""
    colors = [
        (0.02, 0.0, 0.05),   # Almost black
        (0.3, 0.0, 0.1),     # Dark red
        (0.6, 0.05, 0.05),   # Deep red
        (0.9, 0.2, 0.05),    # Red-orange
        (1.0, 0.5, 0.0),     # Orange
        (1.0, 0.8, 0.1),     # Yellow
        (1.0, 1.0, 0.9),     # White-hot
    ]
    return LinearSegmentedColormap.from_list(name, colors)


# Register colormaps if matplotlib is available
if _HAS_MPL:
    SACRED_CMAP = _create_sacred_colormap()
    FIRE_CMAP = _create_fire_colormap()
else:
    SACRED_CMAP = None
    FIRE_CMAP = None


# ---------------------------------------------------------------------------
# AttentionExtractor
# ---------------------------------------------------------------------------

class AttentionExtractor:
    """Extract attention weights from a transformer model via forward hooks.

    Registers forward hooks on all ``nn.MultiheadAttention`` or attention
    layers found in the model, captures their attention weight tensors during
    inference, and provides convenient access.

    Parameters
    ----------
    model : torch.nn.Module
        The transformer model to hook.

    Examples
    --------
    >>> extractor = AttentionExtractor(model)
    >>> extractor.register_hooks()
    >>> attentions = extractor.extract(input_ids)
    >>> # attentions[i] shape: (batch, n_head, seq_len, seq_len)
    >>> extractor.remove_hooks()
    """

    def __init__(self, model: "nn.Module") -> None:
        if not _HAS_TORCH:
            raise ImportError("PyTorch is required for AttentionExtractor.")

        self.model = model
        self._handles: List[Any] = []
        self._attention_outputs: List[torch.Tensor] = []

    def register_hooks(self) -> None:
        """Register forward hooks on all attention layers in the model."""
        self.remove_hooks()  # Clear any existing hooks
        self._attention_outputs.clear()

        def _make_hook(layer_idx: int):
            def _hook(module: nn.Module, _input: Any, output: Any) -> None:
                # output of MultiheadAttention: (attn_output, attn_weights)
                # or for some implementations just attn_output
                if isinstance(output, tuple) and len(output) >= 2:
                    attn_weights = output[1]
                    if attn_weights is not None:
                        self._attention_outputs.append(attn_weights.detach().cpu())
                elif hasattr(module, "_qkv_same_embed_dim"):
                    # Fallback: try to get from module's last attention
                    if hasattr(module, "_last_attn_weights"):
                        self._attention_outputs.append(
                            module._last_attn_weights.detach().cpu()
                        )
            return _hook

        idx = 0
        for name, module in self.model.named_modules():
            if isinstance(module, nn.MultiheadAttention):
                handle = module.register_forward_hook(_make_hook(idx))
                self._handles.append(handle)
                idx += 1
            # Also catch custom attention modules by name convention
            elif "attention" in name.lower() and hasattr(module, "forward"):
                # Try to wrap the forward
                try:
                    handle = module.register_forward_hook(_make_hook(idx))
                    self._handles.append(handle)
                    idx += 1
                except Exception:
                    pass

        if idx == 0:
            warnings.warn(
                "No MultiheadAttention layers found. "
                "Attempting to auto-detect attention layers..."
            )
            for name, module in self.model.named_modules():
                if any(k in name.lower() for k in ("attn", "self_attn", "mha")):
                    try:
                        handle = module.register_forward_hook(_make_hook(idx))
                        self._handles.append(handle)
                        idx += 1
                    except Exception:
                        pass

    def extract(self, input_ids: torch.Tensor, **forward_kwargs) -> List[torch.Tensor]:
        """Run a forward pass and return captured attention weights.

        Parameters
        ----------
        input_ids : torch.Tensor
            Input token IDs of shape ``(batch, seq_len)``.
        **forward_kwargs
            Additional arguments passed to ``model.forward()``.

        Returns
        -------
        list[torch.Tensor]
            List of attention weight tensors, one per layer.
            Each tensor has shape ``(batch, n_head, seq_len, seq_len)``.
        """
        self._attention_outputs.clear()
        self.model.eval()

        with torch.no_grad():
            _ = self.model(input_ids, **forward_kwargs)

        return [a.clone() for a in self._attention_outputs]

    def extract_with_kv_cache(
        self,
        input_ids: torch.Tensor,
        past_key_values: Optional[List[Tuple[torch.Tensor, torch.Tensor]]] = None,
        **forward_kwargs,
    ) -> Tuple[List[torch.Tensor], Any]:
        """Extract attention during autoregressive generation with KV cache.

        Parameters
        ----------
        input_ids : torch.Tensor
            Input token IDs, typically a single new token.
        past_key_values : list or None
            Cached key-value states from previous steps.
        **forward_kwargs
            Additional forward arguments.

        Returns
        -------
        tuple
            ``(attention_weights, output)`` where *output* is the full
            model output (logits, new KV cache, etc.).
        """
        self._attention_outputs.clear()
        self.model.eval()

        with torch.no_grad():
            output = self.model(
                input_ids,
                past_key_values=past_key_values,
                **forward_kwargs,
                output_attentions=True,
            )

        return [a.clone() for a in self._attention_outputs], output

    def remove_hooks(self) -> None:
        """Remove all registered forward hooks."""
        for handle in self._handles:
            handle.remove()
        self._handles.clear()

    def __enter__(self) -> "AttentionExtractor":
        self.register_hooks()
        return self

    def __exit__(self, *args: Any) -> None:
        self.remove_hooks()


# ---------------------------------------------------------------------------
# Heatmap visualization
# ---------------------------------------------------------------------------

def plot_attention_heatmap(
    attention_weights: Union[torch.Tensor, np.ndarray],
    tokens: Optional[List[str]] = None,
    layer_idx: int = 0,
    head_idx: int = 0,
    save_path: Optional[str] = None,
    figsize: Tuple[int, int] = (10, 8),
    cmap: Optional[Any] = None,
    title: Optional[str] = None,
    vmin: Optional[float] = None,
    vmax: Optional[float] = None,
) -> Optional[Any]:
    """Plot an attention heatmap for a single attention head.

    Parameters
    ----------
    attention_weights : Tensor or ndarray
        Attention weights of shape ``(batch, n_head, seq, seq)`` or
        ``(n_head, seq, seq)`` or ``(seq, seq)``.
    tokens : list[str] or None
        Token labels for axes. If ``None``, uses numeric indices.
    layer_idx : int
        Layer index (for title only, when multi-layer tensor provided).
    head_idx : int
        Head index to select from multi-head tensor.
    save_path : str or None
        File path to save figure. If ``None``, returns the figure.
    figsize : tuple[int, int]
        Figure size in inches.
    cmap : matplotlib colormap or None
        Colormap. ``None`` → use ``SACRED_CMAP``.
    title : str or None
        Custom title. ``None`` → auto-generated.
    vmin, vmax : float or None
        Color scale limits.

    Returns
    -------
    matplotlib.figure.Figure or None
        The figure object if *save_path* is ``None``, else ``None``.
    """
    if not _HAS_MPL:
        raise ImportError("matplotlib is required for plotting.")

    # Normalize to 2D: (seq, seq)
    weights = _normalize_to_2d(attention_weights, head_idx)

    seq_len = weights.shape[0]
    if tokens is None:
        tokens = [str(i) for i in range(seq_len)]
    else:
        tokens = tokens[:seq_len]
        # Pad if needed
        while len(tokens) < seq_len:
            tokens.append(str(len(tokens)))

    # Truncate very long sequences for readability
    max_display = 64
    if seq_len > max_display:
        weights = weights[:max_display, :max_display]
        tokens = tokens[:max_display]
        seq_len = max_display
        warnings.warn(f"Sequence truncated to {max_display} for display.")

    if cmap is None:
        cmap = SACRED_CMAP or "viridis"

    fig, ax = plt.subplots(figsize=figsize)

    im = ax.imshow(
        weights,
        cmap=cmap,
        aspect="auto",
        vmin=vmin,
        vmax=vmax,
        interpolation="nearest",
    )

    ax.set_xticks(range(seq_len))
    ax.set_yticks(range(seq_len))
    ax.set_xticklabels(tokens, rotation=45, ha="right", fontsize=6)
    ax.set_yticklabels(tokens, fontsize=6)

    if title is None:
        title = f"Attention Heatmap — Layer {layer_idx}, Head {head_idx}"
    ax.set_title(title, fontsize=12, fontweight="bold", color="white")
    ax.set_xlabel("Key Position", fontsize=10, color="white")
    ax.set_ylabel("Query Position", fontsize=10, color="white")

    # Style
    ax.tick_params(colors="white")
    ax.set_facecolor("#0A0A1A")
    fig.patch.set_facecolor("#0A0A1A")

    # Colorbar
    cbar = plt.colorbar(im, ax=ax, shrink=0.8)
    cbar.set_label("Attention Weight", color="white", fontsize=10)
    cbar.ax.yaxis.set_tick_params(color="white")
    plt.setp(plt.getp(cbar.ax.axes, "yticklabels"), color="white")

    plt.tight_layout()

    if save_path:
        Path(save_path).parent.mkdir(parents=True, exist_ok=True)
        plt.savefig(save_path, dpi=150, bbox_inches="tight",
                    facecolor=fig.get_facecolor())
        plt.close(fig)
        return None

    return fig


def plot_all_heads(
    attention_weights: Union[torch.Tensor, np.ndarray],
    tokens: Optional[List[str]] = None,
    layer_idx: int = 0,
    save_path: Optional[str] = None,
    max_heads: int = 16,
    figsize_per_head: int = 3,
) -> Optional[Any]:
    """Plot all attention heads in a layer as a grid of heatmaps.

    Parameters
    ----------
    attention_weights : Tensor or ndarray
        Shape ``(batch, n_head, seq, seq)`` or ``(n_head, seq, seq)``.
    tokens : list[str] or None
        Token labels.
    layer_idx : int
        Layer index for title.
    save_path : str or None
        Output file path.
    max_heads : int
        Maximum heads to display.
    figsize_per_head : int
        Size of each subplot in inches.

    Returns
    -------
    matplotlib.figure.Figure or None
    """
    if not _HAS_MPL:
        raise ImportError("matplotlib is required for plotting.")

    weights = _to_numpy(attention_weights)
    # Squeeze batch dim if present
    if weights.ndim == 4:
        weights = weights[0]  # (n_head, seq, seq)

    n_heads = min(weights.shape[0], max_heads)
    cols = math.ceil(math.sqrt(n_heads))
    rows = math.ceil(n_heads / cols)

    fig, axes = plt.subplots(
        rows, cols,
        figsize=(cols * figsize_per_head, rows * figsize_per_head),
        squeeze=False,
    )
    fig.patch.set_facecolor("#0A0A1A")

    for h in range(n_heads):
        r, c = divmod(h, cols)
        ax = axes[r][c]
        w = weights[h]

        # Truncate for display
        max_seq = 48
        if w.shape[0] > max_seq:
            w = w[:max_seq, :max_seq]

        im = ax.imshow(w, cmap=SACRED_CMAP or "viridis", aspect="auto",
                       interpolation="nearest")
        ax.set_title(f"Head {h}", fontsize=9, color="white", fontweight="bold")
        ax.set_facecolor("#0A0A1A")
        ax.tick_params(colors="white", labelsize=5)

    # Hide unused subplots
    for h in range(n_heads, rows * cols):
        r, c = divmod(h, cols)
        axes[r][c].axis("off")

    fig.suptitle(
        f"Layer {layer_idx} — All Attention Heads",
        fontsize=14, color="white", fontweight="bold",
    )
    plt.tight_layout()

    if save_path:
        Path(save_path).parent.mkdir(parents=True, exist_ok=True)
        plt.savefig(save_path, dpi=150, bbox_inches="tight",
                    facecolor=fig.get_facecolor())
        plt.close(fig)
        return None

    return fig


# ---------------------------------------------------------------------------
# Attention flow diagrams
# ---------------------------------------------------------------------------

def plot_attention_flow(
    attention_weights: List[Union[torch.Tensor, np.ndarray]],
    tokens: Optional[List[str]] = None,
    save_path: Optional[str] = None,
    aggregation: str = "mean",
    threshold: float = 0.1,
    figsize: Tuple[int, int] = (14, 10),
) -> Optional[Any]:
    """Plot aggregated attention flow across all layers and heads.

    Creates a diagram showing how information propagates through the
    network by aggregating (mean or max) attention across heads and
    visualizing the strongest flows between positions.

    Parameters
    ----------
    attention_weights : list[Tensor or ndarray]
        One tensor per layer, each of shape ``(batch, n_head, seq, seq)``.
    tokens : list[str] or None
        Token labels.
    save_path : str or None
        Output file path.
    aggregation : str
        ``"mean"`` or ``"max"`` across heads.
    threshold : float
        Minimum attention weight to draw a flow line.
    figsize : tuple[int, int]
        Figure size.

    Returns
    -------
    matplotlib.figure.Figure or None
    """
    if not _HAS_MPL:
        raise ImportError("matplotlib is required for plotting.")

    if len(attention_weights) == 0:
        raise ValueError("attention_weights list is empty.")

    # Aggregate across layers and heads
    n_layers = len(attention_weights)

    # First layer's shape for sizing
    w0 = _to_numpy(attention_weights[0])
    if w0.ndim == 4:
        w0 = w0[0]  # Drop batch dim

    seq_len = w0.shape[-1]
    if tokens is None:
        tokens = [str(i) for i in range(seq_len)]
    else:
        tokens = tokens[:seq_len]

    max_display = 32
    if seq_len > max_display:
        tokens = tokens[:max_display]
        seq_len = max_display

    # Compute per-layer aggregated attention
    layer_attns: List[np.ndarray] = []
    for w in attention_weights:
        w = _to_numpy(w)
        if w.ndim == 4:
            w = w[0]
        if w.shape[-1] > seq_len:
            w = w[..., :seq_len, :seq_len]

        if aggregation == "mean":
            agg = w.mean(axis=0)  # (seq, seq)
        elif aggregation == "max":
            agg = w.max(axis=0)
        else:
            raise ValueError(f"aggregation must be 'mean' or 'max', got '{aggregation}'")
        layer_attns.append(agg)

    # Overall flow: mean across layers
    overall_flow = np.stack(layer_attns, axis=0).mean(axis=0)  # (seq, seq)

    # Create flow diagram
    fig, ax = plt.subplots(figsize=figsize)
    fig.patch.set_facecolor("#0A0A1A")
    ax.set_facecolor("#0A0A1A")

    # Layout: positions on a circle
    center_x, center_y = 0.5, 0.5
    layout_radius = 0.35

    positions: List[Tuple[float, float]] = []
    for i in range(seq_len):
        angle = 2 * math.pi * i / seq_len - math.pi / 2
        px = center_x + layout_radius * math.cos(angle)
        py = center_y + layout_radius * math.sin(angle)
        positions.append((px, py))

    # Draw flow lines (strongest attention connections)
    drawn = 0
    max_lines = min(seq_len * 3, 100)
    flat_indices = np.argsort(overall_flow.flatten())[::-1]

    for flat_idx in flat_indices:
        if drawn >= max_lines:
            break
        src, dst = np.unravel_index(flat_idx, overall_flow.shape)
        weight = overall_flow[src, dst]
        if weight < threshold or src == dst:
            continue

        x1, y1 = positions[src]
        x2, y2 = positions[dst]
        alpha = min(1.0, weight * 3)
        lw = 0.3 + weight * 2

        ax.annotate(
            "",
            xy=(x2, y2), xytext=(x1, y1),
            arrowprops=dict(
                arrowstyle="->",
                color="gold",
                lw=lw,
                alpha=alpha,
                connectionstyle="arc3,rad=0.1",
            ),
        )
        drawn += 1

    # Draw position nodes
    for i, (px, py) in enumerate(positions):
        circle = plt.Circle(
            (px, py), 0.015,
            facecolor="#4A90D9", edgecolor="white",
            linewidth=0.5, zorder=5,
        )
        ax.add_patch(circle)
        # Token label (abbreviated)
        label = tokens[i][:6] if len(tokens[i]) > 6 else tokens[i]
        offset_x = 0.03 if px > center_x else -0.03
        ha = "left" if px > center_x else "right"
        ax.text(
            px + offset_x, py, label,
            fontsize=5, color="white", ha=ha, va="center",
        )

    ax.set_xlim(-0.05, 1.05)
    ax.set_ylim(-0.05, 1.05)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(
        f"Attention Flow — {n_layers} Layers, {aggregation} aggregation\n"
        f"({drawn} connections above threshold {threshold})",
        fontsize=12, color="white", fontweight="bold",
    )

    plt.tight_layout()

    if save_path:
        Path(save_path).parent.mkdir(parents=True, exist_ok=True)
        plt.savefig(save_path, dpi=150, bbox_inches="tight",
                    facecolor=fig.get_facecolor())
        plt.close(fig)
        return None

    return fig


# ---------------------------------------------------------------------------
# Head specialization analysis
# ---------------------------------------------------------------------------

@dataclass
class SymmetrySample:
    """A sample with known symmetry properties for head analysis."""
    input_ids: torch.Tensor
    symmetry_type: str
    description: str = ""


def analyze_head_specialization(
    model: "nn.Module",
    dataset: List[Dict[str, Any]],
    tokenizer: Any,
    num_samples: int = 100,
    device: Optional[torch.device] = None,
    symmetry_types: Optional[List[str]] = None,
) -> Dict[str, Dict[str, float]]:
    """Analyze which attention heads specialize in which symmetries.

    Runs the model on samples with known symmetry properties and measures
    which attention heads show the strongest activation patterns for each
    symmetry type.

    Parameters
    ----------
    model : torch.nn.Module
        The transformer model.
    dataset : list[dict]
        List of samples, each with ``"text"`` and ``"symmetry_type"`` keys.
    tokenizer : Any
        Tokenizer with ``__call__`` or ``encode`` method.
    num_samples : int
        Maximum samples to process per symmetry type.
    device : torch.device or None
        Device to run on. ``None`` → auto-select.
    symmetry_types : list[str] or None
        Symmetry categories to analyze. ``None`` → auto-detect from dataset.

    Returns
    -------
    dict[str, dict[str, float]]
        Mapping ``symmetry_type -> {head_label -> activation_score}``.
        Head labels are ``"L{layer}_H{head}"``.
    """
    if not _HAS_TORCH:
        raise ImportError("PyTorch is required.")

    if device is None:
        device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

    model = model.to(device)
    model.eval()

    if symmetry_types is None:
        symmetry_types = sorted(set(
            s.get("symmetry_type", "unknown") for s in dataset
        ))

    # Collect samples by symmetry type
    samples_by_type: Dict[str, List[str]] = defaultdict(list)
    for sample in dataset:
        st = sample.get("symmetry_type", "unknown")
        if st in symmetry_types:
            samples_by_type[st].append(sample.get("text", ""))

    # Results accumulator
    head_scores: Dict[str, Dict[str, List[float]]] = {
        st: defaultdict(list) for st in symmetry_types
    }

    extractor = AttentionExtractor(model)
    extractor.register_hooks()

    try:
        for sym_type in symmetry_types:
            texts = samples_by_type[sym_type][:num_samples]

            for text in texts:
                # Tokenize
                if hasattr(tokenizer, "__call__"):
                    encoded = tokenizer(
                        text, return_tensors="pt",
                        truncation=True, max_length=256,
                    )
                    input_ids = encoded["input_ids"].to(device)
                elif hasattr(tokenizer, "encode"):
                    ids = tokenizer.encode(text)
                    input_ids = torch.tensor([ids[:256]], device=device)
                else:
                    raise TypeError("tokenizer must be callable or have encode()")

                if input_ids.numel() == 0:
                    continue

                attentions = extractor.extract(input_ids)

                if len(attentions) == 0:
                    continue

                # For each layer/head, compute mean attention entropy
                # Low entropy = focused attention = strong specialization signal
                for layer_idx, attn in enumerate(attentions):
                    if attn.ndim == 4:
                        attn = attn[0]  # (n_head, seq, seq)

                    n_heads = attn.shape[0]
                    for h in range(n_heads):
                        head_attn = attn[h].numpy()  # (seq, seq)
                        # Avoid log(0)
                        head_attn = np.clip(head_attn, 1e-10, 1.0)

                        # Entropy: lower = more specialized/focused
                        entropy = -(head_attn * np.log(head_attn)).sum(axis=-1).mean()
                        # Max attention as focus measure
                        max_attn = head_attn.max(axis=-1).mean()

                        # Combined specialization score
                        score = max_attn / (1.0 + entropy)

                        head_label = f"L{layer_idx}_H{h}"
                        head_scores[sym_type][head_label].append(float(score))
    finally:
        extractor.remove_hooks()

    # Average scores
    result: Dict[str, Dict[str, float]] = {}
    for sym_type in symmetry_types:
        result[sym_type] = {}
        for head_label, scores in head_scores[sym_type].items():
            if scores:
                result[sym_type][head_label] = float(np.mean(scores))

    return result


def plot_head_specialization(
    specialization_data: Dict[str, Dict[str, float]],
    save_path: Optional[str] = None,
    figsize: Tuple[int, int] = (14, 10),
) -> Optional[Any]:
    """Visualize head specialization as a heatmap.

    Rows = attention heads (layer_head format), Columns = symmetry types,
    Color intensity = activation score.

    Parameters
    ----------
    specialization_data : dict[str, dict[str, float]]
        Output from :func:`analyze_head_specialization`.
    save_path : str or None
        Output file path.
    figsize : tuple[int, int]
        Figure size.

    Returns
    -------
    matplotlib.figure.Figure or None
    """
    if not _HAS_MPL:
        raise ImportError("matplotlib is required for plotting.")

    if not specialization_data:
        raise ValueError("specialization_data is empty.")

    # Build matrix
    sym_types = sorted(specialization_data.keys())

    # Collect all head labels
    all_heads: set = set()
    for scores in specialization_data.values():
        all_heads.update(scores.keys())

    # Sort heads by layer then head
    def _sort_key(h: str) -> Tuple[int, int]:
        """Parse head label like 'L3_H7' into (3, 7) for sorting."""
        try:
            # Format: L{layer}_H{head}
            parts = h.split("_")
            layer = int(parts[0].replace("L", ""))
            head = int(parts[1].replace("H", ""))
            return (layer, head)
        except (IndexError, ValueError):
            return (0, 0)

    all_heads_sorted = sorted(all_heads, key=_sort_key)

    # Build matrix
    matrix = np.zeros((len(all_heads_sorted), len(sym_types)))
    for j, sym in enumerate(sym_types):
        for i, head in enumerate(all_heads_sorted):
            matrix[i, j] = specialization_data[sym].get(head, 0.0)

    # Normalize per column
    for j in range(matrix.shape[1]):
        col_max = matrix[:, j].max()
        if col_max > 0:
            matrix[:, j] /= col_max

    fig, ax = plt.subplots(figsize=figsize)
    fig.patch.set_facecolor("#0A0A1A")

    im = ax.imshow(
        matrix,
        cmap=FIRE_CMAP or "hot",
        aspect="auto",
        interpolation="nearest",
    )

    ax.set_xticks(range(len(sym_types)))
    ax.set_xticklabels(sym_types, rotation=45, ha="right",
                       fontsize=10, color="white")

    # Show subset of head labels
    n_heads = len(all_heads_sorted)
    tick_step = max(1, n_heads // 20)
    ax.set_yticks(range(0, n_heads, tick_step))
    ax.set_yticklabels(
        [all_heads_sorted[i] for i in range(0, n_heads, tick_step)],
        fontsize=7, color="white",
    )

    ax.set_xlabel("Symmetry Type", fontsize=12, color="white")
    ax.set_ylabel("Attention Head", fontsize=12, color="white")
    ax.set_title(
        "Head Specialization Analysis",
        fontsize=14, color="white", fontweight="bold",
    )
    ax.tick_params(colors="white")
    ax.set_facecolor("#0A0A1A")

    cbar = plt.colorbar(im, ax=ax, shrink=0.8)
    cbar.set_label("Normalized Activation", color="white", fontsize=10)
    cbar.ax.yaxis.set_tick_params(color="white")
    plt.setp(plt.getp(cbar.ax.axes, "yticklabels"), color="white")

    plt.tight_layout()

    if save_path:
        Path(save_path).parent.mkdir(parents=True, exist_ok=True)
        plt.savefig(save_path, dpi=150, bbox_inches="tight",
                    facecolor=fig.get_facecolor())
        plt.close(fig)
        return None

    return fig


# ---------------------------------------------------------------------------
# Layer-wise attention analysis
# ---------------------------------------------------------------------------

def plot_attention_evolution(
    attention_weights: List[Union[torch.Tensor, np.ndarray]],
    tokens: Optional[List[str]] = None,
    head_idx: int = 0,
    save_path: Optional[str] = None,
    figsize_per_layer: int = 3,
) -> Optional[Any]:
    """Show how attention patterns evolve across layers for one head.

    Parameters
    ----------
    attention_weights : list[Tensor or ndarray]
        One tensor per layer.
    tokens : list[str] or None
        Token labels.
    head_idx : int
        Which head to visualize.
    save_path : str or None
        Output file path.
    figsize_per_layer : int
        Size per subplot.

    Returns
    -------
    matplotlib.figure.Figure or None
    """
    if not _HAS_MPL:
        raise ImportError("matplotlib is required.")

    n_layers = len(attention_weights)
    cols = min(n_layers, 4)
    rows = math.ceil(n_layers / cols)

    fig, axes = plt.subplots(
        rows, cols,
        figsize=(cols * figsize_per_layer, rows * figsize_per_layer),
        squeeze=False,
    )
    fig.patch.set_facecolor("#0A0A1A")

    for layer_idx, w in enumerate(attention_weights):
        r, c = divmod(layer_idx, cols)
        ax = axes[r][c]

        w_2d = _normalize_to_2d(w, head_idx)
        max_seq = 48
        if w_2d.shape[0] > max_seq:
            w_2d = w_2d[:max_seq, :max_seq]

        im = ax.imshow(
            w_2d,
            cmap=SACRED_CMAP or "viridis",
            aspect="auto",
            interpolation="nearest",
        )
        ax.set_title(f"Layer {layer_idx}", fontsize=10,
                     color="white", fontweight="bold")
        ax.set_facecolor("#0A0A1A")
        ax.tick_params(colors="white", labelsize=4)

    # Hide unused
    for i in range(n_layers, rows * cols):
        r, c = divmod(i, cols)
        axes[r][c].axis("off")

    fig.suptitle(
        f"Attention Evolution — Head {head_idx}",
        fontsize=14, color="white", fontweight="bold",
    )
    plt.tight_layout()

    if save_path:
        Path(save_path).parent.mkdir(parents=True, exist_ok=True)
        plt.savefig(save_path, dpi=150, bbox_inches="tight",
                    facecolor=fig.get_facecolor())
        plt.close(fig)
        return None

    return fig


# ---------------------------------------------------------------------------
# Generation animation
# ---------------------------------------------------------------------------

def create_generation_animation(
    model: "nn.Module",
    tokenizer: Any,
    seed_sequence: str,
    max_tokens: int = 50,
    save_path: Optional[str] = None,
    device: Optional[torch.device] = None,
    head_idx: int = 0,
    layer_idx: Optional[int] = None,
) -> List[str]:
    """Create a step-by-step animation of attention during generation.

    Generates tokens autoregressively, capturing attention at each step,
    and saves frames as individual image files.

    Parameters
    ----------
    model : torch.nn.Module
        The transformer model.
    tokenizer : Any
        Tokenizer.
    seed_sequence : str
        Prompt text to start generation.
    max_tokens : int
        Number of new tokens to generate.
    save_path : str or None
        Directory to save frames. If ``None``, uses ``./gen_frames/``.
    device : torch.device or None
        Computation device.
    head_idx : int
        Which attention head to visualize.
    layer_idx : int or None
        Which layer to visualize. ``None`` → last layer.

    Returns
    -------
    list[str]
        Paths to all generated frame files.
    """
    if not _HAS_TORCH or not _HAS_MPL:
        raise ImportError("PyTorch and matplotlib are required.")

    if device is None:
        device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

    if save_path is None:
        save_path = "./gen_frames"

    frame_dir = Path(save_path)
    frame_dir.mkdir(parents=True, exist_ok=True)

    # Clear existing frames
    for f in frame_dir.glob("frame_*.png"):
        f.unlink()

    # Tokenize seed
    if hasattr(tokenizer, "__call__"):
        encoded = tokenizer(seed_sequence, return_tensors="pt")
        input_ids = encoded["input_ids"].to(device)
    elif hasattr(tokenizer, "encode"):
        ids = tokenizer.encode(seed_sequence)
        input_ids = torch.tensor([ids], device=device)
    else:
        raise TypeError("tokenizer must be callable or have encode()")

    model = model.to(device)
    model.eval()

    generated_tokens: List[str] = []
    frame_files: List[str] = []

    # Try to get vocab for decoding
    if hasattr(tokenizer, "convert_ids_to_tokens"):
        decode_fn = tokenizer.convert_ids_to_tokens
    elif hasattr(tokenizer, "decode"):
        def decode_fn(ids):
            if isinstance(ids, int):
                return tokenizer.decode([ids])
            return [tokenizer.decode([i]) for i in ids]
    else:
        decode_fn = lambda x: str(x) if isinstance(x, int) else [str(i) for i in x]

    extractor = AttentionExtractor(model)
    extractor.register_hooks()

    try:
        for step in range(max_tokens):
            with torch.no_grad():
                attentions = extractor.extract(input_ids)

            if len(attentions) == 0:
                warnings.warn(f"No attention captured at step {step}")
                break

            # Select layer
            if layer_idx is not None:
                li = min(layer_idx, len(attentions) - 1)
            else:
                li = len(attentions) - 1

            attn = attentions[li]  # (batch, n_head, seq, seq)
            if attn.ndim == 4:
                attn = attn[0]  # (n_head, seq, seq)

            h = min(head_idx, attn.shape[0] - 1)
            head_attn = _to_numpy(attn[h])  # (seq, seq)

            # Get token labels
            seq_ids = input_ids[0].cpu().tolist()
            try:
                token_labels = decode_fn(seq_ids)
                if isinstance(token_labels, str):
                    token_labels = list(token_labels)
            except Exception:
                token_labels = [str(tid) for tid in seq_ids]

            # Truncate for display
            max_display = 40
            display_len = min(len(token_labels), max_display)
            display_labels = token_labels[-display_len:]
            display_attn = head_attn[-display_len:, -display_len:]

            # Create frame
            fig, ax = plt.subplots(figsize=(8, 6))
            fig.patch.set_facecolor("#0A0A1A")

            im = ax.imshow(
                display_attn,
                cmap=SACRED_CMAP or "viridis",
                aspect="auto",
                interpolation="nearest",
            )

            ax.set_xticks(range(display_len))
            ax.set_yticks(range(display_len))
            ax.set_xticklabels(display_labels, rotation=45, ha="right",
                               fontsize=5, color="white")
            ax.set_yticklabels(display_labels, fontsize=5, color="white")
            ax.set_title(
                f"Generation Step {step + 1}/{max_tokens} — "
                f"Layer {li}, Head {h}\n"
                f"Sequence: {''.join(token_labels[-30:])}",
                fontsize=9, color="white", fontweight="bold",
            )
            ax.set_facecolor("#0A0A1A")
            ax.tick_params(colors="white")

            plt.colorbar(im, ax=ax, shrink=0.7).set_label(
                "Weight", color="white",
            )

            frame_file = str(frame_dir / f"frame_{step:04d}.png")
            plt.savefig(frame_file, dpi=120, bbox_inches="tight",
                        facecolor=fig.get_facecolor())
            plt.close(fig)
            frame_files.append(frame_file)

            # Generate next token
            with torch.no_grad():
                outputs = model(input_ids)
                if hasattr(outputs, "logits"):
                    logits = outputs.logits
                elif isinstance(outputs, tuple):
                    logits = outputs[0]
                else:
                    logits = outputs

                next_token_logits = logits[0, -1, :]
                probs = torch.softmax(next_token_logits, dim=-1)
                next_token = torch.multinomial(probs, num_samples=1)

            # Append and continue
            input_ids = torch.cat([input_ids, next_token.unsqueeze(0)], dim=1)

            # Prevent infinite loops on EOS
            if hasattr(tokenizer, "eos_token_id") and tokenizer.eos_token_id is not None:
                if next_token.item() == tokenizer.eos_token_id:
                    break

    finally:
        extractor.remove_hooks()

    return frame_files


def frames_to_gif(
    frame_files: List[str],
    output_path: str,
    duration: int = 500,
) -> str:
    """Convert a list of frame images to an animated GIF.

    Parameters
    ----------
    frame_files : list[str]
        Ordered list of frame image paths.
    output_path : str
        Output GIF file path.
    duration : int
        Frame duration in milliseconds.

    Returns
    -------
    str
        The output file path.
    """
    try:
        from PIL import Image
    except ImportError:
        raise ImportError("PIL is required for GIF creation.")

    if not frame_files:
        raise ValueError("frame_files is empty.")

    images = [Image.open(f) for f in sorted(frame_files)]
    output_path = str(output_path)

    images[0].save(
        output_path,
        save_all=True,
        append_images=images[1:],
        duration=duration,
        loop=0,
        optimize=True,
    )

    return output_path


# ---------------------------------------------------------------------------
# Utility helpers
# ---------------------------------------------------------------------------

def _to_numpy(tensor: Union[torch.Tensor, np.ndarray]) -> np.ndarray:
    """Convert a PyTorch tensor to numpy array."""
    if _HAS_TORCH and isinstance(tensor, torch.Tensor):
        return tensor.detach().cpu().numpy()
    return np.asarray(tensor)


def _normalize_to_2d(
    attention: Union[torch.Tensor, np.ndarray],
    head_idx: int = 0,
) -> np.ndarray:
    """Normalize attention tensor to 2D (seq, seq)."""
    w = _to_numpy(attention)

    if w.ndim == 4:
        # (batch, n_head, seq, seq) → (seq, seq)
        w = w[0, head_idx]
    elif w.ndim == 3:
        # (n_head, seq, seq) → (seq, seq)
        w = w[head_idx]
    elif w.ndim == 2:
        pass  # Already (seq, seq)
    elif w.ndim == 1:
        raise ValueError(f"Attention cannot be 1D. Got shape {w.shape}")
    else:
        raise ValueError(f"Unexpected attention shape: {w.shape}")

    return w


def compute_attention_entropy(
    attention_weights: Union[torch.Tensor, np.ndarray],
    axis: int = -1,
) -> np.ndarray:
    """Compute entropy of attention distributions.

    Low entropy = focused/selective attention.
    High entropy = diffuse/broad attention.

    Parameters
    ----------
    attention_weights : Tensor or ndarray
        Attention weights (last dimension should sum to ~1).
    axis : int
        Axis along which to compute entropy.

    Returns
    -------
    ndarray
        Entropy values.
    """
    w = _to_numpy(attention_weights)
    w = np.clip(w, 1e-10, 1.0)
    return -(w * np.log(w)).sum(axis=axis)


def compute_head_diversity(
    attention_weights: List[Union[torch.Tensor, np.ndarray]],
) -> Dict[str, float]:
    """Compute diversity score for each attention head.

    Measures how different each head's attention pattern is from others
    in the same layer using KL divergence.

    Parameters
    ----------
    attention_weights : list[Tensor or ndarray]
        One tensor per layer, shape ``(batch, n_head, seq, seq)``.

    Returns
    -------
    dict[str, float]
        ``"L{l}_H{h}" -> diversity_score``.
    """
    result: Dict[str, float] = {}

    for layer_idx, w in enumerate(attention_weights):
        w_np = _to_numpy(w)
        if w_np.ndim == 4:
            w_np = w_np[0]  # Drop batch

        n_heads = w_np.shape[0]
        # Average attention pattern per head
        head_patterns = w_np.mean(axis=(1, 2))  # (n_head, seq)

        for h in range(n_heads):
            # KL divergence from uniform
            p = np.clip(head_patterns[h], 1e-10, 1.0)
            uniform = np.ones_like(p) / len(p)
            kl = (p * (np.log(p) - np.log(uniform))).sum()
            result[f"L{layer_idx}_H{h}"] = float(kl)

    return result


# ---------------------------------------------------------------------------
# CLI / self-test
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    print("Attention Visualization Toolkit - Self Test")
    print("=" * 50)

    # Test with synthetic data
    np.random.seed(42)

    batch, n_heads, seq_len, n_layers = 1, 8, 16, 4

    # Create synthetic attention weights
    synthetic_attentions = []
    for _ in range(n_layers):
        w = np.random.dirichlet(np.ones(seq_len), size=(batch, n_heads, seq_len))
        synthetic_attentions.append(w)

    tokens = [f"t{i}" for i in range(seq_len)]

    out_dir = Path("./test_attention_output")
    out_dir.mkdir(exist_ok=True)

    # Test heatmap
    fig = plot_attention_heatmap(
        synthetic_attentions[0], tokens=tokens,
        layer_idx=0, head_idx=2,
        save_path=str(out_dir / "heatmap_single.png"),
    )
    print(f"  ✓ Single heatmap saved")

    # Test all heads
    fig = plot_all_heads(
        synthetic_attentions[0], tokens=tokens,
        layer_idx=0,
        save_path=str(out_dir / "all_heads.png"),
    )
    print(f"  ✓ All heads grid saved")

    # Test attention flow
    fig = plot_attention_flow(
        synthetic_attentions, tokens=tokens,
        save_path=str(out_dir / "attention_flow.png"),
    )
    print(f"  ✓ Attention flow saved")

    # Test evolution
    fig = plot_attention_evolution(
        synthetic_attentions, tokens=tokens,
        head_idx=0,
        save_path=str(out_dir / "attention_evolution.png"),
    )
    print(f"  ✓ Attention evolution saved")

    # Test specialization data (synthetic)
    spec_data = {
        "D6": {f"L{l}_H{h}": np.random.random() for l in range(n_layers) for h in range(n_heads)},
        "D5": {f"L{l}_H{h}": np.random.random() for l in range(n_layers) for h in range(n_heads)},
        "golden_ratio": {f"L{l}_H{h}": np.random.random() for l in range(n_layers) for h in range(n_heads)},
        "radial": {f"L{l}_H{h}": np.random.random() for l in range(n_layers) for h in range(n_heads)},
    }
    fig = plot_head_specialization(
        spec_data,
        save_path=str(out_dir / "head_specialization.png"),
    )
    print(f"  ✓ Head specialization heatmap saved")

    print(f"\nAll test outputs written to: {out_dir.absolute()}")
