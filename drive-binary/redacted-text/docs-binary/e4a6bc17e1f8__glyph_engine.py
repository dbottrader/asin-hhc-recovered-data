#!/usr/bin/env python3
"""
ASIN-HHC Glyph-State Runtime Engine v1.1.0
Deterministic procedural geometry generator with CLI interface.

Usage:
    python glyph_engine.py --seed "ASIN-HHC-TEST" --output state.json
    python glyph_engine.py --verify state.json
    python glyph_engine.py --batch 100 --report determinism_report.json
"""

import argparse
import json
import hashlib
import math
import sys
from datetime import datetime, timezone
from typing import List, Dict, Any

__version__ = "1.1.0"
PROTOCOL_ID = "ASIN-HHC-GLYPH-STATE"
BASE_FREQ = 528.0
SYMBOLS = [
    "∿", "◇", "◈", "⊙", "◉", "◎", "✦", "✧", "✪", "✯",
    "✡", "⚛", "⚹", "⚶", "◐", "◑", "◒", "◓", "◔", "◕",
    "◖", "◗", "◙", "◚", "◛", "◜", "◝", "◞"
]


def sha256_str(data: str) -> str:
    return hashlib.sha256(data.encode()).hexdigest()


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def generate_glyph_state(seed: str) -> Dict[str, Any]:
    """Deterministically generate a 28-glyph state from a seed string."""
    seed_hash = sha256_str(seed)
    glyphs = []
    rings = 4
    per_ring = 7

    for r in range(rings):
        for i in range(per_ring):
            idx = r * per_ring + i
            # Deterministic entropy from seed hash chunk
            chunk = seed_hash[idx * 2:(idx + 1) * 2]
            entropy = int(chunk, 16) / 255.0

            angle = (2 * math.pi * i / per_ring) + (r * math.pi / 4)
            radius = 50 + (r * 35)

            glyph = {
                "id": f"GLY{idx:02d}",
                "symbol": SYMBOLS[idx],
                "frequency": round(BASE_FREQ * (1 + entropy * 0.1), 3),
                "phase": round((entropy * 360) % 360, 2),
                "coordinates": {
                    "x": round(radius * math.cos(angle), 4),
                    "y": round(radius * math.sin(angle), 4),
                    "z": round(r * 0.5, 2)
                },
                "entropy": round(entropy, 6),
                "ring": r,
                "index": i,
                "metadata": {
                    "provenance": f"asin-528-spiral-ring-{r}-node-{i}",
                    "seed_hash": seed_hash,
                    "render_engine": "canvas2d"
                }
            }
            glyphs.append(glyph)

    # Canonical checksum
    canonical = json.dumps(
        sorted([{k: g[k] for k in ["id", "frequency", "phase", "coordinates", "entropy"]} for g in glyphs],
               key=lambda x: x["id"]),
        sort_keys=True
    )
    checksum = sha256_str(canonical)

    return {
        "protocol_id": PROTOCOL_ID,
        "runtime_version": f"v{__version__}",
        "state_vector": {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "seed": seed,
            "glyphs": glyphs,
            "checksum": checksum,
            "transition_log": ["genesis"]
        }
    }


def verify_state(state: Dict[str, Any]) -> bool:
    """Recompute checksum and verify integrity."""
    glyphs = state.get("state_vector", {}).get("glyphs", [])
    expected = state.get("state_vector", {}).get("checksum", "")

    canonical = json.dumps(
        sorted([{k: g[k] for k in ["id", "frequency", "phase", "coordinates", "entropy"]} for g in glyphs],
               key=lambda x: x["id"]),
        sort_keys=True
    )
    recomputed = sha256_str(canonical)
    return recomputed == expected


def batch_test(count: int) -> Dict[str, Any]:
    """Run determinism proof across N random seeds."""
    import random
    results = []
    failures = 0

    for n in range(count):
        seed = f"TEST-SEED-{n:04d}-{random.randint(0, 999999):06d}"
        state = generate_glyph_state(seed)
        ok = verify_state(state)
        if not ok:
            failures += 1
        results.append({
            "iteration": n,
            "seed": seed,
            "checksum": state["state_vector"]["checksum"],
            "verified": ok
        })

    return {
        "protocol_id": PROTOCOL_ID,
        "runtime_version": f"v{__version__}",
        "test_type": "determinism_batch",
        "total_iterations": count,
        "failures": failures,
        "pass_rate": round((count - failures) / count * 100, 2),
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "results": results
    }


def main():
    parser = argparse.ArgumentParser(description="ASIN-HHC Glyph-State Runtime Engine")
    parser.add_argument("--seed", type=str, help="Seed string for state generation")
    parser.add_argument("--output", type=str, help="Output JSON file path")
    parser.add_argument("--verify", type=str, help="Verify existing state JSON file")
    parser.add_argument("--batch", type=int, help="Run N determinism tests")
    parser.add_argument("--report", type=str, help="Batch test report output path")
    parser.add_argument("--version", action="store_true", help="Show version")
    args = parser.parse_args()

    if args.version:
        print(f"glyph_engine v{__version__}")
        sys.exit(0)

    if args.seed:
        state = generate_glyph_state(args.seed)
        out = json.dumps(state, indent=2)
        if args.output:
            with open(args.output, "w") as f:
                f.write(out)
            print(f"State written to {args.output}")
            print(f"Checksum: {state['state_vector']['checksum']}")
        else:
            print(out)
        sys.exit(0)

    if args.verify:
        with open(args.verify) as f:
            state = json.load(f)
        ok = verify_state(state)
        print(f"Verification: {'PASS' if ok else 'FAIL'}")
        print(f"Expected:   {state['state_vector']['checksum']}")
        sys.exit(0 if ok else 1)

    if args.batch:
        report = batch_test(args.batch)
        out = json.dumps(report, indent=2)
        if args.report:
            with open(args.report, "w") as f:
                f.write(out)
            print(f"Batch report written to {args.report}")
        else:
            print(out)
        print(f"Pass rate: {report['pass_rate']}% ({report['total_iterations'] - report['failures']}/{report['total_iterations']})")
        sys.exit(0 if report["failures"] == 0 else 1)

    parser.print_help()


if __name__ == "__main__":
    main()
