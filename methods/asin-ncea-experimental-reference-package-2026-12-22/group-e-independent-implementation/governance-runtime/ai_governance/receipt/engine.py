"""
Receipt Engine — Generates and verifies cryptographic tamper-evident receipts.
"""

import hashlib
import json
import uuid
from typing import Any, Optional

from ai_governance.enforcement.types import EnforcementDecision
from .types import Receipt


class ReceiptEngine:
    """Generates cryptographic receipts for governance decisions.

    Uses SHA-256 over canonical JSON for tamper evidence.
    """

    def __init__(self, chain_store: Optional[Any] = None):
        """Initialize receipt engine.

        Args:
            chain_store: Optional persistence backend.
        """
        self._chain_store = chain_store

    def issue(
        self,
        decision: EnforcementDecision,
        previous_receipt_hash: Optional[str] = None,
    ) -> Receipt:
        """Generate a tamper-evident receipt for a decision.

        Args:
            decision: The enforcement decision to receipt.
            previous_receipt_hash: Hash of previous receipt for chaining.

        Returns:
            Receipt with computed hash.
        """
        result = decision.evaluation_result

        receipt = Receipt(
            receipt_id=str(uuid.uuid4()),
            evaluation_id=result.evaluation_id,
            enforcement_action=decision.action.value,
            policy_id=result.policy_id,
            policy_version=result.policy_version,
            matched_rule_id=result.matched_rule_id,
            context_summary=dict(result.context_snapshot),
            timestamp_ns=result.timestamp_ns,
            previous_receipt_hash=previous_receipt_hash,
            receipt_hash="",  # Computed below
            version="1.0",
            signature=None,
            metadata={"reason": decision.reason},
        )

        # Compute hash over canonical representation (excluding hash itself and signature)
        receipt_hash = self._compute_hash(receipt)

        # Return new receipt with computed hash
        return Receipt(
            receipt_id=receipt.receipt_id,
            evaluation_id=receipt.evaluation_id,
            enforcement_action=receipt.enforcement_action,
            policy_id=receipt.policy_id,
            policy_version=receipt.policy_version,
            matched_rule_id=receipt.matched_rule_id,
            context_summary=receipt.context_summary,
            timestamp_ns=receipt.timestamp_ns,
            previous_receipt_hash=receipt.previous_receipt_hash,
            receipt_hash=receipt_hash,
            version=receipt.version,
            signature=receipt.signature,
            metadata=receipt.metadata,
        )

    def verify(self, receipt: Receipt) -> bool:
        """Verify receipt integrity by recomputing the hash.

        Args:
            receipt: Receipt to verify.

        Returns:
            True if the receipt has not been tampered with.
        """
        expected = self._compute_hash(receipt)
        return expected == receipt.receipt_hash

    def _compute_hash(self, receipt: Receipt) -> str:
        """Compute SHA-256 hash of a receipt's canonical content.

        Excludes receipt_hash and signature fields from the hash input.

        Args:
            receipt: Receipt to hash.

        Returns:
            Hex-encoded SHA-256 hash.
        """
        canonical = self.canonicalize(receipt)
        return hashlib.sha256(canonical).hexdigest()

    def canonicalize(self, receipt: Receipt) -> bytes:
        """Produce deterministic canonical byte representation for hashing.

        Args:
            receipt: Receipt to canonicalize.

        Returns:
            UTF-8 encoded canonical JSON bytes.
        """
        payload = {
            "receipt_id": receipt.receipt_id,
            "evaluation_id": receipt.evaluation_id,
            "enforcement_action": receipt.enforcement_action,
            "policy_id": receipt.policy_id,
            "policy_version": receipt.policy_version,
            "matched_rule_id": receipt.matched_rule_id,
            "context_summary": _sort_keys_recursive(receipt.context_summary),
            "timestamp_ns": receipt.timestamp_ns,
            "previous_receipt_hash": receipt.previous_receipt_hash,
            "version": receipt.version,
            "metadata": _sort_keys_recursive(receipt.metadata),
        }
        return json.dumps(payload, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode("utf-8")


def _sort_keys_recursive(obj: Any) -> Any:
    """Recursively sort dictionary keys for canonicalization."""
    if isinstance(obj, dict):
        return {k: _sort_keys_recursive(v) for k, v in sorted(obj.items())}
    elif isinstance(obj, list):
        return [_sort_keys_recursive(item) for item in obj]
    return obj
