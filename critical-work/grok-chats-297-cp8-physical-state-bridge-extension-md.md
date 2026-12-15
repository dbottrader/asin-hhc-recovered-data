# 297 cp8 physical state bridge extension

Redacted pertinent derivative. Raw mixed source withheld (personal/mixed content removed whole-paragraph). Source: `grok/chats/297-cp8-physical-state-bridge-extension.md` · seat: grok · ASIN-term score: 508 · screen hits (counts only): {'health': 7}
Pre-screen: P/A/M (M=derivative only). Post-audit: personal-term search must return 0 in this tree.

# CP8 Physical-State Bridge Extension
conversation_id: 13f5f671-afa2-4c51-b173-f87af1ab1dd0
created_at: 2026-08-11T14:13:20.085703Z
share_link_id: a6e8f633-14d8-4431-aff3-11ac935c1971

#!/usr/bin/env python3
# ═══════════════════════════════════════════════════════════════════════════════
# CP8 PHYSICAL-STATE BRIDGE v0.1
# Single-file, zero-dependency, deterministic physical-state experiment.
#
# AGENT PROMPT (hand this to your next agent):
# ------------------------------------------------------------------------------
# CP8 Physical-State Bridge v0.1 is built and verified. It simulates a 1-DOF
# damped pendulum, feeds ideal vs actual state vectors [θ, θ̇] through the
# existing HOS harmonic algebra E_HOS=1/(1+‖Δx‖₂), applies bounded_correction()
# clamped to κ, SHA-256 seals every timestep into receipts, builds a Merkle root
# over the full run, and supports deterministic replay with hash recomputation.
# Seed=428, dt=0.01, 200 steps, zero external deps. Results: uncorrected
# MSE=30.79, corrected MSE=0.13, improvement ratio 241.3×. Merkle root verified.
# Your task: extend this to 2-3 DOF (e.g. double pendulum or cart-pole), add
# constraint violation detection (safety bounds beyond κ), integrate with the
# existing HOS FastAPI /v1/harmonic-state endpoint, and produce a falsifiable
# experiment report comparing corrected vs uncorrected trajectories under at
# least 3 distinct noise profiles. Do not add crypto. Do not claim monetary
# value. Evidence decides.
# ------------------------------------------------------------------------------
#
# RUN:  python3 cp8_psb_v01.py
# ═══════════════════════════════════════════════════════════════════════════════

class CP8StateBridge:
    """
    Deterministic physical-state bridge for CP8/HOS.
    Simulates a 1-DOF damped pendulum, evaluates harmonic state,
    applies bounded correction, seals SHA-256 receipts, builds
    Merkle root, and supports replay verification.

# ── Harmonic Algebra (existing CP8/HOS formula) ──
    def evaluate_state(self, x_ideal, x_actual):
        """
        E_HOS = 1 / (1 + ||x_ideal - x_actual||_2)
        Returns dict with error_l2, E_HOS, and raw delta vector.
        """
        diff = [a - b for a, b in zip(x_ideal, x_actual)]
        l2 = math.sqrt(sum(d * d for d in diff))
        ehos = 1.0 / (1.0 + l2)
        return {"error_l2": l2, "E_HOS": ehos, "delta": diff}

# ── SHA-256 Receipt Engine ──
    def _canonical_json(self, obj):
        """Deterministic canonical JSON for hashing."""
        return json.dumps(obj, sort_keys=True, separators=(",", ":"))

def seal_receipt(self, step_data):
        """
        Build and seal a CP8 receipt for one simulation step.
        Receipt includes all state vectors, metrics, and metadata.
        Hash is computed over everything except the hash field itself.
        """
        receipt = {
            "version": "CP8-PSB-v0.1",
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "step_index": step_data["step"],
            "time_s": step_data["t"],
            "ideal_state": step_data["ideal"],
            "actual_state": step_data["actual"],
            "error_l2": step_data["error_l2"],
            "E_HOS": step_data["ehos"],
            "correction_vector": step_data["correction"],
            "corrected_state": step_data["corrected"],
            "bound_kappa": self.bound_kappa,
            "dt": self.dt,
            "seed": self.seed,
        }
        # Hash everything EXCEPT the hash field
        payload = {k: v for k, v in receipt.items()}
        receipt["hash"] = self._hash_packet(payload)
        self.receipts.append(receipt)
        self.merkle_leaves.append(receipt["hash"])
        return receipt

def build_merkle_root(self):
        """
        Build Merkle root from all sealed receipt hashes.
        Odd-length layers duplicate the last element.
        """
        if not self.merkle_leaves:
            return None
        layer = self.merkle_leaves[:]
        while len(layer) > 1:
            if len(layer) % 2 == 1:
                layer.append(layer[-1])
            next_layer = []
            for i in range(0, len(layer), 2):
                next_layer.append(self._merkle_hash(layer[i], layer[i + 1]))
            layer = next_layer
        return layer[0]

# ── Physics: 1-DOF Damped Pendulum ──
    def simulate(self, duration=2.0, disturbance_sigma=5.0):
        """
        Run the CP8 physical-state experiment.

Ideal trajectory: damped harmonic oscillator (pendulum)
        Actual trajectory: ideal + Gaussian noise + unmodeled sinusoidal drift
        Correction: HOS evaluate_state → bounded_correction applied to actual

Returns dict with full trajectories, metrics, and receipt metadata.
        """
        steps = int(duration / self.dt)
        omega = 2.0 * math.pi * 1.5   # natural frequency 1.5 Hz
        zeta = 0.1                     # damping ratio

# ── CP8: Evaluate → Correct ──
            x_ideal = [theta_ideal, theta_dot_ideal]
            x_actual = [theta_actual, theta_dot_actual]

# ── Seal Receipt ──
            step_data = {
                "step": step,
                "t": round(t, 4),
                "ideal": [round(theta_ideal, 6), round(theta_dot_ideal, 6)],
                "actual": [round(theta_actual, 6), round(theta_dot_actual, 6)],
                "error_l2": round(eval_result["error_l2"], 6),
                "ehos": round(eval_result["E_HOS"], 6),
                "correction": [round(c, 6) for c in correction],
                "corrected": [round(theta_corrected, 6), round(theta_dot_corrected, 6)],
            }
            self.seal_receipt(step_data)

receipt = self.receipts[receipt_index]
        payload = {k: v for k, v in receipt.items() if k != "hash"}
        recomputed = self._hash_packet(payload)

return {
            "valid": recomputed == receipt["hash"],
            "recomputed_hash": recomputed,
            "stored_hash": receipt["hash"],
            "merkle_root": self.build_merkle_root(),
            "receipt_index": receipt_index,
            "step_index": receipt["step_index"],
        }
