"""
Policy Evaluator — Deterministic policy evaluation engine.

Thread-safe. Stateless. Same input always produces the same output
(when called at the same nanosecond timestamp).
"""

import hashlib
import json
import re
import time
from typing import Any, Dict, List, Optional

from .types import Policy, Rule, RuleOperator, Effect, EvaluationResult


def _resolve_field(context: Dict[str, Any], field: str) -> Any:
    """Resolve a dot-notation field path from a context dictionary.

    Args:
        context: Nested dictionary context.
        field: Dot-notation path, e.g. "action.type".

    Returns:
        The value at the path, or None if not found.
    """
    if not field:
        return None
    parts = field.split(".")
    current: Any = context
    for part in parts:
        if isinstance(current, dict) and part in current:
            current = current[part]
        else:
            return None
    return current


def _apply_operator(field_value: Any, operator: RuleOperator, compare_value: Any) -> bool:
    """Apply a comparison operator deterministically.

    Args:
        field_value: Value extracted from context.
        operator: Comparison operator.
        compare_value: Value to compare against.

    Returns:
        True if the operator matches.
    """
    if operator == RuleOperator.ALWAYS:
        return True
    if operator == RuleOperator.NEVER:
        return False

    if field_value is None:
        return False

    try:
        if operator == RuleOperator.EQUALS:
            return field_value == compare_value
        elif operator == RuleOperator.NOT_EQUALS:
            return field_value != compare_value
        elif operator == RuleOperator.GREATER_THAN:
            return field_value > compare_value
        elif operator == RuleOperator.LESS_THAN:
            return field_value < compare_value
        elif operator == RuleOperator.CONTAINS:
            if isinstance(compare_value, str) and isinstance(field_value, str):
                return compare_value in field_value
            if isinstance(compare_value, (list, tuple, set, dict)):
                return compare_value in field_value if isinstance(field_value, (list, tuple, set)) else False
            return compare_value in field_value if hasattr(field_value, '__contains__') else False
        elif operator == RuleOperator.IN:
            return field_value in compare_value if hasattr(compare_value, '__contains__') else False
        elif operator == RuleOperator.REGEX_MATCH:
            if isinstance(compare_value, str) and isinstance(field_value, str):
                return bool(re.search(compare_value, field_value))
            return False
    except Exception:
        return False

    return False


def _make_evaluation_id(context: Dict[str, Any], policy_id: str, timestamp_ns: int) -> str:
    """Generate a deterministic evaluation ID.

    Hash of sorted canonical context + policy_id + timestamp.
    """
    canonical = json.dumps(context, sort_keys=True, default=str, ensure_ascii=False)
    payload = f"{canonical}|{policy_id}|{timestamp_ns}"
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()[:16]


class PolicyEvaluator:
    """Deterministic policy evaluator.

    Thread-safe — stores policies as an immutable tuple.
    No mutable state between evaluations.
    """

    def __init__(self, policies: List[Policy]):
        """Initialize with an ordered list of policies.

        Args:
            policies: Policies to evaluate, in priority order.
        """
        self._policies: tuple[Policy, ...] = tuple(policies)

    @property
    def policies(self) -> tuple[Policy, ...]:
        """Read-only access to policies."""
        return self._policies

    def evaluate(self, context: Dict[str, Any]) -> EvaluationResult:
        """Evaluate all policies against the given context.

        Returns the result from the first policy that produces a
        non-ALLOW decision, or the last policy's result.

        Args:
            context: Dictionary describing the action request.

        Returns:
            EvaluationResult with the final decision.
        """
        timestamp_ns = time.time_ns()
        results = self.evaluate_all(context, timestamp_ns=timestamp_ns)

        for result in results:
            if result.decision != Effect.ALLOW:
                return result

        if results:
            return results[-1]

        return EvaluationResult(
            policy_id="",
            policy_version="",
            decision=Effect.DENY,
            timestamp_ns=timestamp_ns,
            evaluation_id=""
        )

    def evaluate_all(
        self,
        context: Dict[str, Any],
        timestamp_ns: Optional[int] = None
    ) -> List[EvaluationResult]:
        """Evaluate all policies, returning per-policy results.

        Args:
            context: Dictionary describing the action request.
            timestamp_ns: Optional timestamp override (for deterministic replay).

        Returns:
            List of EvaluationResult, one per policy.
        """
        if timestamp_ns is None:
            timestamp_ns = time.time_ns()

        results: List[EvaluationResult] = []

        for policy in self._policies:
            decision = policy.default_effect
            matched_rule_id: Optional[str] = None

            for rule in policy.rules:
                field_value = _resolve_field(context, rule.field)
                if _apply_operator(field_value, rule.operator, rule.value):
                    decision = rule.effect
                    matched_rule_id = rule.id
                    break

            eval_id = _make_evaluation_id(context, policy.id, timestamp_ns)

            results.append(EvaluationResult(
                policy_id=policy.id,
                policy_version=policy.version,
                decision=decision,
                matched_rule_id=matched_rule_id,
                context_snapshot=dict(context),
                timestamp_ns=timestamp_ns,
                evaluation_id=eval_id
            ))

        return results
