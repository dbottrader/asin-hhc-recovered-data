"""
Enforcement Engine — Converts evaluation results to allow/block/escalate decisions.
"""

import time
import uuid
from typing import Any, Callable, Dict, Optional

from ai_governance.policy.types import EvaluationResult, Effect
from .types import EnforcementAction, EnforcementDecision, ExecutionTicket


class EnforcementEngine:
    """Converts policy evaluation results into enforcement decisions.

    Deterministic mapping: ALLOW→ALLOW, DENY→BLOCK, ESCALATE→ESCALATE.
    """

    def __init__(
        self,
        escalation_handler: Optional[Callable[[EnforcementDecision], None]] = None,
        ticket_ttl_ms: int = 300_000,
    ):
        """Initialize the enforcement engine.

        Args:
            escalation_handler: Optional callback for ESCALATE decisions.
            ticket_ttl_ms: Ticket time-to-live in milliseconds (default 5 min).
        """
        if ticket_ttl_ms <= 0:
            raise ValueError(f"ticket_ttl_ms must be positive, got {ticket_ttl_ms}")
        self._escalation_handler = escalation_handler
        self._ticket_ttl_ms = ticket_ttl_ms

    def decide(self, evaluation_result: EvaluationResult) -> EnforcementDecision:
        """Convert an evaluation result to an enforcement decision.

        Mapping:
            Effect.ALLOW    → EnforcementAction.ALLOW
            Effect.DENY     → EnforcementAction.BLOCK
            Effect.ESCALATE → EnforcementAction.ESCALATE

        Args:
            evaluation_result: Result from PolicyEvaluator.

        Returns:
            EnforcementDecision with the appropriate action.
        """
        effect = evaluation_result.decision

        if effect == Effect.ALLOW:
            action = EnforcementAction.ALLOW
            reason = f"Policy '{evaluation_result.policy_id}' allowed the action."
        elif effect == Effect.ESCALATE:
            action = EnforcementAction.ESCALATE
            reason = f"Policy '{evaluation_result.policy_id}' requires human escalation."
        else:
            action = EnforcementAction.BLOCK
            reason = f"Policy '{evaluation_result.policy_id}' denied the action."

        decision = EnforcementDecision(
            action=action,
            evaluation_result=evaluation_result,
            reason=reason,
        )

        if action == EnforcementAction.ESCALATE and self._escalation_handler:
            self._escalation_handler(decision)

        return decision

    def issue_ticket(self, decision: EnforcementDecision) -> Optional[ExecutionTicket]:
        """Issue an execution ticket for ALLOW decisions.

        Args:
            decision: Enforcement decision.

        Returns:
            ExecutionTicket if action is ALLOW, None otherwise.
        """
        if decision.action != EnforcementAction.ALLOW:
            return None

        granted_at_ns = time.time_ns()
        expires_at_ns = granted_at_ns + (self._ticket_ttl_ms * 1_000_000)

        return ExecutionTicket(
            ticket_id=str(uuid.uuid4()),
            evaluation_id=decision.evaluation_result.evaluation_id,
            granted_at_ns=granted_at_ns,
            expires_at_ns=expires_at_ns,
            constraints=decision.metadata.get("constraints", {}),
        )

    def validate_ticket(
        self,
        ticket: ExecutionTicket,
        at_ns: Optional[int] = None
    ) -> bool:
        """Check if a ticket is still valid (not expired).

        Args:
            ticket: Execution ticket to validate.
            at_ns: Optional timestamp override for testing.

        Returns:
            True if the ticket has not expired.
        """
        if at_ns is None:
            at_ns = time.time_ns()
        return at_ns < ticket.expires_at_ns
