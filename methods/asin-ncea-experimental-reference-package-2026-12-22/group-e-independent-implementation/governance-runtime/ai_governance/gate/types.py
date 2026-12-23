"""
Governance Gate Types — Data models for the 4-dimension governance gate.

Four evaluation dimensions:
  1. POLICY      — Rule-based policy evaluation (existing engine)
  2. RISK        — Contextual risk scoring
  3. COMPLIANCE  — Regulatory compliance checks
  4. DATA        — Data access permission checks
"""

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional
from enum import Enum

from ai_governance.policy.types import EvaluationResult, Effect


class GateDimension(str, Enum):
    """Four evaluation dimensions of the governance gate."""
    POLICY = "policy"
    RISK = "risk"
    COMPLIANCE = "compliance"
    DATA = "data"


class RiskLevel(str, Enum):
    """Discrete risk levels derived from a 0.0-1.0 risk score."""
    NONE = "none"
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


@dataclass(frozen=True)
class RiskAssessment:
    """Risk & Context evaluation result.

    Attributes:
        dimension: Always GateDimension.RISK.
        risk_level: Discrete risk level derived from risk_score.
        risk_score: Continuous score from 0.0 (safe) to 1.0 (critical).
        factors: Human-readable list of factors that contributed to the score,
                 e.g. ["cost_usd > 10000", "external_agent", "sensitive_resource"].
    """
    dimension: GateDimension = GateDimension.RISK
    risk_level: RiskLevel = RiskLevel.NONE
    risk_score: float = 0.0
    factors: List[str] = field(default_factory=list)


@dataclass(frozen=True)
class ComplianceCheck:
    """Compliance evaluation result.

    Attributes:
        dimension: Always GateDimension.COMPLIANCE.
        compliant: True if no violations were found.
        regulations: List of applicable regulations checked,
                     e.g. ["GDPR", "SOX", "HIPAA"].
        violations: List of specific violation messages.
    """
    dimension: GateDimension = GateDimension.COMPLIANCE
    compliant: bool = True
    regulations: List[str] = field(default_factory=list)
    violations: List[str] = field(default_factory=list)


@dataclass(frozen=True)
class PermissionCheck:
    """Data & Permissions evaluation result.

    Attributes:
        dimension: Always GateDimension.DATA.
        permitted: True if all required permissions are granted.
        resource: The resource being accessed, e.g. "db/customers".
        required_permissions: Permissions needed for the action.
        granted_permissions: Permissions the caller actually has.
        missing_permissions: Set difference required \u2212 granted.
    """
    dimension: GateDimension = GateDimension.DATA
    permitted: bool = True
    resource: str = ""
    required_permissions: List[str] = field(default_factory=list)
    granted_permissions: List[str] = field(default_factory=list)
    missing_permissions: List[str] = field(default_factory=list)


@dataclass(frozen=True)
class GateResult:
    """Result of evaluating all four gate dimensions.

    Attributes:
        request_id: Unique identifier for the request.
        policy_result: Outcome of the Policy & Rules dimension.
        risk_assessment: Outcome of the Risk & Context dimension.
        compliance_check: Outcome of the Compliance dimension.
        permission_check: Outcome of the Data & Permissions dimension.
        overall_decision: Aggregated decision — DENY if any dimension fails,
                          otherwise the strongest individual decision.
        dimension_scores: Per-dimension normalised score (0.0-1.0).
        timestamp_ns: Evaluation timestamp in nanoseconds.
    """
    request_id: str
    policy_result: EvaluationResult
    risk_assessment: RiskAssessment
    compliance_check: ComplianceCheck
    permission_check: PermissionCheck
    overall_decision: Effect
    dimension_scores: Dict[str, float]
    timestamp_ns: int
