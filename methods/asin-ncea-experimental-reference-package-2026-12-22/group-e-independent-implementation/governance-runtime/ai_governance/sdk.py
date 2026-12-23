"""
AI Governance SDK — Unified facade over all four primitives.

Typical usage:
    rt = GovernanceRuntime(policies=[...])
    result = rt.evaluate(context)
    decision = rt.enforce(result)
    receipt = rt.issue_receipt(decision)
    report = rt.replay(receipt)  # Verify
"""

import time
from typing import Any, Callable, Dict, List, Optional

from ai_governance.policy.types import Policy, EvaluationResult
from ai_governance.policy.evaluator import PolicyEvaluator
from ai_governance.enforcement.types import EnforcementDecision, ExecutionTicket
from ai_governance.enforcement.engine import EnforcementEngine
from ai_governance.receipt.types import Receipt
from ai_governance.receipt.engine import ReceiptEngine
from ai_governance.receipt.chain import ReceiptChainManager
from ai_governance.replay.types import ReplayReport
from ai_governance.replay.engine import ReplayEngine


class EnforcementError(Exception):
    """Raised when an action is blocked by governance."""

    def __init__(self, message: str, decision: EnforcementDecision):
        super().__init__(message)
        self.decision = decision


class GovernanceRuntime:
    """Unified governance runtime exposing all four primitives.

    1. Evaluate — Deterministic policy evaluation.
    2. Enforce — Allow or block execution.
    3. Issue Receipt — Generate tamper-evident record.
    4. Replay — Deterministically reconstruct the decision.
    """

    def __init__(
        self,
        policies: List[Policy],
        escalation_handler: Optional[Callable[[EnforcementDecision], None]] = None,
        chain_storage: Optional[str] = None,
        ticket_ttl_ms: int = 300_000,
    ):
        """Initialize the governance runtime.

        Args:
            policies: List of policies to enforce, in priority order.
            escalation_handler: Optional callback for ESCALATE decisions.
            chain_storage: Optional file path for receipt chain persistence.
            ticket_ttl_ms: Execution ticket TTL in milliseconds.
        """
        self._policies = list(policies)
        self._evaluator = PolicyEvaluator(policies)
        self._enforcement = EnforcementEngine(
            escalation_handler=escalation_handler,
            ticket_ttl_ms=ticket_ttl_ms,
        )
        self._receipt_engine = ReceiptEngine()
        self._chain_manager = ReceiptChainManager(storage_path=chain_storage)

        # Policy source for replay: look up in loaded policies
        def _policy_source(pid: str, version: str) -> Optional[Policy]:
            for p in self._policies:
                if p.id == pid and p.version == version:
                    return p
            return None

        self._replay_engine = ReplayEngine(policy_source=_policy_source)

    # ── Primitive 1: Evaluate ──

    def evaluate(self, context: Dict[str, Any]) -> EvaluationResult:
        """Evaluate policies against a context.

        Args:
            context: Dictionary describing the action request.

        Returns:
            EvaluationResult with the decision.
        """
        return self._evaluator.evaluate(context)

    def evaluate_all(self, context: Dict[str, Any]) -> List[EvaluationResult]:
        """Evaluate all policies individually.

        Args:
            context: Dictionary describing the action request.

        Returns:
            List of per-policy EvaluationResult.
        """
        return self._evaluator.evaluate_all(context)

    # ── Primitive 2: Enforce ──

    def enforce(self, evaluation_result: EvaluationResult) -> EnforcementDecision:
        """Convert evaluation to enforcement action.

        Args:
            evaluation_result: Result from evaluate().

        Returns:
            EnforcementDecision with allow/block/escalate.
        """
        return self._enforcement.decide(evaluation_result)

    def issue_ticket(self, decision: EnforcementDecision) -> Optional[ExecutionTicket]:
        """Issue an execution ticket for ALLOW decisions.

        Args:
            decision: Enforcement decision.

        Returns:
            ExecutionTicket if allowed, None otherwise.
        """
        return self._enforcement.issue_ticket(decision)

    # ── Primitive 3: Issue Receipt ──

    def issue_receipt(self, decision: EnforcementDecision) -> Receipt:
        """Generate a tamper-evident receipt for a decision.

        Automatically appends to the receipt chain.

        Args:
            decision: Enforcement decision to receipt.

        Returns:
            Receipt with cryptographic hash.
        """
        receipt = self._receipt_engine.issue(decision)
        return self._chain_manager.append(receipt)

    def verify_receipt(self, receipt: Receipt) -> bool:
        """Verify a receipt's cryptographic integrity.

        Args:
            receipt: Receipt to verify.

        Returns:
            True if the receipt is valid.
        """
        return self._receipt_engine.verify(receipt)

    # ── Primitive 4: Replay ──

    def replay(
        self,
        receipt: Receipt,
        full_context: Optional[Dict[str, Any]] = None,
    ) -> ReplayReport:
        """Deterministically replay a decision from a receipt.

        Args:
            receipt: Receipt to replay.
            full_context: Optional full context override.

        Returns:
            ReplayReport with fidelity score and verification status.
        """
        return self._replay_engine.replay(receipt, full_context=full_context)

    # ── Convenience: Full Pipeline ──

    def request_execution(
        self,
        context: Dict[str, Any],
        action: Callable,
        *args,
        **kwargs
    ) -> Any:
        """Full governance pipeline: evaluate → enforce → receipt → execute.

        Args:
            context: Action request context.
            action: Callable to execute if allowed.
            *args: Positional args for action.
            **kwargs: Keyword args for action.

        Returns:
            Result of action() if allowed.

        Raises:
            EnforcementError: If action is blocked or escalated.
        """
        result = self.evaluate(context)
        decision = self.enforce(result)
        receipt = self.issue_receipt(decision)

        if decision.action.value == "allow":
            return action(*args, **kwargs)
        elif decision.action.value == "escalate":
            raise EnforcementError(
                f"Action escalated for human review: {decision.reason}",
                decision
            )
        else:
            raise EnforcementError(
                f"Action blocked by governance: {decision.reason}",
                decision
            )

    # ── Properties ──

    @property
    def policies(self) -> List[Policy]:
        """Currently loaded policies."""
        return list(self._policies)

    @property
    def chain(self):
        """Current receipt chain state."""
        return self._chain_manager.get_chain()
