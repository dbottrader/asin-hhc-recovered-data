# physical_state_seed.py
# Minimal deterministic Physical-State Bridge seed for Holbrook-CP8-HHC
# Generates ideal vs actual trajectories, E_HOS, bounded correction,
# full execution record, SHA-256, and a simple Merkle root.
# Tag as PLAY until a human decides to promote.

from __future__ import annotations
import hashlib
import json
import math
from dataclasses import dataclass, asdict
from typing import List, Dict, Any
from datetime import datetime, timezone

PHI = (1 + 5**0.5) / 2

@dataclass
class StateVector:
    t: float
    x: float
    y: float
    theta: float

def ideal_trajectory(steps: int = 32, dt: float = 0.1) -> List[StateVector]:
    """Simple circular ideal path."""
    traj = []
    for i in range(steps):
        t = i * dt
        traj.append(StateVector(t=t, x=math.cos(t), y=math.sin(t), theta=t))
    return traj

def inject_deviation(ideal: List[StateVector], noise_amp: float = 0.08) -> List[StateVector]:
    """Controlled, deterministic deviation (no random)."""
    actual = []
    for i, s in enumerate(ideal):
        # Deterministic phase-based deviation
        phase = (i * PHI) % 1.0
        dx = noise_amp * math.sin(2 * math.pi * phase)
        dy = noise_amp * math.cos(2 * math.pi * phase)
        actual.append(StateVector(t=s.t, x=s.x + dx, y=s.y + dy, theta=s.theta + dx * 0.3))
    return actual

def e_hos(ideal: StateVector, actual: StateVector) -> float:
    """Existing HOS-style harmonic alignment metric."""
    dist = math.sqrt(
        (ideal.x - actual.x)**2 +
        (ideal.y - actual.y)**2 +
        (ideal.theta - actual.theta)**2
    )
    return 1.0 / (1.0 + dist)

def bounded_correction(ideal: StateVector, actual: StateVector, max_delta: float = 0.05) -> StateVector:
    """Bounded correction — never invents unbounded authority."""
    dx = max(-max_delta, min(max_delta, ideal.x - actual.x))
    dy = max(-max_delta, min(max_delta, ideal.y - actual.y))
    dtheta = max(-max_delta, min(max_delta, ideal.theta - actual.theta))
    return StateVector(
        t=actual.t,
        x=actual.x + dx,
        y=actual.y + dy,
        theta=actual.theta + dtheta
    )

def sha256_record(record: Dict[str, Any]) -> str:
    canonical = json.dumps(record, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()

def simple_merkle(leaves: List[str]) -> str:
    """Minimal Merkle root for the execution record."""
    if not leaves:
        return hashlib.sha256(b"").hexdigest()
    layer = [hashlib.sha256(h.encode()).hexdigest() for h in leaves]
    while len(layer) > 1:
        next_layer = []
        for i in range(0, len(layer), 2):
            left = layer[i]
            right = layer[i + 1] if i + 1 < len(layer) else left
            next_layer.append(hashlib.sha256((left + right).encode()).hexdigest())
        layer = next_layer
    return layer[0]

def run_seed(steps: int = 32, noise_amp: float = 0.08, tag: str = "PLAY") -> Dict[str, Any]:
    ideal = ideal_trajectory(steps)
    actual = inject_deviation(ideal, noise_amp)

    pre_scores = [e_hos(i, a) for i, a in zip(ideal, actual)]
    corrected = [bounded_correction(i, a) for i, a in zip(ideal, actual)]
    post_scores = [e_hos(i, c) for i, c in zip(ideal, corrected)]

    record = {
        "protocol": "CP8-Physical-State-Seed",
        "version": "0.1.0",
        "tag": tag,                          # PLAY until promoted
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "steps": steps,
        "noise_amp": noise_amp,
        "pre_mean_E_HOS": sum(pre_scores) / len(pre_scores),
        "post_mean_E_HOS": sum(post_scores) / len(post_scores),
        "improvement": (sum(post_scores) - sum(pre_scores)) / len(pre_scores),
        "ideal": [asdict(s) for s in ideal],
        "actual": [asdict(s) for s in actual],
        "corrected": [asdict(s) for s in corrected],
        "evidence_tier": "PLAY / LOCALLY_EXECUTED",
    }

    record_hash = sha256_record(record)
    leaf_hashes = [
        sha256_record({"step": i, "ideal": asdict(ideal[i]), "actual": asdict(actual[i]), "corrected": asdict(corrected[i])})
        for i in range(steps)
    ]
    merkle_root = simple_merkle(leaf_hashes)

    receipt = {
        "protocol": "CP8-Physical-State-Seed",
        "record_hash": record_hash,
        "merkle_root": merkle_root,
        "tag": tag,
        "evidence_tier": "PLAY / LOCALLY_EXECUTED",
        "pre_mean_E_HOS": record["pre_mean_E_HOS"],
        "post_mean_E_HOS": record["post_mean_E_HOS"],
        "improvement": record["improvement"],
        "status": "ACCEPTED_AS_PLAY" if record["improvement"] > 0 else "NO_IMPROVEMENT",
    }
    return {"record": record, "receipt": receipt}

if __name__ == "__main__":
    result = run_seed()
    print(json.dumps(result["receipt"], indent=2))
    # Full record is available in result["record"] for inspection / later promotion