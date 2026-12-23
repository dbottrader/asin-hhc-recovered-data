"""
Tests for the Receipt Engine module.
"""

import os
import tempfile
import time
import pytest
from ai_governance.policy.types import EvaluationResult, Effect
from ai_governance.enforcement.types import EnforcementDecision, EnforcementAction
from ai_governance.receipt.types import Receipt, ReceiptChain
from ai_governance.receipt.engine import ReceiptEngine
from ai_governance.receipt.chain import ReceiptChainManager


class TestReceipt:
    def test_creation(self):
        r = Receipt(
            receipt_id="r1",
            evaluation_id="e1",
            enforcement_action="allow",
            policy_id="p1",
            policy_version="1.0",
            matched_rule_id=None,
            context_summary={},
            timestamp_ns=1000,
            receipt_hash="abc",
        )
        assert r.receipt_id == "r1"
        assert r.version == "1.0"

    def test_frozen(self):
        r = Receipt(
            receipt_id="r1", evaluation_id="e1", enforcement_action="allow",
            policy_id="p1", policy_version="1.0", matched_rule_id=None,
            context_summary={}, timestamp_ns=1000, receipt_hash="abc",
        )
        with pytest.raises(Exception):
            r.receipt_id = "r2"


class TestReceiptEngine:
    def _make_decision(self, action=EnforcementAction.ALLOW) -> EnforcementDecision:
        er = EvaluationResult(
            policy_id="p1", policy_version="1.0",
            decision=Effect.ALLOW if action == EnforcementAction.ALLOW else Effect.DENY,
            matched_rule_id="r1", context_snapshot={"action": "test"},
            timestamp_ns=time.time_ns(), evaluation_id="ev1",
        )
        return EnforcementDecision(action=action, evaluation_result=er, reason="test")

    def test_issue_returns_receipt(self):
        engine = ReceiptEngine()
        d = self._make_decision()
        r = engine.issue(d)
        assert isinstance(r, Receipt)
        assert r.receipt_hash != ""

    def test_verify_valid_receipt(self):
        engine = ReceiptEngine()
        d = self._make_decision()
        r = engine.issue(d)
        assert engine.verify(r)

    def test_verify_detects_tampering(self):
        engine = ReceiptEngine()
        d = self._make_decision()
        r = engine.issue(d)
        # Tamper with the receipt
        tampered = Receipt(
            receipt_id=r.receipt_id,
            evaluation_id=r.evaluation_id,
            enforcement_action="block",  # Changed!
            policy_id=r.policy_id,
            policy_version=r.policy_version,
            matched_rule_id=r.matched_rule_id,
            context_summary=r.context_summary,
            timestamp_ns=r.timestamp_ns,
            previous_receipt_hash=r.previous_receipt_hash,
            receipt_hash=r.receipt_hash,  # Original hash
            version=r.version,
            metadata=r.metadata,
        )
        assert not engine.verify(tampered)

    def test_canonicalize_deterministic(self):
        engine = ReceiptEngine()
        d = self._make_decision()
        r = engine.issue(d)
        c1 = engine.canonicalize(r)
        c2 = engine.canonicalize(r)
        assert c1 == c2

    def test_hash_changes_with_content(self):
        engine = ReceiptEngine()
        d1 = self._make_decision(EnforcementAction.ALLOW)
        d2 = self._make_decision(EnforcementAction.BLOCK)
        r1 = engine.issue(d1)
        r2 = engine.issue(d2)
        assert r1.receipt_hash != r2.receipt_hash

    def test_receipt_id_unique(self):
        engine = ReceiptEngine()
        ids = set()
        for _ in range(20):
            d = self._make_decision()
            r = engine.issue(d)
            ids.add(r.receipt_id)
        assert len(ids) == 20


class TestReceiptChainManager:
    def _make_receipt(self, action="allow") -> Receipt:
        er = EvaluationResult(
            policy_id="p1", policy_version="1.0",
            decision=Effect.ALLOW, matched_rule_id="r1",
            context_snapshot={}, timestamp_ns=time.time_ns(), evaluation_id="ev1",
        )
        d = EnforcementDecision(
            action=EnforcementAction.ALLOW if action == "allow" else EnforcementAction.BLOCK,
            evaluation_result=er,
        )
        engine = ReceiptEngine()
        return engine.issue(d)

    def test_empty_chain_valid(self):
        cm = ReceiptChainManager()
        assert cm.verify_chain()

    def test_append_single(self):
        cm = ReceiptChainManager()
        r = self._make_receipt()
        linked = cm.append(r)
        assert linked.previous_receipt_hash is None
        assert linked.receipt_hash != ""

    def test_append_links(self):
        cm = ReceiptChainManager()
        r1 = self._make_receipt()
        r2 = self._make_receipt()
        linked1 = cm.append(r1)
        linked2 = cm.append(r2)
        assert linked2.previous_receipt_hash == linked1.receipt_hash

    def test_verify_valid_chain(self):
        cm = ReceiptChainManager()
        for _ in range(5):
            cm.append(self._make_receipt())
        assert cm.verify_chain()

    def test_get_receipt(self):
        cm = ReceiptChainManager()
        r = self._make_receipt()
        linked = cm.append(r)
        found = cm.get_receipt(linked.receipt_id)
        assert found is not None
        assert found.receipt_id == linked.receipt_id

    def test_get_receipt_not_found(self):
        cm = ReceiptChainManager()
        assert cm.get_receipt("nonexistent") is None

    def test_chain_hash(self):
        cm = ReceiptChainManager()
        assert cm.get_chain().chain_hash == ""
        cm.append(self._make_receipt())
        assert cm.get_chain().chain_hash != ""

    def test_persistence(self):
        with tempfile.NamedTemporaryFile(delete=False, suffix=".json") as f:
            path = f.name
        try:
            cm1 = ReceiptChainManager(storage_path=path)
            r = self._make_receipt()
            linked = cm1.append(r)

            cm2 = ReceiptChainManager(storage_path=path)
            found = cm2.get_receipt(linked.receipt_id)
            assert found is not None
            assert found.receipt_id == linked.receipt_id
            assert cm2.verify_chain()
        finally:
            os.unlink(path)
