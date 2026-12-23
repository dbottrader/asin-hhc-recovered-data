"""
Tests for the Policy Engine module.
"""

import pytest
from ai_governance.policy.types import RuleOperator, Effect, Rule, Policy, EvaluationResult
from ai_governance.policy.schema import (
    validate_policy_json,
    policy_from_dict,
    policy_to_dict,
    POLICY_JSON_SCHEMA,
)
from ai_governance.policy.evaluator import PolicyEvaluator, _resolve_field, _apply_operator


class TestRuleOperator:
    def test_enum_values(self):
        assert RuleOperator.EQUALS.value == "equals"
        assert RuleOperator.NEVER.value == "never"


class TestEffect:
    def test_enum_values(self):
        assert Effect.ALLOW.value == "allow"
        assert Effect.ESCALATE.value == "escalate"


class TestRule:
    def test_creation(self):
        r = Rule(id="r1", field="action.type", operator=RuleOperator.EQUALS, value="read")
        assert r.id == "r1"
        assert r.field == "action.type"
        assert r.effect == Effect.DENY  # default

    def test_frozen(self):
        r = Rule(id="r1", field="action.type", operator=RuleOperator.ALWAYS)
        with pytest.raises(Exception):
            r.id = "r2"


class TestPolicy:
    def test_creation(self):
        p = Policy(id="p1", version="1.0", name="Test Policy")
        assert p.id == "p1"
        assert p.default_effect == Effect.DENY
        assert p.rules == []

    def test_with_rules(self):
        r = Rule(id="r1", field="x", operator=RuleOperator.ALWAYS, effect=Effect.ALLOW)
        p = Policy(id="p1", version="1.0", name="Test", rules=[r])
        assert len(p.rules) == 1

    def test_frozen(self):
        p = Policy(id="p1", version="1.0", name="Test")
        with pytest.raises(Exception):
            p.id = "p2"


class TestEvaluationResult:
    def test_creation(self):
        e = EvaluationResult(
            policy_id="p1",
            policy_version="1.0",
            decision=Effect.ALLOW,
        )
        assert e.decision == Effect.ALLOW
        assert e.matched_rule_id is None


class TestSchemaValidation:
    def test_valid_minimal(self):
        validate_policy_json({"id": "p1", "version": "1.0", "name": "Test"})

    def test_valid_full(self):
        validate_policy_json({
            "id": "p1",
            "version": "1.0",
            "name": "Test",
            "description": "A test policy",
            "rules": [
                {"id": "r1", "field": "action.type", "operator": "equals", "value": "read", "effect": "allow"}
            ],
            "default_effect": "deny",
            "metadata": {"owner": "team"},
        })

    def test_missing_required_id(self):
        with pytest.raises(ValueError):
            validate_policy_json({"version": "1.0", "name": "Test"})

    def test_missing_required_version(self):
        with pytest.raises(ValueError):
            validate_policy_json({"id": "p1", "name": "Test"})

    def test_missing_required_name(self):
        with pytest.raises(ValueError):
            validate_policy_json({"id": "p1", "version": "1.0"})

    def test_invalid_operator(self):
        with pytest.raises(ValueError):
            validate_policy_json({
                "id": "p1", "version": "1.0", "name": "Test",
                "rules": [{"id": "r1", "field": "x", "operator": "invalid_op"}]
            })

    def test_invalid_effect(self):
        with pytest.raises(ValueError):
            validate_policy_json({
                "id": "p1", "version": "1.0", "name": "Test",
                "rules": [{"id": "r1", "field": "x", "operator": "equals", "effect": "invalid"}]
            })

    def test_invalid_default_effect(self):
        with pytest.raises(ValueError):
            validate_policy_json({
                "id": "p1", "version": "1.0", "name": "Test",
                "default_effect": "invalid"
            })

    def test_valid_id_pattern(self):
        # Alphanumeric, hyphens, underscores are valid
        validate_policy_json({"id": "valid-id_123", "version": "1.0", "name": "Test"})


class TestPolicyRoundTrip:
    def test_round_trip(self):
        r = Rule(id="r1", field="action.type", operator=RuleOperator.EQUALS, value="read", effect=Effect.ALLOW)
        p = Policy(id="p1", version="1.0", name="Test", rules=[r])
        d = policy_to_dict(p)
        p2 = policy_from_dict(d)
        assert p2.id == p.id
        assert p2.rules[0].operator == RuleOperator.EQUALS


class TestFieldResolution:
    def test_simple(self):
        assert _resolve_field({"a": 1}, "a") == 1

    def test_nested(self):
        assert _resolve_field({"a": {"b": 2}}, "a.b") == 2

    def test_deep(self):
        assert _resolve_field({"a": {"b": {"c": 3}}}, "a.b.c") == 3

    def test_missing(self):
        assert _resolve_field({"a": 1}, "b") is None

    def test_missing_nested(self):
        assert _resolve_field({"a": {}}, "a.b") is None

    def test_not_dict_intermediate(self):
        assert _resolve_field({"a": "string"}, "a.b") is None


class TestOperators:
    def test_equals_match(self):
        assert _apply_operator("read", RuleOperator.EQUALS, "read")

    def test_equals_no_match(self):
        assert not _apply_operator("read", RuleOperator.EQUALS, "write")

    def test_not_equals(self):
        assert _apply_operator("a", RuleOperator.NOT_EQUALS, "b")

    def test_greater_than(self):
        assert _apply_operator(10, RuleOperator.GREATER_THAN, 5)

    def test_less_than(self):
        assert _apply_operator(3, RuleOperator.LESS_THAN, 5)

    def test_contains_string(self):
        assert _apply_operator("hello world", RuleOperator.CONTAINS, "world")

    def test_in_list(self):
        assert _apply_operator("a", RuleOperator.IN, ["a", "b"])

    def test_regex_match(self):
        assert _apply_operator("hello123", RuleOperator.REGEX_MATCH, r"\d+")

    def test_always(self):
        assert _apply_operator(None, RuleOperator.ALWAYS, None)

    def test_never(self):
        assert not _apply_operator(None, RuleOperator.NEVER, None)

    def test_none_field(self):
        assert not _apply_operator(None, RuleOperator.EQUALS, "x")


class TestPolicyEvaluator:
    def test_allow(self):
        r = Rule(id="r1", field="action.type", operator=RuleOperator.EQUALS, value="read", effect=Effect.ALLOW)
        p = Policy(id="p1", version="1.0", name="Test", rules=[r], default_effect=Effect.DENY)
        ev = PolicyEvaluator([p])
        result = ev.evaluate({"action": {"type": "read"}})
        assert result.decision == Effect.ALLOW
        assert result.matched_rule_id == "r1"

    def test_deny_no_match(self):
        p = Policy(id="p1", version="1.0", name="Test", rules=[], default_effect=Effect.DENY)
        ev = PolicyEvaluator([p])
        result = ev.evaluate({"action": {"type": "read"}})
        assert result.decision == Effect.DENY

    def test_default_allow(self):
        p = Policy(id="p1", version="1.0", name="Test", rules=[], default_effect=Effect.ALLOW)
        ev = PolicyEvaluator([p])
        result = ev.evaluate({"action": {"type": "anything"}})
        assert result.decision == Effect.ALLOW

    def test_first_match_wins(self):
        r1 = Rule(id="r1", field="action.type", operator=RuleOperator.EQUALS, value="read", effect=Effect.ALLOW)
        r2 = Rule(id="r2", field="action.type", operator=RuleOperator.EQUALS, value="read", effect=Effect.DENY)
        p = Policy(id="p1", version="1.0", name="Test", rules=[r1, r2])
        ev = PolicyEvaluator([p])
        result = ev.evaluate({"action": {"type": "read"}})
        assert result.decision == Effect.ALLOW
        assert result.matched_rule_id == "r1"

    def test_evaluate_all(self):
        r = Rule(id="r1", field="x", operator=RuleOperator.ALWAYS, effect=Effect.ALLOW)
        p1 = Policy(id="p1", version="1.0", name="P1", rules=[r])
        p2 = Policy(id="p2", version="1.0", name="P2", rules=[], default_effect=Effect.DENY)
        ev = PolicyEvaluator([p1, p2])
        results = ev.evaluate_all({"x": 1})
        assert len(results) == 2
        assert results[0].decision == Effect.ALLOW
        assert results[1].decision == Effect.DENY

    def test_evaluation_id_determinism(self):
        r = Rule(id="r1", field="x", operator=RuleOperator.ALWAYS, effect=Effect.ALLOW)
        p = Policy(id="p1", version="1.0", name="Test", rules=[r])
        ev = PolicyEvaluator([p])
        result1 = ev.evaluate_all({"x": 1}, timestamp_ns=123456789)
        result2 = ev.evaluate_all({"x": 1}, timestamp_ns=123456789)
        assert result1[0].evaluation_id == result2[0].evaluation_id

    def test_greater_than_threshold(self):
        r = Rule(id="r1", field="value", operator=RuleOperator.GREATER_THAN, value=100, effect=Effect.ESCALATE)
        p = Policy(id="p1", version="1.0", name="Test", rules=[r])
        ev = PolicyEvaluator([p])
        result = ev.evaluate({"value": 200})
        assert result.decision == Effect.ESCALATE

    def test_regex_match(self):
        r = Rule(id="r1", field="email", operator=RuleOperator.REGEX_MATCH, value=r"^.*@example\.com$", effect=Effect.ALLOW)
        p = Policy(id="p1", version="1.0", name="Test", rules=[r])
        ev = PolicyEvaluator([p])
        result = ev.evaluate({"email": "user@example.com"})
        assert result.decision == Effect.ALLOW

    def test_empty_policies(self):
        ev = PolicyEvaluator([])
        result = ev.evaluate({"x": 1})
        assert result.decision == Effect.DENY

    def test_context_snapshot(self):
        r = Rule(id="r1", field="x", operator=RuleOperator.ALWAYS, effect=Effect.ALLOW)
        p = Policy(id="p1", version="1.0", name="Test", rules=[r])
        ev = PolicyEvaluator([p])
        result = ev.evaluate({"x": 1, "y": 2})
        assert result.context_snapshot == {"x": 1, "y": 2}
