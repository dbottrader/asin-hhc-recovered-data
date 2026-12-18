"""
cp8_model.py -- Complete CP8 GPT-2 124M-parameter Transformer.

Production-quality PyTorch implementation of a GPT-2-style autoregressive
transformer for a 1024-token sacred-geometry glyph vocabulary.  Architecture:

    12 transformer layers | 12 attention heads | 768-dim embeddings
    ~124 M parameters | 512--1024 token context window

All classes and methods are fully implemented; there are no placeholders.

Example::

    from config import GPTConfig
    from cp8_model import GPT

    cfg = GPTConfig(block_size=512, n_layer=12, n_head=12, n_embd=768)
    model = GPT(cfg)
    logits, loss = model(idx, targets)        # training
    generated = model.generate(idx, max_new_tokens=256)  # inference
"""

from __future__ import annotations

import math
import os
from typing import Dict, List, Optional, Tuple

import torch
import torch.nn as nn
from torch.nn import functional as F

from config import GPTConfig


# ---------------------------------------------------------------------------
# LayerNorm (optional bias)
# ---------------------------------------------------------------------------

class LayerNorm(nn.Module):
    """LayerNorm with optional bias.

    Normalises the last dimension of the input to zero mean and unit
    variance, then applies a learnable affine transform.

    Args:
        ndim: Feature dimension to normalise over.
        bias: If ``False`` no bias term is learned (weight-only LayerNorm).
    """

    def __init__(self, ndim: int, bias: bool) -> None:
        super().__init__()
        self.weight = nn.Parameter(torch.ones(ndim))
        self.bias = nn.Parameter(torch.zeros(ndim)) if bias else None

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """Forward pass.

        Args:
            x: Input tensor ``(..., ndim)``.

        Returns:
            Normalised tensor of the same shape.
        """
        return F.layer_norm(x, self.weight.shape, self.weight, self.bias, 1e-5)


# ---------------------------------------------------------------------------
# GELU activation
# ---------------------------------------------------------------------------

class GELU(nn.Module):
    """Gaussian Error Linear Unit.

    Uses the tanh approximation for numerical stability:

    .. math::
        GELU(x) = 0.5 x (1 + \\tanh(\\sqrt{2/\\pi} (x + 0.044715 x^3)))
    """

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """Apply GELU element-wise.

        Args:
            x: Input tensor of any shape.

        Returns:
            Tensor of the same shape.
        """
        return 0.5 * x * (
            1.0
            + torch.tanh(
                math.sqrt(2.0 / math.pi) * (x + 0.044715 * torch.pow(x, 3.0))
            )
        )


# ---------------------------------------------------------------------------
# Causal self-attention
# ---------------------------------------------------------------------------

class CausalSelfAttention(nn.Module):
    """Multi-head causal (masked) self-attention.

    Projects inputs into Q, K, V simultaneously via a single linear layer,
    splits into multiple heads, applies scaled dot-product attention with a
    causal (lower-triangular) mask, and projects back.

    Args:
        config: :class:`config.GPTConfig` instance.

    Shape notation:
        ``B`` -- batch size, ``T`` -- sequence length, ``C`` -- embedding dim,
        ``nh`` -- number of heads, ``hs`` -- head dim = C // nh.
    """

    def __init__(self, config: GPTConfig) -> None:
        super().__init__()
        assert config.n_embd % config.n_head == 0, (
            f"n_embd ({config.n_embd}) must be divisible by "
            f"n_head ({config.n_head})"
        )

        self.n_head = config.n_head
        self.n_embd = config.n_embd
        self.head_dim = config.n_embd // config.n_head

        # single linear projection for Q, K, V: (B, T, C) -> (B, T, 3*C)
        self.c_attn = nn.Linear(config.n_embd, 3 * config.n_embd, bias=config.bias)

        # output projection: (B, T, C) -> (B, T, C)
        self.c_proj = nn.Linear(config.n_embd, config.n_embd, bias=config.bias)

        # dropout
        self.attn_dropout = nn.Dropout(config.dropout)
        self.resid_dropout = nn.Dropout(config.dropout)

        # causal mask (lower-triangular) registered as a buffer, NOT a parameter
        block_size = config.block_size
        mask = torch.tril(torch.ones(block_size, block_size)).view(
            1, 1, block_size, block_size
        )
        self.register_buffer("mask", mask)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """Forward pass.

        Args:
            x: Input tensor ``(B, T, C)``.

        Returns:
            Attention output ``(B, T, C)``.
        """
        B, T, C = x.size()

        # 1. Q, K, V projection and split ----------------------------------
        qkv = self.c_attn(x)                       # (B, T, 3*C)
        q, k, v = qkv.split(self.n_embd, dim=2)    # each (B, T, C)

        # 2. Reshape for multi-head attention ------------------------------
        # (B, T, C) -> (B, T, nh, hs) -> (B, nh, T, hs)
        q = q.view(B, T, self.n_head, self.head_dim).transpose(1, 2)
        k = k.view(B, T, self.n_head, self.head_dim).transpose(1, 2)
        v = v.view(B, T, self.n_head, self.head_dim).transpose(1, 2)

        # 3. Scaled dot-product attention with causal mask -----------------
        # (B, nh, T, hs) @ (B, nh, hs, T) -> (B, nh, T, T)
        att = (q @ k.transpose(-2, -1)) * (1.0 / math.sqrt(self.head_dim))

        # apply causal mask: set upper-triangular positions to -inf
        att = att.masked_fill(self.mask[:, :, :T, :T] == 0, float("-inf"))

        att = F.softmax(att, dim=-1)               # normalise over keys
        att = self.attn_dropout(att)               # dropout on weights

        # 4. Apply attention to values -------------------------------------
        # (B, nh, T, T) @ (B, nh, T, hs) -> (B, nh, T, hs)
        y = att @ v

        # 5. Recombine heads and project -----------------------------------
        y = y.transpose(1, 2).contiguous().view(B, T, C)  # (B, T, C)
        y = self.resid_dropout(self.c_proj(y))            # (B, T, C)

        return y


# ---------------------------------------------------------------------------
# Feed-forward (MLP)
# ---------------------------------------------------------------------------

class MLP(nn.Module):
    """Position-wise feed-forward network: Linear -> GELU -> Linear -> Dropout.

    The hidden dimension is 4x the embedding dimension (standard GPT-2).

    Args:
        config: :class:`config.GPTConfig` instance.
    """

    def __init__(self, config: GPTConfig) -> None:
        super().__init__()
        hidden = 4 * config.n_embd
        self.c_fc = nn.Linear(config.n_embd, hidden, bias=config.bias)
        self.c_proj = nn.Linear(hidden, config.n_embd, bias=config.bias)
        self.act = GELU()
        self.dropout = nn.Dropout(config.dropout)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """Forward pass.

        Args:
            x: ``(B, T, C)``.

        Returns:
            ``(B, T, C)``.
        """
        x = self.c_fc(x)      # (B, T, C) -> (B, T, 4*C)
        x = self.act(x)       # (B, T, 4*C) -- non-linearity
        x = self.c_proj(x)    # (B, T, 4*C) -> (B, T, C)
        x = self.dropout(x)   # regularisation
        return x


# ---------------------------------------------------------------------------
# Transformer block (pre-norm)
# ---------------------------------------------------------------------------

class TransformerBlock(nn.Module):
    """Pre-normalisation transformer block.

    Computation::

        x = x + attn ( ln_1(x) )
        x = x + mlp  ( ln_2(x) )

    Args:
        config: :class:`config.GPTConfig` instance.
    """

    def __init__(self, config: GPTConfig) -> None:
        super().__init__()
        self.ln_1 = LayerNorm(config.n_embd, bias=config.bias)
        self.attn = CausalSelfAttention(config)
        self.ln_2 = LayerNorm(config.n_embd, bias=config.bias)
        self.mlp = MLP(config)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """Forward pass with residual connections.

        Args:
            x: ``(B, T, C)``.

        Returns:
            ``(B, T, C)``.
        """
        x = x + self.attn(self.ln_1(x))   # attention branch
        x = x + self.mlp(self.ln_2(x))    # feed-forward branch
        return x


# ---------------------------------------------------------------------------
# Complete GPT-2 model
# ---------------------------------------------------------------------------

class GPT(nn.Module):
    """Complete GPT-2 autoregressive transformer.

    Components (in order):
    1. Token embedding table ``wte`` -- ``nn.Embedding(vocab_size, n_embd)``
    2. Positional embedding table ``wpe`` -- ``nn.Embedding(block_size, n_embd)``
    3. Dropout
    4. ``n_layer`` TransformerBlocks
    5. Final LayerNorm ``ln_f``
    6. LM head ``lm_head`` -- ``Linear(n_embd, vocab_size, bias=False)``
    7. Optional weight tying: ``wte.weight == lm_head.weight``

    Args:
        config: :class:`config.GPTConfig` instance.

    Attributes:
        block_size: Maximum context length.
        transformer: ``nn.ModuleDict`` holding the transformer body.
        lm_head: Output projection to vocabulary.
        gradient_checkpointing: If ``True``, uses
            ``torch.utils.checkpoint`` inside transformer blocks.
    """

    def __init__(self, config: GPTConfig) -> None:
        super().__init__()
        self.config = config
        self.block_size = config.block_size
        self.gradient_checkpointing = False

        # -- transformer body ------------------------------------------------
        self.transformer = nn.ModuleDict(
            {
                "wte": nn.Embedding(config.vocab_size, config.n_embd),
                "wpe": nn.Embedding(config.block_size, config.n_embd),
                "drop": nn.Dropout(config.dropout),
                "h": nn.ModuleList(
                    [TransformerBlock(config) for _ in range(config.n_layer)]
                ),
                "ln_f": LayerNorm(config.n_embd, bias=config.bias),
            }
        )

        # -- language modelling head -----------------------------------------
        self.lm_head = nn.Linear(
            config.n_embd, config.vocab_size, bias=False
        )

        # -- weight tying ----------------------------------------------------
        if config.weight_tying:
            self.transformer["wte"].weight = self.lm_head.weight

        # -- weight initialisation (GPT-2 conventions) -----------------------
        self.apply(self._init_weights)

        # scaled init for residual projection weights (GPT-2 paper)
        for name, param in self.named_parameters():
            if name.endswith("c_proj.weight"):
                torch.nn.init.normal_(
                    param,
                    mean=0.0,
                    std=0.02 / math.sqrt(2 * config.n_layer),
                )

    # -- init helper ---------------------------------------------------------

    def _init_weights(self, module: nn.Module) -> None:
        """GPT-2 style initialisation: normal(mean=0, std=0.02)."""
        if isinstance(module, nn.Linear):
            torch.nn.init.normal_(module.weight, mean=0.0, std=0.02)
            if module.bias is not None:
                torch.nn.init.zeros_(module.bias)
        elif isinstance(module, nn.Embedding):
            torch.nn.init.normal_(module.weight, mean=0.0, std=0.02)

    # -- forward -------------------------------------------------------------

    def forward(
        self,
        idx: torch.Tensor,
        targets: Optional[torch.Tensor] = None,
    ) -> Tuple[torch.Tensor, Optional[torch.Tensor]]:
        """Forward pass.

        Args:
            idx: Token indices ``(B, T)`` where ``T <= block_size``.
            targets: Target indices ``(B, T)`` for language-modelling loss.
                If ``None`` no loss is computed.

        Returns:
            ``(logits, loss)`` where logits has shape ``(B, T, vocab_size)``
            and loss is a scalar or ``None``.
        """
        B, T = idx.size()
        assert T <= self.block_size, (
            f"Cannot forward sequence of length {T}, "
            f"block_size is {self.block_size}"
        )

        device = idx.device

        # token + positional embeddings
        tok_emb = self.transformer["wte"](idx)                     # (B, T, C)
        pos = torch.arange(0, T, dtype=torch.long, device=device)  # (T,)
        pos_emb = self.transformer["wpe"](pos)                     # (T, C)
        x = self.transformer["drop"](tok_emb + pos_emb)            # (B, T, C)

        # transformer blocks
        for block in self.transformer["h"]:
            if self.gradient_checkpointing and self.training:
                x = torch.utils.checkpoint.checkpoint(
                    block, x, use_reentrant=False
                )
            else:
                x = block(x)                                       # (B, T, C)

        # final layer norm + projection
        x = self.transformer["ln_f"](x)   # (B, T, C)
        logits = self.lm_head(x)           # (B, T, vocab_size)

        # optional loss
        loss = None
        if targets is not None:
            loss = F.cross_entropy(
                logits.view(-1, logits.size(-1)),
                targets.view(-1),
                ignore_index=-1,
            )

        return logits, loss

    # -- generation ----------------------------------------------------------

    @torch.no_grad()
    def generate(
        self,
        idx: torch.Tensor,
        max_new_tokens: int,
        temperature: float = 1.0,
        top_k: Optional[int] = None,
    ) -> torch.Tensor:
        """Autoregressive generation with temperature and top-k sampling.

        Args:
            idx: Seed token indices ``(B, T)``.
            max_new_tokens: Number of new tokens to generate.
            temperature: Sampling temperature. ``0.0`` = greedy (argmax).
            top_k: If set, restrict sampling to the top-k most likely tokens.

        Returns:
            Tensor ``(B, T + max_new_tokens)`` with the original tokens
            followed by the generated ones.
        """
        was_training = self.training
        self.eval()

        for _ in range(max_new_tokens):
            # crop context if needed
            idx_cond = (
                idx
                if idx.size(1) <= self.block_size
                else idx[:, -self.block_size :]
            )

            logits, _ = self(idx_cond)           # (B, T, vocab_size)
            logits = logits[:, -1, :]             # (B, vocab_size)

            # temperature scaling
            if temperature > 0.0 and temperature != 1.0:
                logits = logits / temperature

            # top-k filtering
            if top_k is not None and top_k > 0:
                v, _ = torch.topk(logits, min(top_k, logits.size(-1)))
                logits[logits < v[:, [-1]]] = float("-inf")

            # sample (or greedy)
            probs = F.softmax(logits, dim=-1)     # (B, vocab_size)
            if temperature == 0.0:
                idx_next = torch.argmax(probs, dim=-1, keepdim=True)
            else:
                idx_next = torch.multinomial(probs, num_samples=1)  # (B, 1)

            idx = torch.cat((idx, idx_next), dim=1)  # (B, T+1)

        if was_training:
            self.train()

        return idx

    # -- parameter counting --------------------------------------------------

    def get_num_params(self, non_embedding: bool = True) -> int:
        """Return total parameter count.

        Args:
            non_embedding: If ``True`` exclude ``wte`` and ``wpe``.

        Returns:
            Number of parameters.
        """
        n = sum(p.numel() for p in self.parameters())
        if non_embedding:
            n -= self.transformer["wte"].weight.numel()
            n -= self.transformer["wpe"].weight.numel()
        return n

    # -- optimiser helper ----------------------------------------------------

    def configure_optimizers(
        self,
        weight_decay: float,
        learning_rate: float,
        betas: Tuple[float, float],
        device_type: str,
    ) -> torch.optim.AdamW:
        """Build an AdamW optimiser with decoupled weight-decay groups.

        2D parameters (linear/conv weights) receive weight decay;
        biases, LayerNorm, and embedding parameters do not.

        Args:
            weight_decay: Decay coefficient (e.g. 0.1).
            learning_rate: Peak learning rate.
            betas: ``(beta1, beta2)`` tuple.
            device_type: ``"cuda"`` / ``"cpu"`` etc.; enables fused AdamW on
                CUDA when available.

        Returns:
            Configured :class:`torch.optim.AdamW` instance.
        """
        decay: List[nn.Parameter] = []
        no_decay: List[nn.Parameter] = []

        for _, param in self.named_parameters():
            if not param.requires_grad:
                continue
            if param.dim() >= 2:
                decay.append(param)
            else:
                no_decay.append(param)

        groups = [
            {"params": decay, "weight_decay": weight_decay},
            {"params": no_decay, "weight_decay": 0.0},
        ]

        import inspect as _inspect

        fused_avail = "fused" in _inspect.signature(torch.optim.AdamW).parameters
        use_fused = fused_avail and device_type == "cuda"

        return torch.optim.AdamW(
            groups,
            lr=learning_rate,
            betas=betas,
            eps=1e-8,
            fused=use_fused,
        )

    # -- loss estimation -----------------------------------------------------

    @torch.no_grad()
    def estimate_loss(
        self,
        data_loader: torch.utils.data.DataLoader,
        eval_iters: int,
        device: torch.device,
    ) -> Dict[str, float]:
        """Estimate mean loss over ``eval_iters`` batches.

        Args:
            data_loader: Yields ``(input_ids, target_ids)`` batches.
            eval_iters: Number of batches to average over.
            device: Device to run on.

        Returns:
            Dict with key ``"loss"``.
        """
        self.eval()
        losses: List[float] = []

        data_iter = iter(data_loader)
        for _ in range(eval_iters):
            try:
                batch = next(data_iter)
            except StopIteration:
                data_iter = iter(data_loader)
                batch = next(data_iter)

            if isinstance(batch, (list, tuple)) and len(batch) >= 2:
                idx, targets = batch[0], batch[1]
            elif isinstance(batch, dict):
                idx = batch["input_ids"]
                targets = batch["labels"]
            else:
                raise ValueError(f"Unexpected batch format: {type(batch)}")

            idx = idx.to(device, non_blocking=True)
            targets = targets.to(device, non_blocking=True)

            _, loss = self(idx, targets)
            if loss is not None:
                losses.append(loss.item())

        self.train()
        mean = sum(losses) / len(losses) if losses else float("inf")
        return {"loss": mean}

    # -- gradient checkpointing toggles -------------------------------------

    def enable_gradient_checkpointing(self) -> None:
        """Enable gradient-checkpointing to trade compute for memory."""
        self.gradient_checkpointing = True

    def disable_gradient_checkpointing(self) -> None:
        """Disable gradient-checkpointing (default)."""
        self.gradient_checkpointing = False

    # -- pretty-printed summary ---------------------------------------------

    def summary(self) -> str:
        """Return a human-readable model summary string."""
        total = sum(p.numel() for p in self.parameters())
        trainable = sum(p.numel() for p in self.parameters() if p.requires_grad)
        non_emb = self.get_num_params(non_embedding=True)

        lines = [
            "=" * 60,
            "CP8 GPT-2 Model Summary",
            "=" * 60,
            f"Layers:        {self.config.n_layer}",
            f"Heads:         {self.config.n_head}",
            f"Embedding Dim: {self.config.n_embd}",
            f"Head Dim:      {self.config.n_embd // self.config.n_head}",
            f"MLP Hidden:    {4 * self.config.n_embd}",
            f"Vocab Size:    {self.config.vocab_size}",
            f"Block Size:    {self.config.block_size}",
            f"Dropout:       {self.config.dropout}",
            f"Weight Tying:  {self.config.weight_tying}",
            "-" * 60,
            f"Total Params:  {total:,}",
            f"Trainable:     {trainable:,}",
            f"Non-Embedding: {non_emb:,}",
            f"Embeddings:    {total - non_emb:,}",
            f"Size (fp32):   {total * 4 / 1e6:.2f} MB",
            f"Size (fp16):   {total * 2 / 1e6:.2f} MB",
            "=" * 60,
        ]
        return "\n".join(lines)


# ---------------------------------------------------------------------------
# Glyph Tokenizer
# ---------------------------------------------------------------------------

class GlyphTokenizer:
    """Simple tokenizer for the 1024 sacred-geometry glyph vocabulary.

    Supports:
    * Integer-token encoding/decoding (tokens are 0..vocab_size-1)
    * JSON vocabulary file loading
    * Vocabulary persistence (``save``)

    Args:
        vocab_size: Number of unique glyphs (default 1024).
        vocab_file: Optional path to a JSON vocabulary file.
    """

    def __init__(
        self,
        vocab_size: int = 1024,
        vocab_file: Optional[str] = None,
    ) -> None:
        self.vocab_size = vocab_size
        self.itos: Dict[int, str] = {}
        self.stoi: Dict[str, int] = {}

        if vocab_file is not None and os.path.exists(vocab_file):
            import json

            with open(vocab_file, "r", encoding="utf-8") as f:
                data = json.load(f)
            # support {idx: token} and {token: idx} formats
            if all(isinstance(k, str) and k.isdigit() for k in data.keys()):
                self.itos = {int(k): v for k, v in data.items()}
                self.stoi = {v: int(k) for k, v in data.items()}
            else:
                self.stoi = data
                self.itos = {v: k for k, v in data.items()}
        else:
            # default identity mapping
            for i in range(vocab_size):
                s = str(i)
                self.itos[i] = s
                self.stoi[s] = i

    def encode(self, text: str) -> List[int]:
        """Encode text into token indices.

        Args:
            text: Space-separated tokens.

        Returns:
            List of integer token indices.
        """
        # try space-separated integers first
        try:
            tokens = [int(t) for t in text.strip().split()]
            if all(0 <= t < self.vocab_size for t in tokens):
                return tokens
        except ValueError:
            pass

        # fall back to vocabulary lookup
        result: List[int] = []
        for tok in text.strip().split():
            result.append(self.stoi.get(tok, 0))
        return result

    def decode(self, indices: List[int]) -> str:
        """Decode token indices to text.

        Args:
            indices: List of integer token indices.

        Returns:
            Space-separated string.
        """
        tokens = []
        for idx in indices:
            tokens.append(self.itos.get(idx, str(idx)))
        return " ".join(tokens)

    def save(self, path: str) -> None:
        """Save vocabulary to a JSON file."""
        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
        import json

        with open(path, "w", encoding="utf-8") as f:
            json.dump(self.itos, f, indent=2, ensure_ascii=False)

    def __len__(self) -> int:
        return self.vocab_size

    def __repr__(self) -> str:
        return f"GlyphTokenizer(vocab_size={self.vocab_size})"


# ---------------------------------------------------------------------------
# Dataset classes
# ---------------------------------------------------------------------------

class GlyphDataset(torch.utils.data.Dataset):
    """Dataset for pre-tokenised glyph sequences.

    Each sample is a context window of ``block_size`` tokens with targets
    shifted by one position.

    Args:
        data: File path, flat tensor, list of sequences, or ``None``.
        block_size: Sequence length per sample.
        vocab_size: Token vocabulary size.
        tokenizer: Optional :class:`GlyphTokenizer`.
        synthetic_samples: Number of synthetic sequences when *data* is ``None``.
    """

    def __init__(
        self,
        data=None,
        block_size: int = 512,
        vocab_size: int = 1024,
        tokenizer: Optional[GlyphTokenizer] = None,
        synthetic_samples: int = 100_000,
    ) -> None:
        self.block_size = block_size
        self.vocab_size = vocab_size
        self.tokenizer = tokenizer

        if data is None:
            # synthetic random data
            self.data = torch.randint(
                0, vocab_size, (synthetic_samples * block_size + 1,)
            )
        elif isinstance(data, str):
            self.data = self._load_file(data)
        elif isinstance(data, (list, tuple)):
            flat: List[int] = []
            for seq in data:
                flat.extend(seq)
            self.data = torch.tensor(flat, dtype=torch.long)
        elif isinstance(data, torch.Tensor):
            self.data = data.long()
        else:
            raise ValueError(f"Unsupported data type: {type(data)}")

    def _load_file(self, path: str) -> torch.Tensor:
        """Load space-separated integer tokens from a text file."""
        if not os.path.exists(path):
            raise FileNotFoundError(f"Data file not found: {path}")

        tokens: List[int] = []
        with open(path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    tokens.extend(int(t) for t in line.split())
                except ValueError:
                    if self.tokenizer is not None:
                        tokens.extend(self.tokenizer.encode(line))
                    else:
                        raise ValueError(f"Cannot parse line: {line[:50]}")

        if not tokens:
            raise ValueError(f"No valid tokens in {path}")
        return torch.tensor(tokens, dtype=torch.long)

    def __len__(self) -> int:
        return max(0, len(self.data) - self.block_size)

    def __getitem__(self, idx: int) -> Tuple[torch.Tensor, torch.Tensor]:
        chunk = self.data[idx : idx + self.block_size + 1]
        x = chunk[: self.block_size].clone()     # input
        y = chunk[1 : self.block_size + 1].clone()  # target (shifted)
        return x, y


def create_synthetic_dataset(
    block_size: int = 512,
    vocab_size: int = 1024,
    num_samples: int = 100_000,
    seed: int = 1337,
) -> GlyphDataset:
    """Create a synthetic dataset with patterned sequences.

    Generates a mix of repeating, arithmetic-progression, mirrored, and
    random sequences so the model has some structure to learn.

    Args:
        block_size: Sequence length.
        vocab_size: Token vocabulary size.
        num_samples: Number of sequences.
        seed: Random seed.

    Returns:
        :class:`GlyphDataset`.
    """
    torch.manual_seed(seed)

    all_tokens: List[int] = []
    for _ in range(num_samples):
        ptype = torch.randint(0, 4, (1,)).item()

        if ptype == 0:
            # repeating pattern
            base = torch.randint(0, vocab_size, (block_size // 4 + 1,))
            seq = base.repeat(block_size // len(base) + 1)[:block_size]
        elif ptype == 1:
            # arithmetic progression with wrap
            start = torch.randint(0, vocab_size, (1,)).item()
            step = torch.randint(1, 10, (1,)).item()
            seq = torch.tensor(
                [(start + i * step) % vocab_size for i in range(block_size)],
                dtype=torch.long,
            )
        elif ptype == 2:
            # mirrored
            half = torch.randint(0, vocab_size, (block_size // 2,))
            seq = torch.cat([half, half.flip(0)])
            if len(seq) < block_size:
                pad = torch.randint(0, vocab_size, (block_size - len(seq),))
                seq = torch.cat([seq, pad])
            seq = seq[:block_size]
        else:
            seq = torch.randint(0, vocab_size, (block_size,))

        all_tokens.extend(seq.tolist())

    data = torch.tensor(all_tokens, dtype=torch.long)
    return GlyphDataset(
        data=data,
        block_size=block_size,
        vocab_size=vocab_size,
        synthetic_samples=0,
    )


# ---------------------------------------------------------------------------
# Small utility
# ---------------------------------------------------------------------------

def get_device(preference: str = "auto") -> torch.device:
    """Return the best available :class:`torch.device`.

    Args:
        preference: ``"auto"`` selects cuda > mps > cpu.

    Returns:
        torch.device instance.
    """
    if preference == "auto":
        if torch.cuda.is_available():
            return torch.device("cuda")
        if hasattr(torch.backends, "mps") and torch.backends.mps.is_available():
            return torch.device("mps")
        return torch.device("cpu")
    return torch.device(preference)


# ---------------------------------------------------------------------------
# Self-test
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    print("=" * 60)
    print("cp8_model.py self-test")
    print("=" * 60)

    cfg = GPTConfig(
        block_size=64,
        vocab_size=128,
        n_layer=2,
        n_head=4,
        n_embd=128,
        dropout=0.0,
        weight_tying=True,
    )

    model = GPT(cfg)
    print(f"\n{model.summary()}")

    # forward pass
    B, T = 2, 16
    idx = torch.randint(0, 128, (B, T))
    targets = torch.randint(0, 128, (B, T))
    logits, loss = model(idx, targets)
    print(f"Forward:  idx={tuple(idx.shape)} -> logits={tuple(logits.shape)}, loss={loss.item():.4f}")

    # inference (no targets)
    logits2, loss2 = model(idx)
    assert loss2 is None
    print(f"Inference: loss={loss2}")

    # generation
    prompt = torch.randint(0, 128, (1, 4))
    gen = model.generate(prompt, max_new_tokens=8, temperature=1.0, top_k=10)
    print(f"Generate: prompt={tuple(prompt.shape)} -> gen={tuple(gen.shape)}")

    # optimiser
    opt = model.configure_optimizers(0.1, 6e-4, (0.9, 0.95), "cpu")
    print(f"Optimizer: {type(opt).__name__}, groups={len(opt.param_groups)}")

    # tokenizer
    tok = GlyphTokenizer(vocab_size=128)
    assert tok.encode("1 2 3") == [1, 2, 3]
    assert tok.decode([1, 2, 3]) == "1 2 3"
    print(f"Tokenizer: encode/decode OK")

    # dataset
    ds = create_synthetic_dataset(block_size=16, vocab_size=128, num_samples=50, seed=42)
    x, y = ds[0]
    assert x.shape == (16,) and y.shape == (16,)
    print(f"Dataset:   len={len(ds)}, sample={tuple(x.shape)}")

    # dataloader
    loader = torch.utils.data.DataLoader(ds, batch_size=4, shuffle=True)
    bx, by = next(iter(loader))
    assert bx.shape == (4, 16)
    print(f"DataLoader: batch={tuple(bx.shape)}")

    print("\n" + "=" * 60)
    print("All self-tests passed.")
    print("=" * 60)
