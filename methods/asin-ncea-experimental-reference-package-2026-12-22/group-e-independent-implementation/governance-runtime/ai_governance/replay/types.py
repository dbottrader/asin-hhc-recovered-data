"""
Replay Engine Types — Deterministic reconstruction and fidelity verification.
"""

from dataclasses import dataclass, field
from typing import Dict, List, Any
from enum import Enum


class ReplayStatus(str, Enum):
    """Status of a replay operation."""
    VERIFIED = "verified"
    MISMATCH = "mismatch"
    CORRUPTED = "corrupted"
    INCOMPLETE = "incomplete"


@dataclass(frozen=True)
class ReplayReport:
    """Result of replaying a decision from a receipt."""
    status: ReplayStatus
    receipt_id: str
    original_decision: str
    replayed_decision: str
    fidelity: float
    details: Dict[str, Any] = field(default_factory=dict)
    mismatches: List[str] = field(default_factory=list)
