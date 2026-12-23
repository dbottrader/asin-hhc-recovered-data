"""
Tests for the Enforcement Layer module.
"""

import time
import pytest
from ai_governance.policy.types import EvaluationResult, Effect
from ai_governance.enforcement.types import EnforcementAction, EnforcementDecision, ExecutionTicket
from ai_governance.enforcement.engine import EnforcementEngine


class TestEnforcementAction:
    def test_values(self):
        assert EnforcementAction.ALLOW.value == "allow"
        assert EnforcementAction.BLOCK.value == "block"
        assert EnforcementAction.ESCALATE.value == "escalate"


class TestEnforcementDecision:
    def test_creation(self):
        er = EvaluationResult(policy_id="p1", policy_version="1.0", decision=Effect.ALLOW)
        d = EnforcementDecision(action=EnforcementAction.ALLOW, evaluation_result=er)
        assert d.action == EnforcementAction.ALLOW


class TestExecutionTicket:
    def test_creation(self):
        t = ExecutionTicket(
            ticket_id="t1",
            evaluation_id="e1",
            granted_at_ns=1000,
            expires_at_ns=2000,
        )
        assert t.ticket_id == "t1"


class TestEnforcementEngine:
    def _make_result(self, effect: Effect) -> EvaluationResult:
        return EvaluationResult(
            policy_id="p1",
            policy_version="1.0",
            decision=effect,
            matched_rule_id="r1",
            context_snapshot={},
            timestamp_ns=time.time_ns(),
            evaluation_id="ev123",
        )

    def test_allow(self):
        engine = EnforcementEngine()
        result = self._make_result(Effect.ALLOW)
        decision = engine.decide(result)
        assert decision.action == EnforcementAction.ALLOW

    def test_block(self):
        engine = EnforcementEngine()
        result = self._make_result(Effect.DENY)
        decision = engine.decide(result)
        assert decision.action == EnforcementAction.BLOCK

    def test_escalate(self):
        engine = EnforcementEngine()
        result = self._make_result(Effect.ESCALATE)
        decision = engine.decide(result)
        assert decision.action == EnforcementAction.ESCALATE

    def test_escalation_handler_called(self):
        called = []
        def handler(d):
            called.append(d)
        engine = EnforcementEngine(escalation_handler=handler)
        result = self._make_result(Effect.ESCALATE)
        engine.decide(result)
        assert len(called) == 1

    def test_escalation_handler_not_called_for_allow(self):
        called = []
        def handler(d):
            called.append(d)
        engine = EnforcementEngine(escalation_handler=handler)
        result = self._make_result(Effect.ALLOW)
        engine.decide(result)
        assert len(called) == 0

    def test_ticket_issued_for_allow(self):
        engine = EnforcementEngine()
        result = self._make_result(Effect.ALLOW)
        decision = engine.decide(result)
        ticket = engine.issue_ticket(decision)
        assert ticket is not None
        assert ticket.evaluation_id == "ev123"

    def test_ticket_not_issued_for_block(self):
        engine = EnforcementEngine()
        result = self._make_result(Effect.DENY)
        decision = engine.decide(result)
        ticket = engine.issue_ticket(decision)
        assert ticket is None

    def test_ticket_not_issued_for_escalate(self):
        engine = EnforcementEngine()
        result = self._make_result(Effect.ESCALATE)
        decision = engine.decide(result)
        ticket = engine.issue_ticket(decision)
        assert ticket is None

    def test_valid_ticket(self):
        engine = EnforcementEngine()
        result = self._make_result(Effect.ALLOW)
        decision = engine.decide(result)
        ticket = engine.issue_ticket(decision)
        assert engine.validate_ticket(ticket)

    def test_expired_ticket(self):
        engine = EnforcementEngine()
        result = self._make_result(Effect.ALLOW)
        decision = engine.decide(result)
        ticket = engine.issue_ticket(decision)
        # Simulate time passing
        future = ticket.expires_at_ns + 1
        assert not engine.validate_ticket(ticket, at_ns=future)

    def test_custom_ttl(self):
        engine = EnforcementEngine(ticket_ttl_ms=1000)
        result = self._make_result(Effect.ALLOW)
        decision = engine.decide(result)
        ticket = engine.issue_ticket(decision)
        lifetime_ms = (ticket.expires_at_ns - ticket.granted_at_ns) // 1_000_000
        assert lifetime_ms == 1000

    def test_invalid_ttl(self):
        with pytest.raises(ValueError):
            EnforcementEngine(ticket_ttl_ms=0)

    def test_ticket_unique_ids(self):
        engine = EnforcementEngine()
        result = self._make_result(Effect.ALLOW)
        decision = engine.decide(result)
        ids = set()
        for _ in range(20):
            t = engine.issue_ticket(decision)
            ids.add(t.ticket_id)
        assert len(ids) == 20
