"""
Shared Utilities
================
Common utility functions for the CP8/CP9 Sacred Geometry Transformer System.

Includes:
    - Random seed management
    - Model parameter counting
    - Device selection
    - Checkpoint save/load
    - Learning rate scheduling
    - Experiment directory management
    - Metric logging
    - Number formatting
    - Timing and memory utilities

(c) CP8/CP9 Sacred Geometry Transformer System
"""

from __future__ import annotations

import gc
import json
import math
import os
import random
import time
from collections import OrderedDict
from datetime import datetime
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple, Union

import numpy as np

# PyTorch
try:
    import torch
    import torch.nn as nn
    _HAS_TORCH = True
except ImportError:
    _HAS_TORCH = False
    torch = None  # type: ignore[assignment]
    nn = None  # type: ignore[assignment]

# Optional: wandb logging
try:
    import wandb
    _HAS_WANDB = True
except ImportError:
    _HAS_WANDB = False

# Optional: psutil for system memory
try:
    import psutil
    _HAS_PSUTIL = True
except ImportError:
    _HAS_PSUTIL = False


# ---------------------------------------------------------------------------
# Random seed management
# ---------------------------------------------------------------------------

def set_seed(seed: int = 42) -> None:
    """Set all random seeds for reproducible results.

    Sets seeds for: Python ``random``, NumPy, and PyTorch (CPU and CUDA).

    Parameters
    ----------
    seed : int
        The seed value to use. Default is 42 (the answer to everything).
    """
    random.seed(seed)
    np.random.seed(seed)

    if _HAS_TORCH:
        torch.manual_seed(seed)
        torch.cuda.manual_seed_all(seed)
        # Make CuDNN deterministic (may reduce performance)
        torch.backends.cudnn.deterministic = True
        torch.backends.cudnn.benchmark = False

    # Environment variable for additional determinism
    os.environ["PYTHONHASHSEED"] = str(seed)


# ---------------------------------------------------------------------------
# Model parameter counting
# ---------------------------------------------------------------------------

def count_parameters(model: "nn.Module") -> Dict[str, Union[int, Dict[str, int]]]:
    """Count model parameters with a detailed breakdown.

    Parameters
    ----------
    model : torch.nn.Module
        The model to analyze.

    Returns
    -------
    dict
        Dictionary with keys:
        - ``total``: Total parameter count
        - ``trainable``: Trainable parameter count
        - ``frozen``: Non-trainable (frozen) parameter count
        - ``by_module``: Per-module breakdown
        - ``by_dtype``: Per-data-type breakdown
    """
    if not _HAS_TORCH:
        raise ImportError("PyTorch is required for count_parameters.")

    total = 0
    trainable = 0
    frozen = 0
    by_module: Dict[str, int] = {}
    by_dtype: Dict[str, int] = {}

    for name, param in model.named_parameters():
        n = param.numel()
        total += n

        if param.requires_grad:
            trainable += n
        else:
            frozen += n

        # By module (top-level)
        top_name = name.split(".")[0] if "." in name else "(root)"
        by_module[top_name] = by_module.get(top_name, 0) + n

        # By dtype
        dtype_str = str(param.dtype).replace("torch.", "")
        by_dtype[dtype_str] = by_dtype.get(dtype_str, 0) + n

    return {
        "total": total,
        "trainable": trainable,
        "frozen": frozen,
        "by_module": dict(sorted(by_module.items(), key=lambda x: -x[1])),
        "by_dtype": dict(sorted(by_dtype.items(), key=lambda x: -x[1])),
    }


def format_parameter_count(n: int) -> str:
    """Format a parameter count in human-readable form.

    Parameters
    ----------
    n : int
        Number of parameters.

    Returns
    -------
    str
        Formatted string like ``"12.5M"`` or ``"850K"``.
    """
    if n >= 1_000_000_000:
        return f"{n / 1_000_000_000:.2f}B"
    elif n >= 1_000_000:
        return f"{n / 1_000_000:.2f}M"
    elif n >= 1_000:
        return f"{n / 1_000:.1f}K"
    return str(n)


def print_model_summary(model: "nn.Module", verbose: bool = False) -> None:
    """Print a formatted summary of model parameters.

    Parameters
    ----------
    model : torch.nn.Module
        The model.
    verbose : bool
        If True, print per-module breakdown.
    """
    counts = count_parameters(model)

    print("=" * 50)
    print("Model Parameter Summary")
    print("=" * 50)
    print(f"  Total:      {counts['total']:>12,}  ({format_parameter_count(counts['total'])})")
    print(f"  Trainable:  {counts['trainable']:>12,}  ({format_parameter_count(counts['trainable'])})")
    print(f"  Frozen:     {counts['frozen']:>12,}  ({format_parameter_count(counts['frozen'])})")

    if verbose:
        print("\n  By Module:")
        for name, count in counts["by_module"].items():
            pct = 100.0 * count / counts["total"] if counts["total"] > 0 else 0
            print(f"    {name:20s} {count:>12,}  ({pct:5.1f}%)")

        print("\n  By Data Type:")
        for dtype, count in counts["by_dtype"].items():
            pct = 100.0 * count / counts["total"] if counts["total"] > 0 else 0
            print(f"    {dtype:15s} {count:>12,}  ({pct:5.1f}%)")

    print("=" * 50)


# ---------------------------------------------------------------------------
# Device management
# ---------------------------------------------------------------------------

def get_device(preference: str = "auto") -> "torch.device":
    """Get the best available computation device.

    Priority order (auto): CUDA > MPS (Apple Silicon) > CPU

    Parameters
    ----------
    preference : str
        One of ``"auto"``, ``"cuda"``, ``"mps"``, ``"cpu"``.

    Returns
    -------
    torch.device
        The selected device.
    """
    if not _HAS_TORCH:
        raise ImportError("PyTorch is required.")

    preference = preference.lower().strip()

    if preference == "cuda":
        if torch.cuda.is_available():
            return torch.device("cuda")
        raise RuntimeError("CUDA requested but not available.")

    elif preference == "mps":
        if hasattr(torch.backends, "mps") and torch.backends.mps.is_available():
            return torch.device("mps")
        raise RuntimeError("MPS requested but not available.")

    elif preference == "cpu":
        return torch.device("cpu")

    elif preference == "auto":
        if torch.cuda.is_available():
            return torch.device("cuda")
        if hasattr(torch.backends, "mps") and torch.backends.mps.is_available():
            return torch.device("mps")
        return torch.device("cpu")

    else:
        raise ValueError(
            f"Unknown device preference: {preference}. "
            f"Use 'auto', 'cuda', 'mps', or 'cpu'."
        )


def get_device_info(device: Optional["torch.device"] = None) -> Dict[str, Any]:
    """Get detailed information about a compute device.

    Parameters
    ----------
    device : torch.device or None
        Device to query. ``None`` → current device.

    Returns
    -------
    dict
        Device properties.
    """
    if not _HAS_TORCH:
        return {"pytorch_available": False}

    if device is None:
        device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

    info: Dict[str, Any] = {
        "device": str(device),
        "pytorch_available": True,
        "cuda_available": torch.cuda.is_available(),
        "cuda_device_count": torch.cuda.device_count() if torch.cuda.is_available() else 0,
    }

    if device.type == "cuda" and torch.cuda.is_available():
        info["cuda_device_name"] = torch.cuda.get_device_name(device)
        info["cuda_device_capability"] = torch.cuda.get_device_capability(device)
        info["cuda_total_memory_gb"] = torch.cuda.get_device_properties(device).total_memory / 1e9

        # Current memory usage
        info["cuda_allocated_gb"] = torch.cuda.memory_allocated(device) / 1e9
        info["cuda_reserved_gb"] = torch.cuda.memory_reserved(device) / 1e9

    return info


# ---------------------------------------------------------------------------
# Checkpoint management
# ---------------------------------------------------------------------------

def save_checkpoint(
    model: "nn.Module",
    optimizer: "torch.optim.Optimizer",
    step: int,
    loss: float,
    path: Union[str, Path],
    config: Optional[Dict[str, Any]] = None,
    extra: Optional[Dict[str, Any]] = None,
    verbose: bool = True,
) -> str:
    """Save a training checkpoint.

    The checkpoint contains model state, optimizer state, training step,
    current loss, configuration, and timestamp.

    Parameters
    ----------
    model : torch.nn.Module
        The model to save.
    optimizer : torch.optim.Optimizer
        The optimizer to save.
    step : int
        Current training step.
    loss : float
        Current loss value.
    path : str or Path
        File path to save the checkpoint.
    config : dict or None
        Model/training configuration dictionary.
    extra : dict or None
        Additional data to include in the checkpoint.
    verbose : bool
        Print confirmation message.

    Returns
    -------
    str
        The file path written.
    """
    if not _HAS_TORCH:
        raise ImportError("PyTorch is required.")

    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)

    checkpoint: Dict[str, Any] = {
        "model_state": model.state_dict(),
        "optimizer_state": optimizer.state_dict(),
        "step": step,
        "loss": loss,
        "timestamp": datetime.now().isoformat(),
        "version": "cp9_v1",
    }

    if config is not None:
        checkpoint["config"] = config

    if extra is not None:
        checkpoint["extra"] = extra

    torch.save(checkpoint, path)

    if verbose:
        size_mb = path.stat().st_size / 1e6
        print(f"Checkpoint saved: {path} ({size_mb:.1f} MB)")

    return str(path)


def load_checkpoint(
    path: Union[str, Path],
    model: "nn.Module",
    optimizer: Optional["torch.optim.Optimizer"] = None,
    device: Optional["torch.device"] = None,
    strict: bool = True,
) -> Tuple["nn.Module", Optional["torch.optim.Optimizer"], int, float, Dict[str, Any]]:
    """Load a training checkpoint.

    Parameters
    ----------
    path : str or Path
        Checkpoint file path.
    model : torch.nn.Module
        Model to load state into.
    optimizer : torch.optim.Optimizer or None
        Optimizer to restore state. ``None`` → skip.
    device : torch.device or None
        Device to map tensors to.
    strict : bool
        Strict state_dict loading.

    Returns
    -------
    tuple
        ``(model, optimizer, step, loss, checkpoint_dict)``.
    """
    if not _HAS_TORCH:
        raise ImportError("PyTorch is required.")

    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"Checkpoint not found: {path}")

    if device is None:
        device = get_device("auto")

    map_location = str(device)
    checkpoint = torch.load(path, map_location=map_location)

    # Load model state
    if "model_state" in checkpoint:
        model.load_state_dict(checkpoint["model_state"], strict=strict)
    elif "state_dict" in checkpoint:
        model.load_state_dict(checkpoint["state_dict"], strict=strict)
    else:
        model.load_state_dict(checkpoint, strict=strict)

    model = model.to(device)

    # Load optimizer state
    if optimizer is not None and "optimizer_state" in checkpoint:
        optimizer.load_state_dict(checkpoint["optimizer_state"])

    step = checkpoint.get("step", 0)
    loss = checkpoint.get("loss", float("inf"))

    return model, optimizer, step, loss, checkpoint


def list_checkpoints(directory: Union[str, Path]) -> List[Path]:
    """List checkpoint files in a directory, sorted by modification time.

    Parameters
    ----------
    directory : str or Path
        Directory to search.

    Returns
    -------
    list[Path]
        Sorted list of checkpoint files (newest first).
    """
    directory = Path(directory)
    if not directory.exists():
        return []

    checkpoints = [
        f for f in directory.iterdir()
        if f.suffix in (".pt", ".pth", ".ckpt", ".bin")
    ]
    return sorted(checkpoints, key=lambda p: p.stat().st_mtime, reverse=True)


def get_latest_checkpoint(directory: Union[str, Path]) -> Optional[Path]:
    """Get the most recent checkpoint in a directory.

    Parameters
    ----------
    directory : str or Path
        Directory to search.

    Returns
    -------
    Path or None
        Path to the latest checkpoint, or ``None`` if no checkpoints found.
    """
    checkpoints = list_checkpoints(directory)
    return checkpoints[0] if checkpoints else None


# ---------------------------------------------------------------------------
# Loss estimation
# ---------------------------------------------------------------------------

def estimate_loss(
    model: "nn.Module",
    data_loader: "torch.utils.data.DataLoader",
    eval_iters: int,
    device: "torch.device",
    criterion: Optional[Callable] = None,
) -> Dict[str, float]:
    """Estimate the average loss on a dataset.

    Runs *eval_iters* batches through the model without gradients
    and returns the mean loss.

    Parameters
    ----------
    model : torch.nn.Module
        The model.
    data_loader : torch.utils.data.DataLoader
        Data loader for evaluation.
    eval_iters : int
        Number of batches to evaluate.
    device : torch.device
        Computation device.
    criterion : callable or None
        Loss function. ``None`` → use CrossEntropyLoss.

    Returns
    -------
    dict
        ``{"loss": float, "perplexity": float}``.
    """
    if not _HAS_TORCH:
        raise ImportError("PyTorch is required.")

    if criterion is None:
        criterion = nn.CrossEntropyLoss()

    model.eval()
    losses: List[float] = []

    with torch.no_grad():
        for i, batch in enumerate(data_loader):
            if i >= eval_iters:
                break

            # Handle different batch formats
            if isinstance(batch, (list, tuple)):
                inputs = batch[0].to(device)
                targets = batch[1].to(device) if len(batch) > 1 else inputs
            elif isinstance(batch, dict):
                inputs = batch["input_ids"].to(device)
                targets = batch.get("labels", inputs).to(device)
            else:
                inputs = batch.to(device)
                targets = inputs

            outputs = model(inputs)
            if hasattr(outputs, "logits"):
                logits = outputs.logits
            elif isinstance(outputs, tuple):
                logits = outputs[0]
            else:
                logits = outputs

            # Compute loss
            if logits.dim() == 3:
                loss = criterion(
                    logits.view(-1, logits.size(-1)),
                    targets.view(-1),
                )
            else:
                loss = criterion(logits, targets)

            losses.append(loss.item())

    mean_loss = float(np.mean(losses)) if losses else float("inf")
    perplexity = math.exp(mean_loss) if mean_loss < 20 else float("inf")

    return {"loss": mean_loss, "perplexity": perplexity}


# ---------------------------------------------------------------------------
# Learning rate scheduling
# ---------------------------------------------------------------------------

def get_lr(
    step: int,
    warmup_steps: int,
    max_steps: int,
    max_lr: float,
    min_lr: float = 0.0,
) -> float:
    """Cosine learning rate schedule with linear warmup.

    Phase 1 (warmup): Linear increase from 0 to max_lr.
    Phase 2 (cosine): Cosine decay from max_lr to min_lr.

    Parameters
    ----------
    step : int
        Current training step.
    warmup_steps : int
        Number of warmup steps.
    max_steps : int
        Maximum training steps.
    max_lr : float
        Peak learning rate.
    min_lr : float
        Minimum learning rate.

    Returns
    -------
    float
        The learning rate for the current step.
    """
    if step < 0:
        return 0.0

    if step < warmup_steps:
        # Linear warmup
        return max_lr * (step + 1) / warmup_steps

    if step >= max_steps:
        return min_lr

    # Cosine decay
    progress = (step - warmup_steps) / (max_steps - warmup_steps)
    decay = 0.5 * (1.0 + math.cos(math.pi * progress))

    return min_lr + (max_lr - min_lr) * decay


def get_lr_with_restarts(
    step: int,
    warmup_steps: int,
    max_steps: int,
    max_lr: float,
    min_lr: float = 0.0,
    n_restarts: int = 0,
    restart_factor: float = 1.0,
) -> float:
    """Cosine annealing with warm restarts (SGDR).

    Parameters
    ----------
    step : int
        Current step.
    warmup_steps : int
        Warmup steps.
    max_steps : int
        Steps per cycle.
    max_lr : float
        Peak LR.
    min_lr : float
        Minimum LR.
    n_restarts : int
        Number of restarts to perform.
    restart_factor : float
        Factor to multiply cycle length by after each restart.

    Returns
    -------
    float
        Learning rate.
    """
    if step < warmup_steps:
        return max_lr * (step + 1) / warmup_steps

    effective_step = step - warmup_steps
    cycle_len = max_steps - warmup_steps

    # Determine which cycle we're in
    restarts_completed = 0
    while restarts_completed < n_restarts and effective_step >= cycle_len:
        effective_step -= cycle_len
        cycle_len = int(cycle_len * restart_factor)
        restarts_completed += 1

    if effective_step >= cycle_len:
        return min_lr

    progress = effective_step / cycle_len
    decay = 0.5 * (1.0 + math.cos(math.pi * progress))
    return min_lr + (max_lr - min_lr) * decay


# ---------------------------------------------------------------------------
# Experiment directory management
# ---------------------------------------------------------------------------

def create_experiment_dir(
    base_dir: str = "./experiments",
    experiment_name: Optional[str] = None,
    timestamp_format: str = "%Y%m%d_%H%M%S",
) -> str:
    """Create a timestamped experiment directory.

    Parameters
    ----------
    base_dir : str
        Base directory for experiments.
    experiment_name : str or None
        Optional name prefix. ``None`` → use ``"exp"``.
    timestamp_format : str
        Datetime format string.

    Returns
    -------
    str
        Path to the created directory.
    """
    base = Path(base_dir)
    base.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime(timestamp_format)
    name = experiment_name or "exp"
    exp_dir = base / f"{name}_{timestamp}"
    exp_dir.mkdir(parents=True, exist_ok=True)

    # Create subdirectories
    for sub in ("checkpoints", "logs", "outputs", "figures"):
        (exp_dir / sub).mkdir(exist_ok=True)

    # Write metadata
    meta = {
        "created": datetime.now().isoformat(),
        "name": name,
        "timestamp": timestamp,
    }
    (exp_dir / "metadata.json").write_text(
        json.dumps(meta, indent=2), encoding="utf-8",
    )

    return str(exp_dir)


def write_config(config: Dict[str, Any], output_dir: str) -> str:
    """Write a configuration dictionary to JSON.

    Parameters
    ----------
    config : dict
        Configuration data.
    output_dir : str
        Directory to write to.

    Returns
    -------
    str
        Path to the written config file.
    """
    config_path = Path(output_dir) / "config.json"
    config_path.parent.mkdir(parents=True, exist_ok=True)
    config_path.write_text(
        json.dumps(config, indent=2, default=str), encoding="utf-8",
    )
    return str(config_path)


# ---------------------------------------------------------------------------
# Metric logging
# ---------------------------------------------------------------------------

def log_metrics(
    metrics: Dict[str, Union[int, float, str]],
    step: int,
    logger: Optional[Any] = None,
    prefix: str = "",
    console: bool = True,
) -> None:
    """Log metrics to console and optionally to Weights & Biases.

    Parameters
    ----------
    metrics : dict
        Metric name → value mapping.
    step : int
        Current training step.
    logger : wandb.Run or None
        Wandb logger instance. ``None`` → skip wandb logging.
    prefix : str
        Prefix for metric names.
    console : bool
        Whether to print to console.
    """
    timestamp = datetime.now().strftime("%H:%M:%S")
    prefix_str = f"{prefix}/" if prefix else ""

    if console:
        parts = [f"[{timestamp}] Step {step:>6d}"]
        for key, value in metrics.items():
            if isinstance(value, float):
                parts.append(f"{prefix_str}{key}={value:.6f}")
            else:
                parts.append(f"{prefix_str}{key}={value}")
        print(" | ".join(parts))

    # Wandb logging
    if logger is not None and _HAS_WANDB:
        log_dict = {f"{prefix_str}{k}": v for k, v in metrics.items()}
        log_dict["step"] = step
        try:
            logger.log(log_dict)
        except Exception as e:
            warnings.warn(f"wandb logging failed: {e}")


# ---------------------------------------------------------------------------
# Number formatting
# ---------------------------------------------------------------------------

def format_number(n: Union[int, float]) -> str:
    """Format large numbers in compact notation.

    Examples::

        >>> format_number(1234567)
        '1.23M'
        >>> format_number(42)
        '42'

    Parameters
    ----------
    n : int or float
        Number to format.

    Returns
    -------
    str
        Formatted string.
    """
    if isinstance(n, float) and (n != n or math.isinf(n)):  # NaN or Inf
        return str(n)

    abs_n = abs(n)
    if abs_n >= 1_000_000_000_000:
        return f"{n / 1_000_000_000_000:.2f}T"
    elif abs_n >= 1_000_000_000:
        return f"{n / 1_000_000_000:.2f}B"
    elif abs_n >= 1_000_000:
        return f"{n / 1_000_000:.2f}M"
    elif abs_n >= 1_000:
        return f"{n / 1_000:.1f}K"
    elif isinstance(n, float):
        return f"{n:.4f}" if abs_n < 0.01 else f"{n:.2f}"
    return str(n)


def format_ratio(numerator: int, denominator: int, decimals: int = 1) -> str:
    """Format a ratio as percentage.

    Parameters
    ----------
    numerator : int
        Numerator.
    denominator : int
        Denominator.
    decimals : int
        Decimal places.

    Returns
    -------
    str
        Formatted percentage string.
    """
    if denominator == 0:
        return "N/A"
    pct = 100.0 * numerator / denominator
    return f"{pct:.{decimals}f}%"


# ---------------------------------------------------------------------------
# Timing utilities
# ---------------------------------------------------------------------------

def time_since(start_time: float) -> str:
    """Format elapsed time since a start timestamp.

    Parameters
    ----------
    start_time : float
        Timestamp from :func:`time.time()`.

    Returns
    -------
    str
        Formatted elapsed time like ``"2h 15m 30s"``.
    """
    elapsed = time.time() - start_time

    hours = int(elapsed // 3600)
    minutes = int((elapsed % 3600) // 60)
    seconds = int(elapsed % 60)
    milliseconds = int((elapsed % 1) * 1000)

    parts: List[str] = []
    if hours > 0:
        parts.append(f"{hours}h")
    if minutes > 0 or hours > 0:
        parts.append(f"{minutes}m")
    if seconds > 0 or minutes > 0 or hours > 0:
        parts.append(f"{seconds}s")
    elif milliseconds > 0:
        parts.append(f"{milliseconds}ms")

    return " ".join(parts) if parts else "0s"


class Timer:
    """Context manager for timing code blocks.

    Example::

        with Timer("Training step"):
            loss = model(inputs)
        # Prints: Training step: 0.523s
    """

    def __init__(self, name: str = "Block", verbose: bool = True) -> None:
        self.name = name
        self.verbose = verbose
        self.start: float = 0.0
        self.elapsed: float = 0.0

    def __enter__(self) -> "Timer":
        self.start = time.time()
        return self

    def __exit__(self, *args: Any) -> None:
        self.elapsed = time.time() - self.start
        if self.verbose:
            print(f"{self.name}: {self.elapsed:.3f}s")


# ---------------------------------------------------------------------------
# Memory utilities
# ---------------------------------------------------------------------------

def get_memory_usage() -> Dict[str, str]:
    """Get current GPU and CPU memory usage.

    Returns
    -------
    dict
        Memory statistics with human-readable values.
    """
    result: Dict[str, str] = {}

    # GPU memory
    if _HAS_TORCH and torch.cuda.is_available():
        for i in range(torch.cuda.device_count()):
            allocated = torch.cuda.memory_allocated(i) / 1e9
            reserved = torch.cuda.memory_reserved(i) / 1e9
            total = torch.cuda.get_device_properties(i).total_memory / 1e9
            result[f"cuda:{i}_allocated"] = f"{allocated:.2f} GB"
            result[f"cuda:{i}_reserved"] = f"{reserved:.2f} GB"
            result[f"cuda:{i}_total"] = f"{total:.2f} GB"
            result[f"cuda:{i}_pct"] = f"{100 * allocated / total:.1f}%"

    # CPU memory
    if _HAS_PSUTIL:
        mem = psutil.virtual_memory()
        result["cpu_used"] = f"{mem.used / 1e9:.2f} GB"
        result["cpu_total"] = f"{mem.total / 1e9:.2f} GB"
        result["cpu_pct"] = f"{mem.percent:.1f}%"
    else:
        result["cpu"] = "psutil not installed"

    return result


def print_memory_usage() -> None:
    """Print current memory usage to console."""
    usage = get_memory_usage()
    print("Memory Usage:")
    for key, value in usage.items():
        print(f"  {key:20s}: {value}")


def clear_gpu_cache() -> None:
    """Clear PyTorch GPU memory cache and run garbage collection."""
    gc.collect()
    if _HAS_TORCH and torch.cuda.is_available():
        torch.cuda.empty_cache()
        torch.cuda.synchronize()


def get_gpu_memory_summary(device: Optional["torch.device"] = None) -> str:
    """Get a formatted GPU memory summary.

    Parameters
    ----------
    device : torch.device or None
        Device to query.

    Returns
    -------
    str
        Formatted summary string.
    """
    if not _HAS_TORCH or not torch.cuda.is_available():
        return "No CUDA available"

    if device is None:
        device = torch.device("cuda")

    allocated = torch.cuda.memory_allocated(device) / 1e9
    reserved = torch.cuda.memory_reserved(device) / 1e9
    total = torch.cuda.get_device_properties(device).total_memory / 1e9
    free = total - allocated

    bar_len = 30
    filled = int(bar_len * allocated / total)
    bar = "█" * filled + "░" * (bar_len - filled)

    lines = [
        f"GPU Memory [{bar}]",
        f"  Allocated: {allocated:.2f} / {total:.2f} GB  ({100*allocated/total:.1f}%)",
        f"  Reserved:  {reserved:.2f} GB",
        f"  Free:      {free:.2f} GB",
    ]
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Gradient utilities
# ---------------------------------------------------------------------------

def clip_gradients(
    model: "nn.Module",
    max_norm: float = 1.0,
) -> float:
    """Clip gradients by global norm.

    Parameters
    ----------
    model : torch.nn.Module
        Model with gradients.
    max_norm : float
        Maximum global norm.

    Returns
    -------
    float
        The computed global norm before clipping.
    """
    if not _HAS_TORCH:
        raise ImportError("PyTorch is required.")

    return torch.nn.utils.clip_grad_norm_(model.parameters(), max_norm).item()


def get_gradient_norm(model: "nn.Module") -> float:
    """Compute the global gradient norm.

    Parameters
    ----------
    model : torch.nn.Module
        Model with gradients.

    Returns
    -------
    float
        Global L2 norm of all gradients.
    """
    if not _HAS_TORCH:
        raise ImportError("PyTorch is required.")

    total_norm = 0.0
    for p in model.parameters():
        if p.grad is not None:
            param_norm = p.grad.data.norm(2).item()
            total_norm += param_norm ** 2
    return math.sqrt(total_norm)


# ---------------------------------------------------------------------------
# Data utilities
# ---------------------------------------------------------------------------

def chunk_list(lst: List[Any], chunk_size: int) -> List[List[Any]]:
    """Split a list into chunks of given size.

    Parameters
    ----------
    lst : list
        List to chunk.
    chunk_size : int
        Maximum chunk size.

    Returns
    -------
    list[list]
        List of chunks.
    """
    return [lst[i:i + chunk_size] for i in range(0, len(lst), chunk_size)]


def flatten_dict(d: Dict[str, Any], parent_key: str = "", sep: str = "/") -> Dict[str, Any]:
    """Flatten a nested dictionary.

    Parameters
    ----------
    d : dict
        Dictionary to flatten.
    parent_key : str
        Key prefix for recursion.
    sep : str
        Separator for nested keys.

    Returns
    -------
    dict
        Flattened dictionary.
    """
    items: List[Tuple[str, Any]] = []
    for k, v in d.items():
        new_key = f"{parent_key}{sep}{k}" if parent_key else k
        if isinstance(v, dict):
            items.extend(flatten_dict(v, new_key, sep).items())
        else:
            items.append((new_key, v))
    return dict(items)


def moving_average(data: List[float], window: int = 10) -> List[float]:
    """Compute moving average of a list.

    Parameters
    ----------
    data : list[float]
        Input data.
    window : int
        Window size.

    Returns
    -------
    list[float]
        Smoothed data (same length as input, padded at start).
    """
    if not data:
        return []
    result = []
    cumsum = [0.0]
    for x in data:
        cumsum.append(cumsum[-1] + x)
    for i in range(len(data)):
        start = max(0, i - window + 1)
        n = i - start + 1
        result.append((cumsum[i + 1] - cumsum[start]) / n)
    return result


# ---------------------------------------------------------------------------
# Sacred geometry math utilities
# ---------------------------------------------------------------------------

def fibonacci(n: int) -> int:
    """Compute the n-th Fibonacci number.

    Parameters
    ----------
    n : int
        Index (0-based).

    Returns
    -------
    int
        F(n).
    """
    if n < 0:
        raise ValueError("n must be non-negative")
    if n <= 1:
        return n
    a, b = 0, 1
    for _ in range(2, n + 1):
        a, b = b, a + b
    return b


def fibonacci_sequence(length: int) -> List[int]:
    """Generate a Fibonacci sequence.

    Parameters
    ----------
    length : int
        Number of terms.

    Returns
    -------
    list[int]
        Fibonacci sequence.
    """
    if length <= 0:
        return []
    if length == 1:
        return [0]
    seq = [0, 1]
    for _ in range(2, length):
        seq.append(seq[-1] + seq[-2])
    return seq


def is_golden_ratio_approx(a: float, b: float, tolerance: float = 0.01) -> bool:
    """Check if a/b approximates the golden ratio.

    Parameters
    ----------
    a, b : float
        Values to check.
    tolerance : float
        Relative tolerance.

    Returns
    -------
    bool
        True if |a/b - φ| < tolerance * φ.
    """
    if b == 0:
        return False
    ratio = a / b
    phi = (1 + 5 ** 0.5) / 2
    return abs(ratio - phi) < tolerance * phi


def polygon_area(vertices: List[Tuple[float, float]]) -> float:
    """Compute area of a polygon using the shoelace formula.

    Parameters
    ----------
    vertices : list[tuple[float, float]]
        Polygon vertices in order.

    Returns
    -------
    float
        Polygon area (positive for counter-clockwise ordering).
    """
    if len(vertices) < 3:
        return 0.0
    area = 0.0
    n = len(vertices)
    for i in range(n):
        x1, y1 = vertices[i]
        x2, y2 = vertices[(i + 1) % n]
        area += x1 * y2 - x2 * y1
    return abs(area) / 2.0


def regular_polygon_vertices(
    n_sides: int,
    radius: float = 1.0,
    center: Tuple[float, float] = (0.0, 0.0),
    start_angle: float = -math.pi / 2,
) -> List[Tuple[float, float]]:
    """Generate vertices of a regular polygon.

    Parameters
    ----------
    n_sides : int
        Number of sides (≥ 3).
    radius : float
        Circumradius.
    center : tuple[float, float]
        Center coordinates.
    start_angle : float
        Starting angle in radians.

    Returns
    -------
    list[tuple[float, float]]
        Vertices in counter-clockwise order.
    """
    if n_sides < 3:
        raise ValueError("n_sides must be >= 3")

    cx, cy = center
    vertices = []
    for i in range(n_sides):
        angle = start_angle + 2 * math.pi * i / n_sides
        vertices.append((cx + radius * math.cos(angle),
                         cy + radius * math.sin(angle)))
    return vertices


# ---------------------------------------------------------------------------
# Self-test
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    print("CP9 Utilities - Self Test")
    print("=" * 50)

    # 1. Seed
    print("\n1. Random seed test:")
    set_seed(42)
    r1 = random.random()
    set_seed(42)
    r2 = random.random()
    assert r1 == r2, "Seed reproducibility failed"
    print(f"   ✓ Seeds are reproducible (r1 == r2 == {r1:.6f})")

    # 2. Number formatting
    print("\n2. Number formatting test:")
    test_numbers = [42, 1500, 2500000, 1234567890, 3.14159, 0.001]
    for n in test_numbers:
        print(f"   {n:>15} -> {format_number(n)}")

    # 3. Time formatting
    print("\n3. Time formatting test:")
    start = time.time() - 3665  # 1h 1m 5s ago
    print(f"   Elapsed: {time_since(start)}")

    # 4. Timer context manager
    print("\n4. Timer test:")
    with Timer("Sleep test"):
        time.sleep(0.1)

    # 5. Memory
    print("\n5. Memory usage:")
    usage = get_memory_usage()
    for k, v in usage.items():
        print(f"   {k}: {v}")

    # 6. Fibonacci
    print("\n6. Fibonacci sequence:")
    fibs = fibonacci_sequence(15)
    print(f"   {fibs}")

    # 7. Golden ratio
    print("\n7. Golden ratio check:")
    phi = (1 + 5 ** 0.5) / 2
    print(f"   φ = {phi:.10f}")
    print(f"   Is 34/21 ≈ φ? {is_golden_ratio_approx(34, 21)}")

    # 8. Polygon
    print("\n8. Regular hexagon:")
    hex_verts = regular_polygon_vertices(6, radius=1.0)
    area = polygon_area(hex_verts)
    print(f"   Vertices: {len(hex_verts)}")
    print(f"   Area: {area:.6f} (expected: {3 * 3 ** 0.5 / 2:.6f})")

    # 9. LR schedule
    print("\n9. LR schedule (cosine with warmup):")
    for step in [0, 100, 500, 1000, 2000, 5000]:
        lr = get_lr(step, warmup_steps=500, max_steps=5000, max_lr=1e-3, min_lr=1e-5)
        bar = "█" * int(lr * 1e5)
        print(f"   Step {step:>5d}: lr={lr:.2e} {bar}")

    # 10. Experiment directory
    print("\n10. Experiment directory:")
    exp_dir = create_experiment_dir(base_dir="/tmp/cp9_test_experiments", experiment_name="test")
    print(f"    Created: {exp_dir}")

    # 11. Moving average
    print("\n11. Moving average:")
    data = [1.0, 2.0, 3.0, 4.0, 5.0, 4.0, 3.0, 2.0, 1.0]
    smoothed = moving_average(data, window=3)
    print(f"    Input:  {data}")
    print(f"    Output: {[round(x, 2) for x in smoothed]}")

    # 12. Chunk list
    print("\n12. List chunking:")
    chunks = chunk_list(list(range(10)), 3)
    print(f"    {chunks}")

    print("\n" + "=" * 50)
    print("All self-tests passed!")
