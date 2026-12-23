"""
Replay Engine — Deterministically reconstruct decisions from receipts.
"""

from typing import Any, Callable, Dict, List, Optional

from ai_governance.policy.types import Policy, Effect, EvaluationResult
from ai_governance.policy.evaluator import PolicyEvaluator
from ai_governance.receipt.types import Receipt
from ai_governance.receipt.engine import ReceiptEngine
from .types import ReplayStatus, ReplayReport


class ReplayEngine:
    """Deterministically reconstructs decisions from receipts for verification.

    A third party can replay a receipt to independently verify that
    the recorded decision was correct.
    """

    def __init__(self, policy_source: Callable[[str, str], Optional[Policy]]):
        """Initialize with a policy lookup function.

        Args:
            policy_source: Callable that takes (policy_id, version) and
                returns a Policy or None.
        """
        self._policy_source = policy_source
        self._receipt_engine = ReceiptEngine()

    def replay(
        self,
        receipt: Receipt,
        full_context: Optional[Dict[str, Any]] = None,
    ) -> ReplayReport:
        """Replay a decision from a receipt.

        Verifies receipt integrity, fetches the policy, re-runs evaluation,
        and compares outcomes.

        Args:
            receipt: The receipt to replay.
            full_context: Optional full context (uses receipt.context_summary if None).

        Returns:
            ReplayReport with fidelity score and status.
        """
        # Step 1: Verify receipt integrity
        if not self._receipt_engine.verify(receipt):
            return ReplayReport(
                status=ReplayStatus.CORRUPTED,
                receipt_id=receipt.receipt_id,
                original_decision=receipt.enforcement_action,
                replayed_decision="unknown",
                fidelity=0.0,
                mismatches=["Receipt hash verification failed — receipt has been tampered with."],
            )

        # Step 2: Fetch the policy
        policy = self._policy_source(receipt.policy_id, receipt.policy_version)
        if policy is None:
            return ReplayReport(
                status=ReplayStatus.INCOMPLETE,
                receipt_id=receipt.receipt_id,
                original_decision=receipt.enforcement_action,
                replayed_decision="unknown",
                fidelity=0.0,
                mismatches=[f"Policy '{receipt.policy_id}' version '{receipt.policy_version}' not found."],
            )

        # Step 3: Reconstruct evaluation context
        context = full_context if full_context is not None else receipt.context_summary

        # Step 4: Re-run evaluation
        evaluator = PolicyEvaluator([policy])
        replayed_result = evaluator.evaluate(context)

        # Step 5: Compare outcomes
        # Map enforcement action back to policy effect for comparison
        _action_to_effect = {"allow": "allow", "block": "deny", "escalate": "escalate"}
        original_decision = _action_to_effect.get(receipt.enforcement_action, receipt.enforcement_action)
        replayed_decision = replayed_result.decision.value

        fidelity, mismatches = self._compare(receipt, replayed_result, original_decision)

        if fidelity >= 1.0:
            status = ReplayStatus.VERIFIED
        else:
            status = ReplayStatus.MISMATCH

        return ReplayReport(
            status=status,
            receipt_id=receipt.receipt_id,
            original_decision=original_decision,
            replayed_decision=replayed_decision,
            fidelity=fidelity,
            details={
                "policy_id": receipt.policy_id,
                "policy_version": receipt.policy_version,
                "matched_rule_id_original": receipt.matched_rule_id,
                "matched_rule_id_replay": replayed_result.matched_rule_id,
                "timestamp_ns": receipt.timestamp_ns,
            },
            mismatches=mismatches,
        )

    def batch_replay(self, receipts: List[Receipt]) -> List[ReplayReport]:
        """Replay multiple receipts.

        Args:
            receipts: List of receipts to replay.

        Returns:
            List of ReplayReport, one per receipt.
        """
        return [self.replay(r) for r in receipts]

    def _compare(
        self,
        receipt: Receipt,
        replayed: EvaluationResult,
        original_decision: Optional[str] = None,
    ) -> tuple[float, List[str]]:
        """Compare original receipt with replayed result.

        Args:
            receipt: Original receipt.
            replayed: Replayed evaluation result.
            original_decision: Pre-mapped decision value for comparison.

        Returns:
            Tuple of (fidelity_score, mismatch_descriptions).
        """
        mismatches: List[str] = []
        penalties = 0

        orig = original_decision if original_decision is not None else receipt.enforcement_action

        # Check decision
        if orig != replayed.decision.value:
            mismatches.append(
                f"Decision mismatch: original={orig}, "
                f"replay={replayed.decision.value}"
            )
            penalties += 1

        # Check matched rule
        if receipt.matched_rule_id != replayed.matched_rule_id:
            mismatches.append(
                f"Rule mismatch: original={receipt.matched_rule_id}, "
                f"replay={replayed.matched_rule_id}"
            )
            penalties += 1

        # Check policy ID
        if receipt.policy_id != replayed.policy_id:
            mismatches.append(
                f"Policy ID mismatch: original={receipt.policy_id}, "
                f"replay={replayed.policy_id}"
            )
            penalties += 1

        # Check policy version
        if receipt.policy_version != replayed.policy_version:
            mismatches.append(
                f"Version mismatch: original={receipt.policy_version}, "
                f"replay={replayed.policy_version}"
            )
            penalties += 1

        fidelity = max(0.0, 1.0 - (penalties * 0.25))
        return fidelity, mismatches
