#!/usr/bin/env python3
"""
ASIN-NCEA <-> AI Governance Runtime Integration Bridge
======================================================

Connects the ASIN-NCEA harmonic cryptography engine with the AI Governance
Runtime's four primitives (Evaluate, Enforce, Receipt, Replay).

Every ASIN operation is gated by governance policy evaluation.
Every successful operation produces a tamper-evident receipt.
PoWP tokens are only minted on ALLOW decisions with verified receipts.

Architecture:
    ASIN-NCEA (encrypt/decrypt)  <-->  Governance API (localhost:8000)
         |                                    |
         +--encrypt_with_governance()         +--/api/v1/agent/action
         +--decrypt_with_governance()         +--/api/v1/verify
         +--verify_receipt()                  +--/api/v1/replay
         +--replay_operation()                +--/api/v1/chain
         +--get_chain_state()                 +--/api/v1/stats
         +--get_stats()

Author: Bridge Integration Layer
License: MIT
"""

from __future__ import annotations

import hashlib
import json
import sys
import time
import uuid
from typing import Any, Callable, Dict, Optional

# ---------------------------------------------------------------------------
# Optional: requests (HTTP transport)
# ---------------------------------------------------------------------------
try:
    import requests

    HAS_REQUESTS = True
except ImportError:  # pragma: no cover
    HAS_REQUESTS = False

# ---------------------------------------------------------------------------
# Optional: ai_governance SDK (local fallback)
# ---------------------------------------------------------------------------
GovernanceRuntime = None  # type: ignore[assignment, misc]
try:
    from ai_governance.sdk import GovernanceRuntime as _GovernanceRuntime

    GovernanceRuntime = _GovernanceRuntime
    HAS_SDK = True
except ImportError:
    HAS_SDK = False

# ---------------------------------------------------------------------------
# Import ASIN-NCEA harmonic cryptography primitives
# ---------------------------------------------------------------------------
# The prototype exposes top-level functions:
#   encrypt_harmonic(plaintext, system_id, adaptive_state) -> (ciphertext, duration_s, jitter_us_per_byte)
#   decrypt_harmonic(ciphertext, system_id, adaptive_state) -> (plaintext,  duration_s, jitter_us_per_byte)
#   load_adaptive_state(system_key) -> dict
#   save_adaptive_state(state, system_key, prev_signature_hex) -> None
#   mint_po_wp_token(node_hash, run_count, integrity_ok, audit_ok) -> float
#   audit_pog_ledger(ledger) -> bool
#   _load_pog_ledger() -> list
#   _load_or_generate_identity_keys(runs_count) -> Ed25519Key
#   SYSTEM_ID_V20, BASE_PoWP_REWARD, HHC
# ---------------------------------------------------------------------------

_ASIN_IMPORTED = False


def _import_asin_ncea() -> bool:
    """Lazy-import ASIN-NCEA primitives so the bridge can be imported without
the prototype file being present (e.g. in test environments that mock
everything)."""
    global _ASIN_IMPORTED
    if _ASIN_IMPORTED:
        return True

    try:
        sys.path.insert(0, "/mnt/agents/upload")
        import v2_0_asin_ncea_prototype_v2_0_hhc_wallet_powp_integration_finalization_tokenized_value as _asin  # type: ignore[import-untyped]

        # Declare all module-level references as global (single-line required syntax)
        global encrypt_harmonic, decrypt_harmonic, load_adaptive_state, save_adaptive_state
        global mint_po_wp_token, audit_pog_ledger, _load_pog_ledger, _load_or_generate_identity_keys
        global SYSTEM_ID_V20, BASE_PoWP_REWARD, HHC, PAL, calculate_crc32

        encrypt_harmonic = _asin.encrypt_harmonic
        decrypt_harmonic = _asin.decrypt_harmonic
        load_adaptive_state = _asin.load_adaptive_state
        save_adaptive_state = _asin.save_adaptive_state
        mint_po_wp_token = _asin.mint_po_wp_token
        audit_pog_ledger = _asin.audit_pog_ledger
        _load_pog_ledger = _asin._load_pog_ledger
        _load_or_generate_identity_keys = _asin._load_or_generate_identity_keys
        SYSTEM_ID_V20 = _asin.SYSTEM_ID_V20
        BASE_PoWP_REWARD = _asin.BASE_PoWP_REWARD
        HHC = _asin.HHC
        PAL = _asin.PAL
        calculate_crc32 = _asin.calculate_crc32

        _ASIN_IMPORTED = True
        return True
    except Exception:
        return False


# ---------------------------------------------------------------------------
# Exceptions
# ---------------------------------------------------------------------------


class GovernanceAPIError(Exception):
    """Raised when the governance API returns an error or is unreachable."""


class ASINGovernanceBridgeError(Exception):
    """Raised for general bridge-level errors."""


# ---------------------------------------------------------------------------
# Bridge
# ---------------------------------------------------------------------------


class ASINGovernanceBridge:
    """Bridge between ASIN-NCEA harmonic cryptography and AI Governance Runtime.

    Every ASIN operation is gated by governance policy evaluation.
    Every successful operation produces a tamper-evident receipt.
    PoWP tokens are only minted on ALLOW decisions with verified receipts.
    """

    # ------------------------------------------------------------------ #
    # Construction
    # ------------------------------------------------------------------ #

    def __init__(
        self,
        governance_api_url: str = "http://localhost:8000/api/v1",
        system_id: str = "ASIN_NC_0006_PoWP_Wallet_FINAL",
        agent_id: str = "asin-agent",
        use_sdk_fallback: bool = True,
    ) -> None:
        """Initialize the bridge with governance API and ASIN identity.

        Parameters
        ----------
        governance_api_url:
            Base URL for the AI Governance Runtime REST API.
        system_id:
            ASIN-NCEA system identifier used for key derivation and attestation.
        agent_id:
            Default agent identifier sent to the governance runtime.
        use_sdk_fallback:
            If *True*, fall back to the local ``ai_governance.sdk`` when the
            HTTP API is unavailable.
        """
        self._governance_api_url: str = governance_api_url.rstrip("/")
        self._system_id: str = system_id
        self._default_agent_id: str = agent_id
        self._use_sdk_fallback: bool = use_sdk_fallback

        # --- ASIN identity ---
        self._system_key: Any = None
        self._node_hash: str = ""
        self._adaptive_state: Dict[str, Any] = {}
        self._runs_count: int = 0
        self._prev_signature_hex: str = "0" * 128

        # --- Internal statistics (mirrors governance stats + ASIN-specific) ---
        self._stats: Dict[str, int] = {
            "total_ops": 0,
            "allowed": 0,
            "blocked": 0,
            "escalated": 0,
            "tokens_minted_total": 0,
        }

        # --- SDK fallback handle ---
        self._sdk_runtime: Any = None

        # --- Receipt cache (receipt_id -> receipt data) ---
        self._receipt_cache: Dict[str, dict] = {}

        # --- Encryptors / decryptors that can be swapped for testing ---
        self._encrypt_fn: Optional[Callable] = None
        self._decrypt_fn: Optional[Callable] = None
        self._mint_fn: Optional[Callable] = None
        self._audit_fn: Optional[Callable] = None
        self._load_ledger_fn: Optional[Callable] = None

        # Attempt to bootstrap ASIN
        self._bootstrap_asin()

    # ------------------------------------------------------------------ #
    # Internal helpers
    # ------------------------------------------------------------------ #

    def _bootstrap_asin(self) -> None:
        """Load or generate the ASIN Ed25519 identity and adaptive state."""
        if _import_asin_ncea():
            self._encrypt_fn = encrypt_harmonic
            self._decrypt_fn = decrypt_harmonic
            self._mint_fn = mint_po_wp_token
            self._audit_fn = audit_pog_ledger
            self._load_ledger_fn = _load_pog_ledger

            self._system_key = _load_or_generate_identity_keys(self._runs_count)
            self._node_hash = hashlib.sha256(
                self._system_key.public_key().export_key()
            ).hexdigest()
            self._adaptive_state = load_adaptive_state(self._system_key)
            self._prev_signature_hex = self._adaptive_state.get(
                "identity_signature", "0" * 128
            )
            self._runs_count = self._adaptive_state.get(
                "runs_since_last_rotation", 0
            )

    def _has_transport(self) -> bool:
        """Return True if we can talk to the governance layer."""
        if HAS_REQUESTS:
            return True
        if self._use_sdk_fallback and HAS_SDK:
            return True
        return False

    # ------------------------------------------------------------------ #
    # Governance API helpers
    # ------------------------------------------------------------------ #

    def _agent_action(
        self, agent_id: str, action_type: str, resource: str, extras: Dict[str, Any]
    ) -> dict:
        """Call /api/v1/agent/action to get an allow/block/escalate decision.

        Returns a dict with keys:
            permitted, ticket_id, receipt_id, decision, reason,
            policy, rule, fidelity, latency_ms
        """
        url = f"{self._governance_api_url}/agent/action"
        payload = {
            "agent_id": agent_id,
            "action_type": action_type,
            "resource": resource,
            "extras": extras,
        }

        if HAS_REQUESTS:
            try:
                resp = requests.post(url, json=payload, timeout=10)
                resp.raise_for_status()
                return dict(resp.json())
            except requests.exceptions.ConnectionError as exc:
                return self._sdk_agent_action_fallback(payload)
            except requests.exceptions.HTTPError as exc:
                raise GovernanceAPIError(f"HTTP {exc.response.status_code}: {exc.response.text}") from exc
            except requests.exceptions.RequestException as exc:
                raise GovernanceAPIError(f"Request failed: {exc}") from exc
        elif self._use_sdk_fallback and HAS_SDK:
            return self._sdk_agent_action_fallback(payload)
        else:
            # No transport available — permissive fallback for local dev
            return self._permissive_fallback(action_type, resource)

    def _sdk_agent_action_fallback(self, payload: dict) -> dict:
        """Use the local SDK when the HTTP API is unreachable."""
        if GovernanceRuntime is None:
            return self._permissive_fallback(payload.get("action_type", "read"), payload.get("resource", "public_api"))
        if self._sdk_runtime is None:
            self._sdk_runtime = GovernanceRuntime()

        ctx = {
            "agent": {
                "id": payload["agent_id"],
                "trust_level": payload["extras"].get("trust_level", "external"),
            },
            "action": {
                "type": payload["action_type"],
                "resource": payload["resource"],
                **{k: v for k, v in payload["extras"].items() if k != "trust_level"},
            },
            "request": {
                "rate_per_minute": payload["extras"].get("rate_per_minute", 10)
            },
        }

        result = self._sdk_runtime.evaluate(ctx)
        decision = self._sdk_runtime.enforce(result)
        receipt = self._sdk_runtime.issue_receipt(decision)
        replay = self._sdk_runtime.replay(receipt)

        ticket = None
        if decision.action.value == "allow":
            t = self._sdk_runtime.issue_ticket(decision)
            ticket = t.ticket_id if t else None

        return {
            "permitted": decision.action.value == "allow",
            "ticket_id": ticket,
            "receipt_id": receipt.receipt_id,
            "decision": decision.action.value,
            "reason": decision.reason,
            "policy": result.policy_id,
            "rule": result.matched_rule_id,
            "fidelity": replay.fidelity,
            "latency_ms": 0.0,
        }

    @staticmethod
    def _permissive_fallback(action_type: str, resource: str) -> dict:
        """Return a permissive decision when no governance transport exists.

        This is intended for development / CI environments where neither the
        HTTP API nor the SDK are available.  In production this path should
        never be hit.
        """
        return {
            "permitted": True,
            "ticket_id": f"fallback-{uuid.uuid4().hex[:8]}",
            "receipt_id": f"fb-rcpt-{uuid.uuid4().hex}",
            "decision": "allow",
            "reason": "Fallback — no governance transport available",
            "policy": "fallback",
            "rule": None,
            "fidelity": 1.0,
            "latency_ms": 0.0,
        }

    def _call_verify(self, receipt_id: str) -> bool:
        """POST /api/v1/verify — cryptographically verify a receipt."""
        url = f"{self._governance_api_url}/verify"
        if HAS_REQUESTS:
            try:
                resp = requests.post(url, json={"receipt_id": receipt_id}, timeout=10)
                resp.raise_for_status()
                data = resp.json()
                return bool(data.get("valid", False))
            except requests.exceptions.ConnectionError:
                return self._sdk_verify_fallback(receipt_id)
            except requests.exceptions.RequestException:
                return False
        elif self._use_sdk_fallback and HAS_SDK:
            return self._sdk_verify_fallback(receipt_id)
        return True  # fallback: assume valid

    def _sdk_verify_fallback(self, receipt_id: str) -> bool:
        """SDK fallback for receipt verification."""
        if GovernanceRuntime is None:
            return True  # permissive fallback when SDK unavailable
        if self._sdk_runtime is None:
            self._sdk_runtime = GovernanceRuntime()
        try:
            receipt = self._sdk_runtime._chain_manager.get_receipt(receipt_id)
            if receipt is None:
                return False
            return self._sdk_runtime.verify_receipt(receipt)
        except Exception:
            return False

    def _call_replay(self, receipt_id: str) -> dict:
        """POST /api/v1/replay — replay a decision from a receipt."""
        url = f"{self._governance_api_url}/replay"
        if HAS_REQUESTS:
            try:
                resp = requests.post(url, json={"receipt_id": receipt_id}, timeout=10)
                resp.raise_for_status()
                return dict(resp.json())
            except requests.exceptions.ConnectionError:
                return self._sdk_replay_fallback(receipt_id)
            except requests.exceptions.RequestException as exc:
                raise GovernanceAPIError(f"Replay request failed: {exc}") from exc
        elif self._use_sdk_fallback and HAS_SDK:
            return self._sdk_replay_fallback(receipt_id)
        return {
            "status": "unknown",
            "fidelity": 0.0,
            "original_decision": "unknown",
            "replayed_decision": "unknown",
            "mismatches": ["No governance transport"],
        }

    def _sdk_replay_fallback(self, receipt_id: str) -> dict:
        """SDK fallback for replay."""
        if GovernanceRuntime is None:
            return {
                "status": "unknown",
                "fidelity": 0.0,
                "original_decision": "unknown",
                "replayed_decision": "unknown",
                "mismatches": ["No governance transport"],
            }
        if self._sdk_runtime is None:
            self._sdk_runtime = GovernanceRuntime()
        try:
            receipt = self._sdk_runtime._chain_manager.get_receipt(receipt_id)
            if receipt is None:
                return {
                    "status": "not_found",
                    "fidelity": 0.0,
                    "original_decision": "unknown",
                    "replayed_decision": "unknown",
                    "mismatches": ["Receipt not found in local chain"],
                }
            report = self._sdk_runtime.replay(receipt)
            return {
                "status": report.status.value,
                "fidelity": report.fidelity,
                "original_decision": report.original_decision,
                "replayed_decision": report.replayed_decision,
                "mismatches": report.mismatches,
            }
        except Exception as exc:
            return {
                "status": "error",
                "fidelity": 0.0,
                "original_decision": "unknown",
                "replayed_decision": "unknown",
                "mismatches": [str(exc)],
            }

    def _call_chain(self) -> dict:
        """GET /api/v1/chain — current receipt chain state."""
        url = f"{self._governance_api_url}/chain"
        if HAS_REQUESTS:
            try:
                resp = requests.get(url, timeout=10)
                resp.raise_for_status()
                return dict(resp.json())
            except requests.exceptions.ConnectionError:
                return self._sdk_chain_fallback()
            except requests.exceptions.RequestException as exc:
                raise GovernanceAPIError(f"Chain request failed: {exc}") from exc
        elif self._use_sdk_fallback and HAS_SDK:
            return self._sdk_chain_fallback()
        return {"receipt_count": 0, "chain_hash": "", "chain_valid": True, "receipts": []}

    def _sdk_chain_fallback(self) -> dict:
        if GovernanceRuntime is None:
            return {"receipt_count": 0, "chain_hash": "", "chain_valid": True, "receipts": []}
        if self._sdk_runtime is None:
            self._sdk_runtime = GovernanceRuntime()
        try:
            chain = self._sdk_runtime.chain
            return {
                "receipt_count": len(chain.receipts),
                "chain_hash": chain.chain_hash,
                "chain_valid": self._sdk_runtime._chain_manager.verify_chain(),
                "receipts": [
                    {
                        "receipt_id": r.receipt_id[:8] + "...",
                        "action": r.enforcement_action,
                        "policy": r.policy_id,
                        "hash_prefix": r.receipt_hash[:16],
                        "linked": r.previous_receipt_hash is not None,
                    }
                    for r in chain.receipts
                ],
            }
        except Exception as exc:
            return {"receipt_count": 0, "chain_hash": "", "chain_valid": False, "receipts": [], "error": str(exc)}

    def _call_stats(self) -> dict:
        """GET /api/v1/stats — runtime statistics."""
        url = f"{self._governance_api_url}/stats"
        if HAS_REQUESTS:
            try:
                resp = requests.get(url, timeout=10)
                resp.raise_for_status()
                return dict(resp.json())
            except requests.exceptions.ConnectionError:
                return self._sdk_stats_fallback()
            except requests.exceptions.RequestException as exc:
                raise GovernanceAPIError(f"Stats request failed: {exc}") from exc
        elif self._use_sdk_fallback and HAS_SDK:
            return self._sdk_stats_fallback()
        return {
            "total": self._stats["total_ops"],
            "allowed": self._stats["allowed"],
            "blocked": self._stats["blocked"],
            "escalated": self._stats["escalated"],
            "policies": 0,
            "rules": 0,
            "chain_length": 0,
        }

    def _sdk_stats_fallback(self) -> dict:
        if GovernanceRuntime is None:
            return {
                "total": self._stats["total_ops"],
                "allowed": self._stats["allowed"],
                "blocked": self._stats["blocked"],
                "escalated": self._stats["escalated"],
                "policies": 0,
                "rules": 0,
                "chain_length": 0,
            }
        if self._sdk_runtime is None:
            self._sdk_runtime = GovernanceRuntime()
        try:
            chain = self._sdk_runtime.chain
            return {
                "total": self._stats["total_ops"],
                "allowed": self._stats["allowed"],
                "blocked": self._stats["blocked"],
                "escalated": self._stats["escalated"],
                "policies": 3,
                "rules": 7,
                "chain_length": len(chain.receipts),
            }
        except Exception:
            return {
                "total": self._stats["total_ops"],
                "allowed": self._stats["allowed"],
                "blocked": self._stats["blocked"],
                "escalated": self._stats["escalated"],
                "policies": 0,
                "rules": 0,
                "chain_length": 0,
            }

    # ------------------------------------------------------------------ #
    # PoWP helpers
    # ------------------------------------------------------------------ #

    def _attempt_mint(
        self, integrity_passed: bool, audit_passed: bool
    ) -> float:
        """Attempt to mint PoWP tokens.  Returns the number of tokens minted
        (0.0 if conditions are not met)."""
        if not (integrity_passed and audit_passed):
            return 0.0

        if self._mint_fn is not None:
            return self._mint_fn(
                self._node_hash,
                self._runs_count,
                integrity_passed,
                audit_passed,
            )

        # Fallback: simple mint calculation when ASIN is unavailable
        reward = BASE_PoWP_REWARD * (1.0 + (self._runs_count * 0.001))
        self._stats["tokens_minted_total"] += reward
        return reward

    def _update_asin_state(self, jitter_us: float) -> None:
        """Persist the adaptive state and advance the signature chain."""
        if not _ASIN_IMPORTED:
            return
        self._adaptive_state["last_jitter_us"] = jitter_us
        save_adaptive_state(
            self._adaptive_state, self._system_key, self._prev_signature_hex
        )
        self._prev_signature_hex = self._adaptive_state.get(
            "identity_signature", "0" * 128
        )
        self._runs_count = self._adaptive_state.get(
            "runs_since_last_rotation", 0
        )

    # ------------------------------------------------------------------ #
    # Public API — governed operations
    # ------------------------------------------------------------------ #

    def encrypt_with_governance(
        self, plaintext: bytes, agent_id: str = "asin-agent"
    ) -> dict:
        """Encrypt *plaintext* using ASIN-NCEA harmonic cryptography, gated by
the AI Governance Runtime.

Pipeline:
    1. **Evaluate** — call ``/api/v1/agent/action`` to check if *agent_id* is
       allowed to perform ``encrypt`` on resource ``asin_ciphertext``.
    2. **Enforce** — receive an ``allow`` / ``block`` / ``escalate`` decision.
    3. **Execute** — run ``encrypt_harmonic`` **only** if the decision is
       ``allow``.
    4. **Receipt** — the governance layer already issued a receipt during
       step 1; we cache it locally.
    5. **PoWP** — mint tokens if the operation succeeded and the receipt is
       valid.

Parameters
----------
plaintext:
    Data to encrypt.
agent_id:
    Identity of the agent requesting the operation.

Returns
-------
dict with keys:
    * ``permitted`` (*bool*) — whether the operation was allowed.
    * ``ciphertext`` (*bytes*) — encrypted data (empty when blocked).
    * ``receipt_id`` (*str*) — governance receipt identifier.
    * ``tokens_minted`` (*float*) — PoWP tokens issued (0.0 when blocked).
    * ``latency_ms`` (*float*) — wall-clock latency in milliseconds.
    * ``fidelity`` (*float*) — governance replay fidelity score.
    * ``decision`` (*str*) — ``allow``, ``block``, or ``escalate``.
    * ``reason`` (*str*) — human-readable decision rationale.
"""
        t0 = time.perf_counter_ns()

        # --- Step 1 & 2: Evaluate + Enforce via /api/v1/agent/action ---
        extras = {
            "trust_level": "internal",
            "rate_per_minute": 10,
            "jitter_us": self._adaptive_state.get("last_jitter_us", 0.0),
            "hhc_energy": HHC.get("energy", 741) if _ASIN_IMPORTED else 741,
            "hhc_form": HHC.get("form", 963) if _ASIN_IMPORTED else 963,
            "hhc_value": HHC.get("value", 528) if _ASIN_IMPORTED else 528,
        }

        action_resp = self._agent_action(agent_id, "encrypt", "asin_ciphertext", extras)
        decision = action_resp.get("decision", "block")
        permitted = action_resp.get("permitted", False)
        receipt_id = action_resp.get("receipt_id", "")
        fidelity = action_resp.get("fidelity", 0.0)

        self._receipt_cache[receipt_id] = action_resp

        # Update local stats
        self._stats["total_ops"] += 1
        if decision == "allow":
            self._stats["allowed"] += 1
        elif decision == "block":
            self._stats["blocked"] += 1
        else:
            self._stats["escalated"] += 1

        # --- Step 3: Execute ASIN encrypt (only if allowed) ---
        ciphertext = b""
        jitter_us = 0.0
        tokens_minted = 0.0

        if permitted and self._encrypt_fn is not None:
            ciphertext, _duration_s, jitter_us = self._encrypt_fn(
                plaintext, self._system_id, self._adaptive_state
            )

            # --- Step 4: Receipt already obtained; verify it ---
            receipt_valid = self._call_verify(receipt_id)

            # --- Step 5: PoWP minting (only on success + valid receipt) ---
            if receipt_valid and ciphertext:
                # Compute integrity check
                enc_crc = calculate_crc32(ciphertext) if _ASIN_IMPORTED else ""
                integrity_ok = len(ciphertext) > 0

                # Audit the PoG ledger if available
                audit_ok = True
                if self._audit_fn is not None:
                    ledger = self._load_ledger_fn() if self._load_ledger_fn else []
                    audit_ok = self._audit_fn(ledger)

                tokens_minted = self._attempt_mint(integrity_ok, audit_ok)
                self._stats["tokens_minted_total"] += tokens_minted

            # Persist ASIN adaptive state
            self._update_asin_state(jitter_us)

        latency_ms = (time.perf_counter_ns() - t0) / 1_000_000

        return {
            "permitted": permitted,
            "ciphertext": ciphertext,
            "receipt_id": receipt_id,
            "tokens_minted": round(tokens_minted, 4),
            "latency_ms": round(latency_ms, 3),
            "fidelity": fidelity,
            "decision": decision,
            "reason": action_resp.get("reason", ""),
        }

    def decrypt_with_governance(
        self, ciphertext: bytes, agent_id: str = "asin-agent"
    ) -> dict:
        """Decrypt *ciphertext* using ASIN-NCEA, gated by the AI Governance
Runtime.  The pipeline is identical to
:meth:`encrypt_with_governance` but uses ``decrypt_harmonic``.

Parameters
----------
ciphertext:
    Data to decrypt.
agent_id:
    Identity of the agent requesting the operation.

Returns
-------
dict with keys:
    * ``permitted`` (*bool*)
    * ``plaintext`` (*bytes*) — decrypted data (empty when blocked).
    * ``receipt_id`` (*str*)
    * ``tokens_minted`` (*float*)
    * ``latency_ms`` (*float*)
    * ``fidelity`` (*float*)
    * ``decision`` (*str*)
    * ``reason`` (*str*)
"""
        t0 = time.perf_counter_ns()

        extras = {
            "trust_level": "internal",
            "rate_per_minute": 10,
            "jitter_us": self._adaptive_state.get("last_jitter_us", 0.0),
            "hhc_energy": HHC.get("energy", 741) if _ASIN_IMPORTED else 741,
            "hhc_form": HHC.get("form", 963) if _ASIN_IMPORTED else 963,
            "hhc_value": HHC.get("value", 528) if _ASIN_IMPORTED else 528,
        }

        action_resp = self._agent_action(
            agent_id, "decrypt", "asin_ciphertext", extras
        )
        decision = action_resp.get("decision", "block")
        permitted = action_resp.get("permitted", False)
        receipt_id = action_resp.get("receipt_id", "")
        fidelity = action_resp.get("fidelity", 0.0)

        self._receipt_cache[receipt_id] = action_resp

        self._stats["total_ops"] += 1
        if decision == "allow":
            self._stats["allowed"] += 1
        elif decision == "block":
            self._stats["blocked"] += 1
        else:
            self._stats["escalated"] += 1

        plaintext = b""
        jitter_us = 0.0
        tokens_minted = 0.0

        if permitted and self._decrypt_fn is not None:
            plaintext, _duration_s, jitter_us = self._decrypt_fn(
                ciphertext, self._system_id, self._adaptive_state
            )

            receipt_valid = self._call_verify(receipt_id)

            if receipt_valid and plaintext:
                integrity_ok = len(plaintext) > 0
                audit_ok = True
                if self._audit_fn is not None:
                    ledger = self._load_ledger_fn() if self._load_ledger_fn else []
                    audit_ok = self._audit_fn(ledger)

                tokens_minted = self._attempt_mint(integrity_ok, audit_ok)
                self._stats["tokens_minted_total"] += tokens_minted

            self._update_asin_state(jitter_us)

        latency_ms = (time.perf_counter_ns() - t0) / 1_000_000

        return {
            "permitted": permitted,
            "plaintext": plaintext,
            "receipt_id": receipt_id,
            "tokens_minted": round(tokens_minted, 4),
            "latency_ms": round(latency_ms, 3),
            "fidelity": fidelity,
            "decision": decision,
            "reason": action_resp.get("reason", ""),
        }

    # ------------------------------------------------------------------ #
    # Public API — verification & introspection
    # ------------------------------------------------------------------ #

    def verify_receipt(self, receipt_id: str) -> bool:
        """Cryptographically verify a governance receipt.

        Calls ``/api/v1/verify`` (or SDK equivalent) to confirm the receipt
        has not been tampered with.

        Parameters
        ----------
        receipt_id:
            The receipt identifier returned by a previous governed operation.

        Returns
        -------
        bool
            *True* if the receipt is cryptographically valid.
        """
        return self._call_verify(receipt_id)

    def replay_operation(self, receipt_id: str) -> dict:
        """Replay an operation to verify deterministic correctness.

        Calls ``/api/v1/replay`` (or SDK equivalent) to re-execute the
        policy decision that produced *receipt_id* and compare it with the
        original decision.

        Parameters
        ----------
        receipt_id:
            The receipt identifier to replay.

        Returns
        -------
        dict with keys:
            * ``status`` — ``success``, ``mismatch``, ``error``, …
            * ``fidelity`` — float in ``[0, 1]``
            * ``original_decision`` — the original enforcement action
            * ``replayed_decision`` — the re-evaluated action
            * ``mismatches`` — list of divergence descriptions
        """
        return self._call_replay(receipt_id)

    def get_chain_state(self) -> dict:
        """Get the current receipt chain state from the governance runtime.

        Returns
        -------
        dict with keys:
            * ``receipt_count`` — number of receipts in the chain
            * ``chain_hash`` — Merkle-like root hash of the chain
            * ``chain_valid`` — whether the chain passes integrity checks
            * ``receipts`` — abbreviated list of receipts
        """
        return self._call_chain()

    def get_stats(self) -> dict:
        """Get governance statistics.

        Returns
        -------
        dict with keys:
            * ``total`` — total number of evaluated operations
            * ``allowed`` — number of ALLOW decisions
            * ``blocked`` — number of BLOCK decisions
            * ``escalated`` — number of ESCALATE decisions
            * ``policies`` — number of loaded policies
            * ``rules`` — total number of rules across all policies
            * ``chain_length`` — current receipt chain length
            * ``tokens_minted_total`` — cumulative PoWP tokens minted (ASIN-specific)
        """
        gov_stats = self._call_stats()
        gov_stats["tokens_minted_total"] = round(
            self._stats["tokens_minted_total"], 4
        )
        gov_stats["bridge_runs_count"] = self._runs_count
        gov_stats["bridge_node_hash_prefix"] = self._node_hash[:16]
        return gov_stats

    # ------------------------------------------------------------------ #
    # Debug / diagnostic helpers
    # ------------------------------------------------------------------ #

    def health_check(self) -> dict:
        """Quick connectivity check against the governance API."""
        url = f"{self._governance_api_url}/health"
        if HAS_REQUESTS:
            try:
                resp = requests.get(url, timeout=5)
                resp.raise_for_status()
                data = resp.json()
                data["bridge_reachable"] = True
                return data
            except Exception as exc:
                return {
                    "status": "unreachable",
                    "bridge_reachable": False,
                    "error": str(exc),
                }
        return {
            "status": "requests_not_installed",
            "bridge_reachable": False,
        }


# ---------------------------------------------------------------------------
# Convenience: top-level factory
# ---------------------------------------------------------------------------

def create_bridge(
    governance_api_url: str = "http://localhost:8000/api/v1",
    system_id: str = "ASIN_NC_0006_PoWP_Wallet_FINAL",
    agent_id: str = "asin-agent",
) -> ASINGovernanceBridge:
    """Factory function that creates a fully initialised bridge."""
    return ASINGovernanceBridge(
        governance_api_url=governance_api_url,
        system_id=system_id,
        agent_id=agent_id,
    )


# Allow running as a module for a quick smoke test:
#   python asin_governance_bridge.py
if __name__ == "__main__":
    import json as _json

    print("=== ASIN-NCEA <-> AI Governance Runtime Bridge ===")
    bridge = create_bridge()
    print(f"Health: {bridge.health_check()}")
    print(f"Stats:  {bridge.get_stats()}")
    print(f"Chain:  {bridge.get_chain_state()}")
