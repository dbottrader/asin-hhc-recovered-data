"""
Policy Engine Types — Data models for deterministic policy evaluation.
"""

from dataclasses import dataclass, field
from typing import Dict, List, Any, Optional
from enum import Enum


class RuleOperator(str, Enum):
    """Operators supported in policy rules."""
    EQUALS = "equals"
    NOT_EQUALS = "not_equals"
    GREATER_THAN = "greater_than"
    LESS_THAN = "less_than"
    CONTAINS = "contains"
    IN = "in"
    REGEX_MATCH = "regex_match"
    ALWAYS = "always"
    NEVER = "never"


class Effect(str, Enum):
    """Possible effects of a policy rule or evaluation."""
    ALLOW = "allow"
    DENY = "deny"
    ESCALATE = "escalate"


@dataclass(frozen=True)
class Rule:
    """A single policy rule: evaluates a field against an operator."""
    id: str
    field: str
    operator: RuleOperator
    value: Any = None
    effect: Effect = Effect.DENY
    description: str = ""


@dataclass(frozen=True)
class Policy:
    """A policy is an ordered list of rules with a default fallback effect."""
    id: str
    version: str
    name: str
    description: str = ""
    rules: List[Rule] = field(default_factory=list)
    default_effect: Effect = Effect.DENY
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class EvaluationResult:
    """Immutable result of evaluating a policy against a context."""
    policy_id: str
    policy_version: str
    decision: Effect
    matched_rule_id: Optional[str] = None
    context_snapshot: Dict[str, Any] = field(default_factory=dict)
    timestamp_ns: int = 0
    evaluation_id: str = ""
