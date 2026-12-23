"""
Enforcement Layer Types — Decision and ticket data models.
"""

from dataclasses import dataclass, field
from typing import Dict, Any, Optional, Callable
from enum import Enum

from ai_governance.policy.types import EvaluationResult


class EnforcementAction(str, Enum):
    """Actions the enforcement layer can take."""
    ALLOW = "allow"
    BLOCK = "block"
    ESCALATE = "escalate"


@dataclass(frozen=True)
class EnforcementDecision:
    """Final enforcement decision linking evaluation to action."""
    action: EnforcementAction
    evaluation_result: EvaluationResult
    reason: str = ""
    escalation_recipient: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class ExecutionTicket:
    """Time-bound permit granted when an action is ALLOWed."""
    ticket_id: str
    evaluation_id: str
    granted_at_ns: int
    expires_at_ns: int
    constraints: Dict[str, Any] = field(default_factory=dict)
