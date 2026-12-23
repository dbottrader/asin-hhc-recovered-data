"""
Integration tests — End-to-end governance runtime pipeline.

Tests the full flow: evaluate → enforce → receipt → replay
"""

import time
import pytest
from ai_governance.policy.types import Policy, Rule, RuleOperator, Effect
from ai_governance.enforcement.types import EnforcementAction
from ai_governance.sdk import EnforcementError
from ai_governance.receipt.types import Receipt
from ai_governance.replay.types import ReplayStatus
from ai_governance.sdk import GovernanceRuntime


class TestEndToEnd:
    @pytest.fixture
    def policies(self):
        return [
            Policy(
                id="data-access",
                version="1.0.0",
                name="Data Access",
                rules=[
                    Rule(id="allow-public", field="resource", operator=RuleOperator.EQUALS,
                         value="public", effect=Effect.ALLOW),
                    Rule(id="deny-secret", field="resource", operator=RuleOperator.EQUALS,
                         value="secret", effect=Effect.DENY),
                    Rule(id="escalate-costly", field="cost_usd", operator=RuleOperator.GREATER_THAN,
                         value=1000, effect=Effect.ESCALATE),
                ],
                default_effect=Effect.DENY,
            ),
        ]

    @pytest.fixture
    def runtime(self, policies):
        return GovernanceRuntime(policies=policies)

    def test_full_pipeline_allow(self, runtime):
        ctx = {"resource": "public", "cost_usd": 100}
        result = runtime.evaluate(ctx)
        assert result.decision == Effect.ALLOW

        decision = runtime.enforce(result)
        assert decision.action == EnforcementAction.ALLOW

        receipt = runtime.issue_receipt(decision)
        assert isinstance(receipt, Receipt)
        assert receipt.enforcement_action == "allow"
        assert runtime.verify_receipt(receipt)

        report = runtime.replay(receipt)
        assert report.status == ReplayStatus.VERIFIED
        assert report.fidelity == 1.0

    def test_full_pipeline_deny(self, runtime):
        ctx = {"resource": "secret", "cost_usd": 100}
        result = runtime.evaluate(ctx)
        decision = runtime.enforce(result)
        receipt = runtime.issue_receipt(decision)
        report = runtime.replay(receipt)

        assert result.decision == Effect.DENY
        assert decision.action == EnforcementAction.BLOCK
        assert report.status == ReplayStatus.VERIFIED
        assert report.fidelity == 1.0

    def test_full_pipeline_escalate(self, policies):
        escalated = []
        def handler(d):
            escalated.append(d)
        runtime = GovernanceRuntime(policies=policies, escalation_handler=handler)

        ctx = {"resource": "other", "cost_usd": 5000}
        result = runtime.evaluate(ctx)
        decision = runtime.enforce(result)
        receipt = runtime.issue_receipt(decision)
        report = runtime.replay(receipt)

        assert result.decision == Effect.ESCALATE
        assert decision.action == EnforcementAction.ESCALATE
        assert len(escalated) == 1
        assert report.status == ReplayStatus.VERIFIED
        assert report.fidelity == 1.0

    def test_request_execution_allowed(self, runtime):
        ctx = {"resource": "public", "cost_usd": 50}
        result = runtime.request_execution(ctx, lambda: "executed")
        assert result == "executed"

    def test_request_execution_blocked(self, runtime):
        ctx = {"resource": "secret", "cost_usd": 50}
        with pytest.raises(EnforcementError):
            runtime.request_execution(ctx, lambda: "executed")

    def test_receipt_chain_accumulates(self, runtime):
        for i in range(5):
            ctx = {"resource": "public" if i % 2 == 0 else "secret", "cost_usd": i}
            result = runtime.evaluate(ctx)
            decision = runtime.enforce(result)
            runtime.issue_receipt(decision)

        chain = runtime.chain
        assert len(chain.receipts) == 5
        assert runtime._chain_manager.verify_chain()

    def test_tamper_detection(self, runtime):
        ctx = {"resource": "public", "cost_usd": 10}
        result = runtime.evaluate(ctx)
        decision = runtime.enforce(result)
        receipt = runtime.issue_receipt(decision)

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
        assert not runtime.verify_receipt(tampered)

        report = runtime.replay(tampered)
        assert report.status == ReplayStatus.CORRUPTED
        assert report.fidelity == 0.0

    def test_replay_with_full_context(self, runtime):
        ctx = {"resource": "public", "cost_usd": 10, "extra_field": "preserved"}
        result = runtime.evaluate(ctx)
        decision = runtime.enforce(result)
        receipt = runtime.issue_receipt(decision)
        report = runtime.replay(receipt, full_context=ctx)
        assert report.status == ReplayStatus.VERIFIED
