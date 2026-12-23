"""
Governance Gate Engine — 4-dimension evaluation engine.

Evaluates every request across Policy, Risk, Compliance, and Data dimensions.
A request must pass ALL dimensions to be ALLOWed.
"""

import time
from typing import Any, Callable, Dict, List, Optional, Set

from ai_governance.policy.types import Effect, EvaluationResult
from ai_governance.policy.evaluator import PolicyEvaluator

from .types import (
    ComplianceCheck,
    GateDimension,
    GateResult,
    PermissionCheck,
    RiskAssessment,
    RiskLevel,
)

# ---------------------------------------------------------------------------
# Risk-scoring constants
# ---------------------------------------------------------------------------

# Agent trust level
_AGENT_TRUST_SCORES: Dict[str, float] = {
    "external": 0.30,
    "third_party": 0.25,
    "partner": 0.15,
    "internal": 0.0,
    "trusted": 0.0,
}

# Cost / value thresholds
_COST_HIGH_THRESHOLD: float = 10_000.0
_COST_CRITICAL_THRESHOLD: float = 100_000.0
_COST_HIGH_SCORE: float = 0.30
_COST_CRITICAL_SCORE: float = 0.50

# Resource sensitivity
_SENSITIVITY_SCORES: Dict[str, float] = {
    "pii": 0.40,
    "phi": 0.40,
    "financial": 0.30,
    "confidential": 0.25,
    "internal": 0.10,
    "public": 0.0,
}

# Action type risk
_ACTION_RISK_SCORES: Dict[str, float] = {
    "delete": 0.20,
    "modify": 0.10,
    "create": 0.05,
    "read": 0.0,
}

# Rate / pattern risk
_SUSPICIOUS_RATE_SCORE: float = 0.20

# Compliance regulations that can be auto-detected from context
_DETECTABLE_REGULATIONS: Dict[str, Callable[[Dict[str, Any]], bool]] = {
    "GDPR": lambda ctx: bool(
        _ctx_get(ctx, "data.contains_pii", False)
        or _ctx_get(ctx, "user.region", "") in ("EU", "EEA", "europe")
    ),
    "HIPAA": lambda ctx: bool(
        _ctx_get(ctx, "data.contains_phi", False)
        or _ctx_get(ctx, "data.healthcare_related", False)
    ),
    "SOX": lambda ctx: bool(
        _ctx_get(ctx, "data.financial_reporting", False)
        or _ctx_get(ctx, "action.financial", False)
    ),
    "PCI-DSS": lambda ctx: bool(
        _ctx_get(ctx, "data.contains_payment_data", False)
        or _ctx_get(ctx, "resource.type", "") == "payment_system"
    ),
    "CCPA": lambda ctx: bool(
        _ctx_get(ctx, "data.contains_pii", False)
        and _ctx_get(ctx, "user.region", "") in ("US-CA", "California", "CA")
    ),
}

# Maximum risk score (cap)
_MAX_RISK_SCORE: float = 1.0


# ---------------------------------------------------------------------------
# Helper functions
# ---------------------------------------------------------------------------

def _ctx_get(context: Dict[str, Any], dot_path: str, default: Any = None) -> Any:
    """Safely resolve a dot-notation path from a nested dictionary."""
    parts = dot_path.split(".")
    current: Any = context
    for part in parts:
        if isinstance(current, dict) and part in current:
            current = current[part]
        else:
            return default
    return current if current is not None else default


def _risk_level_from_score(score: float) -> RiskLevel:
    """Map a 0.0-1.0 risk score to a discrete RiskLevel."""
    if score <= 0.0:
        return RiskLevel.NONE
    if score < 0.25:
        return RiskLevel.LOW
    if score < 0.50:
        return RiskLevel.MEDIUM
    if score < 0.75:
        return RiskLevel.HIGH
    return RiskLevel.CRITICAL


def _coerce_str_list(value: Any) -> List[str]:
    """Coerce a value to a list of strings."""
    if isinstance(value, str):
        return [value]
    if isinstance(value, (list, tuple, set)):
        return [str(v) for v in value]
    return []


def _coerce_str(value: Any) -> str:
    """Coerce a value to a string, returning empty string for None."""
    return str(value) if value is not None else ""


# ---------------------------------------------------------------------------
# Governance Gate
# ---------------------------------------------------------------------------

class GovernanceGate:
    """Multi-dimensional governance gate.

    Evaluates every request across 4 dimensions:
      1. POLICY:    Existing rule-based evaluation (PolicyEvaluator)
      2. RISK:      Contextual risk scoring
      3. COMPLIANCE: Regulatory compliance checks
      4. DATA:      Resource permission checks

    A request must pass ALL dimensions to be ALLOWed.  If any dimension
    produces DENY, the overall decision is DENY.  If no dimension
    produces DENY but at least one produces ESCALATE, the overall
    decision is ESCALATE.  Otherwise the decision is ALLOW.
    """

    def __init__(
        self,
        policy_evaluator: PolicyEvaluator,
        compliance_rules: Optional[List[Dict[str, Any]]] = None,
        permission_registry: Optional[Dict[str, List[str]]] = None,
        risk_threshold_deny: float = 0.75,
        risk_threshold_escalate: float = 0.50,
    ) -> None:
        """Initialise the governance gate.

        Args:
            policy_evaluator: The existing PolicyEvaluator instance.
            compliance_rules: Optional list of compliance rule dicts,
                each with keys: ``regulation`` (str), ``condition`` (callable),
                ``violation_message`` (str).
            permission_registry: Optional mapping of resource -> list of
                granted permissions for the current caller.
            risk_threshold_deny: Risk score at or above which the overall
                decision becomes DENY.
            risk_threshold_escalate: Risk score at or above which the
                overall decision becomes ESCALATE (if below deny threshold).
        """
        self._policy_evaluator: PolicyEvaluator = policy_evaluator
        self._compliance_rules: List[Dict[str, Any]] = compliance_rules or []
        self._permission_registry: Dict[str, List[str]] = permission_registry or {}
        self._risk_threshold_deny: float = risk_threshold_deny
        self._risk_threshold_escalate: float = risk_threshold_escalate

    @property
    def policy_evaluator(self) -> PolicyEvaluator:
        """Read-only access to the policy evaluator."""
        return self._policy_evaluator

    @property
    def compliance_rules(self) -> List[Dict[str, Any]]:
        """Read-only access to compliance rules."""
        return list(self._compliance_rules)

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def evaluate(
        self,
        context: Dict[str, Any],
        request_id: str = "",
    ) -> GateResult:
        """Evaluate the request across all 4 dimensions.

        Args:
            context: Dictionary describing the action request.
            request_id: Optional unique identifier for the request.

        Returns:
            GateResult containing per-dimension outcomes and an aggregated
            overall decision.
        """
        timestamp_ns: int = time.time_ns()

        # 1. POLICY dimension (existing engine)
        policy_result: EvaluationResult = self._policy_evaluator.evaluate(context)

        # 2. RISK dimension
        risk_assessment: RiskAssessment = self._assess_risk(context)

        # 3. COMPLIANCE dimension
        compliance_check: ComplianceCheck = self._check_compliance(context)

        # 4. DATA / PERMISSIONS dimension
        permission_check: PermissionCheck = self._check_permissions(context)

        # Aggregate scores
        dimension_scores: Dict[str, float] = {
            GateDimension.POLICY.value: self._score_policy(policy_result),
            GateDimension.RISK.value: 1.0 - min(risk_assessment.risk_score, 1.0),
            GateDimension.COMPLIANCE.value: 1.0 if compliance_check.compliant else 0.0,
            GateDimension.DATA.value: 1.0 if permission_check.permitted else 0.0,
        }

        # Aggregate overall decision
        overall_decision: Effect = self._aggregate_decision(
            policy_result=policy_result,
            risk_assessment=risk_assessment,
            compliance_check=compliance_check,
            permission_check=permission_check,
            dimension_scores=dimension_scores,
        )

        if not request_id:
            request_id = f"gate-{timestamp_ns}"

        return GateResult(
            request_id=request_id,
            policy_result=policy_result,
            risk_assessment=risk_assessment,
            compliance_check=compliance_check,
            permission_check=permission_check,
            overall_decision=overall_decision,
            dimension_scores=dimension_scores,
            timestamp_ns=timestamp_ns,
        )

    # ------------------------------------------------------------------
    # Dimension 1: POLICY (scoring helper)
    # ------------------------------------------------------------------

    @staticmethod
    def _score_policy(policy_result: EvaluationResult) -> float:
        """Convert a policy EvaluationResult to a 0.0-1.0 score.

        ALLOW  -> 1.0
        ESCALATE -> 0.5
        DENY   -> 0.0
        """
        if policy_result.decision == Effect.ALLOW:
            return 1.0
        if policy_result.decision == Effect.ESCALATE:
            return 0.5
        return 0.0

    # ------------------------------------------------------------------
    # Dimension 2: RISK
    # ------------------------------------------------------------------

    def _assess_risk(self, context: Dict[str, Any]) -> RiskAssessment:
        """Score risk based on contextual factors.

        Scoring factors:
        - Agent trust level: external=+0.3, third_party=+0.25, partner=+0.15,
          internal=+0.0, trusted=+0.0
        - Cost / value: >$10k=+0.3, >$100k=+0.5
        - Resource sensitivity: pii=+0.4, phi=+0.4, financial=+0.3,
          confidential=+0.25, internal=+0.1, public=+0.0
        - Action type: delete=+0.2, modify=+0.1, create=+0.05, read=+0.0
        - Rate pattern: suspicious=+0.2

        The total score is capped at 1.0.

        Args:
            context: Dictionary describing the action request.

        Returns:
            RiskAssessment with the computed score and contributing factors.
        """
        factors: List[str] = []
        score: float = 0.0

        # 1. Agent trust level
        agent_type: str = _coerce_str(_ctx_get(context, "agent.type", "")).lower()
        if agent_type in _AGENT_TRUST_SCORES:
            agent_score: float = _AGENT_TRUST_SCORES[agent_type]
            if agent_score > 0.0:
                score += agent_score
                factors.append(f"agent.type={agent_type} (+{agent_score:.2f})")

        # 2. Cost / value
        cost: float = 0.0
        cost_raw = _ctx_get(context, "cost_usd", _ctx_get(context, "value_usd", 0))
        try:
            cost = float(cost_raw)  # type: ignore[arg-type]
        except (TypeError, ValueError):
            cost = 0.0

        if cost >= _COST_CRITICAL_THRESHOLD:
            score += _COST_CRITICAL_SCORE
            factors.append(f"cost_usd >= {_COST_CRITICAL_THRESHOLD} (+{_COST_CRITICAL_SCORE:.2f})")
        elif cost >= _COST_HIGH_THRESHOLD:
            score += _COST_HIGH_SCORE
            factors.append(f"cost_usd >= {_COST_HIGH_THRESHOLD} (+{_COST_HIGH_SCORE:.2f})")

        # 3. Resource sensitivity
        sensitivity: str = _coerce_str(_ctx_get(context, "resource.sensitivity", "")).lower()
        if sensitivity in _SENSITIVITY_SCORES:
            sens_score: float = _SENSITIVITY_SCORES[sensitivity]
            if sens_score > 0.0:
                score += sens_score
                factors.append(f"resource.sensitivity={sensitivity} (+{sens_score:.2f})")

        # 4. Action type
        action: str = _coerce_str(_ctx_get(context, "action.type", "")).lower()
        if action in _ACTION_RISK_SCORES:
            action_score: float = _ACTION_RISK_SCORES[action]
            if action_score > 0.0:
                score += action_score
                factors.append(f"action.type={action} (+{action_score:.2f})")

        # 5. Rate / pattern
        rate_pattern: str = _coerce_str(_ctx_get(context, "rate.pattern", "")).lower()
        if rate_pattern == "suspicious":
            score += _SUSPICIOUS_RATE_SCORE
            factors.append(f"rate.pattern=suspicious (+{_SUSPICIOUS_RATE_SCORE:.2f})")

        score = min(score, _MAX_RISK_SCORE)
        risk_level: RiskLevel = _risk_level_from_score(score)

        return RiskAssessment(
            dimension=GateDimension.RISK,
            risk_level=risk_level,
            risk_score=round(score, 4),
            factors=factors,
        )

    # ------------------------------------------------------------------
    # Dimension 3: COMPLIANCE
    # ------------------------------------------------------------------

    def _check_compliance(self, context: Dict[str, Any]) -> ComplianceCheck:
        """Check regulatory compliance based on context.

        Auto-detects applicable regulations from context fields such as
        ``data.contains_pii``, ``user.region``, ``data.contains_phi``, etc.

        Args:
            context: Dictionary describing the action request.

        Returns:
            ComplianceCheck with detected regulations and any violations.
        """
        regulations: List[str] = []
        violations: List[str] = []

        # Auto-detect applicable regulations
        for reg_name, detector in _DETECTABLE_REGULATIONS.items():
            try:
                if detector(context):
                    regulations.append(reg_name)
            except Exception:
                # A mis-behaving detector must not crash the gate
                continue

        # Run explicit compliance rules (if configured)
        for rule in self._compliance_rules:
            reg_name: str = _coerce_str(rule.get("regulation", ""))
            condition: Any = rule.get("condition")
            violation_msg: str = _coerce_str(rule.get("violation_message", ""))

            if reg_name and reg_name not in regulations:
                regulations.append(reg_name)

            if callable(condition):
                try:
                    if condition(context):
                        if violation_msg:
                            violations.append(f"{reg_name}: {violation_msg}")
                        else:
                            violations.append(f"{reg_name}: violation detected")
                except Exception:
                    continue
            elif condition is True:
                if violation_msg:
                    violations.append(f"{reg_name}: {violation_msg}")
                else:
                    violations.append(f"{reg_name}: violation detected")

        # De-duplicate while preserving order
        seen_regs: Set[str] = set()
        unique_regs: List[str] = []
        for r in regulations:
            if r not in seen_regs:
                seen_regs.add(r)
                unique_regs.append(r)

        seen_violations: Set[str] = set()
        unique_violations: List[str] = []
        for v in violations:
            if v not in seen_violations:
                seen_violations.add(v)
                unique_violations.append(v)

        return ComplianceCheck(
            dimension=GateDimension.COMPLIANCE,
            compliant=len(unique_violations) == 0,
            regulations=unique_regs,
            violations=unique_violations,
        )

    # ------------------------------------------------------------------
    # Dimension 4: DATA / PERMISSIONS
    # ------------------------------------------------------------------

    def _check_permissions(self, context: Dict[str, Any]) -> PermissionCheck:
        """Check data access permissions.

        Compares required permissions for the requested resource/action
        against the permissions granted to the caller.

        Args:
            context: Dictionary describing the action request.  Expected keys:
                - ``resource.name`` or ``resource``: the target resource
                - ``action.type`` or ``action``: the action being attempted
                - ``caller.permissions``: list of granted permissions

        Returns:
            PermissionCheck with required vs granted comparison.
        """
        # Resolve resource
        resource: str = _coerce_str(
            _ctx_get(context, "resource.name", _ctx_get(context, "resource", ""))
        )

        # Resolve action
        action: str = _coerce_str(
            _ctx_get(context, "action.type", _ctx_get(context, "action", ""))
        )

        # Determine required permissions
        required: List[str] = []

        # If context explicitly provides required_permissions, use them
        explicit_required: Any = _ctx_get(context, "permission.required", None)
        if explicit_required is not None:
            required = _coerce_str_list(explicit_required)
        elif resource and action:
            # Derive required permissions from resource + action
            required = [f"{resource}:{action}"]

        # Determine granted permissions
        granted: List[str] = []
        explicit_granted: Any = _ctx_get(context, "caller.permissions", None)
        if explicit_granted is not None:
            granted = _coerce_str_list(explicit_granted)
        elif resource in self._permission_registry:
            granted = list(self._permission_registry.get(resource, []))

        # Also check wildcard / global permissions
        wildcard_perms: List[str] = _coerce_str_list(
            _ctx_get(context, "caller.global_permissions", [])
        )
        granted_set: Set[str] = set(granted + wildcard_perms)

        # Check admin / superuser override
        is_admin: bool = bool(_ctx_get(context, "caller.is_admin", False))
        if is_admin:
            granted_set.add("admin:*")
            granted_set.add("*")

        # Compute missing permissions
        required_set: Set[str] = set(required)
        missing: List[str] = sorted(required_set - granted_set)

        # Check for wildcard grants that cover the required permissions
        if not is_admin:
            for gp in granted_set:
                if gp.endswith(":*"):
                    prefix: str = gp[:-2]
                    missing = [m for m in missing if not m.startswith(prefix + ":")]
                elif gp == "*":
                    missing = []
                    break

        permitted: bool = len(missing) == 0

        return PermissionCheck(
            dimension=GateDimension.DATA,
            permitted=permitted,
            resource=resource,
            required_permissions=sorted(required),
            granted_permissions=sorted(granted_set),
            missing_permissions=missing,
        )

    # ------------------------------------------------------------------
    # Decision aggregation
    # ------------------------------------------------------------------

    def _aggregate_decision(
        self,
        *,
        policy_result: EvaluationResult,
        risk_assessment: RiskAssessment,
        compliance_check: ComplianceCheck,
        permission_check: PermissionCheck,
        dimension_scores: Dict[str, float],
    ) -> Effect:
        """Aggregate per-dimension outcomes into a single overall decision.

        Logic:
        - DENY   if policy says DENY.
        - DENY   if risk_score >= risk_threshold_deny.
        - DENY   if compliance has violations.
        - DENY   if permissions are missing.
        - ESCALATE if policy says ESCALATE.
        - ESCALATE if risk_score >= risk_threshold_escalate.
        - ALLOW  otherwise.

        Returns:
            The aggregated Effect.
        """
        # Policy dimension
        if policy_result.decision == Effect.DENY:
            return Effect.DENY
        if policy_result.decision == Effect.ESCALATE:
            pass  # may still be overridden by a DENY from another dimension

        # Risk dimension
        if risk_assessment.risk_score >= self._risk_threshold_deny:
            return Effect.DENY
        if risk_assessment.risk_score >= self._risk_threshold_escalate:
            pass  # may still be overridden by a DENY from another dimension

        # Compliance dimension
        if not compliance_check.compliant:
            return Effect.DENY

        # Data / Permissions dimension
        if not permission_check.permitted:
            return Effect.DENY

        # No denials — check for escalations
        if policy_result.decision == Effect.ESCALATE:
            return Effect.ESCALATE
        if risk_assessment.risk_score >= self._risk_threshold_escalate:
            return Effect.ESCALATE

        return Effect.ALLOW
