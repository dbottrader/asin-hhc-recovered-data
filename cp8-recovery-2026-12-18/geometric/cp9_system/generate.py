"""
Generation and Inference Script
===============================
Interactive and batch generation of sacred geometry glyph sequences
using the CP8/CP9 transformer model.

Subcommands:
    generate    Single sequence generation with configurable parameters
    interactive REPL loop for interactive exploration
    batch       Batch generation from a file of seed prompts

(c) CP8/CP9 Sacred Geometry Transformer System
"""

from __future__ import annotations

import argparse
import json
import math
import os
import sys
import time
import warnings
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple, Union

import numpy as np

# PyTorch imports with graceful fallback
try:
    import torch
    import torch.nn as nn
    import torch.nn.functional as F
    _HAS_TORCH = True
except ImportError:
    _HAS_TORCH = False
    torch = None  # type: ignore[assignment]
    nn = None  # type: ignore[assignment]
    F = None  # type: ignore[assignment]

# Try to import the local geometric renderer
try:
    from geometric_renderer import SacredGeometryRenderer, PHI
    _HAS_RENDERER = True
except ImportError:
    _HAS_RENDERER = False
    PHI = (1 + 5 ** 0.5) / 2

# Try to import local visualization
try:
    from visualize_attention import (
        AttentionExtractor,
        plot_attention_heatmap,
        create_generation_animation,
    )
    _HAS_VIZ = True
except ImportError:
    _HAS_VIZ = False


# ---------------------------------------------------------------------------
# Token vocabulary
# ---------------------------------------------------------------------------

# Sacred geometry glyph vocabulary
GLYPH_TOKENS: List[str] = [
    "<PAD>", "<UNK>", "<BOS>", "<EOS>", "<SEP>",
    "seed", "flower", "fruit", "metatron", "sri_yantra",
    "tree_of_life", "golden_spiral", "torus", "merkaba",
    "platonic_tetrahedron", "platonic_cube", "platonic_octahedron",
    "platonic_dodecahedron", "platonic_icosahedron",
    "circle", "triangle", "square", "hexagon", "pentagon",
    " vesica_piscis", "egg_of_life", "tree_of_life_complete",
    "mandala_8", "mandala_12", "mandala_16", "mandala_24",
    "spiral_archimedean", "spiral_logarithmic", "spiral_fermat",
    "lattice_square", "lattice_hex", "lattice_triangular",
    "star_5", "star_6", "star_7", "star_8",
    "phi_gauge", "sqrt2_gauge", "sqrt3_gauge",
    "point", "line", "arc", "bezier",
    "group_begin", "group_end", "transform_rotate", "transform_scale",
    "color_gold", "color_blue", "color_red", "color_green",
    "color_violet", "color_white",
    "layer_bg", "layer_fg", "layer_overlay",
    "bindu", "chakra_root", "chakra_sacral", "chakra_solar",
    "chakra_heart", "chakra_throat", "chakra_third_eye", "chakra_crown",
    "zodiac_aries", "zodiac_taurus", "zodiac_gemini", "zodiac_cancer",
    "zodiac_leo", "zodiac_virgo", "zodiac_libra", "zodiac_scorpio",
    "zodiac_sagittarius", "zodiac_capricorn", "zodiac_aquarius", "zodiac_pisces",
    "element_fire", "element_water", "element_air", "element_earth",
    "solfeggio_396", "solfeggio_417", "solfeggio_528",
    "solfeggio_639", "solfeggio_741", "solfeggio_852",
    "ratio_phi", "ratio_sqrt2", "ratio_sqrt3", "ratio_e",
    "symmetry_d6", "symmetry_d5", "symmetry_d4", "symmetry_d3",
    "symmetry_c_inf", "symmetry_reflection",
    "construct_compass", "construct_straightedge", "construct_bisect",
]

# Build token <-> id mappings
TOKEN_TO_ID: Dict[str, int] = {t: i for i, t in enumerate(GLYPH_TOKENS)}
ID_TO_TOKEN: Dict[int, str] = {i: t for i, t in enumerate(GLYPH_TOKENS)}

VOCAB_SIZE = len(GLYPH_TOKENS)


def encode_tokens(tokens: List[str]) -> List[int]:
    """Encode a list of token strings to IDs."""
    return [TOKEN_TO_ID.get(t, TOKEN_TO_ID["<UNK>"]) for t in tokens]


def decode_tokens(ids: List[int]) -> List[str]:
    """Decode a list of token IDs to strings."""
    return [ID_TO_TOKEN.get(i, "<UNK>") for i in ids]


def tokenize_text(text: str) -> List[str]:
    """Simple tokenizer: split on whitespace and punctuation."""
    import re
    text = text.lower().strip()
    # Split on non-alphanumeric (keep internal underscores and hyphens)
    tokens = re.findall(r"[a-z][a-z0-9_]*", text)
    return tokens if tokens else ["<BOS>"]


# ---------------------------------------------------------------------------
# Simple transformer model definition (for standalone use)
# ---------------------------------------------------------------------------

class SimpleSACREDTransformer(nn.Module):
    """A minimal transformer for sacred geometry glyph generation.

    This model can be used standalone or as a reference architecture.
    In production, it would be replaced by the full CP9 checkpoint.

    Parameters
    ----------
    vocab_size : int
        Size of the glyph vocabulary.
    d_model : int
        Embedding dimension.
    n_layers : int
        Number of transformer layers.
    n_heads : int
        Number of attention heads.
    d_ff : int
        Feedforward hidden dimension.
    max_seq_len : int
        Maximum sequence length.
    dropout : float
        Dropout rate.
    """

    def __init__(
        self,
        vocab_size: int = VOCAB_SIZE,
        d_model: int = 256,
        n_layers: int = 6,
        n_heads: int = 8,
        d_ff: int = 512,
        max_seq_len: int = 512,
        dropout: float = 0.1,
    ) -> None:
        if not _HAS_TORCH:
            raise ImportError("PyTorch is required.")

        super().__init__()
        self.vocab_size = vocab_size
        self.d_model = d_model
        self.n_layers = n_layers
        self.n_heads = n_heads
        self.max_seq_len = max_seq_len

        self.token_embedding = nn.Embedding(vocab_size, d_model)
        self.position_embedding = nn.Embedding(max_seq_len, d_model)

        # Geometry-aware rotary positional encoding
        self.register_buffer(
            "rope_freqs",
            self._compute_rope_frequencies(d_model, n_heads, max_seq_len),
        )

        self.layers = nn.ModuleList([
            SACREDTransformerLayer(d_model, n_heads, d_ff, dropout)
            for _ in range(n_layers)
        ])

        self.norm = nn.LayerNorm(d_model)
        self.lm_head = nn.Linear(d_model, vocab_size, bias=False)

        # Tie weights
        self.lm_head.weight = self.token_embedding.weight

        self._init_weights()

    def _compute_rope_frequencies(
        self, d_model: int, n_heads: int, max_len: int,
    ) -> torch.Tensor:
        """Compute RoPE (Rotary Position Embedding) frequency tensor.

        Returns tensor of shape ``(max_len, head_dim // 2)``.
        """
        head_dim = d_model // n_heads
        inv_freq = 1.0 / (
            10000 ** (torch.arange(0, head_dim, 2).float() / head_dim)
        )
        pos = torch.arange(max_len, dtype=torch.float32)
        freqs = torch.einsum("i,j->ij", pos, inv_freq)
        # Shape: (max_len, head_dim // 2)
        return freqs

    def _init_weights(self) -> None:
        """Initialize with small random values."""
        for p in self.parameters():
            if p.dim() > 1:
                nn.init.xavier_uniform_(p)

    def forward(
        self,
        input_ids: torch.Tensor,
        past_key_values: Optional[List[Tuple[torch.Tensor, torch.Tensor]]] = None,
        output_attentions: bool = False,
    ) -> Any:
        """Forward pass.

        Parameters
        ----------
        input_ids : torch.Tensor
            Token IDs of shape ``(batch, seq_len)``.
        past_key_values : list or None
            Cached KV states for autoregressive generation.
        output_attentions : bool
            Whether to return attention weights.

        Returns
        -------
        SimpleLMOutput
            Output object with ``logits`` and optional ``attentions``.
        """
        batch_size, seq_len = input_ids.shape
        device = input_ids.device

        # Embeddings
        tok_emb = self.token_embedding(input_ids)
        pos_ids = torch.arange(seq_len, device=device).unsqueeze(0)
        pos_emb = self.position_embedding(pos_ids)

        x = tok_emb + pos_emb

        # Transformer layers
        all_attentions = [] if output_attentions else None

        past_kv = past_key_values or [None] * self.n_layers

        for i, layer in enumerate(self.layers):
            x, attn = layer(
                x,
                rope_freqs=self.rope_freqs[:seq_len],
                past_key_value=past_kv[i],
                output_attentions=output_attentions,
            )
            if output_attentions and attn is not None:
                all_attentions.append(attn)

        x = self.norm(x)
        logits = self.lm_head(x)

        # Wrap in a simple namespace object
        output = SimpleLMOutput(logits=logits, attentions=all_attentions)
        return output


class SimpleLMOutput:
    """Simple output container mimicking HuggingFace-style outputs."""

    def __init__(
        self,
        logits: torch.Tensor,
        attentions: Optional[List[torch.Tensor]] = None,
    ) -> None:
        self.logits = logits
        self.attentions = attentions


class SACREDTransformerLayer(nn.Module):
    """A single transformer layer with multi-head attention and feedforward."""

    def __init__(
        self,
        d_model: int,
        n_heads: int,
        d_ff: int,
        dropout: float = 0.1,
    ) -> None:
        super().__init__()
        self.d_model = d_model
        self.n_heads = n_heads
        self.head_dim = d_model // n_heads

        self.q_proj = nn.Linear(d_model, d_model)
        self.k_proj = nn.Linear(d_model, d_model)
        self.v_proj = nn.Linear(d_model, d_model)
        self.o_proj = nn.Linear(d_model, d_model)

        self.norm1 = nn.LayerNorm(d_model)
        self.norm2 = nn.LayerNorm(d_model)

        self.ff = nn.Sequential(
            nn.Linear(d_model, d_ff),
            nn.GELU(),
            nn.Dropout(dropout),
            nn.Linear(d_ff, d_model),
        )

        self.dropout = nn.Dropout(dropout)
        self._dpr_scale = nn.Parameter(torch.tensor(1.0))

    def forward(
        self,
        x: torch.Tensor,
        rope_freqs: Optional[torch.Tensor] = None,
        past_key_value: Optional[Tuple[torch.Tensor, torch.Tensor]] = None,
        output_attentions: bool = False,
    ) -> Tuple[torch.Tensor, Optional[torch.Tensor]]:
        """Layer forward pass.

        Parameters
        ----------
        x : torch.Tensor
            Input of shape ``(batch, seq, d_model)``.
        rope_freqs : Tensor or None
            Precomputed RoPE frequency tensor.
        past_key_value : tuple or None
            Cached (key, value) tensors.
        output_attentions : bool
            Whether to return attention weights.

        Returns
        -------
        tuple
            ``(output, attention_weights)``.
        """
        batch, seq_len, _ = x.shape

        # Pre-norm
        x_norm = self.norm1(x)

        # Project
        q = self.q_proj(x_norm)
        k = self.k_proj(x_norm)
        v = self.v_proj(x_norm)

        # Reshape for multi-head
        q = q.view(batch, seq_len, self.n_heads, self.head_dim).transpose(1, 2)
        k = k.view(batch, seq_len, self.n_heads, self.head_dim).transpose(1, 2)
        v = v.view(batch, seq_len, self.n_heads, self.head_dim).transpose(1, 2)

        # Apply RoPE
        if rope_freqs is not None:
            q = self._apply_rope(q, rope_freqs)
            k = self._apply_rope(k, rope_freqs)

        # KV cache
        if past_key_value is not None:
            past_k, past_v = past_key_value
            k = torch.cat([past_k, k], dim=2)
            v = torch.cat([past_v, v], dim=2)

        # Scaled dot-product attention
        scale = (self.head_dim ** -0.5) * torch.abs(self._dpr_scale)
        scores = torch.matmul(q, k.transpose(-2, -1)) * scale

        # Causal mask
        kv_len = k.shape[2]
        mask = torch.triu(
            torch.ones(seq_len, kv_len, device=x.device), diagonal=1
        ).bool()
        scores = scores.masked_fill(mask.unsqueeze(0).unsqueeze(0), float("-inf"))

        attn_weights = F.softmax(scores, dim=-1)
        attn_weights = self.dropout(attn_weights)

        out = torch.matmul(attn_weights, v)
        out = out.transpose(1, 2).contiguous().view(batch, seq_len, self.d_model)
        out = self.o_proj(out)

        # Residual + FF
        x = x + self.dropout(out)
        x = x + self.ff(self.norm2(x))

        if output_attentions:
            return x, attn_weights
        return x, None

    def _apply_rope(
        self, x: torch.Tensor, freqs: torch.Tensor,
    ) -> torch.Tensor:
        """Apply rotary position embeddings."""
        # x: (batch, n_heads, seq, head_dim)
        # freqs: (max_len, head_dim // 2)
        seq_len = x.shape[2]
        head_dim = x.shape[-1]
        f = freqs[:seq_len]  # (seq, head_dim // 2)

        # Split into even/odd indices along head_dim
        x1, x2 = x[..., ::2], x[..., 1::2]  # each: (batch, n_heads, seq, head_dim//2)

        cos_f = torch.cos(f).unsqueeze(0).unsqueeze(0)  # (1, 1, seq, head_dim//2)
        sin_f = torch.sin(f).unsqueeze(0).unsqueeze(0)

        # Apply rotation
        y1 = x1 * cos_f - x2 * sin_f  # (batch, n_heads, seq, head_dim//2)
        y2 = x1 * sin_f + x2 * cos_f

        # Interleave back: stack then flatten the last two dims
        y = torch.stack([y1, y2], dim=-1)  # (batch, n_heads, seq, head_dim//2, 2)
        y = y.view(y.shape[0], y.shape[1], seq_len, head_dim)  # (batch, n_heads, seq, head_dim)
        return y


# ---------------------------------------------------------------------------
# Generation functions
# ---------------------------------------------------------------------------

def generate_glyph_sequence(
    model: Union[nn.Module, "SimpleSACREDTransformer"],
    tokenizer: Any,
    seed_text: str,
    max_new_tokens: int = 100,
    temperature: float = 1.0,
    top_k: int = 40,
    top_p: float = 0.95,
    device: Union[str, torch.device] = "cuda",
    seed: int = 42,
    stop_on_eos: bool = True,
) -> Dict[str, Any]:
    """Generate a sequence of sacred geometry glyphs autoregressively.

    Parameters
    ----------
    model : torch.nn.Module
        The transformer model.
    tokenizer : Any
        Tokenizer (or None to use built-in tokenization).
    seed_text : str
        Initial prompt text containing glyph names.
    max_new_tokens : int
        Maximum number of new tokens to generate.
    temperature : float
        Sampling temperature (> 0). Lower = more deterministic.
    top_k : int
        Top-k sampling: consider only top k tokens.
    top_p : float
        Nucleus (top-p) sampling threshold.
    device : str or torch.device
        Computation device.
    seed : int
        Random seed for reproducibility.
    stop_on_eos : bool
        Stop generation when <EOS> token is produced.

    Returns
    -------
    dict
        ``{
            "tokens": list[str],
            "token_ids": list[int],
            "text": str,
            "metadata": {"temperature", "top_k", "top_p", "n_tokens"}
        }``
    """
    if not _HAS_TORCH:
        raise ImportError("PyTorch is required for generation.")

    torch.manual_seed(seed)
    np.random.seed(seed)

    device = torch.device(device) if isinstance(device, str) else device
    model = model.to(device)
    model.eval()

    # Tokenize seed
    if tokenizer is None:
        seed_tokens = tokenize_text(seed_text)
        seed_tokens = ["<BOS>"] + seed_tokens
    elif hasattr(tokenizer, "__call__"):
        encoded = tokenizer(seed_text, return_tensors="pt")
        input_ids = encoded["input_ids"].to(device)
        seed_tokens = None
    elif hasattr(tokenizer, "encode"):
        ids = tokenizer.encode(seed_text)
        if not isinstance(ids, list):
            ids = ids.tolist() if hasattr(ids, "tolist") else list(ids)
        input_ids = torch.tensor([ids], device=device)
        seed_tokens = None
    else:
        seed_tokens = tokenize_text(seed_text)
        seed_tokens = ["<BOS>"] + seed_tokens
        input_ids = None

    # If using built-in tokens
    if seed_tokens is not None:
        token_ids = encode_tokens(seed_tokens)
        input_ids = torch.tensor([token_ids], device=device)

    generated_ids: List[int] = input_ids[0].cpu().tolist()

    with torch.no_grad():
        for _ in range(max_new_tokens):
            # Forward pass
            if hasattr(model, "forward"):
                outputs = model(input_ids)
            else:
                raise RuntimeError("Model must have a forward() method.")

            # Get logits
            if hasattr(outputs, "logits"):
                logits = outputs.logits
            elif isinstance(outputs, tuple):
                logits = outputs[0]
            else:
                logits = outputs

            # Focus on last token
            next_logits = logits[0, -1, :]

            # Temperature scaling
            if temperature > 0:
                next_logits = next_logits / temperature

            # Top-k filtering
            if top_k > 0:
                indices_to_remove = next_logits < torch.topk(next_logits, top_k)[0][..., -1, None]
                next_logits = next_logits.masked_fill(indices_to_remove, float("-inf"))

            # Top-p (nucleus) filtering
            if top_p < 1.0:
                sorted_logits, sorted_indices = torch.sort(next_logits, descending=True)
                cumulative_probs = torch.cumsum(F.softmax(sorted_logits, dim=-1), dim=-1)
                sorted_indices_to_remove = cumulative_probs > top_p
                sorted_indices_to_remove[..., 1:] = sorted_indices_to_remove[..., :-1].clone()
                sorted_indices_to_remove[..., 0] = False
                indices_to_remove = sorted_indices_to_remove.scatter(
                    0, sorted_indices, sorted_indices_to_remove,
                )
                next_logits = next_logits.masked_fill(indices_to_remove, float("-inf"))

            # Sample
            probs = F.softmax(next_logits, dim=-1)

            # Check for NaN
            if torch.isnan(probs).any() or probs.sum() < 1e-6:
                next_token = torch.tensor([TOKEN_TO_ID["<EOS>"]], device=device)
            else:
                next_token = torch.multinomial(probs, num_samples=1)

            next_id = next_token.item()

            # Stop on EOS
            if stop_on_eos and next_id == TOKEN_TO_ID.get("<EOS>", -1):
                break

            generated_ids.append(next_id)
            input_ids = torch.tensor([generated_ids], device=device)

            # Safety: truncate if too long
            if len(generated_ids) > 1024:
                break

    # Decode
    output_tokens = decode_tokens(generated_ids)
    output_text = " ".join(output_tokens)

    return {
        "tokens": output_tokens,
        "token_ids": generated_ids,
        "text": output_text,
        "metadata": {
            "temperature": temperature,
            "top_k": top_k,
            "top_p": top_p,
            "n_tokens": len(generated_ids),
            "n_new_tokens": len(generated_ids) - len(token_ids) if 'token_ids' in dir() else len(generated_ids),
            "seed": seed,
        },
    }


def render_generation(
    sequence: Union[str, List[str]],
    output_path: Optional[str] = None,
    layout: str = "grid",
    width: int = 800,
    height: int = 600,
) -> Optional[str]:
    """Render a generated glyph sequence as a diagram.

    Parameters
    ----------
    sequence : str or list[str]
        Generated sequence (space-separated glyph names or list).
    output_path : str or None
        File path to save the rendered SVG/image.
    layout : str
        Layout mode: ``"grid"``, ``"circular"``, or ``"flow"``.
    width, height : int
        Canvas dimensions.

    Returns
    -------
    str or None
        Path to rendered file, or None if renderer unavailable.
    """
    if not _HAS_RENDERER:
        warnings.warn(
            "SacredGeometryRenderer not available. "
            "Install geometric_renderer.py in the same directory."
        )
        return None

    # Parse sequence
    if isinstance(sequence, str):
        tokens = [t.strip() for t in sequence.split() if t.strip()]
    else:
        tokens = sequence

    # Filter to known glyph tokens
    known_glyphs = [
        "seed", "flower", "fruit", "metatron", "sri_yantra",
        "tree_of_life", "golden_spiral",
        "platonic_tetrahedron", "platonic_cube", "platonic_octahedron",
        "platonic_dodecahedron", "platonic_icosahedron",
        "circle", "triangle", "square", "hexagon", "pentagon",
        "spiral_logarithmic", "mandala_8", "mandala_12",
    ]

    # Map shorthand
    glyph_map = {
        "tetrahedron": "platonic_tetrahedron",
        "cube": "platonic_cube",
        "octahedron": "platonic_octahedron",
        "dodecahedron": "platonic_dodecahedron",
        "icosahedron": "platonic_icosahedron",
    }

    render_tokens = []
    for t in tokens:
        clean = t.lower().strip("<>[]{}()")
        if clean in known_glyphs:
            render_tokens.append(clean)
        elif clean in glyph_map:
            render_tokens.append(glyph_map[clean])

    if not render_tokens:
        # Fallback: use first few recognizable tokens
        render_tokens = ["seed", "flower", "metatron"]

    renderer = SacredGeometryRenderer(width=width, height=height)
    renderer.render_glyph_sequence(render_tokens, layout=layout)

    if output_path is None:
        output_path = "generation_output.svg"

    if output_path.lower().endswith(".svg"):
        renderer.to_svg(output_path)
    else:
        renderer.to_image(output_path)

    return output_path


# ---------------------------------------------------------------------------
# Interactive mode
# ---------------------------------------------------------------------------

def interactive_mode(
    model_path: Optional[str] = None,
    device: str = "cuda",
    use_dummy_model: bool = False,
) -> None:
    """Run an interactive REPL for generation and rendering.

    Commands:
        /quit or /q       Exit the REPL
        /help or /h       Show help
        /clear            Clear screen
        /render           Toggle auto-render
        /temp <val>       Set temperature
        /topk <val>       Set top-k
        /topp <val>       Set top-p
        /tokens <n>       Set max new tokens
        /layout <mode>    Set layout (grid/circular/flow)

    Parameters
    ----------
    model_path : str or None
        Path to a model checkpoint. If None and use_dummy_model=False,
        creates a fresh model.
    device : str
        Device string.
    use_dummy_model : bool
        If True, always create a fresh untrained model.
    """
    if not _HAS_TORCH:
        print("ERROR: PyTorch is required for interactive mode.")
        sys.exit(1)

    device_obj = torch.device(device if torch.cuda.is_available() else "cpu")
    print(f"Using device: {device_obj}")

    # Load or create model
    if model_path and not use_dummy_model:
        try:
            checkpoint = torch.load(model_path, map_location=device_obj)
            if "model_state" in checkpoint:
                model = SimpleSACREDTransformer()
                model.load_state_dict(checkpoint["model_state"])
            elif "state_dict" in checkpoint:
                model = SimpleSACREDTransformer()
                model.load_state_dict(checkpoint["state_dict"])
            else:
                model = SimpleSACREDTransformer()
                model.load_state_dict(checkpoint)
            model = model.to(device_obj)
            print(f"Loaded model from: {model_path}")
        except Exception as e:
            print(f"Failed to load model from {model_path}: {e}")
            print("Creating fresh model...")
            model = SimpleSACREDTransformer().to(device_obj)
    else:
        model = SimpleSACREDTransformer().to(device_obj)
        if use_dummy_model:
            print("Using fresh (untrained) model.")
        else:
            print("No model path provided. Using fresh model.")

    model.eval()

    # Generation parameters
    params = {
        "temperature": 1.0,
        "top_k": 40,
        "top_p": 0.95,
        "max_new_tokens": 50,
        "layout": "grid",
        "auto_render": True,
        "device": device_obj,
    }

    print("\n" + "=" * 60)
    print("  CP9 Sacred Geometry Generator - Interactive Mode")
    print("=" * 60)
    print("  Type a seed sequence (e.g., 'seed flower metatron')")
    print("  Commands: /help, /quit, /temp, /topk, /render")
    print("=" * 60 + "\n")

    history: List[Dict[str, Any]] = []

    while True:
        try:
            user_input = input("\ncp9> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break

        if not user_input:
            continue

        # Commands
        if user_input.startswith("/"):
            cmd = user_input[1:].lower().split()
            if not cmd:
                continue

            if cmd[0] in ("quit", "q"):
                print("Goodbye!")
                break

            elif cmd[0] in ("help", "h", "?"):
                _print_interactive_help()

            elif cmd[0] == "clear":
                print("\n" * 50)

            elif cmd[0] == "render":
                params["auto_render"] = not params["auto_render"]
                print(f"Auto-render: {'ON' if params['auto_render'] else 'OFF'}")

            elif cmd[0] == "temp" and len(cmd) > 1:
                try:
                    params["temperature"] = float(cmd[1])
                    print(f"Temperature set to: {params['temperature']}")
                except ValueError:
                    print("Invalid temperature value.")

            elif cmd[0] == "topk" and len(cmd) > 1:
                try:
                    params["top_k"] = int(cmd[1])
                    print(f"Top-k set to: {params['top_k']}")
                except ValueError:
                    print("Invalid top-k value.")

            elif cmd[0] == "topp" and len(cmd) > 1:
                try:
                    params["top_p"] = float(cmd[1])
                    print(f"Top-p set to: {params['top_p']}")
                except ValueError:
                    print("Invalid top-p value.")

            elif cmd[0] == "tokens" and len(cmd) > 1:
                try:
                    params["max_new_tokens"] = int(cmd[1])
                    print(f"Max tokens set to: {params['max_new_tokens']}")
                except ValueError:
                    print("Invalid token count.")

            elif cmd[0] == "layout" and len(cmd) > 1:
                if cmd[1] in ("grid", "circular", "flow"):
                    params["layout"] = cmd[1]
                    print(f"Layout set to: {params['layout']}")
                else:
                    print("Layout must be: grid, circular, or flow")

            elif cmd[0] == "history":
                for i, entry in enumerate(history[-10:], 1):
                    print(f"  {i}. {entry['seed']!r} -> {entry['first_tokens']}...")

            elif cmd[0] == "params":
                for k, v in params.items():
                    print(f"  {k}: {v}")

            else:
                print(f"Unknown command: /{cmd[0]}. Type /help for usage.")

            continue

        # Generate
        seed = user_input
        print(f"\n  Generating from: {seed!r}")
        print(f"  Parameters: temp={params['temperature']}, "
              f"top_k={params['top_k']}, top_p={params['top_p']}, "
              f"max_tokens={params['max_new_tokens']}")

        start_time = time.time()
        result = generate_glyph_sequence(
            model=model,
            tokenizer=None,  # Use built-in
            seed_text=seed,
            max_new_tokens=params["max_new_tokens"],
            temperature=params["temperature"],
            top_k=params["top_k"],
            top_p=params["top_p"],
            device=params["device"],
        )
        elapsed = time.time() - start_time

        print(f"\n  Generated ({elapsed:.2f}s):")
        print(f"  {'=' * 50}")
        print(f"  {result['text'][:200]}")
        if len(result['text']) > 200:
            print(f"  ... ({len(result['tokens'])} tokens total)")
        print(f"  {'=' * 50}")

        # Render if enabled
        if params["auto_render"] and _HAS_RENDERER:
            render_path = render_generation(
                result["tokens"],
                output_path="cp9_interactive_output.svg",
                layout=params["layout"],
            )
            if render_path:
                print(f"  Rendered to: {render_path}")

        # Save to history
        history.append({
            "seed": seed,
            "result": result,
            "first_tokens": " ".join(result["tokens"][:5]),
            "time": elapsed,
        })


def _print_interactive_help() -> None:
    """Print interactive mode help text."""
    help_text = """
    Interactive Commands:
      /quit, /q        Exit the REPL
      /help, /h        Show this help
      /clear           Clear screen
      /render          Toggle auto-render (default: ON)
      /history         Show recent generations
      /params          Show current parameters

    Parameter Commands:
      /temp <float>    Set temperature (default: 1.0)
      /topk <int>      Set top-k (default: 40, 0=off)
      /topp <float>    Set top-p/nucleus (default: 0.95)
      /tokens <int>    Set max new tokens (default: 50)
      /layout <mode>   Set render layout: grid/circular/flow

    Just type a seed sequence (e.g., "seed of life flower metatron")
    and press Enter to generate.
    """
    print(help_text)


# ---------------------------------------------------------------------------
# Batch generation
# ---------------------------------------------------------------------------

def batch_generate(
    model: nn.Module,
    tokenizer: Any,
    seeds: List[str],
    output_dir: str,
    **gen_kwargs,
) -> List[Dict[str, Any]]:
    """Generate multiple sequences and save to files.

    Parameters
    ----------
    model : torch.nn.Module
        The transformer model.
    tokenizer : Any
        Tokenizer.
    seeds : list[str]
        Seed prompts, one per generation.
    output_dir : str
        Directory to save outputs.
    **gen_kwargs
        Additional arguments passed to :func:`generate_glyph_sequence`.

    Returns
    -------
    list[dict]
        One result dict per seed, with added ``"save_path"`` key.
    """
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    results: List[Dict[str, Any]] = []

    for i, seed in enumerate(seeds):
        print(f"  [{i + 1}/{len(seeds)}] Generating: {seed!r}")

        result = generate_glyph_sequence(
            model=model,
            tokenizer=tokenizer,
            seed_text=seed,
            **gen_kwargs,
        )

        # Save text
        text_path = output_dir / f"batch_{i:04d}.txt"
        text_path.write_text(
            f"Seed: {seed}\n\n{result['text']}", encoding="utf-8",
        )

        # Save JSON
        json_path = output_dir / f"batch_{i:04d}.json"
        json_data = {
            "seed": seed,
            "tokens": result["tokens"],
            "text": result["text"],
            "metadata": result["metadata"],
        }
        json_path.write_text(json.dumps(json_data, indent=2), encoding="utf-8")

        # Render SVG
        svg_path = output_dir / f"batch_{i:04d}.svg"
        try:
            render_generation(result["tokens"], output_path=str(svg_path))
        except Exception as e:
            warnings.warn(f"Failed to render batch {i}: {e}")

        result["save_path"] = str(text_path)
        result["svg_path"] = str(svg_path)
        results.append(result)

    # Save summary
    summary = {
        "n_seeds": len(seeds),
        "results": [
            {
                "seed": r["seed"] if "seed" in r else seeds[i],
                "n_tokens": r["metadata"]["n_tokens"],
                "save_path": r["save_path"],
            }
            for i, r in enumerate(results)
        ],
    }
    summary_path = output_dir / "summary.json"
    summary_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")

    return results


def batch_generate_from_file(
    model: nn.Module,
    tokenizer: Any,
    seed_file: str,
    output_dir: str,
    **gen_kwargs,
) -> List[Dict[str, Any]]:
    """Read seeds from a file (one per line) and batch generate.

    Parameters
    ----------
    model : torch.nn.Module
        The model.
    tokenizer : Any
        Tokenizer.
    seed_file : str
        Path to file containing one seed per line.
    output_dir : str
        Output directory.
    **gen_kwargs
        Generation parameters.

    Returns
    -------
    list[dict]
        Generation results.
    """
    seed_path = Path(seed_file)
    if not seed_path.exists():
        raise FileNotFoundError(f"Seed file not found: {seed_file}")

    seeds = [
        line.strip()
        for line in seed_path.read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.startswith("#")
    ]

    print(f"Loaded {len(seeds)} seeds from {seed_file}")

    return batch_generate(model, tokenizer, seeds, output_dir, **gen_kwargs)


# ---------------------------------------------------------------------------
# CLI entry point
# ---------------------------------------------------------------------------

def _build_parser() -> argparse.ArgumentParser:
    """Build the argument parser."""
    parser = argparse.ArgumentParser(
        prog="cp9_generate",
        description="CP9 Sacred Geometry Sequence Generator",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Interactive REPL
  %(prog)s interactive --device cuda

  # Single generation
  %(prog)s generate --seed "seed flower metatron" --temp 0.8 --topk 20

  # Batch from file
  %(prog)s batch --seed-file seeds.txt --output-dir ./output
        """,
    )

    subparsers = parser.add_subparsers(dest="command", help="Command to run")

    # ---- generate ----
    gen_parser = subparsers.add_parser("generate", help="Single sequence generation")
    gen_parser.add_argument("--seed", type=str, required=True,
                            help="Seed text for generation")
    gen_parser.add_argument("--max-tokens", type=int, default=100,
                            help="Maximum new tokens (default: 100)")
    gen_parser.add_argument("--temp", type=float, default=1.0,
                            help="Sampling temperature (default: 1.0)")
    gen_parser.add_argument("--topk", type=int, default=40,
                            help="Top-k sampling (default: 40)")
    gen_parser.add_argument("--topp", type=float, default=0.95,
                            help="Top-p/nucleus sampling (default: 0.95)")
    gen_parser.add_argument("--model", type=str, default=None,
                            help="Path to model checkpoint")
    gen_parser.add_argument("--device", type=str, default="cuda",
                            help="Device (cuda/cpu)")
    gen_parser.add_argument("--output", type=str, default=None,
                            help="Output file path")
    gen_parser.add_argument("--render", action="store_true",
                            help="Render output as SVG")
    gen_parser.add_argument("--layout", type=str, default="grid",
                            choices=["grid", "circular", "flow"],
                            help="Render layout")
    gen_parser.add_argument("--seed-int", type=int, default=42,
                            help="Random seed")

    # ---- interactive ----
    int_parser = subparsers.add_parser("interactive", help="Interactive REPL mode")
    int_parser.add_argument("--model", type=str, default=None,
                            help="Path to model checkpoint")
    int_parser.add_argument("--device", type=str, default="cuda",
                            help="Device")

    # ---- batch ----
    batch_parser = subparsers.add_parser("batch", help="Batch generation")
    batch_parser.add_argument("--seed-file", type=str, required=True,
                              help="File with one seed per line")
    batch_parser.add_argument("--output-dir", type=str, required=True,
                              help="Output directory")
    batch_parser.add_argument("--max-tokens", type=int, default=50,
                              help="Max new tokens per generation")
    batch_parser.add_argument("--temp", type=float, default=1.0,
                              help="Temperature")
    batch_parser.add_argument("--topk", type=int, default=40,
                              help="Top-k")
    batch_parser.add_argument("--topp", type=float, default=0.95,
                              help="Top-p")
    batch_parser.add_argument("--model", type=str, default=None,
                              help="Model checkpoint path")
    batch_parser.add_argument("--device", type=str, default="cuda",
                              help="Device")

    return parser


def main(argv: Optional[List[str]] = None) -> int:
    """CLI entry point.

    Parameters
    ----------
    argv : list[str] or None
        Command-line arguments. ``None`` → use ``sys.argv[1:]``.

    Returns
    -------
    int
        Exit code (0 = success).
    """
    parser = _build_parser()
    args = parser.parse_args(argv)

    if args.command is None:
        parser.print_help()
        return 1

    if not _HAS_TORCH:
        print("ERROR: PyTorch is required. Install with: pip install torch")
        return 1

    device = torch.device(
        args.device if torch.cuda.is_available() else "cpu"
    )

    # ---- generate ----
    if args.command == "generate":
        # Load or create model
        if args.model and Path(args.model).exists():
            try:
                checkpoint = torch.load(args.model, map_location=device)
                model = SimpleSACREDTransformer()
                if "model_state" in checkpoint:
                    model.load_state_dict(checkpoint["model_state"])
                elif "state_dict" in checkpoint:
                    model.load_state_dict(checkpoint["state_dict"])
                else:
                    model.load_state_dict(checkpoint)
                print(f"Loaded model from: {args.model}")
            except Exception as e:
                print(f"Failed to load model: {e}")
                model = SimpleSACREDTransformer()
        else:
            model = SimpleSACREDTransformer()
            if args.model:
                print(f"Model not found at {args.model}, using fresh model.")
            else:
                print("Using fresh (untrained) model.")

        model = model.to(device)
        model.eval()

        print(f"\nSeed: {args.seed}")
        print(f"Parameters: temp={args.temp}, topk={args.topk}, "
              f"topp={args.topp}, max_tokens={args.max_tokens}\n")

        result = generate_glyph_sequence(
            model=model,
            tokenizer=None,
            seed_text=args.seed,
            max_new_tokens=args.max_tokens,
            temperature=args.temp,
            top_k=args.topk,
            top_p=args.topp,
            device=device,
            seed=args.seed_int,
        )

        print("Generated sequence:")
        print("=" * 50)
        print(result["text"])
        print("=" * 50)
        print(f"\nTokens: {result['metadata']['n_tokens']}")

        # Save
        if args.output:
            Path(args.output).write_text(
                json.dumps(result, indent=2), encoding="utf-8",
            )
            print(f"Saved to: {args.output}")

        # Render
        if args.render:
            render_path = render_generation(
                result["tokens"],
                output_path=(args.output or "output").rsplit(".", 1)[0] + ".svg",
                layout=args.layout,
            )
            if render_path:
                print(f"Rendered to: {render_path}")

        return 0

    # ---- interactive ----
    if args.command == "interactive":
        interactive_mode(
            model_path=args.model,
            device=args.device,
            use_dummy_model=args.model is None,
        )
        return 0

    # ---- batch ----
    if args.command == "batch":
        if args.model and Path(args.model).exists():
            checkpoint = torch.load(args.model, map_location=device)
            model = SimpleSACREDTransformer()
            if "model_state" in checkpoint:
                model.load_state_dict(checkpoint["model_state"])
            elif "state_dict" in checkpoint:
                model.load_state_dict(checkpoint["state_dict"])
            else:
                model.load_state_dict(checkpoint)
            print(f"Loaded model from: {args.model}")
        else:
            model = SimpleSACREDTransformer()
            print("Using fresh (untrained) model.")

        model = model.to(device)

        results = batch_generate_from_file(
            model=model,
            tokenizer=None,
            seed_file=args.seed_file,
            output_dir=args.output_dir,
            max_new_tokens=args.max_tokens,
            temperature=args.temp,
            top_k=args.topk,
            top_p=args.topp,
            device=device,
        )

        print(f"\nBatch complete: {len(results)} sequences generated.")
        print(f"Output directory: {args.output_dir}")
        return 0

    return 0


# ---------------------------------------------------------------------------
# Self-test
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    print("CP9 Generation Script - Self Test")
    print("=" * 50)

    if not _HAS_TORCH:
        print("PyTorch not available. Running in dry mode.")
        print("Install PyTorch for full functionality.")
        sys.exit(0)

    # Test tokenization
    print("\n1. Tokenization test:")
    test_text = "seed of life flower metatron"
    tokens = tokenize_text(test_text)
    print(f"   Input: {test_text}")
    print(f"   Tokens: {tokens}")
    ids = encode_tokens(tokens)
    print(f"   IDs: {ids}")
    decoded = decode_tokens(ids)
    print(f"   Decoded: {decoded}")

    # Test model creation
    print("\n2. Model creation test:")
    model = SimpleSACREDTransformer(
        vocab_size=VOCAB_SIZE,
        d_model=128,
        n_layers=4,
        n_heads=4,
        d_ff=256,
    )
    n_params = sum(p.numel() for p in model.parameters())
    print(f"   Model created with {n_params:,} parameters")

    # Test forward pass
    print("\n3. Forward pass test:")
    test_ids = torch.tensor([encode_tokens(["<BOS>", "seed", "flower"])])
    with torch.no_grad():
        outputs = model(test_ids)
    print(f"   Input shape: {test_ids.shape}")
    print(f"   Output logits shape: {outputs.logits.shape}")

    # Test generation
    print("\n4. Generation test:")
    result = generate_glyph_sequence(
        model=model,
        tokenizer=None,
        seed_text="seed flower",
        max_new_tokens=20,
        temperature=1.0,
        top_k=10,
        device="cpu",
    )
    print(f"   Generated: {result['text'][:100]}")
    print(f"   Tokens: {result['metadata']}")

    # Test rendering
    if _HAS_RENDERER:
        print("\n5. Rendering test:")
        render_path = render_generation(
            result["tokens"],
            output_path="/tmp/cp9_gen_test.svg",
            layout="grid",
        )
        print(f"   Rendered to: {render_path}")
    else:
        print("\n5. Rendering skipped (renderer not available)")

    print("\nAll self-tests passed!")
