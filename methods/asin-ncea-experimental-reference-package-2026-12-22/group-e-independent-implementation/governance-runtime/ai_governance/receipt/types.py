"""
Receipt Engine Types — Tamper-evident receipt data models.
"""

from dataclasses import dataclass, field
from typing import Dict, List, Any, Optional


@dataclass(frozen=True)
class Receipt:
    """Tamper-evident cryptographic receipt of a governance decision."""
    receipt_id: str
    evaluation_id: str
    enforcement_action: str
    policy_id: str
    policy_version: str
    matched_rule_id: Optional[str]
    context_summary: Dict[str, Any]
    timestamp_ns: int
    receipt_hash: str
    previous_receipt_hash: Optional[str] = None
    version: str = "1.0"
    signature: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ReceiptChain:
    """Chain of receipts for tamper-evident audit trail."""
    receipts: List[Receipt] = field(default_factory=list)
    chain_hash: str = ""
