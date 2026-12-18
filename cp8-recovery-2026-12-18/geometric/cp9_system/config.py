"""
cp9_system/config.py

Central configuration module for the CP8/CP9 sacred geometry transformer system.

Defines four dataclass configurations covering the GPT language model (CP8),
the dual-stream CP9 visual/contrastive architecture, training hyperparameters,
and data pipeline settings.  All configs support JSON round-trip serialization.

Example::
    >>> from config import GPTConfig, CP9Config, TrainingConfig, DataConfig
    >>> gpt_cfg = GPTConfig()
    >>> cp9_cfg = CP9Config()
    >>> train_cfg = TrainingConfig()
    >>> data_cfg = DataConfig()
    >>> gpt_cfg.save("gpt_config.json")
    >>> loaded = GPTConfig.load("gpt_config.json")
"""

from __future__ import annotations

import json
import logging
import os
from dataclasses import asdict, dataclass, field
from typing import Any, Dict, Optional

__all__ = [
    "GPTConfig",
    "CP9Config",
    "TrainingConfig",
    "DataConfig",
    "get_device",
]

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Helper utilities
# ---------------------------------------------------------------------------

def get_device(preference: str = "auto") -> str:
    """Return the best available torch device string.

    Args:
        preference: One of ``"auto"``, ``"cuda"``, ``"mps"``, ``"cpu"``.
            When ``"auto"`` the priority is ``cuda > mps > cpu``.

    Returns:
        A torch device string, e.g. ``"cuda"`` or ``"cpu"``.

    Raises:
        ValueError: If *preference* is not a recognized value.
    """
    if preference not in {"auto", "cuda", "mps", "cpu"}:
        raise ValueError(
            f"device preference must be one of 'auto', 'cuda', 'mps', 'cpu', "
            f"got {preference!r}"
        )

    if preference == "cpu":
        return "cpu"

    try:
        import torch
    except ImportError:  # pragma: no cover
        return "cpu"

    if preference == "cuda" or preference == "auto":
        if torch.cuda.is_available():
            return "cuda"

    if preference == "mps" or preference == "auto":
        if torch.backends.mps.is_available():
            return "mps"

    return "cpu"


def _serialize(value: Any) -> Any:
    """Recursively convert dataclass values to JSON-serializable primitives."""
    if isinstance(value, dict):
        return {k: _serialize(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_serialize(v) for v in value]
    return value


def _to_dict(cfg: Any) -> Dict[str, Any]:
    """Convert a dataclass instance to a plain dictionary."""
    return {k: _serialize(v) for k, v in asdict(cfg).items()}


# ---------------------------------------------------------------------------
# GPTConfig — CP8 Language Model
# ---------------------------------------------------------------------------

@dataclass
class GPTConfig:
    """Hyper-parameters for the CP8 GPT-2 style transformer (124 M params).

    Defaults target a 124 M-parameter model with 12 layers, 12 attention heads,
    768-dim embeddings, and a 1024-token sacred-geometry vocabulary.

    Attributes:
        block_size: Maximum context length (default 512, can be raised to 1024).
        vocab_size: Size of the sacred-geometry glyph vocabulary.
        n_layer: Number of transformer decoder blocks.
        n_head: Number of parallel self-attention heads.
        n_embd: Dimensionality of token and position embeddings.
        dropout: Dropout probability applied to embeddings, attention, and MLP.
        bias: Whether to include bias vectors in ``nn.Linear`` layers.
        weight_tying: Whether to tie token-embedding weights to the LM head.
    """

    block_size: int = 512
    vocab_size: int = 1024
    n_layer: int = 12
    n_head: int = 12
    n_embd: int = 768
    dropout: float = 0.1
    bias: bool = True
    weight_tying: bool = True

    # ------------------------------------------------------------------
    # Derived read-only properties
    # ------------------------------------------------------------------

    @property
    def num_parameters(self) -> int:
        """Approximate parameter count (embedding + transformer + head)."""
        # Embeddings
        params = self.vocab_size * self.n_embd           # wte
        params += self.block_size * self.n_embd          # wpe
        # Transformer blocks
        head_dim = self.n_embd // self.n_head
        per_block = (
            4 * self.n_embd * self.n_embd               # q, k, v, proj
            + 8 * self.n_embd * head_dim * self.n_head   # bias terms (approx)
            + 8 * self.n_embd * self.n_embd * 4          # MLP up + down
        )
        params += self.n_layer * per_block
        # LM head (if not weight-tied, else shared with wte)
        if not self.weight_tying:
            params += self.vocab_size * self.n_embd
        return params

    def validate(self) -> None:
        """Sanity-check configuration values.

        Raises:
            ValueError: If any hyper-parameter is inconsistent or out of range.
        """
        if self.vocab_size <= 0:
            raise ValueError(f"vocab_size must be positive, got {self.vocab_size}")
        if self.block_size <= 0:
            raise ValueError(f"block_size must be positive, got {self.block_size}")
        if self.n_layer <= 0:
            raise ValueError(f"n_layer must be positive, got {self.n_layer}")
        if self.n_head <= 0:
            raise ValueError(f"n_head must be positive, got {self.n_head}")
        if self.n_embd <= 0:
            raise ValueError(f"n_embd must be positive, got {self.n_embd}")
        if self.n_embd % self.n_head != 0:
            raise ValueError(
                f"n_embd ({self.n_embd}) must be divisible by n_head ({self.n_head})"
            )
        if not 0.0 <= self.dropout < 1.0:
            raise ValueError(f"dropout must be in [0, 1), got {self.dropout}")

    # ------------------------------------------------------------------
    # Serialization
    # ------------------------------------------------------------------

    def to_dict(self) -> Dict[str, Any]:
        """Export this config as a plain dictionary."""
        return _to_dict(self)

    def save(self, filepath: str) -> None:
        """Serialize this config to a JSON file.

        Args:
            filepath: Destination path (``.json`` extension recommended).

        Raises:
            OSError: If the directory cannot be created or the file cannot be
                written.
        """
        directory = os.path.dirname(filepath)
        if directory:
            os.makedirs(directory, exist_ok=True)
        with open(filepath, "w", encoding="utf-8") as fh:
            json.dump(self.to_dict(), fh, indent=2, ensure_ascii=False)
        logger.info("Saved GPTConfig to %s", filepath)

    @classmethod
    def load(cls, filepath: str) -> "GPTConfig":
        """Deserialize a :class:`GPTConfig` from a JSON file.

        Args:
            filepath: Path to a JSON file previously written by :meth:`save`.

        Returns:
            A fully populated ``GPTConfig`` instance.

        Raises:
            FileNotFoundError: If *filepath* does not exist.
            ValueError: If the JSON payload contains unexpected keys.
        """
        with open(filepath, "r", encoding="utf-8") as fh:
            payload: Dict[str, Any] = json.load(fh)

        valid_keys = {f.name for f in cls.__dataclass_fields__.values()}
        extra = set(payload.keys()) - valid_keys
        if extra:
            raise ValueError(
                f"Unexpected keys in {filepath!r}: {extra}. "
                f"Expected one of {valid_keys}."
            )

        return cls(**{k: v for k, v in payload.items() if k in valid_keys})

    def __repr__(self) -> str:  # pragma: no cover
        return (
            f"{self.__class__.__name__}("
            f"block_size={self.block_size}, "
            f"vocab_size={self.vocab_size}, "
            f"n_layer={self.n_layer}, "
            f"n_head={self.n_head}, "
            f"n_embd={self.n_embd}, "
            f"dropout={self.dropout}, "
            f"bias={self.bias}, "
            f"weight_tying={self.weight_tying})"
        )


# ---------------------------------------------------------------------------
# CP9Config — Dual-Stream Visual / Contrastive / Verifier
# ---------------------------------------------------------------------------

@dataclass
class CP9Config:
    """Hyper-parameters for the CP9 dual-stream architecture.

    CP9 extends CP8 with:
    1. A ViT-based visual encoder for diagram images.
    2. A GNN encoder for structured geometric graphs.
    3. Cross-modal fusion (cross-attention, gated, or concatenation).
    4. CLIP-style contrastive alignment between glyph sequences and visuals.
    5. A geometric verifier (neural, symbolic, or hybrid).

    Attributes:
        vit_patch_size: Pixel size of each ViT patch.
        vit_embed_dim: Embedding dimension inside the ViT encoder.
        vit_depth: Number of ViT transformer blocks.
        vit_num_heads: Number of attention heads in ViT.
        vit_mlp_ratio: Expansion ratio for ViT MLP layers.
        img_size: Input image resolution (assumes square images).

        gnn_hidden_dim: Hidden dimension for GNN message passing.
        gnn_num_layers: Number of GNN propagation layers.
        gnn_num_edge_types: Number of distinct edge relation types.

        fusion_type: Fusion mechanism — ``"cross_attention"``, ``"gated"``,
            or ``"concat"``.
        fusion_dim: Output dimension of the fusion module.

        contrastive_temperature: Temperature scalar τ for CLIP-style InfoNCE.
        contrastive_dim: Projection head output dimension.

        verifier_type: Verifier style — ``"neural"``, ``"symbolic"``,
            or ``"hybrid"``.
        verifier_threshold: Decision threshold for binary geometric validity.
    """

    # --- ViT ---
    vit_patch_size: int = 16
    vit_embed_dim: int = 768
    vit_depth: int = 6
    vit_num_heads: int = 12
    vit_mlp_ratio: float = 4.0
    img_size: int = 224

    # --- GNN ---
    gnn_hidden_dim: int = 256
    gnn_num_layers: int = 4
    gnn_num_edge_types: int = 8

    # --- Fusion ---
    fusion_type: str = "cross_attention"
    fusion_dim: int = 768

    # --- Contrastive ---
    contrastive_temperature: float = 0.07
    contrastive_dim: int = 256

    # --- Verifier ---
    verifier_type: str = "hybrid"
    verifier_threshold: float = 0.5

    # --- Valid fusion / verifier choices ---
    _VALID_FUSION: set = field(default_factory=lambda: {"cross_attention", "gated", "concat"})
    _VALID_VERIFIER: set = field(default_factory=lambda: {"neural", "symbolic", "hybrid"})

    def __post_init__(self) -> None:
        """Validate choices after dataclass construction."""
        self.validate()

    @property
    def vit_num_patches(self) -> int:
        """Number of non-overlapping patches per image.

        Returns:
            ``(img_size // patch_size) ** 2``.
        """
        if self.img_size % self.vit_patch_size != 0:
            raise ValueError(
                f"img_size ({self.img_size}) must be divisible by "
                f"vit_patch_size ({self.vit_patch_size})"
            )
        return (self.img_size // self.vit_patch_size) ** 2

    def validate(self) -> None:
        """Sanity-check CP9-specific values.

        Raises:
            ValueError: On any inconsistent or unsupported configuration.
        """
        if self.vit_patch_size <= 0:
            raise ValueError(f"vit_patch_size must be > 0, got {self.vit_patch_size}")
        if self.vit_embed_dim <= 0:
            raise ValueError(f"vit_embed_dim must be > 0, got {self.vit_embed_dim}")
        if self.vit_depth <= 0:
            raise ValueError(f"vit_depth must be > 0, got {self.vit_depth}")
        if self.vit_num_heads <= 0:
            raise ValueError(f"vit_num_heads must be > 0, got {self.vit_num_heads}")
        if self.img_size <= 0:
            raise ValueError(f"img_size must be > 0, got {self.img_size}")
        if self.img_size % self.vit_patch_size != 0:
            raise ValueError(
                f"img_size ({self.img_size}) must be divisible by "
                f"vit_patch_size ({self.vit_patch_size})"
            )

        if self.gnn_hidden_dim <= 0:
            raise ValueError(f"gnn_hidden_dim must be > 0, got {self.gnn_hidden_dim}")
        if self.gnn_num_layers <= 0:
            raise ValueError(f"gnn_num_layers must be > 0, got {self.gnn_num_layers}")
        if self.gnn_num_edge_types <= 0:
            raise ValueError(
                f"gnn_num_edge_types must be > 0, got {self.gnn_num_edge_types}"
            )

        if self.fusion_type not in self._VALID_FUSION:
            raise ValueError(
                f"fusion_type must be one of {self._VALID_FUSION}, "
                f"got {self.fusion_type!r}"
            )
        if self.fusion_dim <= 0:
            raise ValueError(f"fusion_dim must be > 0, got {self.fusion_dim}")

        if self.contrastive_temperature <= 0.0:
            raise ValueError(
                f"contrastive_temperature must be > 0, got {self.contrastive_temperature}"
            )
        if self.contrastive_dim <= 0:
            raise ValueError(
                f"contrastive_dim must be > 0, got {self.contrastive_dim}"
            )

        if self.verifier_type not in self._VALID_VERIFIER:
            raise ValueError(
                f"verifier_type must be one of {self._VALID_VERIFIER}, "
                f"got {self.verifier_type!r}"
            )
        if not 0.0 <= self.verifier_threshold <= 1.0:
            raise ValueError(
                f"verifier_threshold must be in [0, 1], got {self.verifier_threshold}"
            )

    # ------------------------------------------------------------------
    # Serialization
    # ------------------------------------------------------------------

    def to_dict(self) -> Dict[str, Any]:
        """Export this config as a plain dictionary."""
        return _to_dict(self)

    def save(self, filepath: str) -> None:
        """Serialize this config to a JSON file.

        Args:
            filepath: Destination path.

        Raises:
            OSError: If the directory cannot be created or the file cannot be
                written.
        """
        directory = os.path.dirname(filepath)
        if directory:
            os.makedirs(directory, exist_ok=True)
        with open(filepath, "w", encoding="utf-8") as fh:
            json.dump(self.to_dict(), fh, indent=2, ensure_ascii=False)
        logger.info("Saved CP9Config to %s", filepath)

    @classmethod
    def load(cls, filepath: str) -> "CP9Config":
        """Deserialize a :class:`CP9Config` from a JSON file.

        Args:
            filepath: Path to a JSON file previously written by :meth:`save`.

        Returns:
            A fully populated ``CP9Config`` instance.

        Raises:
            FileNotFoundError: If *filepath* does not exist.
            ValueError: If the JSON payload contains unexpected keys.
        """
        with open(filepath, "r", encoding="utf-8") as fh:
            payload: Dict[str, Any] = json.load(fh)

        valid_keys = {f.name for f in cls.__dataclass_fields__.values() if not f.name.startswith("_")}
        extra = set(payload.keys()) - valid_keys
        if extra:
            raise ValueError(
                f"Unexpected keys in {filepath!r}: {extra}. "
                f"Expected one of {valid_keys}."
            )

        return cls(**{k: v for k, v in payload.items() if k in valid_keys})

    def __repr__(self) -> str:  # pragma: no cover
        return (
            f"{self.__class__.__name__}("
            f"vit_patch_size={self.vit_patch_size}, "
            f"vit_depth={self.vit_depth}, "
            f"gnn_hidden_dim={self.gnn_hidden_dim}, "
            f"fusion_type={self.fusion_type!r}, "
            f"contrastive_temp={self.contrastive_temperature}, "
            f"verifier_type={self.verifier_type!r})"
        )


# ---------------------------------------------------------------------------
# TrainingConfig — Optimizer, Schedule, Loop
# ---------------------------------------------------------------------------

@dataclass
class TrainingConfig:
    """Training-loop hyper-parameters.

    Attributes:
        learning_rate: Peak learning rate after warmup.
        weight_decay: Coefficient for L2 regularization.
        beta1: First moment coefficient for Adam(W).
        beta2: Second moment coefficient for Adam(W).
        warmup_steps: Linear warmup steps at the start of training.
        max_steps: Total training steps.
        lr_decay: Learning-rate decay schedule — ``"cosine"`` or ``"linear"``.
        min_lr: Floor learning rate after full decay.
        batch_size: Global batch size (before gradient accumulation).
        gradient_accumulation_steps: Number of forward/backward passes per
            optimizer step.
        max_grad_norm: Gradient-clipping maximum L2 norm.
        eval_interval: Evaluate (and possibly log) every *N* steps.
        save_interval: Save checkpoint every *N* steps.
        device: Compute device — ``"auto"`` selects ``cuda > mps > cpu``.
        compile: Whether to ``torch.compile`` the model (PyTorch 2.0+).
        data_dir: Root directory containing training data.
        checkpoint_dir: Directory to write checkpoint files.
        log_dir: Directory for TensorBoard / CSV logs.
    """

    # Optimizer
    learning_rate: float = 6e-4
    weight_decay: float = 0.1
    beta1: float = 0.9
    beta2: float = 0.95

    # Schedule
    warmup_steps: int = 2000
    max_steps: int = 500_000
    lr_decay: str = "cosine"
    min_lr: float = 6e-5

    # Training
    batch_size: int = 32
    gradient_accumulation_steps: int = 8
    max_grad_norm: float = 1.0
    eval_interval: int = 500
    save_interval: int = 1000

    # Device
    device: str = "auto"
    compile: bool = False

    # Paths
    data_dir: str = "./data"
    checkpoint_dir: str = "./checkpoints"
    log_dir: str = "./logs"

    _VALID_DECAY: set = field(default_factory=lambda: {"cosine", "linear"})

    def __post_init__(self) -> None:
        """Validate training configuration."""
        self.validate()

    @property
    def effective_batch_size(self) -> int:
        """Global batch size accounting for gradient accumulation."""
        return self.batch_size * self.gradient_accumulation_steps

    def validate(self) -> None:
        """Sanity-check training hyper-parameters.

        Raises:
            ValueError: On any invalid setting.
        """
        if self.learning_rate <= 0.0:
            raise ValueError(f"learning_rate must be > 0, got {self.learning_rate}")
        if self.weight_decay < 0.0:
            raise ValueError(f"weight_decay must be >= 0, got {self.weight_decay}")
        if not 0.0 <= self.beta1 < 1.0:
            raise ValueError(f"beta1 must be in [0, 1), got {self.beta1}")
        if not 0.0 <= self.beta2 < 1.0:
            raise ValueError(f"beta2 must be in [0, 1), got {self.beta2}")

        if self.warmup_steps < 0:
            raise ValueError(f"warmup_steps must be >= 0, got {self.warmup_steps}")
        if self.max_steps <= 0:
            raise ValueError(f"max_steps must be > 0, got {self.max_steps}")
        if self.lr_decay not in self._VALID_DECAY:
            raise ValueError(
                f"lr_decay must be one of {self._VALID_DECAY}, got {self.lr_decay!r}"
            )
        if self.min_lr < 0.0 or self.min_lr > self.learning_rate:
            raise ValueError(
                f"min_lr ({self.min_lr}) must be in [0, learning_rate]"
            )

        if self.batch_size <= 0:
            raise ValueError(f"batch_size must be > 0, got {self.batch_size}")
        if self.gradient_accumulation_steps <= 0:
            raise ValueError(
                f"gradient_accumulation_steps must be > 0, "
                f"got {self.gradient_accumulation_steps}"
            )
        if self.max_grad_norm <= 0.0:
            raise ValueError(
                f"max_grad_norm must be > 0, got {self.max_grad_norm}"
            )

        if self.eval_interval <= 0:
            raise ValueError(f"eval_interval must be > 0, got {self.eval_interval}")
        if self.save_interval <= 0:
            raise ValueError(f"save_interval must be > 0, got {self.save_interval}")

    # ------------------------------------------------------------------
    # Serialization
    # ------------------------------------------------------------------

    def to_dict(self) -> Dict[str, Any]:
        """Export this config as a plain dictionary."""
        return _to_dict(self)

    def save(self, filepath: str) -> None:
        """Serialize this config to a JSON file.

        Args:
            filepath: Destination path.

        Raises:
            OSError: If the directory cannot be created or the file cannot be
                written.
        """
        directory = os.path.dirname(filepath)
        if directory:
            os.makedirs(directory, exist_ok=True)
        with open(filepath, "w", encoding="utf-8") as fh:
            json.dump(self.to_dict(), fh, indent=2, ensure_ascii=False)
        logger.info("Saved TrainingConfig to %s", filepath)

    @classmethod
    def load(cls, filepath: str) -> "TrainingConfig":
        """Deserialize a :class:`TrainingConfig` from a JSON file.

        Args:
            filepath: Path to a JSON file previously written by :meth:`save`.

        Returns:
            A fully populated ``TrainingConfig`` instance.

        Raises:
            FileNotFoundError: If *filepath* does not exist.
            ValueError: If the JSON payload contains unexpected keys.
        """
        with open(filepath, "r", encoding="utf-8") as fh:
            payload: Dict[str, Any] = json.load(fh)

        valid_keys = {f.name for f in cls.__dataclass_fields__.values() if not f.name.startswith("_")}
        extra = set(payload.keys()) - valid_keys
        if extra:
            raise ValueError(
                f"Unexpected keys in {filepath!r}: {extra}. "
                f"Expected one of {valid_keys}."
            )

        return cls(**{k: v for k, v in payload.items() if k in valid_keys})


# ---------------------------------------------------------------------------
# DataConfig — Pipeline / File Paths
# ---------------------------------------------------------------------------

@dataclass
class DataConfig:
    """Data-source and pre-processing configuration.

    Attributes:
        vocab_file: Path to the glyph-vocabulary JSON file.
        train_file: Path to the training glyph-sequence text file.
        val_file: Path to the validation glyph-sequence text file.
        diagram_dir: Directory containing geometric diagram images.
        synthetic_sequences: Number of synthetic sequences to generate if real
            data is insufficient.
        seq_length: Maximum sequence length for model inputs.
        augmentation: Whether to apply random data augmentation.
    """

    vocab_file: str = "./data/glyph_vocab.json"
    train_file: str = "./data/train_glyph_sequences.txt"
    val_file: str = "./data/val_glyph_sequences.txt"
    diagram_dir: str = "./data/diagrams"
    synthetic_sequences: int = 100_000
    seq_length: int = 512
    augmentation: bool = True

    def validate(self) -> None:
        """Sanity-check data configuration.

        Raises:
            ValueError: On any invalid setting.
        """
        if self.synthetic_sequences < 0:
            raise ValueError(
                f"synthetic_sequences must be >= 0, got {self.synthetic_sequences}"
            )
        if self.seq_length <= 0:
            raise ValueError(f"seq_length must be > 0, got {self.seq_length}")

    # ------------------------------------------------------------------
    # Serialization
    # ------------------------------------------------------------------

    def to_dict(self) -> Dict[str, Any]:
        """Export this config as a plain dictionary."""
        return _to_dict(self)

    def save(self, filepath: str) -> None:
        """Serialize this config to a JSON file.

        Args:
            filepath: Destination path.

        Raises:
            OSError: If the directory cannot be created or the file cannot be
                written.
        """
        directory = os.path.dirname(filepath)
        if directory:
            os.makedirs(directory, exist_ok=True)
        with open(filepath, "w", encoding="utf-8") as fh:
            json.dump(self.to_dict(), fh, indent=2, ensure_ascii=False)
        logger.info("Saved DataConfig to %s", filepath)

    @classmethod
    def load(cls, filepath: str) -> "DataConfig":
        """Deserialize a :class:`DataConfig` from a JSON file.

        Args:
            filepath: Path to a JSON file previously written by :meth:`save`.

        Returns:
            A fully populated ``DataConfig`` instance.

        Raises:
            FileNotFoundError: If *filepath* does not exist.
            ValueError: If the JSON payload contains unexpected keys.
        """
        with open(filepath, "r", encoding="utf-8") as fh:
            payload: Dict[str, Any] = json.load(fh)

        valid_keys = {f.name for f in cls.__dataclass_fields__.values()}
        extra = set(payload.keys()) - valid_keys
        if extra:
            raise ValueError(
                f"Unexpected keys in {filepath!r}: {extra}. "
                f"Expected one of {valid_keys}."
            )

        return cls(**{k: v for k, v in payload.items() if k in valid_keys})


# ---------------------------------------------------------------------------
# Convenience: load *all* configs from a directory
# ---------------------------------------------------------------------------

def load_all_configs(config_dir: str) -> Dict[str, Any]:
    """Load all four config files from a directory.

    Looks for ``gpt.json``, ``cp9.json``, ``training.json``, and ``data.json``.

    Args:
        config_dir: Directory containing the JSON config files.

    Returns:
        Dictionary mapping config name (lowercase) to loaded instance.

    Raises:
        FileNotFoundError: If *config_dir* does not exist.
    """
    if not os.path.isdir(config_dir):
        raise FileNotFoundError(f"Config directory not found: {config_dir}")

    configs: Dict[str, Any] = {}
    name_map = {
        "gpt": GPTConfig,
        "cp9": CP9Config,
        "training": TrainingConfig,
        "data": DataConfig,
    }

    for name, cls in name_map.items():
        path = os.path.join(config_dir, f"{name}.json")
        if os.path.exists(path):
            configs[name] = cls.load(path)
            logger.info("Loaded %s from %s", cls.__name__, path)
        else:
            logger.warning("Missing config file: %s (using defaults)", path)
            configs[name] = cls()

    return configs


# ---------------------------------------------------------------------------
# Example usage
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)

    # 1. Build configs with defaults
    gpt_cfg = GPTConfig()
    cp9_cfg = CP9Config()
    train_cfg = TrainingConfig()
    data_cfg = DataConfig()

    print("=" * 60)
    print("CP8/CP9 Sacred Geometry Transformer — Configuration")
    print("=" * 60)
    print(f"\nGPTConfig:     {gpt_cfg}")
    print(f"CP9Config:     {cp9_cfg}")
    print(f"TrainingConfig: effective_batch={train_cfg.effective_batch_size}")
    print(f"DataConfig:    {data_cfg}")

    # 2. Validate
    gpt_cfg.validate()
    cp9_cfg.validate()
    train_cfg.validate()
    data_cfg.validate()
    print("\nAll configurations validated successfully.")

    # 3. Save round-trip
    os.makedirs("/mnt/agents/output/cp9_system/_demo_configs", exist_ok=True)
    gpt_cfg.save("/mnt/agents/output/cp9_system/_demo_configs/gpt.json")
    cp9_cfg.save("/mnt/agents/output/cp9_system/_demo_configs/cp9.json")
    train_cfg.save("/mnt/agents/output/cp9_system/_demo_configs/training.json")
    data_cfg.save("/mnt/agents/output/cp9_system/_demo_configs/data.json")

    # 4. Load round-trip
    gpt_loaded = GPTConfig.load("/mnt/agents/output/cp9_system/_demo_configs/gpt.json")
    cp9_loaded = CP9Config.load("/mnt/agents/output/cp9_system/_demo_configs/cp9.json")
    train_loaded = TrainingConfig.load("/mnt/agents/output/cp9_system/_demo_configs/training.json")
    data_loaded = DataConfig.load("/mnt/agents/output/cp9_system/_demo_configs/data.json")

    assert gpt_loaded.to_dict() == gpt_cfg.to_dict()
    assert cp9_loaded.to_dict() == cp9_cfg.to_dict()
    assert train_loaded.to_dict() == train_cfg.to_dict()
    assert data_loaded.to_dict() == data_cfg.to_dict()
    print("JSON round-trip serialization OK.")

    # 5. Device detection
    print(f"Auto-detected device: {get_device('auto')}")

    # 6. Approximate parameter count
    print(f"Approx. GPT parameters: {gpt_cfg.num_parameters:,}")

    print("\nDemo complete.")
