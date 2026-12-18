"""
train_cp8.py -- Complete training script for the CP8 GPT-2 124M model.

Features
--------
* AdamW with decoupled weight-decay groups
* Cosine LR schedule with linear warmup
* Gradient accumulation, gradient clipping, AMP
* torch.compile() support (PyTorch 2.0+)
* Periodic evaluation, checkpointing, and sample generation
* Optional Weights & Biases logging
* Graceful keyboard-interrupt handling

Usage::

    # Defaults (synthetic data)
    python train_cp8.py

    # With real data files
    python train_cp8.py --train_file data/train.txt --val_file data/val.txt

    # Custom hyperparameters
    python train_cp8.py --batch_size 64 --learning_rate 3e-4 --max_steps 100000

    # Resume from checkpoint
    python train_cp8.py --resume_from checkpoints/checkpoint_010000.pt

    # Enable wandb
    python train_cp8.py --use_wandb --wandb_run_name my_experiment

    # Self-test (no training)
    python train_cp8.py --self_test
"""

from __future__ import annotations

import argparse
import math
import os
import signal
import sys
import time
from datetime import datetime
from typing import Dict, List, Optional, Tuple

import numpy as np
import torch
import torch.nn as nn
from torch.utils.data import DataLoader
from tqdm import tqdm

from config import GPTConfig, TrainingConfig, DataConfig
from cp8_model import (
    GPT,
    GlyphTokenizer,
    GlyphDataset,
    create_synthetic_dataset,
    get_device,
)


# ---------------------------------------------------------------------------
# Learning-rate scheduler
# ---------------------------------------------------------------------------

def get_lr(
    step: int,
    warmup_steps: int,
    max_steps: int,
    max_lr: float,
    min_lr: float,
) -> float:
    """Cosine learning-rate schedule with linear warmup.

    Phase 1 (warmup): linear from 0 to ``max_lr``.
    Phase 2 (decay):  cosine from ``max_lr`` down to ``min_lr``.
    Phase 3 (post):   constant at ``min_lr``.

    Args:
        step: Current step (0-indexed).
        warmup_steps: Number of warmup steps.
        max_steps: Total training steps.
        max_lr: Peak learning rate.
        min_lr: Floor learning rate.

    Returns:
        Learning rate for *step*.
    """
    # warmup
    if step < warmup_steps:
        return max_lr * (step + 1) / warmup_steps

    # past max_steps -> min_lr
    if step >= max_steps:
        return min_lr

    # cosine decay
    decay_ratio = (step - warmup_steps) / (max_steps - warmup_steps)
    coeff = 0.5 * (1.0 + math.cos(math.pi * decay_ratio))
    return min_lr + coeff * (max_lr - min_lr)


# ---------------------------------------------------------------------------
# Checkpoint helpers
# ---------------------------------------------------------------------------

def save_checkpoint(
    path: str,
    model: nn.Module,
    optimizer: torch.optim.Optimizer,
    step: int,
    train_loss: float,
    val_loss: float,
    model_cfg: GPTConfig,
    train_cfg: TrainingConfig,
    best_val_loss: float,
) -> None:
    """Save a full training checkpoint.

    Args:
        path: Destination file path.
        model: The GPT model.
        optimizer: AdamW optimiser.
        step: Current training step.
        train_loss: Latest training loss.
        val_loss: Latest validation loss.
        model_cfg: Model configuration.
        train_cfg: Training configuration.
        best_val_loss: Best validation loss seen so far.
    """
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)

    ckpt = {
        "step": step,
        "model_state_dict": model.state_dict(),
        "optimizer_state_dict": optimizer.state_dict(),
        "train_loss": train_loss,
        "val_loss": val_loss,
        "best_val_loss": best_val_loss,
        "model_config": {
            "block_size": model_cfg.block_size,
            "vocab_size": model_cfg.vocab_size,
            "n_layer": model_cfg.n_layer,
            "n_head": model_cfg.n_head,
            "n_embd": model_cfg.n_embd,
            "dropout": model_cfg.dropout,
            "bias": model_cfg.bias,
            "weight_tying": model_cfg.weight_tying,
        },
        "train_config": {
            "learning_rate": train_cfg.learning_rate,
            "min_lr": train_cfg.min_lr,
            "warmup_steps": train_cfg.warmup_steps,
            "weight_decay": train_cfg.weight_decay,
            "beta1": train_cfg.beta1,
            "beta2": train_cfg.beta2,
            "batch_size": train_cfg.batch_size,
            "gradient_accumulation_steps": train_cfg.gradient_accumulation_steps,
            "max_grad_norm": train_cfg.max_grad_norm,
        },
        "timestamp": datetime.now().isoformat(),
    }
    torch.save(ckpt, path)
    tqdm.write(f"  Checkpoint saved: {path} (step {step}, val_loss={val_loss:.4f})")


def load_checkpoint(
    path: str,
    model: nn.Module,
    optimizer: Optional[torch.optim.Optimizer] = None,
    device: torch.device = torch.device("cpu"),
) -> Dict:
    """Load a checkpoint.

    Args:
        path: Checkpoint file path.
        model: Model to load state into.
        optimizer: Optional optimiser to restore.
        device: Device to map tensors onto.

    Returns:
        Dictionary with ``step``, ``val_loss``, ``best_val_loss``, etc.
    """
    if not os.path.exists(path):
        raise FileNotFoundError(f"Checkpoint not found: {path}")

    print(f"Loading checkpoint from {path} ...")
    ckpt = torch.load(path, map_location=device, weights_only=False)

    model.load_state_dict(ckpt["model_state_dict"])

    if optimizer is not None and "optimizer_state_dict" in ckpt:
        optimizer.load_state_dict(ckpt["optimizer_state_dict"])
        print("  Optimiser state restored.")

    step = ckpt.get("step", 0)
    print(f"  Resumed from step {step:,}")
    return {
        "step": step,
        "val_loss": ckpt.get("val_loss", float("inf")),
        "best_val_loss": ckpt.get("best_val_loss", float("inf")),
    }


# ---------------------------------------------------------------------------
# Data loading
# ---------------------------------------------------------------------------

def load_datasets(
    data_cfg: DataConfig,
    model_cfg: GPTConfig,
    tokenizer: GlyphTokenizer,
) -> Tuple[GlyphDataset, GlyphDataset]:
    """Load or create training and validation datasets.

    Tries real files first; falls back to synthetic data when files are
    missing or ``data_cfg.train_file`` is ``""``.

    Args:
        data_cfg: Data configuration.
        model_cfg: Model configuration (for ``block_size`` / ``vocab_size``).
        tokenizer: Glyph tokenizer.

    Returns:
        ``(train_dataset, val_dataset)``.
    """
    train_path = data_cfg.train_file
    val_path = data_cfg.val_file
    train_exists = os.path.exists(train_path) if train_path else False
    val_exists = os.path.exists(val_path) if val_path else False

    block_size = model_cfg.block_size
    vocab_size = model_cfg.vocab_size

    if train_exists and val_exists:
        print(f"Loading real data:")
        print(f"  Train: {train_path}")
        print(f"  Val:   {val_path}")
        train_ds = GlyphDataset(
            data=train_path,
            block_size=block_size,
            vocab_size=vocab_size,
            tokenizer=tokenizer,
        )
        val_ds = GlyphDataset(
            data=val_path,
            block_size=block_size,
            vocab_size=vocab_size,
            tokenizer=tokenizer,
        )
    else:
        synth = getattr(data_cfg, "synthetic_sequences", 100_000)
        print(f"Real data not found; using synthetic ({synth:,} train / {synth // 10:,} val)")
        train_ds = create_synthetic_dataset(
            block_size=block_size,
            vocab_size=vocab_size,
            num_samples=synth,
            seed=42,
        )
        val_ds = create_synthetic_dataset(
            block_size=block_size,
            vocab_size=vocab_size,
            num_samples=synth // 10,
            seed=43,
        )

    print(f"  Train samples: {len(train_ds):,}")
    print(f"  Val samples:   {len(val_ds):,}")
    return train_ds, val_ds


def create_dataloaders(
    train_ds: GlyphDataset,
    val_ds: GlyphDataset,
    train_cfg: TrainingConfig,
) -> Tuple[DataLoader, DataLoader]:
    """Build DataLoaders.

    Args:
        train_ds: Training dataset.
        val_ds: Validation dataset.
        train_cfg: Training config (for batch size).

    Returns:
        ``(train_loader, val_loader)``.
    """
    pin = torch.cuda.is_available()
    num_workers = getattr(train_cfg, "num_workers", 4)

    train_loader = DataLoader(
        train_ds,
        batch_size=train_cfg.batch_size,
        shuffle=True,
        num_workers=num_workers,
        pin_memory=pin,
        drop_last=True,
    )
    val_loader = DataLoader(
        val_ds,
        batch_size=train_cfg.batch_size,
        shuffle=False,
        num_workers=num_workers,
        pin_memory=pin,
        drop_last=False,
    )
    return train_loader, val_loader


# ---------------------------------------------------------------------------
# Main training loop
# ---------------------------------------------------------------------------

def train_cp8(
    train_cfg: TrainingConfig,
    model_cfg: GPTConfig,
    data_cfg: DataConfig,
    log_interval: int = 100,
    eval_iters: int = 200,
    generate_interval: int = 5000,
    mixed_precision: bool = True,
    resume_from: Optional[str] = None,
    use_wandb: bool = False,
    wandb_project: str = "cp8-sacred-geometry",
    wandb_run_name: Optional[str] = None,
    seed: int = 1337,
) -> None:
    """Train the CP8 GPT-2 model.

    Orchestrates the full training pipeline: device setup, data loading,
    model construction, optimisation, LR scheduling, evaluation,
    checkpointing, and sample generation.

    Args:
        train_cfg: Training hyperparameters.
        model_cfg: Model architecture config.
        data_cfg: Data-loading config.
        log_interval: Log every N steps (default 100).
        eval_iters: Batches for validation-loss estimation (default 200).
        generate_interval: Generate samples every N steps (default 5000).
        mixed_precision: Enable AMP (default True).
        resume_from: Checkpoint path to resume from.
        use_wandb: Enable W&B logging.
        wandb_project: W&B project name.
        wandb_run_name: W&B run name.
        seed: Random seed.
    """

    # =====================================================================
    # 1. Device & seeds
    # =====================================================================
    device = get_device(train_cfg.device)
    print("=" * 70)
    print("CP8 GPT-2 Training")
    print("=" * 70)
    print(f"Device:    {device}")
    print(f"PyTorch:   {torch.__version__}")
    print(f"Started:   {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

    torch.manual_seed(seed)
    np.random.seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)
        torch.backends.cudnn.benchmark = True

    # =====================================================================
    # 2. Tokenizer
    # =====================================================================
    tokenizer = GlyphTokenizer(
        vocab_size=model_cfg.vocab_size,
        vocab_file=data_cfg.vocab_file if os.path.exists(data_cfg.vocab_file) else None,
    )
    print(f"\nTokenizer: {tokenizer}")

    # =====================================================================
    # 3. Datasets
    # =====================================================================
    print(f"\n--- Loading data ---")
    train_ds, val_ds = load_datasets(data_cfg, model_cfg, tokenizer)
    train_loader, val_loader = create_dataloaders(train_ds, val_ds, train_cfg)
    print(f"Train batches: {len(train_loader):,}")
    print(f"Val batches:   {len(val_loader):,}")

    # =====================================================================
    # 4. Model
    # =====================================================================
    print(f"\n--- Model ---")
    model = GPT(model_cfg).to(device)
    print(model.summary())

    # =====================================================================
    # 5. torch.compile
    # =====================================================================
    do_compile = getattr(train_cfg, "compile", False)
    if do_compile:
        if hasattr(torch, "compile"):
            print("Compiling model with torch.compile() ...")
            try:
                model = torch.compile(model)
                print("  Compiled OK.")
            except Exception as exc:
                print(f"  torch.compile() failed: {exc}")
        else:
            print("torch.compile() not available (need PyTorch >= 2.0).")

    # =====================================================================
    # 6. Optimiser
    # =====================================================================
    optimizer = model.configure_optimizers(
        weight_decay=train_cfg.weight_decay,
        learning_rate=train_cfg.learning_rate,
        betas=(train_cfg.beta1, train_cfg.beta2),
        device_type=str(device),
    )
    print(f"\nOptimiser: AdamW")
    print(f"  weight_decay: {train_cfg.weight_decay}")
    print(f"  max_lr:       {train_cfg.learning_rate:.2e}")
    print(f"  min_lr:       {train_cfg.min_lr:.2e}")
    print(f"  betas:        ({train_cfg.beta1}, {train_cfg.beta2})")
    print(f"  param groups: {len(optimizer.param_groups)}")

    # =====================================================================
    # 7. Resume
    # =====================================================================
    start_step = 0
    best_val_loss = float("inf")

    resume_path = resume_from
    if resume_path is None:
        resume_path = getattr(train_cfg, "resume_from", None)

    if resume_path is not None:
        print(f"\n--- Resuming ---")
        meta = load_checkpoint(resume_path, model, optimizer, device)
        start_step = meta["step"]
        best_val_loss = meta["best_val_loss"]

    # =====================================================================
    # 8. AMP
    # =====================================================================
    use_amp = mixed_precision and torch.cuda.is_available()
    scaler = torch.cuda.amp.GradScaler() if use_amp else None
    print(f"AMP:       {'enabled' if use_amp else 'disabled'}")

    # =====================================================================
    # 9. wandb
    # =====================================================================
    wandb = None
    if use_wandb:
        try:
            import wandb
            run = wandb_run_name or f"cp8_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            wandb.init(
                project=wandb_project,
                name=run,
                config={
                    **{k: v for k, v in vars(train_cfg).items() if not k.startswith("_")},
                    **{f"model_{k}": v for k, v in vars(model_cfg).items()},
                },
            )
            print(f"W&B:       project='{wandb_project}', run='{run}'")
        except ImportError:
            print("W&B not installed.  Install: pip install wandb")
            wandb = None

    # =====================================================================
    # 10. Training state
    # =====================================================================
    train_iter = iter(train_loader)
    running_loss = 0.0
    grad_accum = train_cfg.gradient_accumulation_steps
    max_steps = train_cfg.max_steps
    max_grad_norm = train_cfg.max_grad_norm
    ckpt_dir = train_cfg.checkpoint_dir
    os.makedirs(ckpt_dir, exist_ok=True)

    interrupted = False

    def _signal_handler(sig, frame):
        nonlocal interrupted
        interrupted = True
        tqdm.write("\nInterrupt received -- finishing current step ...")

    signal.signal(signal.SIGINT, _signal_handler)
    signal.signal(signal.SIGTERM, _signal_handler)

    # =====================================================================
    # 11. Training loop
    # =====================================================================
    print("\n" + "=" * 70)
    print("Training")
    print("=" * 70)
    print(f"Steps:     {start_step:,} -> {max_steps:,}")
    print(f"Warmup:    {train_cfg.warmup_steps:,}")
    print(f"Grad accum: {grad_accum}  (eff. batch: {train_cfg.effective_batch_size})")
    print(f"Eval every: {train_cfg.eval_interval}")
    print(f"Save every: {train_cfg.save_interval}")
    print(f"Generate every: {generate_interval}")
    print(f"Log every: {log_interval}")
    print("=" * 70)

    model.train()
    pbar = tqdm(
        range(start_step, max_steps),
        initial=start_step,
        total=max_steps,
        desc="Training",
        ncols=100,
    )

    step_start = time.time()

    for step in pbar:
        if interrupted:
            break

        # -- LR --------------------------------------------------------------
        lr = get_lr(
            step=step,
            warmup_steps=train_cfg.warmup_steps,
            max_steps=max_steps,
            max_lr=train_cfg.learning_rate,
            min_lr=train_cfg.min_lr,
        )
        for pg in optimizer.param_groups:
            pg["lr"] = lr

        # -- gradient accumulation -------------------------------------------
        accum_loss = 0.0

        for micro in range(grad_accum):
            try:
                batch = next(train_iter)
            except StopIteration:
                train_iter = iter(train_loader)
                batch = next(train_iter)

            if isinstance(batch, (list, tuple)):
                idx, targets = batch[0], batch[1]
            elif isinstance(batch, dict):
                idx = batch["input_ids"]
                targets = batch["labels"]
            else:
                raise ValueError(f"Unexpected batch type: {type(batch)}")

            idx = idx.to(device, non_blocking=True)
            targets = targets.to(device, non_blocking=True)

            scale = 1.0 / grad_accum

            if use_amp:
                with torch.cuda.amp.autocast():
                    logits, loss = model(idx, targets)
                    if loss is not None:
                        loss = loss * scale
            else:
                logits, loss = model(idx, targets)
                if loss is not None:
                    loss = loss * scale

            if loss is not None:
                accum_loss += loss.item() * grad_accum
                if use_amp:
                    scaler.scale(loss).backward()
                else:
                    loss.backward()

        # -- gradient clipping -----------------------------------------------
        if max_grad_norm > 0.0:
            if use_amp:
                scaler.unscale_(optimizer)
            torch.nn.utils.clip_grad_norm_(model.parameters(), max_grad_norm)

        # -- optimiser step --------------------------------------------------
        if use_amp:
            scaler.step(optimizer)
            scaler.update()
        else:
            optimizer.step()
        optimizer.zero_grad(set_to_none=True)

        # -- logging ---------------------------------------------------------
        step_loss = accum_loss / grad_accum
        running_loss += step_loss
        pbar.set_postfix({"loss": f"{step_loss:.4f}", "lr": f"{lr:.2e}"})

        if step > 0 and step % log_interval == 0:
            avg = running_loss / log_interval
            elapsed = time.time() - step_start
            tok_s = train_cfg.effective_batch_size * model_cfg.block_size * log_interval / elapsed
            tqdm.write(
                f"Step {step:>7,} | Loss: {avg:.4f} | LR: {lr:.2e} | Tok/s: {tok_s:,.0f}"
            )
            if wandb is not None:
                wandb.log({
                    "train/loss": avg,
                    "train/lr": lr,
                    "train/tokens_per_sec": tok_s,
                    "train/step": step,
                })
            running_loss = 0.0
            step_start = time.time()

        # -- evaluation ------------------------------------------------------
        if step > 0 and step % train_cfg.eval_interval == 0:
            tqdm.write(f"\n{'─' * 50}")
            tqdm.write(f"Evaluating at step {step:,} ...")
            t0 = time.time()
            val_metrics = model.estimate_loss(val_loader, eval_iters, device)
            val_loss = val_metrics["loss"]
            tqdm.write(f"  Val loss: {val_loss:.4f}  ({time.time() - t0:.1f}s)")

            if val_loss < best_val_loss:
                best_val_loss = val_loss
                best_path = os.path.join(ckpt_dir, "best_checkpoint.pt")
                save_checkpoint(
                    best_path, model, optimizer, step, step_loss, val_loss,
                    model_cfg, train_cfg, best_val_loss,
                )
                tqdm.write(f"  New best val loss!")

            if wandb is not None:
                wandb.log({"val/loss": val_loss, "val/best": best_val_loss, "val/step": step})

            model.train()
            tqdm.write(f"{'─' * 50}\n")

        # -- sample generation -----------------------------------------------
        if step > 0 and step % generate_interval == 0:
            tqdm.write(f"\n{'─' * 50}")
            tqdm.write(f"Generating at step {step:,} ...")
            model.eval()
            prompt_len = min(16, model_cfg.block_size // 4)
            prompt = torch.randint(0, model_cfg.vocab_size, (1, prompt_len), device=device)
            gen = model.generate(prompt, max_new_tokens=64, temperature=0.8, top_k=50)
            new_ids = gen[0, prompt_len:].cpu().tolist()
            tqdm.write(f"  Prompt:  {prompt[0].cpu().tolist()}")
            tqdm.write(f"  Out:     {new_ids[:32]} ...")
            if wandb is not None:
                wandb.log({"gen/output": str(new_ids), "gen/step": step})
            model.train()
            tqdm.write(f"{'─' * 50}\n")

        # -- checkpointing ---------------------------------------------------
        if step > 0 and step % train_cfg.save_interval == 0:
            ckpt_path = os.path.join(ckpt_dir, f"checkpoint_{step:08d}.pt")
            save_checkpoint(
                ckpt_path, model, optimizer, step, step_loss, val_loss if "val_loss" in dir() else float("inf"),
                model_cfg, train_cfg, best_val_loss,
            )

    # =====================================================================
    # 12. Final save
    # =====================================================================
    pbar.close()

    print("\n" + "=" * 70)
    print("Training complete")
    print("=" * 70)

    print("\nFinal evaluation ...")
    model.eval()
    final = model.estimate_loss(val_loader, eval_iters * 2, device)
    final_loss = final["loss"]
    print(f"  Final val loss: {final_loss:.4f}")
    print(f"  Best val loss:  {best_val_loss:.4f}")

    save_checkpoint(
        os.path.join(ckpt_dir, "final_checkpoint.pt"),
        model, optimizer,
        max_steps if not interrupted else step, 0.0, final_loss,
        model_cfg, train_cfg, best_val_loss,
    )
    torch.save(
        {
            "model_state_dict": model.state_dict(),
            "model_config": {
                "block_size": model_cfg.block_size,
                "vocab_size": model_cfg.vocab_size,
                "n_layer": model_cfg.n_layer,
                "n_head": model_cfg.n_head,
                "n_embd": model_cfg.n_embd,
                "dropout": model_cfg.dropout,
                "bias": model_cfg.bias,
                "weight_tying": model_cfg.weight_tying,
            },
        },
        os.path.join(ckpt_dir, "final_model.pt"),
    )

    if wandb is not None:
        wandb.log({"final/loss": final_loss, "final/best": best_val_loss})
        wandb.finish()

    print(f"\nFinished: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 70)


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def parse_args() -> argparse.Namespace:
    """Parse command-line arguments.

    Returns:
        Parsed namespace.
    """
    parser = argparse.ArgumentParser(
        description="Train the CP8 GPT-2 124M model on sacred-geometry glyphs.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python train_cp8.py
  python train_cp8.py --train_file data/train.txt --val_file data/val.txt
  python train_cp8.py --batch_size 64 --learning_rate 3e-4 --max_steps 100000
  python train_cp8.py --resume_from checkpoints/checkpoint_010000.pt
  python train_cp8.py --use_wandb --wandb_run_name exp01
  python train_cp8.py --self_test
        """,
    )

    # --- model ---
    mg = parser.add_argument_group("Model")
    mg.add_argument("--vocab_size", type=int, default=1024)
    mg.add_argument("--block_size", type=int, default=512)
    mg.add_argument("--n_layer", type=int, default=12)
    mg.add_argument("--n_head", type=int, default=12)
    mg.add_argument("--n_embd", type=int, default=768)
    mg.add_argument("--dropout", type=float, default=0.1)
    mg.add_argument("--no_weight_tying", action="store_true", help="Disable wte/lm_head weight tying")
    mg.add_argument("--no_bias", action="store_true", help="Disable bias in Linear/LayerNorm")

    # --- training ---
    tg = parser.add_argument_group("Training")
    tg.add_argument("--batch_size", type=int, default=32)
    tg.add_argument("--gradient_accumulation_steps", "--grad_accum", type=int, default=8)
    tg.add_argument("--max_steps", type=int, default=500_000)
    tg.add_argument("--warmup_steps", type=int, default=2000)
    tg.add_argument("--learning_rate", "--lr", type=float, default=6e-4)
    tg.add_argument("--min_lr", type=float, default=6e-5)
    tg.add_argument("--weight_decay", type=float, default=0.1)
    tg.add_argument("--beta1", type=float, default=0.9)
    tg.add_argument("--beta2", type=float, default=0.95)
    tg.add_argument("--max_grad_norm", type=float, default=1.0)
    tg.add_argument("--eval_interval", type=int, default=500)
    tg.add_argument("--save_interval", type=int, default=1000)
    tg.add_argument("--seed", type=int, default=1337)

    # --- data ---
    dg = parser.add_argument_group("Data")
    dg.add_argument("--train_file", type=str, default="")
    dg.add_argument("--val_file", type=str, default="")
    dg.add_argument("--vocab_file", type=str, default="")
    dg.add_argument("--data_dir", type=str, default="./data")
    dg.add_argument("--synthetic_sequences", type=int, default=100_000)

    # --- system ---
    sg = parser.add_argument_group("System")
    sg.add_argument("--device", type=str, default="auto", choices=["auto", "cuda", "mps", "cpu"])
    sg.add_argument("--compile", action="store_true", help="torch.compile the model")
    sg.add_argument("--no_mixed_precision", action="store_true", help="Disable AMP")
    sg.add_argument("--checkpoint_dir", type=str, default="./checkpoints")
    sg.add_argument("--resume_from", type=str, default=None)
    sg.add_argument("--num_workers", type=int, default=4)

    # --- logging ---
    lg = parser.add_argument_group("Logging")
    lg.add_argument("--log_interval", type=int, default=100)
    lg.add_argument("--eval_iters", type=int, default=200)
    lg.add_argument("--generate_interval", type=int, default=5000)
    lg.add_argument("--use_wandb", action="store_true")
    lg.add_argument("--wandb_project", type=str, default="cp8-sacred-geometry")
    lg.add_argument("--wandb_run_name", type=str, default=None)

    # --- misc ---
    parser.add_argument("--self_test", action="store_true", help="Run self-test and exit")

    return parser.parse_args()


def args_to_configs(args: argparse.Namespace):
    """Convert argparse namespace to config dataclasses.

    Returns:
        ``(TrainingConfig, GPTConfig, DataConfig)``.
    """
    model_cfg = GPTConfig(
        vocab_size=args.vocab_size,
        block_size=args.block_size,
        n_layer=args.n_layer,
        n_head=args.n_head,
        n_embd=args.n_embd,
        dropout=args.dropout,
        bias=not args.no_bias,
        weight_tying=not args.no_weight_tying,
    )

    train_cfg = TrainingConfig(
        learning_rate=args.learning_rate,
        weight_decay=args.weight_decay,
        beta1=args.beta1,
        beta2=args.beta2,
        warmup_steps=args.warmup_steps,
        max_steps=args.max_steps,
        min_lr=args.min_lr,
        batch_size=args.batch_size,
        gradient_accumulation_steps=args.gradient_accumulation_steps,
        max_grad_norm=args.max_grad_norm,
        eval_interval=args.eval_interval,
        save_interval=args.save_interval,
        device=args.device,
        compile=args.compile,
        checkpoint_dir=args.checkpoint_dir,
    )
    # attach extra fields consumed by train_cp8 but not in the dataclass
    train_cfg.num_workers = args.num_workers
    train_cfg.resume_from = args.resume_from

    # data config -- only pass fields that exist in the dataclass
    data_kwargs = {
        "synthetic_sequences": args.synthetic_sequences,
        "seq_length": args.block_size,
        "augmentation": True,
    }
    if args.vocab_file:
        data_kwargs["vocab_file"] = args.vocab_file
    if args.train_file:
        data_kwargs["train_file"] = args.train_file
    if args.val_file:
        data_kwargs["val_file"] = args.val_file
    if args.data_dir:
        # data_dir is not in DataConfig but we store it for reference
        pass

    data_cfg = DataConfig(**data_kwargs)

    return train_cfg, model_cfg, data_cfg


def main() -> None:
    """CLI entry point."""
    args = parse_args()

    if args.self_test:
        _self_test()
        return

    train_cfg, model_cfg, data_cfg = args_to_configs(args)

    train_cp8(
        train_cfg=train_cfg,
        model_cfg=model_cfg,
        data_cfg=data_cfg,
        log_interval=args.log_interval,
        eval_iters=args.eval_iters,
        generate_interval=args.generate_interval,
        mixed_precision=not args.no_mixed_precision,
        resume_from=args.resume_from,
        use_wandb=args.use_wandb,
        wandb_project=args.wandb_project,
        wandb_run_name=args.wandb_run_name,
        seed=args.seed,
    )


# ---------------------------------------------------------------------------
# Self-test
# ---------------------------------------------------------------------------

def _self_test():
    """Run a quick smoke test of all components."""
    print("=" * 60)
    print("train_cp8.py self-test")
    print("=" * 60)

    # 1. LR scheduler
    print("\n1. LR scheduler")
    lr0 = get_lr(0, 100, 1000, 6e-4, 6e-5)
    lr_end_warmup = get_lr(99, 100, 1000, 6e-4, 6e-5)
    lr_mid = get_lr(500, 100, 1000, 6e-4, 6e-5)
    lr_end = get_lr(1000, 100, 1000, 6e-4, 6e-5)
    assert abs(lr0 - 6e-4 / 100) < 1e-10
    assert abs(lr_end_warmup - 6e-4) < 1e-10
    assert lr_mid < 6e-4 and lr_mid > 6e-5
    assert abs(lr_end - 6e-5) < 1e-10
    print(f"   step 0:   {lr0:.2e}  OK")
    print(f"   step 99:  {lr_end_warmup:.2e}  OK")
    print(f"   step 500: {lr_mid:.2e}  OK")
    print(f"   step 1000: {lr_end:.2e}  OK")

    # 2. Model forward + backward
    print("\n2. Model forward/backward")
    cfg = GPTConfig(block_size=32, vocab_size=64, n_layer=2, n_head=4, n_embd=64, dropout=0.0)
    device = get_device("cpu")
    model = GPT(cfg).to(device)
    opt = model.configure_optimizers(0.1, 1e-3, (0.9, 0.95), "cpu")

    idx = torch.randint(0, 64, (4, 16), device=device)
    tgt = torch.randint(0, 64, (4, 16), device=device)
    logits, loss = model(idx, tgt)
    assert logits.shape == (4, 16, 64)
    assert loss is not None and loss.item() > 0
    loss.backward()
    opt.step()
    opt.zero_grad()
    print(f"   logits={tuple(logits.shape)}, loss={loss.item():.4f}  OK")

    # 3. Generation
    print("\n3. Generation")
    prompt = torch.randint(0, 64, (1, 4), device=device)
    gen = model.generate(prompt, max_new_tokens=6, temperature=1.0, top_k=5)
    assert gen.shape[1] == 10
    print(f"   prompt={tuple(prompt.shape)} -> gen={tuple(gen.shape)}  OK")

    # 4. Dataset & DataLoader
    print("\n4. Dataset / DataLoader")
    ds = create_synthetic_dataset(block_size=16, vocab_size=64, num_samples=100, seed=42)
    loader = DataLoader(ds, batch_size=8, shuffle=True)
    x, y = next(iter(loader))
    assert x.shape == (8, 16)
    print(f"   batch={tuple(x.shape)}  OK")

    # 5. estimate_loss
    print("\n5. estimate_loss")
    metrics = model.estimate_loss(loader, 5, device)
    assert "loss" in metrics
    print(f"   loss={metrics['loss']:.4f}  OK")

    # 6. Checkpoint round-trip
    print("\n6. Checkpoint round-trip")
    import tempfile
    with tempfile.NamedTemporaryFile(suffix=".pt", delete=False) as f:
        tmp = f.name
    train_cfg = TrainingConfig(max_steps=100)
    save_checkpoint(tmp, model, opt, 42, 1.5, 1.3, cfg, train_cfg, 1.2)

    model2 = GPT(cfg).to(device)
    meta = load_checkpoint(tmp, model2, device=device)
    assert meta["step"] == 42
    os.unlink(tmp)
    print(f"   step restored: {meta['step']}  OK")

    # 7. AMP availability check
    print("\n7. AMP")
    print(f"   CUDA available: {torch.cuda.is_available()}")
    if torch.cuda.is_available():
        print(f"   AMP scaler: OK")
    else:
        print(f"   AMP skipped (no CUDA)")

    print("\n" + "=" * 60)
    print("All self-tests passed.")
    print("=" * 60)


if __name__ == "__main__":
    main()
