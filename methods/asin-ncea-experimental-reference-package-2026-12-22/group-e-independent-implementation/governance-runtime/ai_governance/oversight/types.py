"""
Active Human Oversight Types — Review tickets, queues, and human decision tracking.

This module provides the data models for human-in-the-loop governance where
humans actively review, approve, deny, or override system decisions — rather
than being passively notified.
"""

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional
from enum import Enum


class ReviewStatus(str, Enum):
    """Lifecycle states of a human review ticket."""

    PENDING = "pending"          # Awaiting human review
    ASSIGNED = "assigned"        # Assigned to a reviewer
    APPROVED = "approved"        # Human approved the system's decision
    DENIED = "denied"            # Human denied the system's decision
    OVERRIDDEN = "overridden"    # Human overrode the system decision
    EXPIRED = "expired"          # Review timed out


@dataclass(frozen=True)
class ReviewTicket:
    """A ticket requesting human review of a system decision.

    Immutable once created. All human actions (approve/deny/override) produce
    a new ticket instance via the engine, preserving the audit trail.

    Attributes:
        ticket_id: Unique identifier for this review ticket.
        status: Current lifecycle state of the review.
        request_id: Links to the original governance request.
        receipt_id: Links to the governance receipt.
        system_decision: What the system decided (allow/block/escalate).
        context_summary: Sanitized context for the human reviewer.
        submitted_at_ns: Timestamp (ns) when the ticket was submitted.
        assigned_to: Identity of the assigned reviewer, if any.
        decided_at_ns: Timestamp (ns) when the human made a decision.
        human_decision: The human's decision (approve/deny/override).
        human_reason: Human-provided rationale for their decision.
        override_effect: If overridden, the new effect (e.g., "allow").
    """

    ticket_id: str
    status: ReviewStatus
    request_id: str
    receipt_id: str
    system_decision: str
    context_summary: Dict[str, Any]
    submitted_at_ns: int
    assigned_to: Optional[str] = None
    decided_at_ns: Optional[int] = None
    human_decision: Optional[str] = None
    human_reason: str = ""
    override_effect: Optional[str] = None


@dataclass
class ReviewQueue:
    """Queue of pending human reviews with configurable timeout.

    Attributes:
        tickets: List of review tickets in this queue.
        max_review_time_ms: Maximum time (ms) before a ticket expires.
    """

    tickets: List[ReviewTicket] = field(default_factory=list)
    max_review_time_ms: int = 300_000  # 5 min timeout default

    def pending(self) -> List[ReviewTicket]:
        """Return tickets awaiting assignment."""
        return [t for t in self.tickets if t.status == ReviewStatus.PENDING]

    def assigned(self) -> List[ReviewTicket]:
        """Return tickets assigned to reviewers."""
        return [t for t in self.tickets if t.status == ReviewStatus.ASSIGNED]

    def resolved(self) -> List[ReviewTicket]:
        """Return tickets with a human decision."""
        return [t for t in self.tickets if t.status in {
            ReviewStatus.APPROVED, ReviewStatus.DENIED, ReviewStatus.OVERRIDDEN
        }]

    def expired(self) -> List[ReviewTicket]:
        """Return tickets that timed out."""
        return [t for t in self.tickets if t.status == ReviewStatus.EXPIRED]
