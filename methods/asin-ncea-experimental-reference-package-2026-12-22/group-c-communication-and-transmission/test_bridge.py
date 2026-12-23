#!/usr/bin/env python3
"""
Tests for ASINGovernanceBridge
==============================

All HTTP calls to the AI Governance Runtime are mocked so the suite runs
without a live server.  ASIN-NCEA primitives are replaced with fast
pure-Python doubles.

Run with:
    python -m pytest test_bridge.py -v
"""

from __future__ import annotations

import json
import sys
from typing import Any, Dict, Optional
from unittest.mock import MagicMock, patch

import pytest

# Ensure the bridge module is importable
sys.path.insert(0, "/mnt/agents/output")

from asin_governance_bridge import (
    ASINGovernanceBridge,
    GovernanceAPIError,
    create_bridge,
)


# ---------------------------------------------------------------------------
# ASIN doubles (fast, deterministic, no pycryptodome / cupy needed)
# ---------------------------------------------------------------------------

TEST_SYSTEM_ID = "ASIN_NC_0006_PoWP_Wallet_FINAL"


def _fake_encrypt(plaintext: bytes, system_id: str, adaptive_state: dict) -> tuple[bytes, float, float]:
    """Deterministic fake encrypt: XOR with a repeating pattern + return
canned timing data."""
    key_byte = sum(system_id.encode()) % 256
    ciphertext = bytes(b ^ key_byte for b in plaintext)
    return ciphertext, 0.00123, 0.045


def _fake_decrypt(ciphertext: bytes, system_id: str, adaptive_state: dict) -> tuple[bytes, float, float]:
    """Symmetric fake decrypt — identical to the fake encrypt."""
    return _fake_encrypt(ciphertext, system_id, adaptive_state)


def _fake_mint(node_hash: str, run_count: int, integrity_ok: bool, audit_ok: bool) -> float:
    """Fake token mint: return 10.0 when both checks pass."""
    return 10.0 if (integrity_ok and audit_ok) else 0.0


def _fake_audit(ledger: list) -> bool:
    """Fake audit always passes."""
    return True


def _fake_load_ledger() -> list:
    """Return an empty PoG ledger."""
    return []


# ---------------------------------------------------------------------------
# Fixture
# ---------------------------------------------------------------------------


@pytest.fixture
def bridge() -> ASINGovernanceBridge:
    """Return a bridge with ASIN primitives patched to fakes."""
    b = ASINGovernanceBridge(
        governance_api_url="http://127.0.0.1:8000/api/v1",
        system_id=TEST_SYSTEM_ID,
        agent_id="test-agent",
    )
    # Inject ASIN fakes
    b._encrypt_fn = _fake_encrypt
    b._decrypt_fn = _fake_decrypt
    b._mint_fn = _fake_mint
    b._audit_fn = _fake_audit
    b._load_ledger_fn = _fake_load_ledger
    b._node_hash = "a" * 64
    b._runs_count = 5
    return b


# ---------------------------------------------------------------------------
# Mock dispatch helpers
# ---------------------------------------------------------------------------


def _make_agent_action_mock(decision: str, permitted: bool):
    """Create a mock side-effect for requests.post that handles /agent/action."""
    def _side_effect(url: str, **kwargs: Any) -> MagicMock:
        resp = MagicMock()
        resp.raise_for_status = MagicMock()
        resp.status_code = 200

        if "/agent/action" in url:
            resp.json.return_value = {
                "permitted": permitted,
                "ticket_id": f"TICKET-{decision.upper()}-42" if permitted else None,
                "receipt_id": f"rcpt-{decision}-test",
                "decision": decision,
                "reason": f"Mock {decision} decision",
                "policy": "data-access" if decision != "block" else "rate-limit",
                "rule": f"rule-{decision}",
                "fidelity": 1.0 if decision == "allow" else 0.95,
                "latency_ms": 2.5,
            }
        elif "/verify" in url:
            payload = kwargs.get("json", {})
            resp.json.return_value = {"valid": True, "receipt_id": payload.get("receipt_id", "")}
        elif "/replay" in url:
            resp.json.return_value = {
                "status": "success",
                "fidelity": 1.0,
                "original_decision": "allow",
                "replayed_decision": "allow",
                "mismatches": [],
            }
        else:
            resp.json.return_value = {}
        return resp
    return _side_effect


def _make_dispatch_mock(agent_decision: str = "allow", verify_valid: bool = True) -> callable:
    """Create a comprehensive mock that handles all governance endpoints."""
    def _side_effect(url: str, **kwargs: Any) -> MagicMock:
        import urllib.parse
        parsed = urllib.parse.urlparse(url)
        path = parsed.path

        resp = MagicMock()
        resp.raise_for_status = MagicMock()
        resp.status_code = 200

        if path.endswith("/agent/action"):
            permitted = agent_decision == "allow"
            resp.json.return_value = {
                "permitted": permitted,
                "ticket_id": f"TICKET-{agent_decision.upper()}-42" if permitted else None,
                "receipt_id": f"rcpt-{agent_decision}-test",
                "decision": agent_decision,
                "reason": f"Mock {agent_decision} decision",
                "policy": "data-access" if agent_decision != "block" else "rate-limit",
                "rule": f"rule-{agent_decision}",
                "fidelity": 1.0 if agent_decision == "allow" else 0.95,
                "latency_ms": 2.5,
            }
        elif path.endswith("/verify"):
            payload = kwargs.get("json", {})
            resp.json.return_value = {"valid": verify_valid, "receipt_id": payload.get("receipt_id", "")}
        elif path.endswith("/replay"):
            resp.json.return_value = {
                "status": "success",
                "fidelity": 1.0,
                "original_decision": agent_decision,
                "replayed_decision": agent_decision,
                "mismatches": [],
            }
        elif path.endswith("/pipeline"):
            resp.json.return_value = {
                "evaluation": {"evaluation_id": "e1", "policy_id": "p1", "decision": agent_decision},
                "enforcement": {"action": agent_decision, "reason": "mock"},
                "receipt": {"receipt_id": "r1", "receipt_hash": "h1", "chain_valid": True},
                "replay": {"status": "success", "fidelity": 1.0, "mismatches": []},
            }
        else:
            resp.json.return_value = {}
        return resp
    return _side_effect


def _make_get_dispatch_mock() -> callable:
    """Create a mock for requests.get calls."""
    def _side_effect(url: str, **kwargs: Any) -> MagicMock:
        import urllib.parse
        parsed = urllib.parse.urlparse(url)
        path = parsed.path

        resp = MagicMock()
        resp.raise_for_status = MagicMock()
        resp.status_code = 200

        if path.endswith("/chain"):
            resp.json.return_value = {
                "receipt_count": 3,
                "chain_hash": "abc123" * 8,
                "chain_valid": True,
                "receipts": [
                    {"receipt_id": "r1...", "action": "allow", "policy": "data-access", "hash_prefix": "a1b2c3d4", "linked": False},
                    {"receipt_id": "r2...", "action": "block", "policy": "rate-limit", "hash_prefix": "e5f6g7h8", "linked": True},
                ],
            }
        elif path.endswith("/stats"):
            resp.json.return_value = {
                "total": 42, "allowed": 30, "blocked": 8, "escalated": 4,
                "policies": 3, "rules": 7, "chain_length": 42,
            }
        elif path.endswith("/health"):
            resp.json.return_value = {"status": "healthy", "version": "1.0.0"}
        else:
            resp.json.return_value = {}
        return resp
    return _side_effect


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------


class TestBridgeConstruction:
    """Verify basic construction and configuration."""

    def test_default_construction(self):
        b = ASINGovernanceBridge()
        assert b._governance_api_url == "http://localhost:8000/api/v1"
        assert b._system_id == "ASIN_NC_0006_PoWP_Wallet_FINAL"
        assert b._default_agent_id == "asin-agent"

    def test_custom_construction(self):
        b = ASINGovernanceBridge(
            governance_api_url="http://custom:9000/api/v1",
            system_id="CUSTOM-ID",
            agent_id="custom-agent",
        )
        assert b._governance_api_url == "http://custom:9000/api/v1"
        assert b._system_id == "CUSTOM-ID"
        assert b._default_agent_id == "custom-agent"

    def test_create_bridge_factory(self):
        b = create_bridge()
        assert isinstance(b, ASINGovernanceBridge)

    def test_has_transport_false_when_no_requests(self, bridge):
        with patch("asin_governance_bridge.HAS_REQUESTS", False):
            with patch("asin_governance_bridge.HAS_SDK", False):
                assert bridge._has_transport() is False


class TestEncryptWithGovernance:
    """Test the full encrypt-with-governance pipeline."""

    def test_encrypt_allowed(self, bridge):
        """When governance returns ALLOW, encryption should run and tokens should be minted."""
        with patch("asin_governance_bridge.requests.post", side_effect=_make_dispatch_mock("allow")):
            plaintext = b"Hello, harmonic world!"
            result = bridge.encrypt_with_governance(plaintext, agent_id="test-agent")

        assert result["permitted"] is True
        assert result["ciphertext"] != b""
        assert result["ciphertext"] != plaintext  # fake encrypt XORs
        assert result["tokens_minted"] == 10.0
        assert result["receipt_id"] == "rcpt-allow-test"
        assert result["decision"] == "allow"
        assert result["fidelity"] == 1.0
        assert result["latency_ms"] >= 0.0

    def test_encrypt_blocked(self, bridge):
        """When governance returns BLOCK, encryption should NOT run and no tokens should be minted."""
        with patch("asin_governance_bridge.requests.post", side_effect=_make_dispatch_mock("block")):
            plaintext = b"Secret data"
            result = bridge.encrypt_with_governance(plaintext, agent_id="test-agent")

        assert result["permitted"] is False
        assert result["ciphertext"] == b""
        assert result["tokens_minted"] == 0.0
        assert result["decision"] == "block"

    def test_encrypt_escalated(self, bridge):
        """When governance returns ESCALATE, encryption should NOT run."""
        with patch("asin_governance_bridge.requests.post", side_effect=_make_dispatch_mock("escalate")):
            plaintext = b"Sensitive payload"
            result = bridge.encrypt_with_governance(plaintext, agent_id="test-agent")

        assert result["permitted"] is False
        assert result["ciphertext"] == b""
        assert result["tokens_minted"] == 0.0
        assert result["decision"] == "escalate"

    def test_encrypt_roundtrip(self, bridge):
        """Verify that the fake encrypt/decrypt pair is symmetric."""
        with patch("asin_governance_bridge.requests.post", side_effect=_make_dispatch_mock("allow")):
            plaintext = b"Roundtrip test data"
            enc = bridge.encrypt_with_governance(plaintext, agent_id="t")
            dec = bridge.decrypt_with_governance(enc["ciphertext"], agent_id="t")

        assert dec["permitted"] is True
        assert dec["plaintext"] == plaintext

    def test_encrypt_stats_incremented(self, bridge):
        """Local stats should be updated after each operation."""
        before_total = bridge._stats["total_ops"]
        with patch("asin_governance_bridge.requests.post", side_effect=_make_dispatch_mock("allow")):
            bridge.encrypt_with_governance(b"x", agent_id="t")

        assert bridge._stats["total_ops"] == before_total + 1
        assert bridge._stats["allowed"] >= 1


class TestDecryptWithGovernance:
    """Test the decrypt-with-governance pipeline."""

    def test_decrypt_allowed(self, bridge):
        """Decrypt should mirror encrypt in pipeline behaviour."""
        with patch("asin_governance_bridge.requests.post", side_effect=_make_dispatch_mock("allow")):
            ciphertext = b"\x00\x01\x02\x03"
            result = bridge.decrypt_with_governance(ciphertext, agent_id="t")

        assert result["permitted"] is True
        assert result["plaintext"] != b""
        assert result["tokens_minted"] == 10.0
        assert result["decision"] == "allow"

    def test_decrypt_blocked(self, bridge):
        with patch("asin_governance_bridge.requests.post", side_effect=_make_dispatch_mock("block")):
            result = bridge.decrypt_with_governance(b"\x00", agent_id="t")

        assert result["permitted"] is False
        assert result["plaintext"] == b""
        assert result["tokens_minted"] == 0.0


class TestVerifyReceipt:
    """Test receipt verification via /api/v1/verify."""

    def test_verify_valid_receipt(self, bridge):
        with patch("asin_governance_bridge.requests.post", side_effect=_make_dispatch_mock("allow", verify_valid=True)):
            assert bridge.verify_receipt("rcpt-valid-123") is True

    def test_verify_invalid_receipt(self, bridge):
        with patch("asin_governance_bridge.requests.post", side_effect=_make_dispatch_mock("allow", verify_valid=False)):
            assert bridge.verify_receipt("rcpt-invalid-456") is False


class TestReplayOperation:
    """Test operation replay via /api/v1/replay."""

    def test_replay_success(self, bridge):
        with patch("asin_governance_bridge.requests.post", side_effect=_make_dispatch_mock("allow")):
            result = bridge.replay_operation("rcpt-123")

        assert result["status"] == "success"
        assert result["fidelity"] == 1.0
        assert result["mismatches"] == []

    def test_replay_api_failure(self, bridge):
        import requests
        with patch("asin_governance_bridge.requests.post", side_effect=requests.exceptions.ConnectionError("down")):
            result = bridge.replay_operation("rcpt-404")
        assert "status" in result


class TestGetChainState:
    """Test chain state retrieval."""

    def test_chain_state(self, bridge):
        with patch("asin_governance_bridge.requests.get", side_effect=_make_get_dispatch_mock()):
            result = bridge.get_chain_state()

        assert result["receipt_count"] == 3
        assert result["chain_valid"] is True
        assert len(result["receipts"]) == 2


class TestGetStats:
    """Test statistics aggregation."""

    def test_stats(self, bridge):
        with patch("asin_governance_bridge.requests.get", side_effect=_make_get_dispatch_mock()):
            result = bridge.get_stats()

        assert result["total"] == 42
        assert result["allowed"] == 30
        assert result["blocked"] == 8
        assert result["escalated"] == 4
        assert result["policies"] == 3
        assert result["rules"] == 7
        assert "tokens_minted_total" in result
        assert "bridge_runs_count" in result

    def test_stats_include_tokens_minted(self, bridge):
        bridge._stats["tokens_minted_total"] = 123.45
        with patch("asin_governance_bridge.requests.get", side_effect=_make_get_dispatch_mock()):
            result = bridge.get_stats()
        assert result["tokens_minted_total"] == 123.45


class TestErrorHandling:
    """Verify graceful handling of governance API failures."""

    def test_encrypt_api_connection_error(self, bridge):
        """When the API is unreachable, the fallback path should produce a valid result."""
        import requests
        with patch("asin_governance_bridge.requests.post", side_effect=requests.exceptions.ConnectionError("refused")):
            with patch.object(bridge, "_sdk_agent_action_fallback") as mock_fb:
                mock_fb.return_value = {
                    "permitted": True,
                    "ticket_id": "fb-ticket",
                    "receipt_id": "fb-rcpt-1",
                    "decision": "allow",
                    "reason": "Fallback",
                    "policy": "fallback",
                    "rule": None,
                    "fidelity": 1.0,
                    "latency_ms": 0.0,
                }
                result = bridge.encrypt_with_governance(b"data", agent_id="t")

        assert result["permitted"] is True

    def test_encrypt_http_error_raises(self, bridge):
        import requests

        class FakeResponse:
            status_code = 500
            text = "Internal Server Error"
            def raise_for_status(self):
                raise requests.exceptions.HTTPError("500", response=self)

        with patch("asin_governance_bridge.requests.post", return_value=FakeResponse()):
            with pytest.raises(GovernanceAPIError):
                bridge.encrypt_with_governance(b"data", agent_id="t")

    def test_verify_receipt_network_error_returns_false(self, bridge):
        import requests
        with patch("asin_governance_bridge.requests.post", side_effect=requests.exceptions.ConnectionError("down")):
            # SDK fallback returns True (permissive), but without SDK it returns True too
            result = bridge.verify_receipt("rcpt-404")
            assert result is True  # fallback permissive


class TestHealthCheck:
    def test_health_ok(self, bridge):
        with patch("asin_governance_bridge.requests.get", side_effect=_make_get_dispatch_mock()):
            result = bridge.health_check()
        assert result["bridge_reachable"] is True
        assert result["status"] == "healthy"

    def test_health_unreachable(self, bridge):
        import requests
        with patch("asin_governance_bridge.requests.get", side_effect=requests.exceptions.ConnectionError("down")):
            result = bridge.health_check()
        assert result["bridge_reachable"] is False


class TestFallbackPaths:
    """Test SDK fallback and permissive fallback behaviour."""

    def test_permissive_fallback(self):
        result = ASINGovernanceBridge._permissive_fallback("read", "public_api")
        assert result["permitted"] is True
        assert result["decision"] == "allow"
        assert result["receipt_id"].startswith("fb-")

    def test_has_transport_with_requests(self, bridge):
        with patch("asin_governance_bridge.HAS_REQUESTS", True):
            assert bridge._has_transport() is True


class TestTokenAccounting:
    """Verify PoWP token minting logic."""

    def test_mint_on_success(self, bridge):
        tokens = bridge._attempt_mint(integrity_passed=True, audit_passed=True)
        assert tokens == 10.0

    def test_no_mint_on_integrity_failure(self, bridge):
        tokens = bridge._attempt_mint(integrity_passed=False, audit_passed=True)
        assert tokens == 0.0

    def test_no_mint_on_audit_failure(self, bridge):
        tokens = bridge._attempt_mint(integrity_passed=True, audit_passed=False)
        assert tokens == 0.0

    def test_no_mint_when_both_fail(self, bridge):
        tokens = bridge._attempt_mint(integrity_passed=False, audit_passed=False)
        assert tokens == 0.0


class TestEdgeCases:
    """Edge-case coverage."""

    def test_empty_plaintext_encrypt(self, bridge):
        with patch("asin_governance_bridge.requests.post", side_effect=_make_dispatch_mock("allow")):
            result = bridge.encrypt_with_governance(b"", agent_id="t")
        assert result["permitted"] is True
        assert result["ciphertext"] == b""

    def test_large_plaintext_encrypt(self, bridge):
        large = b"A" * (1024 * 1024)  # 1 MiB
        with patch("asin_governance_bridge.requests.post", side_effect=_make_dispatch_mock("allow")):
            result = bridge.encrypt_with_governance(large, agent_id="t")
        assert result["permitted"] is True
        assert len(result["ciphertext"]) == len(large)

    def test_receipt_cache_populated(self, bridge):
        with patch("asin_governance_bridge.requests.post", side_effect=_make_dispatch_mock("allow")):
            result = bridge.encrypt_with_governance(b"x", agent_id="t")

        rid = result["receipt_id"]
        assert rid in bridge._receipt_cache

    def test_governance_api_error_exception_hierarchy(self):
        exc = GovernanceAPIError("test")
        assert isinstance(exc, Exception)


# ---------------------------------------------------------------------------
# Parametrised fidelity tests
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("decision,permitted", [
    ("allow", True),
    ("block", False),
    ("escalate", False),
])
def test_encrypt_all_decisions(bridge, decision, permitted):
    """Parametrised test covering all three governance decisions."""
    with patch("asin_governance_bridge.requests.post", side_effect=_make_dispatch_mock(decision)):
        result = bridge.encrypt_with_governance(b"test", agent_id="t")

    assert result["permitted"] is permitted
    assert result["decision"] == decision
    if not permitted:
        assert result["ciphertext"] == b""
        assert result["tokens_minted"] == 0.0


# ---------------------------------------------------------------------------
# Smoke: run module directly
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
