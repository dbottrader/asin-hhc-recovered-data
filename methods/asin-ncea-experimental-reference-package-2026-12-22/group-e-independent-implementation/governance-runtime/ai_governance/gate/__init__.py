"""Governance Gate — 4-dimension policy evaluation gate.

Dimensions:
  POLICY     — Rule-based policy evaluation (existing engine)
  RISK       — Contextual risk scoring
  COMPLIANCE — Regulatory compliance checks
  DATA       — Data access permission checks
"""

from .types import (
    ComplianceCheck,
    GateDimension,
    GateResult,
    PermissionCheck,
    RiskAssessment,
    RiskLevel,
)
from .engine import GovernanceGate

__all__ = [
    # Types
    "GateDimension",
    "RiskLevel",
    "RiskAssessment",
    "ComplianceCheck",
    "PermissionCheck",
    "GateResult",
    # Engine
    "GovernanceGate",
]
