"""
train_cp9.py

Three-stage curriculum training pipeline for the CP9 dual-stream model.

Stages::
    1. **Visual Pre-training**     — Train ViT+GNN on diagram reconstruction.
    2. **Contrastive Alignment**   — Freeze visual, align symbolic<->visual.
    3. **Joint Training**          — Full model with generation + alignment + verifier.

Features::
    * Cosine / linear LR scheduling with warmup
    * Gradient clipping and gradient accumulation
    * Automatic mixed precision (AMP) training
    * Checkpoint saving / loading with resume support
    * TensorBoard + CSV logging
    * Per-stage optimizer configuration
    * Curriculum learning with progressive unfreezing

Usage::
    # Stage 1: Visual pre-training
    $ python train_cp9.py --stage 1 --config_dir ./configs

    # Stage 2: Contrastive alignment
    $ python train_cp9.py --stage 2 --config_dir ./configs

    # Stage 3: Joint training
    $ python train_cp9.py --stage 3 --config_dir ./configs

    # All stages sequentially
    $ python train_cp9.py --stage all --config_dir ./configs
"""

from __future__ import annotations

import argparse
import csv
import logging
import math
import os
import random
import time
from collections import defaultdict
from contextlib import nullcontext
from pathlib import Path
from typing import Any, Dict, Iterator, List, Optional, Tuple

import torch
import torch.nn as nn
import torch.nn.functional as F
from torch import Tensor
from torch.cuda.amp import GradScaler, autocast
from torch.utils.data import DataLoader, Dataset, random_split

from config import CP9Config, DataConfig, GPTConfig, TrainingConfig, get_device
from cp9_hybrid import CP9Hybrid, GPT
from geometric_verifier import EuclideanVerifier, HybridVerifier, NeuralVerifier

__all__ = [
    "train_stage1_visual",
    "train_stage2_alignment",
    "train_stage3_joint",
    "main",
]

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# 0. Synthetic Datasets (for when real data is not available)
# ---------------------------------------------------------------------------


class SyntheticDiagramDataset(Dataset):
    """Synthetic dataset of diagram-image / coordinate pairs.

    Generates random geometric constructions as images and their
    corresponding coordinate representations for Stage 1 visual pre-training.

    Args:
        num_samples:   Number of synthetic samples to generate.
        img_size:      Spatial resolution of generated images.
        max_elements:  Maximum geometric primitives per sample.
        coord_dim:     Dimension of coordinate encoding per element.
    """

    def __init__(
        self,
        num_samples: int = 10_000,
        img_size: int = 224,
        max_elements: int = 32,
        coord_dim: int = 12,
    ) -> None:
        self.num_samples = num_samples
        self.img_size = img_size
        self.max_elements = max_elements
        self.coord_dim = coord_dim

    def __len__(self) -> int:
        return self.num_samples

    def __getitem__(self, idx: int) -> Dict[str, Tensor]:
        """Return a single synthetic sample.

        Returns:
            Dict with keys:
            * ``"image"``:       ``(3, H, W)`` image tensor
            * ``"coordinates"``: ``(max_elements, coord_dim)`` coordinate encoding
            * ``"label"``:       scalar label (0=invalid, 1=valid)
        """
        rng = torch.Generator().manual_seed(idx)

        # Generate random image (simulated diagram)
        image = torch.randn(3, self.img_size, self.img_size, generator=rng)
        image = torch.sigmoid(image)  # Simulate image in [0, 1]

        # Generate coordinate encoding
        num_elements = torch.randint(1, self.max_elements + 1, (1,), generator=rng).item()
        coords = torch.zeros(self.max_elements, self.coord_dim)

        for i in range(num_elements):
            element_type = torch.randint(0, 4, (1,), generator=rng).item()
            coords[i, 0] = float(element_type)
            if element_type == 0:  # Circle
                coords[i, 1] = torch.rand(1, generator=rng).item() * 2 - 1  # cx
                coords[i, 2] = torch.rand(1, generator=rng).item() * 2 - 1  # cy
                coords[i, 3] = torch.rand(1, generator=rng).item() * 0.8 + 0.1  # r
            elif element_type == 1:  # Line
                coords[i, 1] = torch.rand(1, generator=rng).item() * 2 - 1
                coords[i, 2] = torch.rand(1, generator=rng).item() * 2 - 1
                coords[i, 3] = torch.rand(1, generator=rng).item() * 2 - 1
                coords[i, 4] = torch.rand(1, generator=rng).item() * 2 - 1
            elif element_type == 2:  # Point
                coords[i, 1] = torch.rand(1, generator=rng).item() * 2 - 1
                coords[i, 2] = torch.rand(1, generator=rng).item() * 2 - 1
            else:  # Polygon (simplified)
                for v in range(3):
                    coords[i, 1 + v * 2] = torch.rand(1, generator=rng).item() * 2 - 1
                    coords[i, 2 + v * 2] = torch.rand(1, generator=rng).item() * 2 - 1

        # Mark remaining slots as empty
        for i in range(num_elements, self.max_elements):
            coords[i, 0] = -1.0

        # Random validity label
        label = torch.randint(0, 2, (1,), generator=rng).float().item()

        return {
            "image": image,
            "coordinates": coords,
            "label": torch.tensor(label),
        }


class SyntheticGlyphDiagramDataset(Dataset):
    """Synthetic dataset of paired glyph sequences and diagram images.

    Used for Stage 2 contrastive alignment training.  Each sample
    contains a glyph token sequence and a corresponding diagram image
    that represents the same geometric construction.

    Args:
        num_samples:    Number of samples.
        vocab_size:     Glyph vocabulary size.
        seq_length:     Maximum sequence length.
        img_size:       Image resolution.
        cp9_config:     CP9Config for visual encoder dimensions.
    """

    def __init__(
        self,
        num_samples: int = 10_000,
        vocab_size: int = 1024,
        seq_length: int = 512,
        img_size: int = 224,
        cp9_config: Optional[CP9Config] = None,
    ) -> None:
        self.num_samples = num_samples
        self.vocab_size = vocab_size
        self.seq_length = seq_length
        self.img_size = img_size
        self.cp9_config = cp9_config or CP9Config()

    def __len__(self) -> int:
        return self.num_samples

    def __getitem__(self, idx: int) -> Dict[str, Tensor]:
        """Return paired glyph sequence and diagram image.

        Returns:
            Dict with keys:
            * ``"glyph_ids"``: ``(seq_length,)`` token sequence
            * ``"image"``:     ``(3, H, W)`` diagram image
            * ``"is_match"``:  scalar (1.0 = positive pair, 0.0 = negative)
        """
        rng = torch.Generator().manual_seed(idx)

        # Random glyph sequence
        seq_len = torch.randint(16, self.seq_length + 1, (1,), generator=rng).item()
        glyph_ids = torch.zeros(self.seq_length, dtype=torch.long)
        glyph_ids[:seq_len] = torch.randint(
            0, self.vocab_size, (seq_len,), generator=rng
        )
        # Pad rest with -100 (ignore index)
        glyph_ids[seq_len:] = -100

        # Corresponding image
        image = torch.randn(3, self.img_size, self.img_size, generator=rng)
        image = torch.sigmoid(image)

        return {
            "glyph_ids": glyph_ids,
            "image": image,
            "seq_length": torch.tensor(seq_len),
            "is_match": torch.tensor(1.0),  # Positive pair
        }

    def get_negative_pair(self, idx: int) -> Dict[str, Tensor]:
        """Get a mismatched glyph-image pair (negative sample)."""
        # Glyph from idx, image from different sample
        glyph_sample = self.__getitem__(idx)
        img_idx = (idx + random.randint(1, self.num_samples - 1)) % self.num_samples
        img_sample = self.__getitem__(img_idx)

        return {
            "glyph_ids": glyph_sample["glyph_ids"],
            "image": img_sample["image"],
            "seq_length": glyph_sample["seq_length"],
            "is_match": torch.tensor(0.0),  # Negative pair
        }


# ---------------------------------------------------------------------------
# 1. Training Utilities
# ---------------------------------------------------------------------------


def get_lr(step: int, config: TrainingConfig) -> float:
    """Compute the learning rate for a given training step.

    Applies linear warmup followed by cosine or linear decay to
    :attr:`config.min_lr`.

    Args:
        step:   Current training step (0-indexed).
        config: Training configuration.

    Returns:
        Learning rate as a float.
    """
    if step < config.warmup_steps:
        # Linear warmup
        return config.learning_rate * (step + 1) / config.warmup_steps

    if step >= config.max_steps:
        return config.min_lr

    # Decay phase
    decay_ratio = (step - config.warmup_steps) / (config.max_steps - config.warmup_steps)

    if config.lr_decay == "cosine":
        # Cosine decay to min_lr
        coeff = 0.5 * (1.0 + math.cos(math.pi * decay_ratio))
        return config.min_lr + coeff * (config.learning_rate - config.min_lr)
    else:
        # Linear decay
        return config.learning_rate - decay_ratio * (config.learning_rate - config.min_lr)


def setup_optimizer(
    model: nn.Module,
    config: TrainingConfig,
    parameter_groups: Optional[List[Dict[str, Any]]] = None,
) -> torch.optim.Optimizer:
    """Create an AdamW optimizer.

    Args:
        model:             The model to optimize.
        config:            Training configuration.
        parameter_groups:  Optional custom parameter groups with per-group
                           ``lr_scale`` values.  If ``None``, uses all
                           trainable parameters with the base LR.

    Returns:
        Configured :class:`torch.optim.AdamW` instance.
    """
    if parameter_groups is not None:
        # Apply per-group LR scaling
        for group in parameter_groups:
            lr_scale = group.pop("lr_scale", 1.0)
            group["lr"] = config.learning_rate * lr_scale
            if "weight_decay" not in group:
                group["weight_decay"] = config.weight_decay
        optimizer = torch.optim.AdamW(
            parameter_groups,
            betas=(config.beta1, config.beta2),
        )
    else:
        optimizer = torch.optim.AdamW(
            [p for p in model.parameters() if p.requires_grad],
            lr=config.learning_rate,
            betas=(config.beta1, config.beta2),
            weight_decay=config.weight_decay,
        )
    return optimizer


def save_checkpoint(
    filepath: str,
    model: nn.Module,
    optimizer: torch.optim.Optimizer,
    step: int,
    loss: float,
    config: Optional[Any] = None,
    extra: Optional[Dict[str, Any]] = None,
) -> None:
    """Save a training checkpoint.

    Args:
        filepath:   Destination path (``.pt`` extension recommended).
        model:      Model to save.
        optimizer:  Optimizer to save.
        step:       Current training step.
        loss:       Current loss value.
        config:     Optional config object to serialize.
        extra:      Additional state dict entries.
    """
    directory = os.path.dirname(filepath)
    if directory:
        os.makedirs(directory, exist_ok=True)

    checkpoint = {
        "step": step,
        "model_state_dict": model.state_dict(),
        "optimizer_state_dict": optimizer.state_dict(),
        "loss": loss,
    }
    if config is not None:
        checkpoint["config"] = config.to_dict() if hasattr(config, "to_dict") else config
    if extra is not None:
        checkpoint.update(extra)

    torch.save(checkpoint, filepath)
    logger.info("Saved checkpoint to %s (step=%d, loss=%.4f)", filepath, step, loss)


def load_checkpoint(
    filepath: str,
    model: nn.Module,
    optimizer: Optional[torch.optim.Optimizer] = None,
    device: str = "cpu",
) -> Dict[str, Any]:
    """Load a training checkpoint.

    Args:
        filepath:   Path to checkpoint file.
        model:      Model to load state into.
        optimizer:  Optional optimizer to load state into.
        device:     Device to map tensors to.

    Returns:
        Dictionary with checkpoint metadata (step, loss, etc.).
    """
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"Checkpoint not found: {filepath}")

    checkpoint = torch.load(filepath, map_location=device)
    model.load_state_dict(checkpoint["model_state_dict"])

    if optimizer is not None and "optimizer_state_dict" in checkpoint:
        optimizer.load_state_dict(checkpoint["optimizer_state_dict"])

    step = checkpoint.get("step", 0)
    loss = checkpoint.get("loss", float("inf"))
    logger.info("Loaded checkpoint from %s (step=%d, loss=%.4f)", filepath, step, loss)
    return checkpoint


class MetricsLogger:
    """Unified metrics logger: prints to console, writes CSV, and
    optionally logs to TensorBoard.

    Args:
        log_dir:        Directory for log files.
        use_tensorboard: Whether to use TensorBoard.  Default: ``True``.
    """

    def __init__(
        self,
        log_dir: str = "./logs",
        use_tensorboard: bool = True,
    ) -> None:
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(parents=True, exist_ok=True)
        self.use_tensorboard = use_tensorboard

        # CSV file
        self.csv_path = self.log_dir / "metrics.csv"
        self.csv_file: Optional[Any] = None
        self.csv_writer: Optional[Any] = None

        # TensorBoard
        self.writer: Optional[Any] = None
        if use_tensorboard:
            try:
                from torch.utils.tensorboard import SummaryWriter
                self.writer = SummaryWriter(str(self.log_dir / "tensorboard"))
            except ImportError:
                logger.warning("TensorBoard not available; using CSV only.")

    def _ensure_csv(self, headers: List[str]) -> None:
        """Initialize CSV file with headers if not already open."""
        if self.csv_file is None:
            self.csv_file = open(self.csv_path, "w", newline="")
            self.csv_writer = csv.writer(self.csv_file)
            self.csv_writer.writerow(headers)
            self.csv_file.flush()

    def log(self, step: int, metrics: Dict[str, float]) -> None:
        """Log metrics at a given training step.

        Args:
            step:     Training step number.
            metrics:  Dictionary of metric name -> value.
        """
        # Ensure CSV is initialized
        headers = ["step"] + list(metrics.keys())
        self._ensure_csv(headers)

        # Write CSV
        row = [step] + [metrics.get(k, "") for k in headers[1:]]
        if self.csv_writer is not None:
            self.csv_writer.writerow(row)
            self.csv_file.flush()

        # TensorBoard
        if self.writer is not None:
            for key, value in metrics.items():
                if isinstance(value, (int, float)):
                    self.writer.add_scalar(key, value, step)

        # Console
        metrics_str = ", ".join(f"{k}={v:.4f}" for k, v in metrics.items())
        logger.info("[Step %6d] %s", step, metrics_str)

    def close(self) -> None:
        """Close all log files."""
        if self.csv_file is not None:
            self.csv_file.close()
        if self.writer is not None:
            self.writer.close()


# ---------------------------------------------------------------------------
# 2. Stage 1: Visual Pre-training
# ---------------------------------------------------------------------------


def train_stage1_visual(
    config: TrainingConfig,
    cp9_config: CP9Config,
    data_config: DataConfig,
    resume_from: Optional[str] = None,
) -> str:
    """Stage 1: Pre-train the visual stream (ViT + GNN) on diagram data.

    Trains the HybridVisualEncoder to reconstruct or classify geometric
    diagrams.  The symbolic stream (CP8) is not involved in this stage.

    Args:
        config:       Training configuration.
        cp9_config:   CP9 architecture configuration.
        data_config:  Data pipeline configuration.
        resume_from:  Optional checkpoint path to resume from.

    Returns:
        Path to the saved checkpoint file.
    """
    logger.info("=" * 60)
    logger.info("STAGE 1: Visual Pre-training")
    logger.info("=" * 60)

    device = get_device(config.device)
    logger.info("Using device: %s", device)

    # ---- Create synthetic dataset (or load real data) ----
    logger.info("Creating synthetic diagram dataset...")
    full_dataset = SyntheticDiagramDataset(
        num_samples=data_config.synthetic_sequences,
        img_size=cp9_config.img_size,
    )

    train_size = int(0.9 * len(full_dataset))
    val_size = len(full_dataset) - train_size
    train_ds, val_ds = random_split(
        full_dataset, [train_size, val_size],
        generator=torch.Generator().manual_seed(42),
    )

    train_loader = DataLoader(
        train_ds,
        batch_size=config.batch_size,
        shuffle=True,
        num_workers=4,
        pin_memory=True,
        drop_last=True,
    )
    val_loader = DataLoader(
        val_ds,
        batch_size=config.batch_size,
        shuffle=False,
        num_workers=2,
        pin_memory=True,
    )

    logger.info(f"Train: {len(train_ds):,} samples")
    logger.info(f"Val:   {len(val_ds):,} samples")

    # ---- Build model (visual encoder only) ----
    logger.info("Building visual encoder...")
    gpt_cfg = GPTConfig(
        vocab_size=cp9_config.contrastive_dim,
        n_layer=1,
        n_embd=cp9_config.fusion_dim,
    )
    gpt_stub = GPT(gpt_cfg)
    cp9_model = CP9Hybrid(gpt_stub, cp9_config)

    # Freeze everything except the visual encoder
    for param in cp9_model.parameters():
        param.requires_grad = False
    for param in cp9_model.visual_encoder.parameters():
        param.requires_grad = True

    cp9_model = cp9_model.to(device)

    # Task head: binary classification (valid/invalid geometry)
    validity_head = nn.Sequential(
        nn.Linear(cp9_config.fusion_dim, 256),
        nn.ReLU(),
        nn.Dropout(0.1),
        nn.Linear(256, 1),
    ).to(device)

    # Optimizer (visual encoder + validity head only)
    params = list(cp9_model.visual_encoder.parameters()) + \
             list(validity_head.parameters())
    optimizer = torch.optim.AdamW(
        params,
        lr=config.learning_rate,
        betas=(config.beta1, config.beta2),
        weight_decay=config.weight_decay,
    )

    # Resume
    start_step = 0
    if resume_from:
        ckpt = load_checkpoint(resume_from, cp9_model, optimizer, device)
        start_step = ckpt.get("step", 0)

    # AMP
    scaler = GradScaler() if device == "cuda" else None
    autocast_context = autocast() if device == "cuda" else nullcontext()

    # Logger
    metrics_logger = MetricsLogger(config.log_dir)

    # ---- Training loop ----
    cp9_model.train()
    best_val_loss = float("inf")
    train_iter = iter(train_loader)

    logger.info("Starting training loop...")
    for step in range(start_step, config.max_steps):
        t0 = time.time()

        # Get batch
        try:
            batch = next(train_iter)
        except StopIteration:
            train_iter = iter(train_loader)
            batch = next(train_iter)

        images = batch["image"].to(device, non_blocking=True)              # (B, 3, H, W)
        coordinates = batch["coordinates"].to(device, non_blocking=True)    # (B, N, D)
        labels = batch["label"].to(device, non_blocking=True)              # (B,)

        # LR schedule
        lr = get_lr(step, config)
        for param_group in optimizer.param_groups:
            param_group["lr"] = lr

        # Forward + backward
        with autocast_context:
            # Encode images
            visual_features = cp9_model.visual_encoder(image=images)  # (B, fusion_dim)

            # Predict validity
            scores = validity_head(visual_features).squeeze(-1)       # (B,)
            loss = F.binary_cross_entropy_with_logits(scores, labels.float())

        # Scale loss for gradient accumulation
        loss = loss / config.gradient_accumulation_steps

        if scaler is not None:
            scaler.scale(loss).backward()
        else:
            loss.backward()

        # Optimizer step
        if (step + 1) % config.gradient_accumulation_steps == 0:
            if scaler is not None:
                scaler.unscale_(optimizer)
            torch.nn.utils.clip_grad_norm_(
                list(cp9_model.visual_encoder.parameters()) +
                list(validity_head.parameters()),
                config.max_grad_norm,
            )
            if scaler is not None:
                scaler.step(optimizer)
                scaler.update()
            else:
                optimizer.step()
            optimizer.zero_grad()

        # Logging
        if step % config.eval_interval == 0:
            metrics_logger.log(step, {
                "train/loss": loss.item() * config.gradient_accumulation_steps,
                "train/lr": lr,
                "train/stage": 1.0,
            })

        # Validation
        if step % (config.eval_interval * 5) == 0 and step > 0:
            cp9_model.eval()
            val_losses = []
            with torch.no_grad():
                for val_batch in val_loader:
                    v_images = val_batch["image"].to(device)
                    v_labels = val_batch["label"].to(device)

                    v_features = cp9_model.visual_encoder(image=v_images)
                    v_scores = validity_head(v_features).squeeze(-1)
                    v_loss = F.binary_cross_entropy_with_logits(
                        v_scores, v_labels.float()
                    )
                    val_losses.append(v_loss.item())

            val_loss = sum(val_losses) / max(len(val_losses), 1)
            metrics_logger.log(step, {
                "val/loss": val_loss,
                "train/stage": 1.0,
            })

            # Save best
            if val_loss < best_val_loss:
                best_val_loss = val_loss
                ckpt_path = os.path.join(
                    config.checkpoint_dir,
                    "stage1_visual_best.pt",
                )
                save_checkpoint(
                    ckpt_path,
                    cp9_model,
                    optimizer,
                    step,
                    val_loss,
                    cp9_config,
                )
            cp9_model.train()

        # Periodic checkpoint
        if step % config.save_interval == 0 and step > 0:
            ckpt_path = os.path.join(
                config.checkpoint_dir,
                f"stage1_visual_step_{step}.pt",
            )
            save_checkpoint(
                ckpt_path,
                cp9_model,
                optimizer,
                step,
                loss.item(),
                cp9_config,
            )

    # ---- Final save ----
    final_path = os.path.join(config.checkpoint_dir, "stage1_visual_final.pt")
    save_checkpoint(final_path, cp9_model, optimizer, config.max_steps, best_val_loss, cp9_config)
    metrics_logger.close()

    logger.info("Stage 1 complete. Best val loss: %.4f", best_val_loss)
    logger.info("Checkpoint saved to: %s", final_path)

    return final_path


# ---------------------------------------------------------------------------
# 3. Stage 2: Contrastive Alignment
# ---------------------------------------------------------------------------


def train_stage2_alignment(
    config: TrainingConfig,
    cp9_config: CP9Config,
    data_config: DataConfig,
    stage1_checkpoint: Optional[str] = None,
    resume_from: Optional[str] = None,
) -> str:
    """Stage 2: Contrastive alignment between symbolic and visual streams.

    Freezes the visual encoder (pre-trained from Stage 1) and trains
    the contrastive projection heads to align glyph sequences with their
    corresponding diagram images.  Uses CLIP-style symmetric InfoNCE loss.

    Args:
        config:           Training configuration.
        cp9_config:       CP9 architecture configuration.
        data_config:      Data pipeline configuration.
        stage1_checkpoint: Path to Stage 1 checkpoint to load visual encoder from.
        resume_from:       Optional checkpoint path to resume from.

    Returns:
        Path to saved checkpoint.
    """
    logger.info("=" * 60)
    logger.info("STAGE 2: Contrastive Alignment")
    logger.info("=" * 60)

    device = get_device(config.device)
    logger.info("Using device: %s", device)

    # ---- Dataset ----
    logger.info("Creating paired glyph-diagram dataset...")
    gpt_cfg = GPTConfig(
        vocab_size=cp9_config.contrastive_dim,
        block_size=512,
        n_layer=12,
        n_embd=768,
    )

    full_dataset = SyntheticGlyphDiagramDataset(
        num_samples=data_config.synthetic_sequences,
        vocab_size=gpt_cfg.vocab_size,
        seq_length=data_config.seq_length,
        img_size=cp9_config.img_size,
        cp9_config=cp9_config,
    )

    train_size = int(0.9 * len(full_dataset))
    val_size = len(full_dataset) - train_size
    train_ds, val_ds = random_split(
        full_dataset, [train_size, val_size],
        generator=torch.Generator().manual_seed(42),
    )

    train_loader = DataLoader(
        train_ds,
        batch_size=config.batch_size,
        shuffle=True,
        num_workers=4,
        pin_memory=True,
        drop_last=True,
    )
    val_loader = DataLoader(
        val_ds,
        batch_size=config.batch_size,
        shuffle=False,
        num_workers=2,
        pin_memory=True,
    )

    logger.info(f"Train: {len(train_ds):,} samples")
    logger.info(f"Val:   {len(val_ds):,} samples")

    # ---- Build model ----
    logger.info("Building CP9 model...")
    cp8 = GPT(gpt_cfg)
    cp9_model = CP9Hybrid(cp8, cp9_config)

    # Load Stage 1 visual encoder weights
    if stage1_checkpoint and os.path.exists(stage1_checkpoint):
        logger.info("Loading Stage 1 visual encoder from %s", stage1_checkpoint)
        ckpt = torch.load(stage1_checkpoint, map_location=device)
        cp9_model.load_state_dict(ckpt["model_state_dict"], strict=False)

    # Freeze CP8 base entirely
    for param in cp9_model.cp8.parameters():
        param.requires_grad = False

    # Freeze visual encoder (mostly) — only train projection heads + LoRA
    for param in cp9_model.visual_encoder.parameters():
        param.requires_grad = False
    # Optionally unfreeze last ViT block for fine-tuning
    if hasattr(cp9_model.visual_encoder.vit, "blocks") and cp9_model.visual_encoder.vit.blocks:
        for param in cp9_model.visual_encoder.vit.blocks[-1].parameters():
            param.requires_grad = True

    cp9_model = cp9_model.to(device)

    # Optimizer: only contrastive heads, LoRA, and last ViT block
    trainable_params = [
        p for p in cp9_model.lora_adapters.parameters() if p.requires_grad
    ] + [
        p for p in cp9_model.contrastive_head_glyph.parameters() if p.requires_grad
    ] + [
        p for p in cp9_model.contrastive_head_visual.parameters() if p.requires_grad
    ] + [
        p for p in cp9_model.logit_scale.parameters() if p.requires_grad
    ] + [
        p for p in cp9_model.cross_attention.parameters() if p.requires_grad
    ] + [
        p for p in cp9_model.gated_fusion.parameters() if p.requires_grad
    ]
    # Add last ViT block params
    if hasattr(cp9_model.visual_encoder.vit, "blocks"):
        trainable_params += [
            p for p in cp9_model.visual_encoder.vit.blocks[-1].parameters()
            if p.requires_grad
        ]

    optimizer = torch.optim.AdamW(
        trainable_params,
        lr=config.learning_rate,
        betas=(config.beta1, config.beta2),
        weight_decay=config.weight_decay,
    )

    start_step = 0
    if resume_from:
        ckpt = load_checkpoint(resume_from, cp9_model, optimizer, device)
        start_step = ckpt.get("step", 0)

    scaler = GradScaler() if device == "cuda" else None
    autocast_context = autocast() if device == "cuda" else nullcontext()
    metrics_logger = MetricsLogger(config.log_dir)

    # ---- Training loop ----
    cp9_model.train()
    best_val_loss = float("inf")
    train_iter = iter(train_loader)

    logger.info("Starting contrastive alignment training...")
    for step in range(start_step, config.max_steps):
        try:
            batch = next(train_iter)
        except StopIteration:
            train_iter = iter(train_loader)
            batch = next(train_iter)

        glyph_ids = batch["glyph_ids"].to(device, non_blocking=True)    # (B, T)
        images = batch["image"].to(device, non_blocking=True)           # (B, 3, H, W)

        # Replace padding tokens with 0 for embedding
        glyph_ids_input = glyph_ids.clone()
        glyph_ids_input[glyph_ids_input == -100] = 0

        # LR schedule
        lr = get_lr(step, config)
        for param_group in optimizer.param_groups:
            param_group["lr"] = lr

        # Forward
        with autocast_context:
            logits, glyph_features, visual_features, similarity, loss = cp9_model(
                glyph_ids=glyph_ids_input,
                visual_input={"image": images, "positive_pairs": True},
                targets=None,
                return_contrastive=True,
            )

        if loss is None:
            logger.warning("Step %d: no loss computed, skipping", step)
            continue

        loss = loss / config.gradient_accumulation_steps

        if scaler is not None:
            scaler.scale(loss).backward()
        else:
            loss.backward()

        if (step + 1) % config.gradient_accumulation_steps == 0:
            if scaler is not None:
                scaler.unscale_(optimizer)
            torch.nn.utils.clip_grad_norm_(trainable_params, config.max_grad_norm)
            if scaler is not None:
                scaler.step(optimizer)
                scaler.update()
            else:
                optimizer.step()
            optimizer.zero_grad()

        # Logging
        if step % config.eval_interval == 0:
            metrics = {
                "train/contrastive_loss": loss.item() * config.gradient_accumulation_steps,
                "train/lr": lr,
                "train/stage": 2.0,
            }
            if similarity is not None:
                # Log mean diagonal similarity (positive pair scores)
                diag_sim = similarity.diag().mean().item()
                metrics["train/mean_positive_sim"] = diag_sim
            metrics_logger.log(step, metrics)

        # Validation
        if step % (config.eval_interval * 5) == 0 and step > 0:
            cp9_model.eval()
            val_losses = []
            val_sims = []
            with torch.no_grad():
                for val_batch in val_loader:
                    v_glyph = val_batch["glyph_ids"].to(device)
                    v_images = val_batch["image"].to(device)
                    v_glyph[v_glyph == -100] = 0

                    _, g_f, v_f, sim, v_loss = cp9_model(
                        glyph_ids=v_glyph,
                        visual_input={"image": v_images, "positive_pairs": True},
                        return_contrastive=True,
                    )
                    if v_loss is not None:
                        val_losses.append(v_loss.item())
                    if sim is not None:
                        val_sims.append(sim.diag().mean().item())

            val_metrics = {
                "val/contrastive_loss": sum(val_losses) / max(len(val_losses), 1),
                "val/mean_positive_sim": sum(val_sims) / max(len(val_sims), 1),
                "train/stage": 2.0,
            }
            metrics_logger.log(step, val_metrics)

            if val_metrics["val/contrastive_loss"] < best_val_loss:
                best_val_loss = val_metrics["val/contrastive_loss"]
                save_checkpoint(
                    os.path.join(config.checkpoint_dir, "stage2_alignment_best.pt"),
                    cp9_model, optimizer, step, best_val_loss, cp9_config,
                )
            cp9_model.train()

        if step % config.save_interval == 0 and step > 0:
            save_checkpoint(
                os.path.join(config.checkpoint_dir, f"stage2_alignment_step_{step}.pt"),
                cp9_model, optimizer, step, loss.item(), cp9_config,
            )

    final_path = os.path.join(config.checkpoint_dir, "stage2_alignment_final.pt")
    save_checkpoint(final_path, cp9_model, optimizer, config.max_steps, best_val_loss, cp9_config)
    metrics_logger.close()

    logger.info("Stage 2 complete. Best val loss: %.4f", best_val_loss)
    return final_path


# ---------------------------------------------------------------------------
# 4. Stage 3: Joint Training
# ---------------------------------------------------------------------------


def train_stage3_joint(
    config: TrainingConfig,
    cp9_config: CP9Config,
    data_config: DataConfig,
    stage2_checkpoint: Optional[str] = None,
    resume_from: Optional[str] = None,
) -> str:
    """Stage 3: Joint training with generation + alignment + verifier.

    Trains the full model end-to-end with three loss terms::

        L_total = L_generation + lambda_align * L_contrastive + lambda_verify * L_verifier

    Progressively unfreezes CP8 LoRA adapters throughout training.

    Args:
        config:            Training configuration.
        cp9_config:        CP9 architecture configuration.
        data_config:       Data pipeline configuration.
        stage2_checkpoint: Path to Stage 2 checkpoint.
        resume_from:       Optional checkpoint to resume from.

    Returns:
        Path to saved checkpoint.
    """
    logger.info("=" * 60)
    logger.info("STAGE 3: Joint Training (Generation + Alignment + Verifier)")
    logger.info("=" * 60)

    device = get_device(config.device)
    logger.info("Using device: %s", device)

    lambda_align = 0.1   # Contrastive loss weight
    lambda_verify = 0.05  # Verifier loss weight

    # ---- Dataset ----
    logger.info("Creating joint training dataset...")
    gpt_cfg = GPTConfig(
        vocab_size=cp9_config.contrastive_dim,
        block_size=512,
        n_layer=12,
        n_embd=768,
    )

    full_dataset = SyntheticGlyphDiagramDataset(
        num_samples=data_config.synthetic_sequences,
        vocab_size=gpt_cfg.vocab_size,
        seq_length=data_config.seq_length,
        img_size=cp9_config.img_size,
        cp9_config=cp9_config,
    )

    train_size = int(0.9 * len(full_dataset))
    val_size = len(full_dataset) - train_size
    train_ds, val_ds = random_split(
        full_dataset, [train_size, val_size],
        generator=torch.Generator().manual_seed(42),
    )

    train_loader = DataLoader(
        train_ds,
        batch_size=config.batch_size,
        shuffle=True,
        num_workers=4,
        pin_memory=True,
        drop_last=True,
    )
    val_loader = DataLoader(
        val_ds,
        batch_size=config.batch_size,
        shuffle=False,
        num_workers=2,
        pin_memory=True,
    )

    logger.info(f"Train: {len(train_ds):,} samples")
    logger.info(f"Val:   {len(val_ds):,} samples")

    # ---- Build model ----
    logger.info("Building full CP9 model...")
    cp8 = GPT(gpt_cfg)
    cp9_model = CP9Hybrid(cp8, cp9_config)

    if stage2_checkpoint and os.path.exists(stage2_checkpoint):
        logger.info("Loading Stage 2 checkpoint from %s", stage2_checkpoint)
        ckpt = torch.load(stage2_checkpoint, map_location=device)
        cp9_model.load_state_dict(ckpt["model_state_dict"], strict=False)

    # Progressive unfreezing schedule:
    # Steps 0-25%:  Only visual + projection heads
    # Steps 25-50%: Add LoRA adapters
    # Steps 50-75%: Add cross-attention + fusion
    # Steps 75-100%: Full trainable (except frozen CP8 base)
    total_steps = config.max_steps
    unfreeze_lora_at = int(0.25 * total_steps)
    unfreeze_fusion_at = int(0.50 * total_steps)
    unfreeze_all_at = int(0.75 * total_steps)

    # Initially freeze LoRA
    cp9_model.freeze_lora()

    cp9_model = cp9_model.to(device)

    # ---- Build verifier ----
    logger.info("Building hybrid verifier...")
    neural_verifier = NeuralVerifier(
        input_dim=12,
        hidden_dim=512,
        num_layers=4,
        num_heads=8,
        attn_layers=2,
    )
    symbolic_verifier = EuclideanVerifier()
    hybrid_verifier = HybridVerifier(
        neural_verifier=neural_verifier,
        symbolic_verifier=symbolic_verifier,
        consensus_threshold=0.5,
        neural_weight=0.4,
        device=device,
    )
    hybrid_verifier = hybrid_verifier.to(device)

    # Optimizer: all trainable parameters
    param_groups = cp9_model.get_trainable_parameter_groups()
    # Add verifier parameters
    param_groups.append({
        "params": [p for p in hybrid_verifier.neural.parameters() if p.requires_grad],
        "lr_scale": 1.0,
    })

    optimizer = setup_optimizer(cp9_model, config, parameter_groups=param_groups)

    start_step = 0
    if resume_from:
        ckpt = load_checkpoint(resume_from, cp9_model, optimizer, device)
        start_step = ckpt.get("step", 0)

    scaler = GradScaler() if device == "cuda" else None
    autocast_context = autocast() if device == "cuda" else nullcontext()
    metrics_logger = MetricsLogger(config.log_dir)

    # ---- Training loop ----
    cp9_model.train()
    hybrid_verifier.train_verifier()
    best_val_loss = float("inf")
    train_iter = iter(train_loader)

    logger.info("Starting joint training loop...")
    logger.info(f"Unfreeze LoRA at step {unfreeze_lora_at}")
    logger.info(f"Unfreeze fusion at step {unfreeze_fusion_at}")
    logger.info(f"Unfreeze all at step {unfreeze_all_at}")

    for step in range(start_step, config.max_steps):
        # ---- Progressive unfreezing ----
        if step == unfreeze_lora_at:
            logger.info("Unfreezing LoRA adapters at step %d", step)
            cp9_model.unfreeze_lora()
            # Re-build optimizer with new parameters
            param_groups = cp9_model.get_trainable_parameter_groups()
            param_groups.append({
                "params": [p for p in hybrid_verifier.neural.parameters() if p.requires_grad],
                "lr_scale": 1.0,
            })
            optimizer = setup_optimizer(cp9_model, config, parameter_groups=param_groups)

        if step == unfreeze_fusion_at:
            logger.info("Unfreezing fusion layers at step %d", step)
            for param in cp9_model.cross_attention.parameters():
                param.requires_grad = True
            for param in cp9_model.gated_fusion.parameters():
                param.requires_grad = True

        if step == unfreeze_all_at:
            logger.info("Unfreezing all remaining parameters at step %d", step)
            for param in cp9_model.visual_encoder.parameters():
                param.requires_grad = True
            # Re-build optimizer
            param_groups = cp9_model.get_trainable_parameter_groups()
            param_groups.append({
                "params": [p for p in hybrid_verifier.neural.parameters() if p.requires_grad],
                "lr_scale": 1.0,
            })
            optimizer = setup_optimizer(cp9_model, config, parameter_groups=param_groups)

        # ---- Get batch ----
        try:
            batch = next(train_iter)
        except StopIteration:
            train_iter = iter(train_loader)
            batch = next(train_iter)

        glyph_ids = batch["glyph_ids"].to(device, non_blocking=True)     # (B, T)
        images = batch["image"].to(device, non_blocking=True)            # (B, 3, H, W)

        glyph_ids_input = glyph_ids.clone()
        mask = glyph_ids == -100
        glyph_ids_input[mask] = 0

        # Targets for generation: shift left
        targets = glyph_ids.clone()                                       # (B, T)
        targets[mask] = -100  # Keep ignore index for padding

        # LR schedule
        lr = get_lr(step, config)
        for param_group in optimizer.param_groups:
            param_group["lr"] = lr

        # ---- Forward pass ----
        with autocast_context:
            # CP9 forward: generation + contrastive
            logits, glyph_features, visual_features, similarity, contrastive_loss = cp9_model(
                glyph_ids=glyph_ids_input,
                visual_input={"image": images, "positive_pairs": True},
                targets=targets,
                return_contrastive=True,
            )

            # Generation loss
            gen_loss = F.cross_entropy(
                logits.reshape(-1, logits.size(-1)),
                targets.reshape(-1),
                ignore_index=-100,
            )

            # Contrastive loss
            if contrastive_loss is not None:
                align_loss = lambda_align * contrastive_loss
            else:
                align_loss = torch.tensor(0.0, device=device)

            # Verifier loss
            # Generate coordinate representation from logits for verification
            B = logits.size(0)
            dummy_coords = torch.randn(
                B, 32, 12, device=device
            ) * 0.5  # Placeholder; in production, parse from logits
            # Mark some as empty
            dummy_coords[:, 16:, 0] = -1.0

            # Validity labels: assume positive pairs are "valid"
            validity_labels = torch.ones(B, device=device)

            verifier_scores = hybrid_verifier.neural(dummy_coords).squeeze(-1)  # (B,)
            verifier_loss = F.binary_cross_entropy(
                verifier_scores, validity_labels.float()
            )
            verifier_loss = lambda_verify * verifier_loss

            # Combined loss
            total_loss = gen_loss + align_loss + verifier_loss

        total_loss = total_loss / config.gradient_accumulation_steps

        # ---- Backward ----
        if scaler is not None:
            scaler.scale(total_loss).backward()
        else:
            total_loss.backward()

        if (step + 1) % config.gradient_accumulation_steps == 0:
            if scaler is not None:
                scaler.unscale_(optimizer)
            torch.nn.utils.clip_grad_norm_(
                [p for p in cp9_model.parameters() if p.requires_grad] +
                [p for p in hybrid_verifier.parameters() if p.requires_grad],
                config.max_grad_norm,
            )
            if scaler is not None:
                scaler.step(optimizer)
                scaler.update()
            else:
                optimizer.step()
            optimizer.zero_grad()

        # ---- Logging ----
        if step % config.eval_interval == 0:
            metrics = {
                "train/total_loss": total_loss.item() * config.gradient_accumulation_steps,
                "train/gen_loss": gen_loss.item(),
                "train/align_loss": align_loss.item(),
                "train/verifier_loss": verifier_loss.item(),
                "train/lr": lr,
                "train/stage": 3.0,
            }
            if similarity is not None:
                metrics["train/mean_positive_sim"] = similarity.diag().mean().item()
            metrics_logger.log(step, metrics)

        # ---- Validation ----
        if step % (config.eval_interval * 5) == 0 and step > 0:
            cp9_model.eval()
            hybrid_verifier.eval_verifier()
            val_losses = defaultdict(list)

            with torch.no_grad():
                for val_batch in val_loader:
                    v_glyph = val_batch["glyph_ids"].to(device)
                    v_images = val_batch["image"].to(device)
                    v_glyph[v_glyph == -100] = 0

                    v_targets = val_batch["glyph_ids"].clone().to(device)
                    v_targets[v_targets == -100] = -100

                    v_logits, _, _, v_sim, v_cont_loss = cp9_model(
                        glyph_ids=v_glyph,
                        visual_input={"image": v_images, "positive_pairs": True},
                        targets=v_targets,
                        return_contrastive=True,
                    )

                    v_gen_loss = F.cross_entropy(
                        v_logits.reshape(-1, v_logits.size(-1)),
                        v_targets.reshape(-1),
                        ignore_index=-100,
                    )
                    val_losses["gen_loss"].append(v_gen_loss.item())

                    if v_cont_loss is not None:
                        val_losses["align_loss"].append(v_cont_loss.item())
                    if v_sim is not None:
                        val_losses["mean_sim"].append(v_sim.diag().mean().item())

            val_metrics = {
                "val/gen_loss": sum(val_losses["gen_loss"]) / max(len(val_losses["gen_loss"]), 1),
                "val/align_loss": sum(val_losses["align_loss"]) / max(len(val_losses.get("align_loss", [1])), 1),
                "val/mean_sim": sum(val_losses.get("mean_sim", [0])) / max(len(val_losses.get("mean_sim", [])), 1),
                "train/stage": 3.0,
            }
            metrics_logger.log(step, val_metrics)

            avg_val = val_metrics["val/gen_loss"] + lambda_align * val_metrics["val/align_loss"]
            if avg_val < best_val_loss:
                best_val_loss = avg_val
                save_checkpoint(
                    os.path.join(config.checkpoint_dir, "stage3_joint_best.pt"),
                    cp9_model, optimizer, step, best_val_loss, cp9_config,
                )

            cp9_model.train()
            hybrid_verifier.train_verifier()

        # ---- Periodic checkpoint ----
        if step % config.save_interval == 0 and step > 0:
            save_checkpoint(
                os.path.join(config.checkpoint_dir, f"stage3_joint_step_{step}.pt"),
                cp9_model, optimizer, step, total_loss.item(), cp9_config,
                extra={"verifier_state": hybrid_verifier.neural.state_dict()},
            )

    # ---- Final save ----
    final_path = os.path.join(config.checkpoint_dir, "stage3_joint_final.pt")
    save_checkpoint(
        final_path,
        cp9_model,
        optimizer,
        config.max_steps,
        best_val_loss,
        cp9_config,
        extra={"verifier_state": hybrid_verifier.neural.state_dict()},
    )
    metrics_logger.close()

    logger.info("Stage 3 complete. Best val loss: %.4f", best_val_loss)
    logger.info("Final checkpoint: %s", final_path)

    return final_path


# ---------------------------------------------------------------------------
# 5. CLI Entry Point
# ---------------------------------------------------------------------------


def _build_argument_parser() -> argparse.ArgumentParser:
    """Build the argument parser for the training CLI."""
    parser = argparse.ArgumentParser(
        description="CP9 Dual-Stream Training Pipeline",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Stage 1: Visual pre-training
  python train_cp9.py --stage 1 --config_dir ./configs

  # Stage 2: Contrastive alignment
  python train_cp9.py --stage 2 --config_dir ./configs

  # Stage 3: Joint training
  python train_cp9.py --stage 3 --config_dir ./configs

  # All stages sequentially
  python train_cp9.py --stage all --config_dir ./configs
        """,
    )
    parser.add_argument(
        "--stage",
        type=str,
        choices=["1", "2", "3", "all"],
        default="all",
        help="Training stage to run (1=visual, 2=alignment, 3=joint, all=sequential)",
    )
    parser.add_argument(
        "--config_dir",
        type=str,
        default="./configs",
        help="Directory containing config JSON files",
    )
    parser.add_argument(
        "--resume_from",
        type=str,
        default=None,
        help="Checkpoint path to resume from",
    )
    parser.add_argument(
        "--checkpoint_dir",
        type=str,
        default=None,
        help="Override checkpoint directory from config",
    )
    parser.add_argument(
        "--device",
        type=str,
        default=None,
        help="Override device (cuda, mps, cpu, auto)",
    )
    parser.add_argument(
        "--max_steps",
        type=int,
        default=None,
        help="Override max training steps",
    )
    parser.add_argument(
        "--batch_size",
        type=int,
        default=None,
        help="Override batch size",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=42,
        help="Random seed for reproducibility",
    )
    parser.add_argument(
        "--log_level",
        type=str,
        choices=["DEBUG", "INFO", "WARNING", "ERROR"],
        default="INFO",
        help="Logging level",
    )
    return parser


def main() -> None:
    """CLI entry point for CP9 training.

    Parses arguments, loads configurations, and dispatches to the
    appropriate training stage(s).
    """
    parser = _build_argument_parser()
    args = parser.parse_args()

    # Logging
    logging.basicConfig(
        level=getattr(logging, args.log_level),
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    # Set seed
    if args.seed is not None:
        random.seed(args.seed)
        torch.manual_seed(args.seed)
        if torch.cuda.is_available():
            torch.cuda.manual_seed_all(args.seed)

    # Load configs
    config_dir = Path(args.config_dir)
    if not config_dir.exists():
        logger.warning("Config dir %s not found, using defaults.", config_dir)
        gpt_config = GPTConfig()
        cp9_config = CP9Config()
        train_config = TrainingConfig()
        data_config = DataConfig()
    else:
        from config import load_all_configs
        configs = load_all_configs(str(config_dir))
        gpt_config = configs.get("gpt", GPTConfig())
        cp9_config = configs.get("cp9", CP9Config())
        train_config = configs.get("training", TrainingConfig())
        data_config = configs.get("data", DataConfig())

    # Apply CLI overrides
    if args.checkpoint_dir:
        train_config.checkpoint_dir = args.checkpoint_dir
    if args.device:
        train_config.device = args.device
    if args.max_steps:
        train_config.max_steps = args.max_steps
    if args.batch_size:
        train_config.batch_size = args.batch_size

    # Ensure checkpoint dir exists
    os.makedirs(train_config.checkpoint_dir, exist_ok=True)
    os.makedirs(train_config.log_dir, exist_ok=True)

    logger.info("=" * 60)
    logger.info("CP9 Training Pipeline")
    logger.info("=" * 60)
    logger.info("Stage: %s", args.stage)
    logger.info("Device: %s", get_device(train_config.device))
    logger.info("Config dir: %s", args.config_dir)
    logger.info("Checkpoint dir: %s", train_config.checkpoint_dir)
    logger.info("Log dir: %s", train_config.log_dir)
    logger.info("Max steps: %d", train_config.max_steps)
    logger.info("Batch size: %d", train_config.batch_size)
    logger.info("Effective batch size: %d", train_config.effective_batch_size)
    logger.info("Learning rate: %.2e", train_config.learning_rate)
    logger.info("-" * 60)

    # Dispatch
    stage1_ckpt: Optional[str] = None
    stage2_ckpt: Optional[str] = None

    if args.stage in ("1", "all"):
        stage1_ckpt = train_stage1_visual(
            config=train_config,
            cp9_config=cp9_config,
            data_config=data_config,
            resume_from=args.resume_from,
        )
        logger.info("Stage 1 checkpoint: %s", stage1_ckpt)

    if args.stage in ("2", "all"):
        # Use Stage 1 checkpoint if available
        s1_ckpt = stage1_ckpt
        if s1_ckpt is None:
            potential = os.path.join(train_config.checkpoint_dir, "stage1_visual_final.pt")
            if os.path.exists(potential):
                s1_ckpt = potential
                logger.info("Using existing Stage 1 checkpoint: %s", s1_ckpt)

        stage2_ckpt = train_stage2_alignment(
            config=train_config,
            cp9_config=cp9_config,
            data_config=data_config,
            stage1_checkpoint=s1_ckpt,
            resume_from=args.resume_from if args.stage == "2" else None,
        )
        logger.info("Stage 2 checkpoint: %s", stage2_ckpt)

    if args.stage in ("3", "all"):
        # Use Stage 2 checkpoint if available
        s2_ckpt = stage2_ckpt
        if s2_ckpt is None:
            potential = os.path.join(train_config.checkpoint_dir, "stage2_alignment_final.pt")
            if os.path.exists(potential):
                s2_ckpt = potential
                logger.info("Using existing Stage 2 checkpoint: %s", s2_ckpt)

        stage3_ckpt = train_stage3_joint(
            config=train_config,
            cp9_config=cp9_config,
            data_config=data_config,
            stage2_checkpoint=s2_ckpt,
            resume_from=args.resume_from if args.stage == "3" else None,
        )
        logger.info("Stage 3 checkpoint: %s", stage3_ckpt)

    logger.info("=" * 60)
    logger.info("Training pipeline complete!")
    logger.info("=" * 60)


if __name__ == "__main__":
    main()
