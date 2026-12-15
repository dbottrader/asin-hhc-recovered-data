#!/usr/bin/env python3
"""
═══════════════════════════════════════════════════════════════════
  HARMONIC ALGEBRA MODULE v1.0
  ASIN-HHC Resonant Lattice Engine

  Core Primitives:
  • Harmonic Lattice: n-dimensional resonant coordinate system
  • Glyph-Frequency Map: symbolic → vibrational mapping
  • Resonant Mining: CP8 block generation via harmonic difficulty
  • Chronal Delta: 111 Hz base frequency, 8-fold symmetry

  SHA-256: [AUTO-GENERATED]
  Built: 2026-05-22
═══════════════════════════════════════════════════════════════════
"""

import math, hashlib, json, time
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass

# ───────────────────────────────────────────────────────────────
# HARMONIC CONSTANTS
# ───────────────────────────────────────────────────────────────
HARMONIC_BASE = 111.0          # Hz — Chronal Delta carrier
HARMONIC_OCTAVE = 2.0          # Doubling = octave resonance
HARMONIC_FIFTH = 1.5           # 3:2 ratio — perfect fifth
HARMONIC_PHI = 1.618033988749  # Golden ratio — structural growth
HARMONIC_SYMPHONY = 8          # 8-fold symmetry (ASIN-HHC lattice)

# Glyph rune → frequency mapping (vibrational signatures)
GLYPH_MAP = {
    "𓁹": 111.0,   "◇": 222.0, "∞": 333.0, "⊙": 444.0,
    "Ϟ": 555.0,   "∴": 666.0, "⛏": 777.0, "⚓": 888.0,
    "🌀": 999.0,   "🧬": 1110.0, "◈": 1221.0, "∿": 1332.0
}

# ───────────────────────────────────────────────────────────────
# DATA STRUCTURES
# ───────────────────────────────────────────────────────────────
@dataclass
class HarmonicNode:
    """A single point in the resonant lattice."""
    index: int
    frequency: float
    amplitude: float
    phase: float
    glyph: str
    hash: str = ""

    def compute_hash(self) -> str:
        payload = f"{self.index}:{self.frequency}:{self.amplitude}:{self.phase}:{self.glyph}:{time.time()}"
        return hashlib.sha256(payload.encode()).hexdigest()[:16]

    def resonate(self, other: 'HarmonicNode') -> float:
        """Calculate resonance coefficient between two nodes."""
        freq_ratio = self.frequency / other.frequency if other.frequency else 1.0
        # Normalize to octave
        while freq_ratio > 2.0:
            freq_ratio /= 2.0
        while freq_ratio < 1.0:
            freq_ratio *= 2.0
        # Perfect resonance = 1.0 (same pitch class), dissonance = deviation
        deviation = abs(freq_ratio - 1.0)
        return 1.0 - min(deviation, 1.0)

@dataclass
class LatticeState:
    """The full harmonic lattice — n-dimensional resonant memory."""
    dimension: int
    nodes: List[HarmonicNode]
    coherence: float  # 0.0–1.0 lattice integrity
    last_pulse: float

    def pulse(self) -> Dict:
        """Emit a harmonic pulse — all nodes phase-advance."""
        for node in self.nodes:
            node.phase = (node.phase + 2 * math.pi * node.frequency / 1000.0) % (2 * math.pi)
        self.last_pulse = time.time()
        self.coherence = self._calculate_coherence()
        return {
            "dimension": self.dimension,
            "nodes_active": len(self.nodes),
            "coherence": round(self.coherence, 6),
            "base_freq": HARMONIC_BASE,
            "timestamp": self.last_pulse
        }

    def _calculate_coherence(self) -> float:
        """Lattice coherence = average pairwise resonance."""
        if len(self.nodes) < 2:
            return 1.0
        total = 0.0
        count = 0
        for i, a in enumerate(self.nodes):
            for b in self.nodes[i+1:]:
                total += a.resonate(b)
                count += 1
        return total / count if count else 1.0

    def inject_glyph(self, glyph: str, amplitude: float = 1.0) -> HarmonicNode:
        """Add a new node from glyph signature."""
        freq = GLYPH_MAP.get(glyph, HARMONIC_BASE * (1 + len(self.nodes) * 0.1))
        node = HarmonicNode(
            index=len(self.nodes),
            frequency=freq,
            amplitude=amplitude,
            phase=0.0,
            glyph=glyph
        )
        node.hash = node.compute_hash()
        self.nodes.append(node)
        return node

    def export(self) -> Dict:
        return {
            "dimension": self.dimension,
            "coherence": self.coherence,
            "last_pulse": self.last_pulse,
            "nodes": [
                {
                    "index": n.index,
                    "frequency": n.frequency,
                    "amplitude": n.amplitude,
                    "phase": n.phase,
                    "glyph": n.glyph,
                    "hash": n.hash
                }
                for n in self.nodes
            ]
        }

# ───────────────────────────────────────────────────────────────
# RESONANT DIFFICULTY ENGINE (CP8 Integration)
# ───────────────────────────────────────────────────────────────
class ResonantDifficulty:
    """Adjusts CP8 mining difficulty via harmonic lattice coherence."""

    @staticmethod
    def calculate(lattice: LatticeState, base_difficulty: int = 4) -> int:
        """
        Higher coherence → lower difficulty (network is harmonious).
        Lower coherence → higher difficulty (network needs work).
        """
        coherence_factor = max(0.1, lattice.coherence)
        # Invert: harmony eases mining, chaos hardens it
        adjusted = base_difficulty / coherence_factor
        return max(1, min(16, int(adjusted)))

    @staticmethod
    def harmonic_nonce(seed: str, lattice: LatticeState) -> int:
        """Generate a nonce biased by lattice resonance."""
        # Hash lattice state + seed → extract harmonic bias
        lattice_hash = hashlib.sha256(json.dumps(lattice.export(), sort_keys=True).encode()).hexdigest()
        combined = hashlib.sha256((lattice_hash + seed).encode()).hexdigest()
        # Use first 8 hex chars as bias
        bias = int(combined[:8], 16)
        # Bias toward harmonic multiples of base frequency
        harmonic_multiple = (bias % HARMONIC_SYMPHONY) + 1
        return bias * harmonic_multiple

# ───────────────────────────────────────────────────────────────
# HARMONIC BRIDGE INTEGRATION
# ───────────────────────────────────────────────────────────────
class HarmonicBridgePlugin:
    """Plugs into unified_bridge_v2.2.py — adds resonant intelligence."""

    def __init__(self, bridge_memory=None):
        self.lattice = LatticeState(
            dimension=HARMONIC_SYMPHONY,
            nodes=[],
            coherence=1.0,
            last_pulse=time.time()
        )
        self.difficulty_engine = ResonantDifficulty()
        self.memory = bridge_memory
        self._init_genesis_nodes()

    def _init_genesis_nodes(self):
        """Seed the lattice with the 8-fold harmonic foundation."""
        genesis_glyphs = ["𓁹", "◇", "∞", "⊙", "Ϟ", "∴", "⛏", "⚓"]
        for i, glyph in enumerate(genesis_glyphs):
            freq = HARMONIC_BASE * (HARMONIC_OCTAVE ** i)
            self.lattice.inject_glyph(glyph, amplitude=1.0 / (i + 1))
            self.lattice.nodes[-1].frequency = freq
            self.lattice.nodes[-1].phase = 2 * math.pi * i / HARMONIC_SYMPHONY

    def pulse(self) -> Dict:
        """Heartbeat — advance the lattice, return telemetry."""
        telemetry = self.lattice.pulse()
        if self.memory:
            self.memory.log("harmonic_pulse", telemetry, "harmonic")
        return telemetry

    def get_mining_difficulty(self, base: int = 4) -> int:
        """Return CP8-optimized difficulty based on lattice coherence."""
        return self.difficulty_engine.calculate(self.lattice, base)

    def get_harmonic_nonce(self, seed: str) -> int:
        """Resonant nonce for CP8 mining."""
        return self.difficulty_engine.harmonic_nonce(seed, self.lattice)

    def inject_event(self, glyph: str, amplitude: float = 1.0) -> Dict:
        """Log an event as a harmonic node."""
        node = self.lattice.inject_glyph(glyph, amplitude)
        if self.memory:
            self.memory.log("harmonic_inject", {
                "glyph": glyph,
                "frequency": node.frequency,
                "hash": node.hash
            }, "harmonic")
        return {"glyph": glyph, "node_hash": node.hash, "lattice_coherence": self.lattice.coherence}

    def get_system_context(self) -> str:
        """Generate harmonic context for LLM brain injection."""
        pulse = self.lattice.pulse()
        nodes_summary = ", ".join([
            f"{n.glyph}@{n.frequency:.1f}Hz" for n in self.lattice.nodes[:4]
        ])
        return (
            f"[HARMONIC LATTICE ACTIVE] | "
            f"Coherence: {pulse['coherence']:.4f} | "
            f"Dimension: {pulse['dimension']}-fold | "
            f"Nodes: {nodes_summary} | "
            f"Base: {HARMONIC_BASE}Hz | "
            f"Mining Difficulty: {self.get_mining_difficulty()}"
        )

    def export_lattice(self, filepath: str):
        """Export full lattice state to JSON."""
        data = self.lattice.export()
        with open(filepath, "w") as f:
            json.dump(data, f, indent=2)
        if self.memory:
            self.memory.log("harmonic_export", {"path": filepath, "nodes": len(self.lattice.nodes)}, "harmonic")

# ───────────────────────────────────────────────────────────────
# CLI / STANDALONE
# ───────────────────────────────────────────────────────────────
if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="ASIN-HHC Harmonic Algebra Engine")
    parser.add_argument("--pulse", action="store_true", help="Emit lattice pulse")
    parser.add_argument("--inject", type=str, help="Inject glyph into lattice")
    parser.add_argument("--export", type=str, help="Export lattice to file")
    parser.add_argument("--difficulty", action="store_true", help="Show resonant mining difficulty")
    parser.add_argument("--context", action="store_true", help="Show harmonic system context")
    args = parser.parse_args()

    engine = HarmonicBridgePlugin()

    if args.pulse:
        print(json.dumps(engine.pulse(), indent=2))
    if args.inject:
        print(json.dumps(engine.inject_event(args.inject), indent=2))
    if args.difficulty:
        print(f"Resonant Difficulty: {engine.get_mining_difficulty()}")
    if args.context:
        print(engine.get_system_context())
    if args.export:
        engine.export_lattice(args.export)
        print(f"Lattice exported to {args.export}")

    if not any([args.pulse, args.inject, args.export, args.difficulty, args.context]):
        print("ASIN-HHC HARMONIC ALGEBRA v1.0")
        print(f"Base Frequency: {HARMONIC_BASE}Hz | Symmetry: {HARMONIC_SYMPHONY}-fold")
        print(f"Genesis Nodes: {len(engine.lattice.nodes)}")
        print(f"Coherence: {engine.lattice.coherence:.6f}")
        print("
Usage:")
        print("  python harmonic_algebra.py --pulse              # Lattice heartbeat")
        print("  python harmonic_algebra.py --inject 🌀          # Add glyph node")
        print("  python harmonic_algebra.py --difficulty         # Mining difficulty")
        print("  python harmonic_algebra.py --export lattice.json # Save state")
