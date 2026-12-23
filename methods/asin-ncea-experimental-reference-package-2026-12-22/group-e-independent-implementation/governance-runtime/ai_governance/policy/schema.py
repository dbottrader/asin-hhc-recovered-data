"""
Policy Schema — JSON schema validation and serialization for policies.
"""

import json
from typing import Any, Dict

from .types import Policy, Rule, RuleOperator, Effect


POLICY_JSON_SCHEMA: Dict[str, Any] = {
    "$schema": "http://json-schema.org/draft-07/schema#",
    "type": "object",
    "required": ["id", "version", "name"],
    "properties": {
        "id": {"type": "string", "pattern": "^[a-zA-Z0-9_-]+$"},
        "version": {"type": "string"},
        "name": {"type": "string"},
        "description": {"type": "string"},
        "rules": {
            "type": "array",
            "items": {
                "type": "object",
                "required": ["id", "field", "operator"],
                "properties": {
                    "id": {"type": "string"},
                    "field": {"type": "string"},
                    "operator": {
                        "enum": [
                            "equals", "not_equals", "greater_than", "less_than",
                            "contains", "in", "regex_match", "always", "never"
                        ]
                    },
                    "value": {},
                    "effect": {"enum": ["allow", "deny", "escalate"]},
                    "description": {"type": "string"}
                }
            }
        },
        "default_effect": {"enum": ["allow", "deny", "escalate"]},
        "metadata": {"type": "object"}
    }
}


def validate_policy_json(policy_dict: dict) -> None:
    """Validate a raw dict against the policy JSON schema.

    Args:
        policy_dict: Dictionary representation of a policy.

    Raises:
        ValueError: If the dictionary fails schema validation.
    """
    if not isinstance(policy_dict, dict):
        raise ValueError(f"Policy must be a dict, got {type(policy_dict).__name__}")

    required = POLICY_JSON_SCHEMA.get("required", [])
    for key in required:
        if key not in policy_dict:
            raise ValueError(f"Missing required field: {key}")

    _id = policy_dict.get("id", "")
    if not isinstance(_id, str) or not _id:
        raise ValueError("Policy 'id' must be a non-empty string")

    props = POLICY_JSON_SCHEMA["properties"]
    if "id" in policy_dict:
        import re
        pattern = props["id"].get("pattern", "")
        if pattern and not re.match(pattern, str(policy_dict["id"])):
            raise ValueError(f"Policy 'id' must match pattern {pattern}")

    if "rules" in policy_dict:
        rules = policy_dict["rules"]
        if not isinstance(rules, list):
            raise ValueError("Policy 'rules' must be an array")
        rule_items = props["rules"]["items"]
        rule_required = rule_items.get("required", [])
        allowed_ops = set(rule_items["properties"]["operator"]["enum"])
        allowed_effects = set(rule_items["properties"]["effect"]["enum"])

        for idx, rule in enumerate(rules):
            if not isinstance(rule, dict):
                raise ValueError(f"Rule {idx} must be an object")
            for rkey in rule_required:
                if rkey not in rule:
                    raise ValueError(f"Rule {idx} missing required field: {rkey}")
            op = rule.get("operator", "")
            if op not in allowed_ops:
                raise ValueError(f"Rule {idx}: invalid operator '{op}'")
            eff = rule.get("effect", "deny")
            if eff not in allowed_effects:
                raise ValueError(f"Rule {idx}: invalid effect '{eff}'")

    if "default_effect" in policy_dict:
        de = policy_dict["default_effect"]
        allowed_defaults = set(props["default_effect"]["enum"])
        if de not in allowed_defaults:
            raise ValueError(f"Invalid default_effect: '{de}'")


def policy_from_dict(policy_dict: dict) -> Policy:
    """Convert a validated dictionary to a Policy object.

    Args:
        policy_dict: Validated policy dictionary.

    Returns:
        Policy instance.
    """
    validate_policy_json(policy_dict)

    rules = []
    for r in policy_dict.get("rules", []):
        effect_val = r.get("effect", "deny")
        effect = Effect(effect_val) if isinstance(effect_val, str) else Effect.DENY
        op_val = r.get("operator", "always")
        operator = RuleOperator(op_val) if isinstance(op_val, str) else RuleOperator.ALWAYS

        rules.append(Rule(
            id=r["id"],
            field=r["field"],
            operator=operator,
            value=r.get("value"),
            effect=effect,
            description=r.get("description", "")
        ))

    default_effect = Effect(policy_dict.get("default_effect", "deny"))

    return Policy(
        id=policy_dict["id"],
        version=policy_dict["version"],
        name=policy_dict["name"],
        description=policy_dict.get("description", ""),
        rules=rules,
        default_effect=default_effect,
        metadata=policy_dict.get("metadata", {})
    )


def policy_to_dict(policy: Policy) -> dict:
    """Serialize a Policy object to a dictionary.

    Args:
        policy: Policy instance.

    Returns:
        Dictionary representation.
    """
    return {
        "id": policy.id,
        "version": policy.version,
        "name": policy.name,
        "description": policy.description,
        "rules": [
            {
                "id": r.id,
                "field": r.field,
                "operator": r.operator.value,
                "value": r.value,
                "effect": r.effect.value,
                "description": r.description
            }
            for r in policy.rules
        ],
        "default_effect": policy.default_effect.value,
        "metadata": policy.metadata
    }
