"""
Receipt Chain Manager — Tamper-evident chain of receipts.
"""

import json
import os
from typing import List, Optional

from .types import Receipt, ReceiptChain
from .engine import ReceiptEngine


class ReceiptChainManager:
    """Manages an append-only chain of tamper-evident receipts.

    Optionally persists to disk for durability.
    """

    def __init__(self, storage_path: Optional[str] = None):
        """Initialize the chain manager.

        Args:
            storage_path: Optional file path for persistent storage.
        """
        self._storage_path = storage_path
        self._receipts: List[Receipt] = []
        self._engine = ReceiptEngine()

        if storage_path and os.path.exists(storage_path):
            self._load_from_disk()

    def append(self, receipt: Receipt) -> Receipt:
        """Append a receipt to the chain, linking to the previous hash.

        Args:
            receipt: Receipt to append.

        Returns:
            Receipt with updated previous_receipt_hash.
        """
        if self._receipts:
            prev_hash = self._receipts[-1].receipt_hash
        else:
            prev_hash = None

        # Create linked receipt
        linked = Receipt(
            receipt_id=receipt.receipt_id,
            evaluation_id=receipt.evaluation_id,
            enforcement_action=receipt.enforcement_action,
            policy_id=receipt.policy_id,
            policy_version=receipt.policy_version,
            matched_rule_id=receipt.matched_rule_id,
            context_summary=receipt.context_summary,
            timestamp_ns=receipt.timestamp_ns,
            previous_receipt_hash=prev_hash,
            receipt_hash="",
            version=receipt.version,
            signature=receipt.signature,
            metadata=receipt.metadata,
        )

        # Recompute hash with chain link
        linked_hash = self._engine._compute_hash(linked)
        linked = Receipt(
            receipt_id=linked.receipt_id,
            evaluation_id=linked.evaluation_id,
            enforcement_action=linked.enforcement_action,
            policy_id=linked.policy_id,
            policy_version=linked.policy_version,
            matched_rule_id=linked.matched_rule_id,
            context_summary=linked.context_summary,
            timestamp_ns=linked.timestamp_ns,
            previous_receipt_hash=linked.previous_receipt_hash,
            receipt_hash=linked_hash,
            version=linked.version,
            signature=linked.signature,
            metadata=linked.metadata,
        )

        self._receipts.append(linked)

        if self._storage_path:
            self._save_to_disk()

        return linked

    def verify_chain(self) -> bool:
        """Verify the entire chain integrity.

        Checks:
        1. Each receipt's internal hash is valid.
        2. Each receipt's previous_receipt_hash matches the prior receipt's hash.

        Returns:
            True if the chain is intact.
        """
        if not self._receipts:
            return True

        for i, receipt in enumerate(self._receipts):
            # Verify internal hash
            if not self._engine.verify(receipt):
                return False

            # Verify chain link (skip first receipt)
            if i > 0:
                expected_prev = self._receipts[i - 1].receipt_hash
                if receipt.previous_receipt_hash != expected_prev:
                    return False

        return True

    def get_chain(self) -> ReceiptChain:
        """Return current chain state.

        Returns:
            ReceiptChain with all receipts.
        """
        return ReceiptChain(
            receipts=list(self._receipts),
            chain_hash=self._compute_chain_hash()
        )

    def get_receipt(self, receipt_id: str) -> Optional[Receipt]:
        """Retrieve a receipt by ID.

        Args:
            receipt_id: Receipt ID to look up.

        Returns:
            Receipt if found, None otherwise.
        """
        for r in self._receipts:
            if r.receipt_id == receipt_id:
                return r
        return None

    def _compute_chain_hash(self) -> str:
        """Compute aggregate hash of the entire chain."""
        if not self._receipts:
            return ""
        import hashlib
        all_hashes = "".join(r.receipt_hash for r in self._receipts)
        return hashlib.sha256(all_hashes.encode("utf-8")).hexdigest()

    def _save_to_disk(self) -> None:
        """Persist chain to disk."""
        data = {
            "receipts": [
                {
                    "receipt_id": r.receipt_id,
                    "evaluation_id": r.evaluation_id,
                    "enforcement_action": r.enforcement_action,
                    "policy_id": r.policy_id,
                    "policy_version": r.policy_version,
                    "matched_rule_id": r.matched_rule_id,
                    "context_summary": r.context_summary,
                    "timestamp_ns": r.timestamp_ns,
                    "previous_receipt_hash": r.previous_receipt_hash,
                    "receipt_hash": r.receipt_hash,
                    "version": r.version,
                    "signature": r.signature,
                    "metadata": r.metadata,
                }
                for r in self._receipts
            ]
        }
        tmp_path = self._storage_path + ".tmp"
        with open(tmp_path, "w") as f:
            json.dump(data, f, indent=2, sort_keys=True)
        os.replace(tmp_path, self._storage_path)

    def _load_from_disk(self) -> None:
        """Load chain from disk."""
        try:
            with open(self._storage_path, "r") as f:
                data = json.load(f)
            self._receipts = []
            for r in data.get("receipts", []):
                self._receipts.append(Receipt(
                    receipt_id=r["receipt_id"],
                    evaluation_id=r["evaluation_id"],
                    enforcement_action=r["enforcement_action"],
                    policy_id=r["policy_id"],
                    policy_version=r["policy_version"],
                    matched_rule_id=r.get("matched_rule_id"),
                    context_summary=r.get("context_summary", {}),
                    timestamp_ns=r["timestamp_ns"],
                    previous_receipt_hash=r.get("previous_receipt_hash"),
                    receipt_hash=r["receipt_hash"],
                    version=r.get("version", "1.0"),
                    signature=r.get("signature"),
                    metadata=r.get("metadata", {}),
                ))
        except (json.JSONDecodeError, KeyError, OSError):
            self._receipts = []
