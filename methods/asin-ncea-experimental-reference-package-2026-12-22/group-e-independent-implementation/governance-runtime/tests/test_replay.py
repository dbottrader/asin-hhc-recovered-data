"""
Tests for the Replay Engine module.
"""

import time
import pytest
from ai_governance.policy.types import Policy, Rule, RuleOperator, Effect, EvaluationResult
from ai_governance.enforcement.types import EnforcementDecision, EnforcementAction
from ai_governance.receipt.types import Receipt
from ai_governance.receipt.engine import ReceiptEngine
from ai_governance.replay.types import ReplayStatus, ReplayReport
from ai_governance.replay.engine import ReplayEngine


class TestReplayStatus:
    def test_values(self):
        assert ReplayStatus.VERIFIED.value == "verified"
        assert ReplayStatus.CORRUPTED.value == "corrupted"


class TestReplayReport:
    def test_creation(self):
        r = ReplayReport(
            status=ReplayStatus.VERIFIED,
            receipt_id="r1",
            original_decision="allow",
            replayed_decision="allow",
            fidelity=1.0,
        )
        assert r.fidelity == 1.0


class TestReplayEngine:
    def _make_policy(self) -> Policy:
        return Policy(
            id="data-access",
            version="1.0.0",
            name="Test",
            rules=[
                Rule(id="r1", field="action.type", operator=RuleOperator.EQUALS, value="read", effect=Effect.ALLOW),
                Rule(id="r2", field="action.type", operator=RuleOperator.EQUALS, value="delete", effect=Effect.DENY),
            ],
            default_effect=Effect.DENY,
        )

    def _make_policy_source(self):
        policy = self._make_policy()
        def source(pid, version):
            if pid == policy.id and version == policy.version:
                return policy
            return None
        return source

    def _make_receipt(self, context, action="allow") -> Receipt:
        policy = self._make_policy()
        from ai_governance.policy.evaluator import PolicyEvaluator
        ev = PolicyEvaluator([policy])
        result = ev.evaluate(context)
        d = EnforcementDecision(
            action=EnforcementAction.ALLOW if action == "allow" else EnforcementAction.BLOCK,
            evaluation_result=result,
        )
        return ReceiptEngine().issue(d)

    def test_perfect_replay(self):
        engine = ReplayEngine(self._make_policy_source())
        context = {"action": {"type": "read"}}
        receipt = self._make_receipt(context)
        report = engine.replay(receipt, full_context=context)
        assert report.status == ReplayStatus.VERIFIED
        assert report.fidelity == 1.0

    def test_corrupted_receipt(self):
        engine = ReplayEngine(self._make_policy_source())
        context = {"action": {"type": "read"}}
        receipt = self._make_receipt(context)
        # Tamper
        tampered = Receipt(
            receipt_id=receipt.receipt_id,
            evaluation_id=receipt.evaluation_id,
            enforcement_action="block",
            policy_id=receipt.policy_id,
            policy_version=receipt.policy_version,
            matched_rule_id=receipt.matched_rule_id,
            context_summary=receipt.context_summary,
            timestamp_ns=receipt.timestamp_ns,
            previous_receipt_hash=receipt.previous_receipt_hash,
            receipt_hash=receipt.receipt_hash,
            version=receipt.version,
            metadata=receipt.metadata,
        )
        report = engine.replay(tampered)
        assert report.status == ReplayStatus.CORRUPTED
        assert report.fidelity == 0.0

    def test_missing_policy(self):
        def empty_source(pid, version):
            return None
        engine = ReplayEngine(empty_source)
        context = {"action": {"type": "read"}}
        receipt = self._make_receipt(context)
        report = engine.replay(receipt)
        assert report.status == ReplayStatus.INCOMPLETE
        assert report.fidelity == 0.0

    def test_fidelity_score(self):
        engine = ReplayEngine(self._make_policy_source())
        context = {"action": {"type": "delete"}}
        receipt = self._make_receipt(context, action="block")
        report = engine.replay(receipt, full_context=context)
        assert report.fidelity == 1.0

    def test_batch_replay(self):
        engine = ReplayEngine(self._make_policy_source())
        receipts = [
            self._make_receipt({"action": {"type": "read"}}),
            self._make_receipt({"action": {"type": "delete"}}, action="block"),
        ]
        reports = engine.batch_replay(receipts)
        assert len(reports) == 2
        assert all(r.status == ReplayStatus.VERIFIED for r in reports)
