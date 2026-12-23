"""
Active Human Oversight Engine — Review queues, assignment, and human decision tracking.

Unlike passive escalation (which merely notifies humans), this engine provides:
- Review queues with explicit assignment to reviewers
- Human approve / deny / override actions with full audit trail
- Timeout handling with configurable policies
- Auto-escalation triggers based on risk scores

Every human action is captured as an immutable decision record.
"""

import time
import uuid
from typing import Any, Dict, List, Optional

from .types import ReviewStatus, ReviewTicket, ReviewQueue


class OversightEngine:
    """Active human oversight with review queues and full audit trail.

    This engine manages the lifecycle of human review tickets:
    submit → assign → approve/deny/override (or expire).

    Attributes:
        max_review_time_ms: Maximum time (ms) a reviewer has to decide.
        auto_escalate_risk_threshold: Risk score above which review is auto-triggered.
    """

    def __init__(
        self,
        max_review_time_ms: int = 300_000,
        auto_escalate_risk_threshold: float = 0.7,
    ) -> None:
        """Initialize the oversight engine.

        Args:
            max_review_time_ms: Review timeout in milliseconds (default 5 min).
            auto_escalate_risk_threshold: Risk score threshold for auto-escalation.

        Raises:
            ValueError: If max_review_time_ms is not positive.
            ValueError: If risk threshold is not in [0, 1].
        """
        if max_review_time_ms <= 0:
            raise ValueError(
                f"max_review_time_ms must be positive, got {max_review_time_ms}"
            )
        if not (0.0 <= auto_escalate_risk_threshold <= 1.0):
            raise ValueError(
                f"risk_threshold must be in [0, 1], got {auto_escalate_risk_threshold}"
            )

        self._max_review_time_ms: int = max_review_time_ms
        self._auto_escalate_risk_threshold: float = auto_escalate_risk_threshold
        self._queue: ReviewQueue = ReviewQueue(
            tickets=[], max_review_time_ms=max_review_time_ms
        )
        self._ticket_index: Dict[str, ReviewTicket] = {}

    # ------------------------------------------------------------------ #
    # Core lifecycle
    # ------------------------------------------------------------------ #

    def submit_for_review(
        self,
        receipt_id: str,
        system_decision: str,
        context: Dict[str, Any],
        request_id: str = "",
    ) -> ReviewTicket:
        """Submit a system decision for human review.

        Args:
            receipt_id: The governance receipt linked to this decision.
            system_decision: What the system decided (e.g., 'allow', 'block').
            context: Sanitized context for the human reviewer.
            request_id: Optional link to the original governance request.

        Returns:
            The newly created ReviewTicket in PENDING state.
        """
        ticket = ReviewTicket(
            ticket_id=str(uuid.uuid4()),
            status=ReviewStatus.PENDING,
            request_id=request_id or str(uuid.uuid4()),
            receipt_id=receipt_id,
            system_decision=system_decision,
            context_summary=dict(context),
            submitted_at_ns=time.time_ns(),
        )
        self._queue.tickets.append(ticket)
        self._ticket_index[ticket.ticket_id] = ticket
        return ticket

    def assign(self, ticket_id: str, reviewer: str) -> ReviewTicket:
        """Assign a pending ticket to a human reviewer.

        Args:
            ticket_id: The ticket to assign.
            reviewer: Identity of the reviewer.

        Returns:
            The updated ReviewTicket in ASSIGNED state.

        Raises:
            KeyError: If the ticket does not exist.
            ValueError: If the ticket is not in PENDING state.
        """
        old = self._get_ticket(ticket_id)
        if old.status != ReviewStatus.PENDING:
            raise ValueError(
                f"Cannot assign ticket {ticket_id}: status is {old.status.value}, "
                f"expected {ReviewStatus.PENDING.value}"
            )

        new = self._replace(
            old,
            status=ReviewStatus.ASSIGNED,
            assigned_to=reviewer,
        )
        self._update_ticket(new)
        return new

    def approve(self, ticket_id: str, reviewer: str, reason: str = "") -> ReviewTicket:
        """Human approves the system's decision.

        The human agrees with what the system decided. The original decision
        stands and is recorded as approved.

        Args:
            ticket_id: The ticket to approve.
            reviewer: Identity of the approving reviewer.
            reason: Optional human-provided rationale.

        Returns:
            The updated ReviewTicket in APPROVED state.

        Raises:
            KeyError: If the ticket does not exist.
            ValueError: If the ticket is not in ASSIGNED state.
        """
        old = self._get_ticket(ticket_id)
        self._assert_assignable(old, "approve")

        new = self._replace(
            old,
            status=ReviewStatus.APPROVED,
            assigned_to=reviewer,
            decided_at_ns=time.time_ns(),
            human_decision="approve",
            human_reason=reason,
        )
        self._update_ticket(new)
        return new

    def deny(self, ticket_id: str, reviewer: str, reason: str = "") -> ReviewTicket:
        """Human denies the system's decision.

        The human disagrees with what the system decided. The decision is
        rejected and recorded as denied.

        Args:
            ticket_id: The ticket to deny.
            reviewer: Identity of the denying reviewer.
            reason: Optional human-provided rationale.

        Returns:
            The updated ReviewTicket in DENIED state.

        Raises:
            KeyError: If the ticket does not exist.
            ValueError: If the ticket is not in ASSIGNED state.
        """
        old = self._get_ticket(ticket_id)
        self._assert_assignable(old, "deny")

        new = self._replace(
            old,
            status=ReviewStatus.DENIED,
            assigned_to=reviewer,
            decided_at_ns=time.time_ns(),
            human_decision="deny",
            human_reason=reason,
        )
        self._update_ticket(new)
        return new

    def override(
        self,
        ticket_id: str,
        reviewer: str,
        new_decision: str,
        reason: str = "",
    ) -> ReviewTicket:
        """Human overrides the system's decision with a new one.

        This is the strongest human action: the system decided X, but the
        human says the outcome should be Y. For example, the system blocked
        an action but the human overrides to allow it (or vice versa).

        Creates a full audit trail recording:
        - The original system decision
        - The human's override decision
        - The human's rationale

        Args:
            ticket_id: The ticket to override.
            reviewer: Identity of the overriding reviewer.
            new_decision: The new decision (e.g., 'allow', 'block').
            reason: Human-provided rationale for the override.

        Returns:
            The updated ReviewTicket in OVERRIDDEN state.

        Raises:
            KeyError: If the ticket does not exist.
            ValueError: If the ticket is not in ASSIGNED state.
            ValueError: If the override reason is empty.
        """
        if not reason:
            raise ValueError("Override requires a reason (audit trail requirement)")

        old = self._get_ticket(ticket_id)
        self._assert_assignable(old, "override")

        new = self._replace(
            old,
            status=ReviewStatus.OVERRIDDEN,
            assigned_to=reviewer,
            decided_at_ns=time.time_ns(),
            human_decision="override",
            human_reason=reason,
            override_effect=new_decision,
        )
        self._update_ticket(new)
        return new

    # ------------------------------------------------------------------ #
    # Queue management
    # ------------------------------------------------------------------ #

    def get_queue(self, status: Optional[ReviewStatus] = None) -> List[ReviewTicket]:
        """Get tickets, optionally filtered by status.

        Args:
            status: If provided, only return tickets in this state.

        Returns:
            List of matching ReviewTickets.
        """
        if status is None:
            return list(self._queue.tickets)
        return [t for t in self._queue.tickets if t.status == status]

    def get_pending_count(self) -> int:
        """Return the number of tickets awaiting human review.

        Returns:
            Count of PENDING + ASSIGNED tickets.
        """
        return len(
            [
                t
                for t in self._queue.tickets
                if t.status in (ReviewStatus.PENDING, ReviewStatus.ASSIGNED)
            ]
        )

    def check_expired(self, now_ns: Optional[int] = None) -> List[ReviewTicket]:
        """Find and mark expired tickets.

        Tickets are expired if their submitted_at_ns + max_review_time_ms
        has passed and they are still in PENDING or ASSIGNED state.

        Args:
            now_ns: Optional timestamp override for testing.

        Returns:
            List of tickets that were marked as expired.
        """
        if now_ns is None:
            now_ns = time.time_ns()

        max_ns = self._max_review_time_ms * 1_000_000
        expired: List[ReviewTicket] = []

        for ticket in self._queue.tickets:
            if ticket.status in (ReviewStatus.PENDING, ReviewStatus.ASSIGNED):
                elapsed_ns = now_ns - ticket.submitted_at_ns
                if elapsed_ns > max_ns:
                    new = self._replace(ticket, status=ReviewStatus.EXPIRED)
                    self._update_ticket(new)
                    expired.append(new)

        return expired

    def should_auto_escalate(self, risk_score: float) -> bool:
        """Determine whether a request should auto-trigger human review.

        High-risk requests automatically enter the review queue regardless
        of the system's initial decision.

        Args:
            risk_score: A float in [0, 1] representing risk level.

        Returns:
            True if the risk score exceeds the configured threshold.
        """
        return risk_score >= self._auto_escalate_risk_threshold

    # ------------------------------------------------------------------ #
    # Internal helpers
    # ------------------------------------------------------------------ #

    def _get_ticket(self, ticket_id: str) -> ReviewTicket:
        """Look up a ticket by ID.

        Args:
            ticket_id: The ticket UUID.

        Returns:
            The ReviewTicket.

        Raises:
            KeyError: If the ticket does not exist.
        """
        if ticket_id not in self._ticket_index:
            raise KeyError(f"Ticket not found: {ticket_id}")
        return self._ticket_index[ticket_id]

    def _assert_assignable(self, ticket: ReviewTicket, action: str) -> None:
        """Ensure a ticket is in a state that accepts human actions.

        Args:
            ticket: The ticket to check.
            action: The action being attempted (for error messages).

        Raises:
            ValueError: If the ticket is not ASSIGNED.
        """
        if ticket.status not in (ReviewStatus.ASSIGNED,):
            raise ValueError(
                f"Cannot {action} ticket {ticket.ticket_id}: "
                f"status is {ticket.status.value}, expected assigned"
            )

    @staticmethod
    def _replace(ticket: ReviewTicket, **changes: Any) -> ReviewTicket:
        """Create a new ReviewTicket with modified fields.

        Since ReviewTicket is frozen, we construct a new instance with
        the specified field overrides, preserving all others.

        Args:
            ticket: The original ticket.
            **changes: Field name → new value overrides.

        Returns:
            A new ReviewTicket with the applied changes.
        """
        # Build kwargs from the original ticket's fields, then overlay changes
        kwargs: Dict[str, Any] = {
            "ticket_id": ticket.ticket_id,
            "status": changes.get("status", ticket.status),
            "request_id": ticket.request_id,
            "receipt_id": ticket.receipt_id,
            "system_decision": ticket.system_decision,
            "context_summary": ticket.context_summary,
            "submitted_at_ns": ticket.submitted_at_ns,
            "assigned_to": changes.get("assigned_to", ticket.assigned_to),
            "decided_at_ns": changes.get("decided_at_ns", ticket.decided_at_ns),
            "human_decision": changes.get("human_decision", ticket.human_decision),
            "human_reason": changes.get("human_reason", ticket.human_reason),
            "override_effect": changes.get(
                "override_effect", ticket.override_effect
            ),
        }
        return ReviewTicket(**kwargs)

    def _update_ticket(self, ticket: ReviewTicket) -> None:
        """Replace a ticket in both the queue list and the index.

        Args:
            ticket: The updated ticket.
        """
        # Update index
        self._ticket_index[ticket.ticket_id] = ticket

        # Update list (preserve order)
        for i, old in enumerate(self._queue.tickets):
            if old.ticket_id == ticket.ticket_id:
                self._queue.tickets[i] = ticket
                break
