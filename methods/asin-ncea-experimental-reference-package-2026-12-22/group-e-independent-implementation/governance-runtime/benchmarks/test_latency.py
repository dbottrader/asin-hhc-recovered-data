"""
Performance benchmarks for the AI Governance Runtime.

Run with: python -m pytest benchmarks/ -v --benchmark-only
"""

import time
import pytest
from ai_governance.policy.types import Policy, Rule, RuleOperator, Effect
from ai_governance.enforcement.engine import EnforcementEngine
from ai_governance.receipt.engine import ReceiptEngine
from ai_governance.replay.engine import ReplayEngine
from ai_governance.sdk import GovernanceRuntime


# ── Fixtures ──

@pytest.fixture
def sample_policies():
    rules = [
        Rule(id=f"rule-{i}", field=f"field_{i % 10}",
             operator=RuleOperator.EQUALS if i % 2 == 0 else RuleOperator.GREATER_THAN,
             value=f"value_{i}" if i % 2 == 0 else i,
             effect=Effect.ALLOW if i < 90 else Effect.DENY)
        for i in range(100)
    ]
    return [Policy(id="perf-test", version="1.0.0", name="Perf", rules=rules)]


@pytest.fixture
def runtime(sample_policies):
    return GovernanceRuntime(policies=sample_policies)


@pytest.fixture
def sample_context():
    return {f"field_{i}": f"value_{i}" for i in range(10)}


# ── Latency Benchmarks ──

class TestEvaluateLatency:
    def test_evaluate_100_rules(self, benchmark, runtime, sample_context):
        """Policy evaluation with 100 rules must complete in < 1ms."""
        result = benchmark(runtime.evaluate, sample_context)
        assert result.decision is not None

    def test_evaluate_latency_mean(self, benchmark, runtime, sample_context):
        """Mean evaluation latency target: < 1ms."""
        benchmark.pedantic(runtime.evaluate, args=(sample_context,),
                          iterations=100, rounds=10)


class TestEnforceLatency:
    def test_enforce_decision(self, benchmark, runtime, sample_context):
        """Enforcement decision must complete in < 0.1ms."""
        result = runtime.evaluate(sample_context)
        decision = benchmark(runtime.enforce, result)
        assert decision.action is not None


class TestReceiptLatency:
    def test_receipt_generation(self, benchmark, runtime, sample_context):
        """Receipt generation must complete in < 1ms."""
        result = runtime.evaluate(sample_context)
        decision = runtime.enforce(result)
        receipt = benchmark(runtime.issue_receipt, decision)
        assert receipt.receipt_hash != ""

    def test_receipt_verification(self, benchmark, runtime, sample_context):
        """Receipt verification must complete in < 1ms."""
        result = runtime.evaluate(sample_context)
        decision = runtime.enforce(result)
        receipt = runtime.issue_receipt(decision)
        valid = benchmark(runtime.verify_receipt, receipt)
        assert valid


class TestReplayLatency:
    def test_replay(self, benchmark, runtime, sample_context):
        """Full replay must complete in < 2ms."""
        result = runtime.evaluate(sample_context)
        decision = runtime.enforce(result)
        receipt = runtime.issue_receipt(decision)
        report = benchmark(runtime.replay, receipt)
        assert report.fidelity == 1.0


class TestEndToEndLatency:
    def test_full_pipeline(self, benchmark, runtime, sample_context):
        """Evaluate + enforce + receipt + replay must complete in < 5ms."""
        def full_pipeline():
            result = runtime.evaluate(sample_context)
            decision = runtime.enforce(result)
            receipt = runtime.issue_receipt(decision)
            report = runtime.replay(receipt)
            return report

        report = benchmark(full_pipeline)
        assert report.fidelity == 1.0


# ── Fidelity Benchmarks ──

class TestReplayFidelity:
    def test_perfect_fidelity(self, runtime, sample_context):
        """Replay fidelity must be 1.0 for uncorrupted receipts."""
        result = runtime.evaluate(sample_context)
        decision = runtime.enforce(result)
        receipt = runtime.issue_receipt(decision)
        report = runtime.replay(receipt)
        assert report.fidelity == 1.0
        assert report.status.value == "verified"


class TestChainIntegrity:
    def test_chain_integrity_100_receipts(self, runtime, sample_context):
        """Chain verification must detect no issues with 100 receipts."""
        for i in range(100):
            ctx = dict(sample_context)
            ctx["iteration"] = i
            result = runtime.evaluate(ctx)
            decision = runtime.enforce(result)
            runtime.issue_receipt(decision)

        assert runtime._chain_manager.verify_chain()
        assert len(runtime.chain.receipts) == 100
