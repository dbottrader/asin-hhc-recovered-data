#!/usr/bin/env python3
"""
generate_validation_artifacts.py
Deterministic generation of all validation dataset artifacts.
Run this script once to produce the frozen test dataset.

Usage:
    python scripts/generate_validation_artifacts.py tests/data/

All outputs are deterministic (fixed seeds, fixed parameters).
SHA-256s are printed for manual recording in DATASET.md.
"""

import sys
import hashlib
from pathlib import Path

import numpy as np
from PIL import Image


def save_and_hash(arr: np.ndarray, path: Path) -> str:
    """Save grayscale array as PNG and return SHA-256 of file bytes."""
    img = Image.fromarray(arr.astype(np.uint8), mode='L')
    img.save(str(path))
    sha256 = hashlib.sha256(path.read_bytes()).hexdigest()
    return sha256


def generate_noise(out_dir: Path) -> tuple:
    """D — Pure random noise, fixed seed."""
    rng = np.random.RandomState(seed=42)
    arr = rng.randint(0, 2, size=(73, 23), dtype=np.uint8) * 255
    path = out_dir / "synthetic_noise_1679.png"
    h = save_and_hash(arr, path)
    print(f"[D] synthetic_noise_1679.png  SHA-256: {h}")
    return arr, h


def generate_mandala(out_dir: Path) -> tuple:
    """E — Algorithmic 6-fold symmetry + concentric rings."""
    h, w = 73, 23
    cy, cx = h // 2, w // 2
    Y, X = np.ogrid[:h, :w]
    r = np.sqrt((X - cx)**2 + (Y - cy)**2)
    theta = np.arctan2(Y - cy, X - cx)

    rings = np.sin(r * 0.8) ** 2
    petals = np.cos(6 * theta) ** 2
    pattern = rings * petals

    threshold = np.median(pattern)
    arr = (pattern >= threshold).astype(np.uint8) * 255

    path = out_dir / "synthetic_mandala_1679.png"
    h = save_and_hash(arr, path)
    print(f"[E] synthetic_mandala_1679.png  SHA-256: {h}")
    return arr, h


def generate_texture(out_dir: Path) -> tuple:
    """F — 3-octave Perlin-like noise, fixed seed."""
    rng = np.random.RandomState(seed=42)
    h, w = 73, 23

    n1 = rng.rand(h, w)
    n2 = rng.rand(h // 2 + 1, w // 2 + 1)
    n2 = np.repeat(np.repeat(n2, 2, axis=0), 2, axis=1)[:h, :w]
    n3 = rng.rand(h // 4 + 1, w // 4 + 1)
    n3 = np.repeat(np.repeat(n3, 4, axis=0), 4, axis=1)[:h, :w]

    pattern = 0.5 * n1 + 0.3 * n2 + 0.2 * n3
    threshold = np.mean(pattern)
    arr = (pattern >= threshold).astype(np.uint8) * 255

    path = out_dir / "synthetic_texture_1679.png"
    h = save_and_hash(arr, path)
    print(f"[F] synthetic_texture_1679.png  SHA-256: {h}")
    return arr, h


def main():
    out_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("tests/data")
    out_dir.mkdir(parents=True, exist_ok=True)

    print("=" * 60)
    print("ASIN-HHC CP8 Validation Artifact Generation")
    print("All outputs are deterministic. Record SHA-256s in DATASET.md")
    print("=" * 60)

    generate_noise(out_dir)
    generate_mandala(out_dir)
    generate_texture(out_dir)

    print("\nGeneration complete. Artifacts written to:", out_dir)
    print("Next steps:")
    print("  1. Compute SHA-256s for artifacts A, B, C (external sources)")
    print("  2. Record all hashes in DATASET.md")
    print("  3. Commit artifacts to tests/data/")
    print("  4. Run: pytest tests/test_blind_validation.py -v")


if __name__ == "__main__":
    main()
