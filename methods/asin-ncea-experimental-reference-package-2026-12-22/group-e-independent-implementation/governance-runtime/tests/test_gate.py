"""
Tests for the 4-Dimension Governance Gate module.

Covers:
  - GateDimension enum
  - RiskLevel enum
  - RiskAssessment dataclass
  - ComplianceCheck dataclass
  - PermissionCheck dataclass
  - GateResult dataclass
  - GovernanceGate 4-dimension evaluation
  - Decision aggregation logic
"""

import pytest
from typing import Any, Dict, List

from ai_governance.policy.types import (
    Effect,
    EvaluationResult,
    Policy,
    Rule,
    RuleOperator,
)
from ai_governance.policy.evaluator import PolicyEvaluator
from ai_governance.gate.types import (
    ComplianceCheck,
    GateDimension,
    GateResult,
    PermissionCheck,
    RiskAssessment,
    RiskLevel,
)
from ai_governance.gate.engine import (
    GovernanceGate,
    _ctx_get,
    _risk_level_from_score,
    _coerce_str_list,
    _coerce_str,
)


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
def allow_policy() -> Policy:
    """A policy that always allows."""
    return Policy(
        id="allow-all",
        version="1.0",
        name="Allow All",
        rules=[
            Rule(
                id="r-allow",
                field="action.type",
                operator=RuleOperator.ALWAYS,
                effect=Effect.ALLOW,
            )
        ],
        default_effect=Effect.DENY,
    )


@pytest.fixture
def deny_policy() -> Policy:
    """A policy that always denies."""
    return Policy(
        id="deny-all",
        version="1.0",
        name="Deny All",
        rules=[
            Rule(
                id="r-deny",
                field="action.type",
                operator=RuleOperator.ALWAYS,
                effect=Effect.DENY,
            )
        ],
        default_effect=Effect.ALLOW,
    )


@pytest.fixture
def escalate_policy() -> Policy:
    """A policy that escalates on sensitive actions."""
    return Policy(
        id="escalate-sensitive",
        version="1.0",
        name="Escalate Sensitive",
        rules=[
            Rule(
                id="r-escalate",
                field="action.type",
                operator=RuleOperator.EQUALS,
                value="delete",
                effect=Effect.ESCALATE,
            ),
            Rule(
                id="r-allow",
                field="action.type",
                operator=RuleOperator.ALWAYS,
                effect=Effect.ALLOW,
            ),
        ],
        default_effect=Effect.DENY,
    )


@pytest.fixture
def evaluator_allow(allow_policy: Policy) -> PolicyEvaluator:
    return PolicyEvaluator([allow_policy])


@pytest.fixture
def evaluator_deny(deny_policy: Policy) -> PolicyEvaluator:
    return PolicyEvaluator([deny_policy])


@pytest.fixture
def evaluator_escalate(escalate_policy: Policy) -> PolicyEvaluator:
    return PolicyEvaluator([escalate_policy])


# ---------------------------------------------------------------------------
# GateDimension
# ---------------------------------------------------------------------------

class TestGateDimension:
    def test_enum_values(self) -> None:
        assert GateDimension.POLICY.value == "policy"
        assert GateDimension.RISK.value == "risk"
        assert GateDimension.COMPLIANCE.value == "compliance"
        assert GateDimension.DATA.value == "data"

    def test_is_str_subclass(self) -> None:
        assert issubclass(GateDimension, str)


# ---------------------------------------------------------------------------
# RiskLevel
# ---------------------------------------------------------------------------

class TestRiskLevel:
    def test_enum_values(self) -> None:
        assert RiskLevel.NONE.value == "none"
        assert RiskLevel.LOW.value == "low"
        assert RiskLevel.MEDIUM.value == "medium"
        assert RiskLevel.HIGH.value == "high"
        assert RiskLevel.CRITICAL.value == "critical"


# ---------------------------------------------------------------------------
# RiskAssessment
# ---------------------------------------------------------------------------

class TestRiskAssessment:
    def test_defaults(self) -> None:
        ra = RiskAssessment()
        assert ra.dimension == GateDimension.RISK
        assert ra.risk_level == RiskLevel.NONE
        assert ra.risk_score == 0.0
        assert ra.factors == []

    def test_custom_values(self) -> None:
        ra = RiskAssessment(
            dimension=GateDimension.RISK,
            risk_level=RiskLevel.HIGH,
            risk_score=0.65,
            factors=["cost_usd > 10000"],
        )
        assert ra.risk_level == RiskLevel.HIGH
        assert ra.risk_score == 0.65
        assert ra.factors == ["cost_usd > 10000"]

    def test_frozen(self) -> None:
        ra = RiskAssessment()
        with pytest.raises(Exception):
            ra.risk_score = 0.5  # type: ignore[misc]


# ---------------------------------------------------------------------------
# ComplianceCheck
# ---------------------------------------------------------------------------

class TestComplianceCheck:
    def test_defaults(self) -> None:
        cc = ComplianceCheck()
        assert cc.dimension == GateDimension.COMPLIANCE
        assert cc.compliant is True
        assert cc.regulations == []
        assert cc.violations == []

    def test_with_violations(self) -> None:
        cc = ComplianceCheck(
            compliant=False,
            regulations=["GDPR", "SOX"],
            violations=["GDPR: Missing consent", "SOX: Audit trail incomplete"],
        )
        assert cc.compliant is False
        assert len(cc.regulations) == 2
        assert len(cc.violations) == 2

    def test_frozen(self) -> None:
        cc = ComplianceCheck()
        with pytest.raises(Exception):
            cc.compliant = False  # type: ignore[misc]


# ---------------------------------------------------------------------------
# PermissionCheck
# ---------------------------------------------------------------------------

class TestPermissionCheck:
    def test_defaults(self) -> None:
        pc = PermissionCheck()
        assert pc.dimension == GateDimension.DATA
        assert pc.permitted is True
        assert pc.resource == ""
        assert pc.required_permissions == []
        assert pc.granted_permissions == []
        assert pc.missing_permissions == []

    def test_with_missing_permissions(self) -> None:
        pc = PermissionCheck(
            permitted=False,
            resource="db/customers",
            required_permissions=["db/customers:read", "db/customers:write"],
            granted_permissions=["db/customers:read"],
            missing_permissions=["db/customers:write"],
        )
        assert pc.permitted is False
        assert pc.resource == "db/customers"
        assert pc.missing_permissions == ["db/customers:write"]

    def test_frozen(self) -> None:
        pc = PermissionCheck()
        with pytest.raises(Exception):
            pc.permitted = False  # type: ignore[misc]


# ---------------------------------------------------------------------------
# GateResult
# ---------------------------------------------------------------------------

class TestGateResult:
    def test_creation(self) -> None:
        policy_result = EvaluationResult(
            policy_id="p1",
            policy_version="1.0",
            decision=Effect.ALLOW,
        )
        risk = RiskAssessment()
        compliance = ComplianceCheck()
        permission = PermissionCheck()

        gr = GateResult(
            request_id="req-001",
            policy_result=policy_result,
            risk_assessment=risk,
            compliance_check=compliance,
            permission_check=permission,
            overall_decision=Effect.ALLOW,
            dimension_scores={
                "policy": 1.0,
                "risk": 1.0,
                "compliance": 1.0,
                "data": 1.0,
            },
            timestamp_ns=123456789,
        )
        assert gr.request_id == "req-001"
        assert gr.overall_decision == Effect.ALLOW
        assert gr.timestamp_ns == 123456789

    def test_frozen(self) -> None:
        policy_result = EvaluationResult(
            policy_id="p1",
            policy_version="1.0",
            decision=Effect.ALLOW,
        )
        gr = GateResult(
            request_id="req-001",
            policy_result=policy_result,
            risk_assessment=RiskAssessment(),
            compliance_check=ComplianceCheck(),
            permission_check=PermissionCheck(),
            overall_decision=Effect.ALLOW,
            dimension_scores={},
            timestamp_ns=0,
        )
        with pytest.raises(Exception):
            gr.request_id = "req-002"  # type: ignore[misc]


# ---------------------------------------------------------------------------
# Helper functions
# ---------------------------------------------------------------------------

class TestCtxGet:
    def test_simple(self) -> None:
        assert _ctx_get({"a": 1}, "a") == 1

    def test_nested(self) -> None:
        assert _ctx_get({"a": {"b": 2}}, "a.b") == 2

    def test_missing(self) -> None:
        assert _ctx_get({"a": 1}, "b") is None

    def test_missing_nested(self) -> None:
        assert _ctx_get({"a": {}}, "a.b") is None

    def test_default(self) -> None:
        assert _ctx_get({}, "x", default="fallback") == "fallback"


class TestRiskLevelFromScore:
    def test_none(self) -> None:
        assert _risk_level_from_score(0.0) == RiskLevel.NONE

    def test_low(self) -> None:
        assert _risk_level_from_score(0.1) == RiskLevel.LOW
        assert _risk_level_from_score(0.24) == RiskLevel.LOW

    def test_medium(self) -> None:
        assert _risk_level_from_score(0.25) == RiskLevel.MEDIUM
        assert _risk_level_from_score(0.49) == RiskLevel.MEDIUM

    def test_high(self) -> None:
        assert _risk_level_from_score(0.50) == RiskLevel.HIGH
        assert _risk_level_from_score(0.74) == RiskLevel.HIGH

    def test_critical(self) -> None:
        assert _risk_level_from_score(0.75) == RiskLevel.CRITICAL
        assert _risk_level_from_score(1.0) == RiskLevel.CRITICAL


class TestCoerceStrList:
    def test_from_string(self) -> None:
        assert _coerce_str_list("read") == ["read"]

    def test_from_list(self) -> None:
        assert _coerce_str_list(["read", "write"]) == ["read", "write"]

    def test_from_tuple(self) -> None:
        assert _coerce_str_list(("read",)) == ["read"]

    def test_from_none(self) -> None:
        assert _coerce_str_list(None) == []

    def test_from_int(self) -> None:
        assert _coerce_str_list(42) == []


class TestCoerceStr:
    def test_from_string(self) -> None:
        assert _coerce_str("hello") == "hello"

    def test_from_none(self) -> None:
        assert _coerce_str(None) == ""

    def test_from_int(self) -> None:
        assert _coerce_str(42) == "42"


# ---------------------------------------------------------------------------
# GovernanceGate — Policy dimension
# ---------------------------------------------------------------------------

class TestGovernanceGatePolicy:
    def test_policy_allow(self, evaluator_allow: PolicyEvaluator) -> None:
        gate = GovernanceGate(evaluator_allow)
        result = gate.evaluate({"action": {"type": "read"}})
        assert result.policy_result.decision == Effect.ALLOW
        assert result.overall_decision == Effect.ALLOW

    def test_policy_deny(self, evaluator_deny: PolicyEvaluator) -> None:
        gate = GovernanceGate(evaluator_deny)
        result = gate.evaluate({"action": {"type": "read"}})
        assert result.policy_result.decision == Effect.DENY
        assert result.overall_decision == Effect.DENY

    def test_policy_escalate(self, evaluator_escalate: PolicyEvaluator) -> None:
        gate = GovernanceGate(evaluator_escalate)
        result = gate.evaluate({"action": {"type": "delete"}})
        assert result.policy_result.decision == Effect.ESCALATE
        assert result.overall_decision == Effect.ESCALATE

    def test_policy_escalate_overridden_by_risk_deny(
        self, evaluator_escalate: PolicyEvaluator
    ) -> None:
        """If policy says ESCALATE but risk is critical, overall is DENY."""
        gate = GovernanceGate(evaluator_escalate)
        result = gate.evaluate({
            "action": {"type": "delete"},
            "agent": {"type": "external"},
            "cost_usd": 150_000,
            "resource": {"sensitivity": "pii"},
        })
        assert result.policy_result.decision == Effect.ESCALATE
        assert result.risk_assessment.risk_level == RiskLevel.CRITICAL
        assert result.overall_decision == Effect.DENY


# ---------------------------------------------------------------------------
# GovernanceGate — Risk dimension
# ---------------------------------------------------------------------------

class TestGovernanceGateRisk:
    def test_no_risk(self, evaluator_allow: PolicyEvaluator) -> None:
        gate = GovernanceGate(evaluator_allow)
        result = gate.evaluate({"action": {"type": "read"}})
        assert result.risk_assessment.risk_score == 0.0
        assert result.risk_assessment.risk_level == RiskLevel.NONE
        assert result.risk_assessment.factors == []

    def test_external_agent(self, evaluator_allow: PolicyEvaluator) -> None:
        gate = GovernanceGate(evaluator_allow)
        result = gate.evaluate({
            "action": {"type": "read"},
            "agent": {"type": "external"},
        })
        assert result.risk_assessment.risk_score == 0.30
        assert result.risk_assessment.risk_level == RiskLevel.LOW
        assert any("external" in f for f in result.risk_assessment.factors)

    def test_high_cost(self, evaluator_allow: PolicyEvaluator) -> None:
        gate = GovernanceGate(evaluator_allow)
        result = gate.evaluate({
            "action": {"type": "read"},
            "cost_usd": 15_000,
        })
        assert result.risk_assessment.risk_score == 0.30
        assert result.risk_assessment.risk_level == RiskLevel.LOW
        assert any("cost" in f for f in result.risk_assessment.factors)

    def test_critical_cost(self, evaluator_allow: PolicyEvaluator) -> None:
        gate = GovernanceGate(evaluator_allow)
        result = gate.evaluate({
            "action": {"type": "read"},
            "cost_usd": 150_000,
        })
        assert result.risk_assessment.risk_score == 0.50
        assert result.risk_assessment.risk_level == RiskLevel.MEDIUM
        assert any("150000" in f or "100000" in f for f in result.risk_assessment.factors)

    def test_pii_sensitivity(self, evaluator_allow: PolicyEvaluator) -> None:
        gate = GovernanceGate(evaluator_allow)
        result = gate.evaluate({
            "action": {"type": "read"},
            "resource": {"sensitivity": "pii"},
        })
        assert result.risk_assessment.risk_score == 0.40
        assert result.risk_assessment.risk_level == RiskLevel.LOW
        assert any("pii" in f for f in result.risk_assessment.factors)

    def test_delete_action(self, evaluator_allow: PolicyEvaluator) -> None:
        gate = GovernanceGate(evaluator_allow)
        result = gate.evaluate({
            "action": {"type": "delete"},
        })
        assert result.risk_assessment.risk_score == 0.20
        assert result.risk_assessment.risk_level == RiskLevel.LOW
        assert any("delete" in f for f in result.risk_assessment.factors)

    def test_suspicious_rate(self, evaluator_allow: PolicyEvaluator) -> None:
        gate = GovernanceGate(evaluator_allow)
        result = gate.evaluate({
            "action": {"type": "read"},
            "rate": {"pattern": "suspicious"},
        })
        assert result.risk_assessment.risk_score == 0.20
        assert result.risk_assessment.risk_level == RiskLevel.LOW
        assert any("suspicious" in f for f in result.risk_assessment.factors)

    def test_combined_risk(self, evaluator_allow: PolicyEvaluator) -> None:
        """Multiple risk factors accumulate, capped at 1.0."""
        gate = GovernanceGate(evaluator_allow)
        result = gate.evaluate({
            "action": {"type": "delete"},
            "agent": {"type": "external"},
            "cost_usd": 150_000,
            "resource": {"sensitivity": "pii"},
            "rate": {"pattern": "suspicious"},
        })
        # 0.30 (external) + 0.50 (critical cost) + 0.40 (pii) + 0.20 (delete) + 0.20 (suspicious) = 1.60 -> 1.0
        assert result.risk_assessment.risk_score == 1.0
        assert result.risk_assessment.risk_level == RiskLevel.CRITICAL
        assert len(result.risk_assessment.factors) == 5

    def test_risk_triggers_deny(self, evaluator_allow: PolicyEvaluator) -> None:
        """Risk score >= 0.75 triggers overall DENY."""
        gate = GovernanceGate(evaluator_allow)
        result = gate.evaluate({
            "action": {"type": "read"},
            "agent": {"type": "external"},
            "cost_usd": 150_000,
            "resource": {"sensitivity": "pii"},
        })
        assert result.risk_assessment.risk_score >= 0.75
        assert result.overall_decision == Effect.DENY

    def test_risk_triggers_escalate(self, evaluator_allow: PolicyEvaluator) -> None:
        """Risk score >= 0.50 but < 0.75 triggers ESCALATE."""
        gate = GovernanceGate(evaluator_allow)
        result = gate.evaluate({
            "action": {"type": "read"},
            "cost_usd": 150_000,  # +0.50
        })
        assert result.risk_assessment.risk_score == 0.50
        assert result.overall_decision == Effect.ESCALATE

    def test_third_party_agent(self, evaluator_allow: PolicyEvaluator) -> None:
        gate = GovernanceGate(evaluator_allow)
        result = gate.evaluate({
            "action": {"type": "read"},
            "agent": {"type": "third_party"},
        })
        assert result.risk_assessment.risk_score == 0.25
        assert result.risk_assessment.risk_level == RiskLevel.LOW

    def test_partner_agent(self, evaluator_allow: PolicyEvaluator) -> None:
        gate = GovernanceGate(evaluator_allow)
        result = gate.evaluate({
            "action": {"type": "read"},
            "agent": {"type": "partner"},
        })
        assert result.risk_assessment.risk_score == 0.15
        assert result.risk_assessment.risk_level == RiskLevel.LOW

    def test_internal_agent_no_risk(self, evaluator_allow: PolicyEvaluator) -> None:
        gate = GovernanceGate(evaluator_allow)
        result = gate.evaluate({
            "action": {"type": "read"},
            "agent": {"type": "internal"},
        })
        assert result.risk_assessment.risk_score == 0.0
        assert result.risk_assessment.risk_level == RiskLevel.NONE

    def test_phi_sensitivity(self, evaluator_allow: PolicyEvaluator) -> None:
        gate = GovernanceGate(evaluator_allow)
        result = gate.evaluate({
            "action": {"type": "read"},
            "resource": {"sensitivity": "phi"},
        })
        assert result.risk_assessment.risk_score == 0.40

    def test_financial_sensitivity(self, evaluator_allow: PolicyEvaluator) -> None:
        gate = GovernanceGate(evaluator_allow)
        result = gate.evaluate({
            "action": {"type": "read"},
            "resource": {"sensitivity": "financial"},
        })
        assert result.risk_assessment.risk_score == 0.30

    def test_modify_action(self, evaluator_allow: PolicyEvaluator) -> None:
        gate = GovernanceGate(evaluator_allow)
        result = gate.evaluate({
            "action": {"type": "modify"},
        })
        assert result.risk_assessment.risk_score == 0.10

    def test_create_action(self, evaluator_allow: PolicyEvaluator) -> None:
        gate = GovernanceGate(evaluator_allow)
        result = gate.evaluate({
            "action": {"type": "create"},
        })
        assert result.risk_assessment.risk_score == 0.05

    def test_cost_boundary_high(self, evaluator_allow: PolicyEvaluator) -> None:
        gate = GovernanceGate(evaluator_allow)
        result = gate.evaluate({
            "action": {"type": "read"},
            "cost_usd": 10_000,
        })
        assert result.risk_assessment.risk_score == 0.30

    def test_cost_boundary_critical(self, evaluator_allow: PolicyEvaluator) -> None:
        gate = GovernanceGate(evaluator_allow)
        result = gate.evaluate({
            "action": {"type": "read"},
            "cost_usd": 100_000,
        })
        assert result.risk_assessment.risk_score == 0.50

    def test_cost_just_below_high(self, evaluator_allow: PolicyEvaluator) -> None:
        gate = GovernanceGate(evaluator_allow)
        result = gate.evaluate({
            "action": {"type": "read"},
            "cost_usd": 9_999,
        })
        assert result.risk_assessment.risk_score == 0.0
        assert not any("cost" in f for f in result.risk_assessment.factors)

    def test_value_usd_alias(self, evaluator_allow: PolicyEvaluator) -> None:
        """value_usd should be used as fallback when cost_usd is absent."""
        gate = GovernanceGate(evaluator_allow)
        result = gate.evaluate({
            "action": {"type": "read"},
            "value_usd": 50_000,
        })
        assert result.risk_assessment.risk_score == 0.30
        assert any("cost" in f for f in result.risk_assessment.factors)

    def test_custom_risk_thresholds(self, evaluator_allow: PolicyEvaluator) -> None:
        """Custom thresholds change the escalation/deny behavior."""
        gate = GovernanceGate(
            evaluator_allow,
            risk_threshold_deny=0.90,
            risk_threshold_escalate=0.80,
        )
        result = gate.evaluate({
            "action": {"type": "read"},
            "cost_usd": 150_000,  # score = 0.50
        })
        assert result.risk_assessment.risk_score == 0.50
        # With default thresholds 0.50 would ESCALATE, but with custom
        # thresholds (deny=0.90, escalate=0.80) 0.50 < 0.80 so ALLOW
        assert result.overall_decision == Effect.ALLOW

    def test_dimension_scores_contains_all_dimensions(
        self, evaluator_allow: PolicyEvaluator
    ) -> None:
        gate = GovernanceGate(evaluator_allow)
        result = gate.evaluate({"action": {"type": "read"}})
        assert "policy" in result.dimension_scores
        assert "risk" in result.dimension_scores
        assert "compliance" in result.dimension_scores
        assert "data" in result.dimension_scores


# ---------------------------------------------------------------------------
# GovernanceGate — Compliance dimension
# ---------------------------------------------------------------------------

class TestGovernanceGateCompliance:
    def test_no_context_no_regulations(
        self, evaluator_allow: PolicyEvaluator
    ) -> None:
        gate = GovernanceGate(evaluator_allow)
        result = gate.evaluate({"action": {"type": "read"}})
        assert result.compliance_check.compliant is True
        assert result.compliance_check.regulations == []
        assert result.compliance_check.violations == []

    def test_gdpr_detected_via_pii(self, evaluator_allow: PolicyEvaluator) -> None:
        gate = GovernanceGate(evaluator_allow)
        result = gate.evaluate({
            "action": {"type": "read"},
            "data": {"contains_pii": True},
        })
        assert "GDPR" in result.compliance_check.regulations
        assert result.compliance_check.compliant is True  # no violations

    def test_gdpr_detected_via_region(self, evaluator_allow: PolicyEvaluator) -> None:
        gate = GovernanceGate(evaluator_allow)
        result = gate.evaluate({
            "action": {"type": "read"},
            "user": {"region": "EU"},
        })
        assert "GDPR" in result.compliance_check.regulations

    def test_hipaa_detected_via_phi(self, evaluator_allow: PolicyEvaluator) -> None:
        gate = GovernanceGate(evaluator_allow)
        result = gate.evaluate({
            "action": {"type": "read"},
            "data": {"contains_phi": True},
        })
        assert "HIPAA" in result.compliance_check.regulations

    def test_sox_detected(self, evaluator_allow: PolicyEvaluator) -> None:
        gate = GovernanceGate(evaluator_allow)
        result = gate.evaluate({
            "action": {"type": "read"},
            "data": {"financial_reporting": True},
        })
        assert "SOX" in result.compliance_check.regulations

    def test_pci_dss_detected(self, evaluator_allow: PolicyEvaluator) -> None:
        gate = GovernanceGate(evaluator_allow)
        result = gate.evaluate({
            "action": {"type": "read"},
            "data": {"contains_payment_data": True},
        })
        assert "PCI-DSS" in result.compliance_check.regulations

    def test_ccpa_detected(self, evaluator_allow: PolicyEvaluator) -> None:
        gate = GovernanceGate(evaluator_allow)
        result = gate.evaluate({
            "action": {"type": "read"},
            "data": {"contains_pii": True},
            "user": {"region": "US-CA"},
        })
        assert "CCPA" in result.compliance_check.regulations
        assert "GDPR" in result.compliance_check.regulations

    def test_explicit_compliance_rule_violation(
        self, evaluator_allow: PolicyEvaluator
    ) -> None:
        gate = GovernanceGate(
            evaluator_allow,
            compliance_rules=[
                {
                    "regulation": "CUSTOM",
                    "condition": lambda ctx: True,
                    "violation_message": "Custom rule violated",
                }
            ],
        )
        result = gate.evaluate({"action": {"type": "read"}})
        assert result.compliance_check.compliant is False
        assert "CUSTOM" in result.compliance_check.regulations
        assert any("Custom rule violated" in v for v in result.compliance_check.violations)
        assert result.overall_decision == Effect.DENY

    def test_explicit_compliance_rule_no_violation(
        self, evaluator_allow: PolicyEvaluator
    ) -> None:
        gate = GovernanceGate(
            evaluator_allow,
            compliance_rules=[
                {
                    "regulation": "CUSTOM",
                    "condition": lambda ctx: False,
                    "violation_message": "Should not trigger",
                }
            ],
        )
        result = gate.evaluate({"action": {"type": "read"}})
        assert result.compliance_check.compliant is True
        assert "CUSTOM" in result.compliance_check.regulations
        assert result.compliance_check.violations == []

    def test_compliance_dedup(self, evaluator_allow: PolicyEvaluator) -> None:
        """Regulations and violations should be de-duplicated."""
        gate = GovernanceGate(
            evaluator_allow,
            compliance_rules=[
                {
                    "regulation": "GDPR",
                    "condition": lambda ctx: True,
                    "violation_message": "Dupe",
                },
                {
                    "regulation": "GDPR",
                    "condition": lambda ctx: True,
                    "violation_message": "Dupe",
                },
            ],
        )
        result = gate.evaluate({
            "action": {"type": "read"},
            "data": {"contains_pii": True},
        })
        assert result.compliance_check.regulations.count("GDPR") == 1
        assert result.compliance_check.violations.count("GDPR: Dupe") == 1


# ---------------------------------------------------------------------------
# GovernanceGate — Permissions dimension
# ---------------------------------------------------------------------------

class TestGovernanceGatePermissions:
    def test_no_permissions_needed(self, evaluator_allow: PolicyEvaluator) -> None:
        gate = GovernanceGate(evaluator_allow)
        result = gate.evaluate({"action": {"type": "read"}})
        assert result.permission_check.permitted is True
        assert result.permission_check.missing_permissions == []

    def test_explicit_permissions_granted(
        self, evaluator_allow: PolicyEvaluator
    ) -> None:
        gate = GovernanceGate(evaluator_allow)
        result = gate.evaluate({
            "action": {"type": "read"},
            "permission": {"required": ["docs:read"]},
            "caller": {"permissions": ["docs:read"]},
        })
        assert result.permission_check.permitted is True
        assert result.permission_check.missing_permissions == []

    def test_explicit_permissions_denied(
        self, evaluator_allow: PolicyEvaluator
    ) -> None:
        gate = GovernanceGate(evaluator_allow)
        result = gate.evaluate({
            "action": {"type": "read"},
            "permission": {"required": ["docs:read", "docs:write"]},
            "caller": {"permissions": ["docs:read"]},
        })
        assert result.permission_check.permitted is False
        assert "docs:write" in result.permission_check.missing_permissions
        assert result.overall_decision == Effect.DENY

    def test_resource_action_derived_permission(
        self, evaluator_allow: PolicyEvaluator
    ) -> None:
        gate = GovernanceGate(evaluator_allow)
        result = gate.evaluate({
            "action": {"type": "read"},
            "resource": {"name": "db/customers"},
            "caller": {"permissions": ["db/customers:read"]},
        })
        assert result.permission_check.permitted is True
        assert result.permission_check.required_permissions == ["db/customers:read"]

    def test_permission_registry(self, evaluator_allow: PolicyEvaluator) -> None:
        gate = GovernanceGate(
            evaluator_allow,
            permission_registry={"db/orders": ["read", "write"]},
        )
        result = gate.evaluate({
            "action": {"type": "read"},
            "resource": {"name": "db/orders"},
        })
        assert result.permission_check.permitted is True
        assert "read" in result.permission_check.granted_permissions

    def test_wildcard_permission(self, evaluator_allow: PolicyEvaluator) -> None:
        gate = GovernanceGate(evaluator_allow)
        result = gate.evaluate({
            "action": {"type": "write"},
            "resource": {"name": "db/customers"},
            "caller": {
                "permissions": [],
                "global_permissions": ["db/customers:*"],
            },
        })
        assert result.permission_check.permitted is True

    def test_admin_override(self, evaluator_allow: PolicyEvaluator) -> None:
        gate = GovernanceGate(evaluator_allow)
        result = gate.evaluate({
            "action": {"type": "delete"},
            "resource": {"name": "db/secrets"},
            "caller": {
                "permissions": [],
                "is_admin": True,
            },
        })
        assert result.permission_check.permitted is True

    def test_global_star_permission(self, evaluator_allow: PolicyEvaluator) -> None:
        gate = GovernanceGate(evaluator_allow)
        result = gate.evaluate({
            "action": {"type": "anything"},
            "resource": {"name": "anything"},
            "caller": {
                "permissions": [],
                "global_permissions": ["*"],
            },
        })
        assert result.permission_check.permitted is True

    def test_missing_single_permission(self, evaluator_allow: PolicyEvaluator) -> None:
        gate = GovernanceGate(evaluator_allow)
        result = gate.evaluate({
            "action": {"type": "delete"},
            "resource": {"name": "db/users"},
            "caller": {"permissions": ["db/users:read"]},
        })
        assert result.permission_check.permitted is False
        assert "db/users:delete" in result.permission_check.missing_permissions

    def test_short_resource_key(self, evaluator_allow: PolicyEvaluator) -> None:
        """resource (not resource.name) should also work as the resource key."""
        gate = GovernanceGate(evaluator_allow)
        result = gate.evaluate({
            "action": {"type": "read"},
            "resource": "simple-key",
            "caller": {"permissions": ["simple-key:read"]},
        })
        assert result.permission_check.permitted is True
        assert result.permission_check.resource == "simple-key"

    def test_short_action_key(self, evaluator_allow: PolicyEvaluator) -> None:
        gate = GovernanceGate(evaluator_allow)
        result = gate.evaluate({
            "action": "read",
            "resource": "simple-key",
            "caller": {"permissions": ["simple-key:read"]},
        })
        assert result.permission_check.permitted is True


# ---------------------------------------------------------------------------
# GovernanceGate — Decision aggregation
# ---------------------------------------------------------------------------

class TestGovernanceGateAggregation:
    def test_all_allow(self, evaluator_allow: PolicyEvaluator) -> None:
        gate = GovernanceGate(evaluator_allow)
        result = gate.evaluate({
            "action": {"type": "read"},
            "caller": {"permissions": ["*"]},
            "caller.is_admin": True,
        })
        assert result.overall_decision == Effect.ALLOW

    def test_compliance_failure_overrides_policy_allow(
        self, evaluator_allow: PolicyEvaluator
    ) -> None:
        gate = GovernanceGate(
            evaluator_allow,
            compliance_rules=[
                {
                    "regulation": "BLOCKER",
                    "condition": lambda ctx: True,
                    "violation_message": "Always blocks",
                }
            ],
        )
        result = gate.evaluate({"action": {"type": "read"}})
        assert result.policy_result.decision == Effect.ALLOW
        assert result.compliance_check.compliant is False
        assert result.overall_decision == Effect.DENY

    def test_permission_failure_overrides_policy_allow(
        self, evaluator_allow: PolicyEvaluator
    ) -> None:
        gate = GovernanceGate(evaluator_allow)
        result = gate.evaluate({
            "action": {"type": "read"},
            "permission": {"required": ["secret:read"]},
            "caller": {"permissions": ["other:read"]},
        })
        assert result.policy_result.decision == Effect.ALLOW
        assert result.permission_check.permitted is False
        assert result.overall_decision == Effect.DENY

    def test_risk_escalate_only(self, evaluator_allow: PolicyEvaluator) -> None:
        gate = GovernanceGate(evaluator_allow)
        result = gate.evaluate({
            "action": {"type": "read"},
            "cost_usd": 75_000,  # score = 0.50 -> ESCALATE
        })
        assert result.overall_decision == Effect.ESCALATE

    def test_risk_deny_trumps_escalate(self, evaluator_allow: PolicyEvaluator) -> None:
        gate = GovernanceGate(evaluator_allow)
        result = gate.evaluate({
            "action": {"type": "read"},
            "cost_usd": 150_000,  # score = 0.50
            "agent": {"type": "external"},  # +0.30
            "resource": {"sensitivity": "pii"},  # +0.40
        })
        assert result.risk_assessment.risk_score == 1.0
        assert result.overall_decision == Effect.DENY

    def test_multiple_failures_still_deny(self, evaluator_allow: PolicyEvaluator) -> None:
        gate = GovernanceGate(
            evaluator_allow,
            compliance_rules=[
                {
                    "regulation": "FAIL",
                    "condition": lambda ctx: True,
                    "violation_message": "fail",
                }
            ],
        )
        result = gate.evaluate({
            "action": {"type": "read"},
            "permission": {"required": ["x:read"]},
            "caller": {"permissions": []},
        })
        assert result.overall_decision == Effect.DENY

    def test_request_id_auto_generated(self, evaluator_allow: PolicyEvaluator) -> None:
        gate = GovernanceGate(evaluator_allow)
        result = gate.evaluate({"action": {"type": "read"}})
        assert result.request_id.startswith("gate-")

    def test_request_id_explicit(self, evaluator_allow: PolicyEvaluator) -> None:
        gate = GovernanceGate(evaluator_allow)
        result = gate.evaluate({"action": {"type": "read"}}, request_id="my-req-42")
        assert result.request_id == "my-req-42"

    def test_timestamp_populated(self, evaluator_allow: PolicyEvaluator) -> None:
        gate = GovernanceGate(evaluator_allow)
        result = gate.evaluate({"action": {"type": "read"}})
        assert result.timestamp_ns > 0

    def test_gate_properties(self, evaluator_allow: PolicyEvaluator) -> None:
        gate = GovernanceGate(evaluator_allow)
        assert gate.policy_evaluator is evaluator_allow
        assert gate.compliance_rules == []

    def test_gate_with_compliance_rules_property(
        self, evaluator_allow: PolicyEvaluator
    ) -> None:
        rules = [{"regulation": "X", "condition": lambda c: False}]
        gate = GovernanceGate(evaluator_allow, compliance_rules=rules)
        assert len(gate.compliance_rules) == 1


# ---------------------------------------------------------------------------
# Integration — All 4 dimensions in one request
# ---------------------------------------------------------------------------

class TestGovernanceGateIntegration:
    def test_full_allow_scenario(self) -> None:
        """Everything passes — should ALLOW."""
        policy = Policy(
            id="allow-read",
            version="1.0",
            name="Allow Read",
            rules=[
                Rule(
                    id="r1",
                    field="action.type",
                    operator=RuleOperator.EQUALS,
                    value="read",
                    effect=Effect.ALLOW,
                )
            ],
            default_effect=Effect.DENY,
        )
        evaluator = PolicyEvaluator([policy])
        gate = GovernanceGate(evaluator)
        result = gate.evaluate({
            "action": {"type": "read"},
            "agent": {"type": "internal"},
            "resource": {"name": "db/public", "sensitivity": "public"},
            "caller": {"permissions": ["db/public:read"]},
        }, request_id="int-001")

        assert result.request_id == "int-001"
        assert result.policy_result.decision == Effect.ALLOW
        assert result.risk_assessment.risk_score == 0.0
        assert result.risk_assessment.risk_level == RiskLevel.NONE
        assert result.compliance_check.compliant is True
        assert result.permission_check.permitted is True
        assert result.overall_decision == Effect.ALLOW
        assert result.dimension_scores["policy"] == 1.0
        assert result.dimension_scores["risk"] == 1.0
        assert result.dimension_scores["compliance"] == 1.0
        assert result.dimension_scores["data"] == 1.0

    def test_full_deny_scenario(self) -> None:
        """Everything fails — should DENY."""
        policy = Policy(
            id="deny-delete",
            version="1.0",
            name="Deny Delete",
            rules=[
                Rule(
                    id="r1",
                    field="action.type",
                    operator=RuleOperator.EQUALS,
                    value="delete",
                    effect=Effect.DENY,
                )
            ],
            default_effect=Effect.ALLOW,
        )
        evaluator = PolicyEvaluator([policy])
        gate = GovernanceGate(
            evaluator,
            compliance_rules=[
                {
                    "regulation": "GDPR",
                    "condition": lambda ctx: True,
                    "violation_message": "No consent",
                }
            ],
        )
        result = gate.evaluate({
            "action": {"type": "delete"},
            "agent": {"type": "external"},
            "cost_usd": 200_000,
            "resource": {"name": "db/customers", "sensitivity": "pii"},
            "data": {"contains_pii": True},
            "caller": {"permissions": []},
        }, request_id="int-002")

        assert result.overall_decision == Effect.DENY
        assert result.policy_result.decision == Effect.DENY
        assert result.risk_assessment.risk_level == RiskLevel.CRITICAL
        assert result.risk_assessment.risk_score == 1.0
        assert result.compliance_check.compliant is False
        assert result.permission_check.permitted is False
        assert result.dimension_scores["policy"] == 0.0
        assert result.dimension_scores["risk"] == 0.0
        assert result.dimension_scores["compliance"] == 0.0
        assert result.dimension_scores["data"] == 0.0

    def test_mixed_scenario_escalate(self) -> None:
        """Policy allows, risk is medium — should ESCALATE."""
        policy = Policy(
            id="allow-all",
            version="1.0",
            name="Allow All",
            rules=[
                Rule(
                    id="r1",
                    field="action.type",
                    operator=RuleOperator.ALWAYS,
                    effect=Effect.ALLOW,
                )
            ],
            default_effect=Effect.DENY,
        )
        evaluator = PolicyEvaluator([policy])
        gate = GovernanceGate(evaluator)
        result = gate.evaluate({
            "action": {"type": "modify"},
            "agent": {"type": "partner"},
            "cost_usd": 50_000,
            "resource": {"name": "db/internal", "sensitivity": "internal"},
            "caller": {"permissions": ["db/internal:modify"]},
        }, request_id="int-003")

        # policy=ALLOW, risk=0.15(partner)+0.30(50k)+0.10(internal)+0.10(modify)=0.65 -> HIGH
        # risk score 0.65 >= escalate_threshold(0.50) -> ESCALATE
        assert result.policy_result.decision == Effect.ALLOW
        assert result.risk_assessment.risk_score == 0.65
        assert result.risk_assessment.risk_level == RiskLevel.HIGH
        assert result.compliance_check.compliant is True
        assert result.permission_check.permitted is True
        assert result.overall_decision == Effect.ESCALATE

    def test_explicit_permissions_trump_registry(
        self, evaluator_allow: PolicyEvaluator
    ) -> None:
        """caller.permissions in context takes precedence over permission_registry."""
        gate = GovernanceGate(
            evaluator_allow,
            permission_registry={"db/users": ["read"]},  # no write here
        )
        result = gate.evaluate({
            "action": {"type": "write"},
            "resource": {"name": "db/users"},
            "caller": {"permissions": ["db/users:write"]},  # explicit write
        })
        assert result.permission_check.permitted is True

    def test_combined_gdpr_hipaa_detection(self, evaluator_allow: PolicyEvaluator) -> None:
        gate = GovernanceGate(evaluator_allow)
        result = gate.evaluate({
            "action": {"type": "read"},
            "data": {"contains_pii": True, "contains_phi": True},
            "user": {"region": "EU"},
        })
        assert "GDPR" in result.compliance_check.regulations
        assert "HIPAA" in result.compliance_check.regulations
        assert result.compliance_check.compliant is True
