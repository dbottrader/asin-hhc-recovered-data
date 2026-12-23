"""
Tests for the Active Human Oversight module.

Covers the full review ticket lifecycle:
    submit → assign → approve / deny / override (or expire)

Plus queue management, auto-escalation, timeout handling, and audit trail.
"""

import time
import pytest
from ai_governance.oversight.types import ReviewStatus, ReviewTicket, ReviewQueue
from ai_governance.oversight.engine import OversightEngine


# --------------------------------------------------------------------------- #
#  Construction & validation
# --------------------------------------------------------------------------- #


class TestOversightEngineInit:
    """Test engine construction and parameter validation."""

    def test_default_construction(self) -> None:
        engine = OversightEngine()
        assert engine.get_pending_count() == 0
        assert engine.get_queue() == []

    def test_custom_timeout(self) -> None:
        engine = OversightEngine(max_review_time_ms=60_000)
        assert engine._max_review_time_ms == 60_000

    def test_custom_risk_threshold(self) -> None:
        engine = OversightEngine(auto_escalate_risk_threshold=0.5)
        assert engine._auto_escalate_risk_threshold == 0.5

    def test_zero_timeout_raises(self) -> None:
        with pytest.raises(ValueError, match="must be positive"):
            OversightEngine(max_review_time_ms=0)

    def test_negative_timeout_raises(self) -> None:
        with pytest.raises(ValueError, match="must be positive"):
            OversightEngine(max_review_time_ms=-1)

    def test_risk_threshold_above_one_raises(self) -> None:
        with pytest.raises(ValueError, match="must be in \\[0, 1\\]"):
            OversightEngine(auto_escalate_risk_threshold=1.5)

    def test_risk_threshold_below_zero_raises(self) -> None:
        with pytest.raises(ValueError, match="must be in \\[0, 1\\]"):
            OversightEngine(auto_escalate_risk_threshold=-0.1)

    def test_boundary_risk_threshold_zero(self) -> None:
        engine = OversightEngine(auto_escalate_risk_threshold=0.0)
        assert engine.should_auto_escalate(0.0) is True

    def test_boundary_risk_threshold_one(self) -> None:
        engine = OversightEngine(auto_escalate_risk_threshold=1.0)
        assert engine.should_auto_escalate(1.0) is True
        assert engine.should_auto_escalate(0.99) is False


# --------------------------------------------------------------------------- #
#  Submit
# --------------------------------------------------------------------------- #


class TestSubmitForReview:
    """Test ticket submission."""

    def test_submit_creates_pending_ticket(self) -> None:
        engine = OversightEngine()
        ticket = engine.submit_for_review(
            receipt_id="rcpt-1",
            system_decision="block",
            context={"user": "alice", "action": "delete_db"},
            request_id="req-1",
        )
        assert ticket.status == ReviewStatus.PENDING
        assert ticket.receipt_id == "rcpt-1"
        assert ticket.request_id == "req-1"
        assert ticket.system_decision == "block"
        assert ticket.context_summary == {"user": "alice", "action": "delete_db"}
        assert ticket.assigned_to is None
        assert ticket.human_decision is None
        assert ticket.human_reason == ""
        assert ticket.override_effect is None

    def test_submit_generates_uuid_request_id_if_empty(self) -> None:
        engine = OversightEngine()
        ticket = engine.submit_for_review(
            receipt_id="rcpt-1",
            system_decision="allow",
            context={},
        )
        assert ticket.request_id  # auto-generated
        assert len(ticket.request_id) == 36  # UUID format

    def test_submit_adds_to_queue(self) -> None:
        engine = OversightEngine()
        ticket = engine.submit_for_review(
            receipt_id="rcpt-1", system_decision="escalate", context={}
        )
        assert engine.get_pending_count() == 1
        assert engine.get_queue(ReviewStatus.PENDING) == [ticket]

    def test_submit_multiple_tickets(self) -> None:
        engine = OversightEngine()
        t1 = engine.submit_for_review("r1", "block", {})
        t2 = engine.submit_for_review("r2", "allow", {})
        t3 = engine.submit_for_review("r3", "block", {})
        assert engine.get_pending_count() == 3
        assert len(engine.get_queue()) == 3
        assert len(engine.get_queue(ReviewStatus.PENDING)) == 3


# --------------------------------------------------------------------------- #
#  Assign
# --------------------------------------------------------------------------- #


class TestAssign:
    """Test ticket assignment to reviewers."""

    def test_assign_transitions_to_assigned(self) -> None:
        engine = OversightEngine()
        ticket = engine.submit_for_review("rcpt-1", "block", {})
        assigned = engine.assign(ticket.ticket_id, "reviewer-bob")
        assert assigned.status == ReviewStatus.ASSIGNED
        assert assigned.assigned_to == "reviewer-bob"

    def test_assign_updates_queue(self) -> None:
        engine = OversightEngine()
        ticket = engine.submit_for_review("rcpt-1", "block", {})
        assigned = engine.assign(ticket.ticket_id, "reviewer-bob")
        pending = engine.get_queue(ReviewStatus.PENDING)
        assigned_list = engine.get_queue(ReviewStatus.ASSIGNED)
        assert len(pending) == 0
        assert len(assigned_list) == 1
        assert assigned_list[0].ticket_id == assigned.ticket_id

    def test_assign_nonexistent_ticket_raises(self) -> None:
        engine = OversightEngine()
        with pytest.raises(KeyError, match="not found"):
            engine.assign("nonexistent-uuid", "reviewer-bob")

    def test_assign_non_pending_raises(self) -> None:
        engine = OversightEngine()
        ticket = engine.submit_for_review("rcpt-1", "block", {})
        engine.assign(ticket.ticket_id, "reviewer-bob")
        with pytest.raises(ValueError, match="expected pending"):
            engine.assign(ticket.ticket_id, "reviewer-alice")


# --------------------------------------------------------------------------- #
#  Approve
# --------------------------------------------------------------------------- #


class TestApprove:
    """Test human approval of system decisions."""

    def test_approve_workflow(self) -> None:
        engine = OversightEngine()
        ticket = engine.submit_for_review("rcpt-1", "block", {})
        engine.assign(ticket.ticket_id, "reviewer-bob")
        approved = engine.approve(ticket.ticket_id, "reviewer-bob", "Looks correct")

        assert approved.status == ReviewStatus.APPROVED
        assert approved.human_decision == "approve"
        assert approved.human_reason == "Looks correct"
        assert approved.assigned_to == "reviewer-bob"
        assert approved.decided_at_ns is not None
        assert approved.decided_at_ns > approved.submitted_at_ns
        assert approved.override_effect is None

    def test_approve_without_reason(self) -> None:
        engine = OversightEngine()
        ticket = engine.submit_for_review("rcpt-1", "block", {})
        engine.assign(ticket.ticket_id, "reviewer-bob")
        approved = engine.approve(ticket.ticket_id, "reviewer-bob")
        assert approved.human_reason == ""
        assert approved.human_decision == "approve"

    def test_approve_unassigned_raises(self) -> None:
        engine = OversightEngine()
        ticket = engine.submit_for_review("rcpt-1", "block", {})
        with pytest.raises(ValueError, match="expected assigned"):
            engine.approve(ticket.ticket_id, "reviewer-bob")

    def test_approve_nonexistent_raises(self) -> None:
        engine = OversightEngine()
        with pytest.raises(KeyError, match="not found"):
            engine.approve("no-such-id", "reviewer")


# --------------------------------------------------------------------------- #
#  Deny
# --------------------------------------------------------------------------- #


class TestDeny:
    """Test human denial of system decisions."""

    def test_deny_workflow(self) -> None:
        engine = OversightEngine()
        ticket = engine.submit_for_review("rcpt-1", "allow", {})
        engine.assign(ticket.ticket_id, "reviewer-alice")
        denied = engine.deny(
            ticket.ticket_id, "reviewer-alice", "Should not allow this"
        )

        assert denied.status == ReviewStatus.DENIED
        assert denied.human_decision == "deny"
        assert denied.human_reason == "Should not allow this"
        assert denied.assigned_to == "reviewer-alice"
        assert denied.decided_at_ns is not None
        assert denied.override_effect is None

    def test_deny_unassigned_raises(self) -> None:
        engine = OversightEngine()
        ticket = engine.submit_for_review("rcpt-1", "allow", {})
        with pytest.raises(ValueError, match="expected assigned"):
            engine.deny(ticket.ticket_id, "reviewer")

    def test_deny_nonexistent_raises(self) -> None:
        engine = OversightEngine()
        with pytest.raises(KeyError, match="not found"):
            engine.deny("no-such-id", "reviewer")


# --------------------------------------------------------------------------- #
#  Override
# --------------------------------------------------------------------------- #


class TestOverride:
    """Test human override of system decisions — creates full audit trail."""

    def test_override_system_block_to_allow(self) -> None:
        """System said BLOCK, human says ALLOW — full audit trail."""
        engine = OversightEngine()
        ticket = engine.submit_for_review(
            "rcpt-1", "block", {"user": "alice", "action": "export_data"}
        )
        engine.assign(ticket.ticket_id, "reviewer-carol")
        overridden = engine.override(
            ticket.ticket_id,
            "reviewer-carol",
            new_decision="allow",
            reason="Alice has admin privileges for export",
        )

        assert overridden.status == ReviewStatus.OVERRIDDEN
        assert overridden.human_decision == "override"
        assert overridden.human_reason == "Alice has admin privileges for export"
        assert overridden.assigned_to == "reviewer-carol"
        assert overridden.override_effect == "allow"
        # Audit trail: system said block, human overrode to allow
        assert overridden.system_decision == "block"
        assert overridden.decided_at_ns is not None
        assert overridden.decided_at_ns > overridden.submitted_at_ns

    def test_override_system_allow_to_block(self) -> None:
        """System said ALLOW, human says BLOCK."""
        engine = OversightEngine()
        ticket = engine.submit_for_review("rcpt-1", "allow", {})
        engine.assign(ticket.ticket_id, "reviewer-dave")
        overridden = engine.override(
            ticket.ticket_id,
            "reviewer-dave",
            new_decision="block",
            reason="New compliance rule prohibits this",
        )
        assert overridden.system_decision == "allow"
        assert overridden.override_effect == "block"
        assert overridden.status == ReviewStatus.OVERRIDDEN

    def test_override_requires_reason(self) -> None:
        """Override without a reason is rejected — audit trail requirement."""
        engine = OversightEngine()
        ticket = engine.submit_for_review("rcpt-1", "block", {})
        engine.assign(ticket.ticket_id, "reviewer-eve")
        with pytest.raises(ValueError, match="reason"):
            engine.override(ticket.ticket_id, "reviewer-eve", "allow")

    def test_override_unassigned_raises(self) -> None:
        engine = OversightEngine()
        ticket = engine.submit_for_review("rcpt-1", "block", {})
        with pytest.raises(ValueError, match="expected assigned"):
            engine.override(
                ticket.ticket_id, "reviewer", "allow", "reason here"
            )

    def test_override_nonexistent_raises(self) -> None:
        engine = OversightEngine()
        with pytest.raises(KeyError, match="not found"):
            engine.override("no-such-id", "reviewer", "allow", "reason")


# --------------------------------------------------------------------------- #
#  Audit trail
# --------------------------------------------------------------------------- #


class TestAuditTrail:
    """Verify that every human action creates a permanent audit record."""

    def test_approve_preserves_system_decision(self) -> None:
        engine = OversightEngine()
        ticket = engine.submit_for_review("rcpt-1", "block", {"risk": 0.9})
        engine.assign(ticket.ticket_id, "reviewer")
        approved = engine.approve(ticket.ticket_id, "reviewer", "OK")
        assert approved.system_decision == "block"
        assert approved.context_summary == {"risk": 0.9}
        assert approved.human_decision == "approve"

    def test_override_full_audit_fields(self) -> None:
        engine = OversightEngine()
        ticket = engine.submit_for_review("rcpt-1", "escalate", {"risk": 0.85})
        engine.assign(ticket.ticket_id, "senior-reviewer")
        overridden = engine.override(
            ticket.ticket_id,
            "senior-reviewer",
            "allow",
            "Business-critical operation, approved by VP",
        )
        assert overridden.system_decision == "escalate"
        assert overridden.override_effect == "allow"
        assert overridden.human_decision == "override"
        assert overridden.assigned_to == "senior-reviewer"
        assert overridden.human_reason == "Business-critical operation, approved by VP"
        assert overridden.decided_at_ns is not None

    def test_ticket_is_immutable(self) -> None:
        """Frozen dataclass — fields cannot be mutated after creation."""
        ticket = ReviewTicket(
            ticket_id="t1",
            status=ReviewStatus.PENDING,
            request_id="r1",
            receipt_id="rcpt-1",
            system_decision="block",
            context_summary={},
            submitted_at_ns=1,
        )
        with pytest.raises(AttributeError, match="cannot assign to field"):
            ticket.status = ReviewStatus.APPROVED  # type: ignore[misc]

    def test_ticket_immutability_via_engine(self) -> None:
        """Engine creates new ticket instances rather than mutating."""
        engine = OversightEngine()
        original = engine.submit_for_review("rcpt-1", "block", {})
        original_id = original.ticket_id
        original_submitted = original.submitted_at_ns

        engine.assign(original_id, "reviewer")
        # The engine's _replace creates a new instance; the original ref is stale
        # but the ticket in the queue is updated
        from_queue = engine.get_queue(ReviewStatus.ASSIGNED)[0]
        assert from_queue.ticket_id == original_id
        assert from_queue.submitted_at_ns == original_submitted  # preserved
        assert from_queue.status == ReviewStatus.ASSIGNED


# --------------------------------------------------------------------------- #
#  Timeout / expiry
# --------------------------------------------------------------------------- #


class TestTimeoutHandling:
    """Test that tickets expire after the configured timeout."""

    def test_no_expiry_when_within_timeout(self) -> None:
        engine = OversightEngine(max_review_time_ms=300_000)
        ticket = engine.submit_for_review("rcpt-1", "block", {})
        now_ns = ticket.submitted_at_ns + 60_000_000_000  # 60s later
        expired = engine.check_expired(now_ns=now_ns)
        assert len(expired) == 0
        assert engine.get_queue(ReviewStatus.PENDING)[0].status == ReviewStatus.PENDING

    def test_expiry_when_past_timeout(self) -> None:
        engine = OversightEngine(max_review_time_ms=1000)  # 1s timeout
        ticket = engine.submit_for_review("rcpt-1", "block", {})
        now_ns = ticket.submitted_at_ns + 2_000_000_000  # 2s later
        expired = engine.check_expired(now_ns=now_ns)
        assert len(expired) == 1
        assert expired[0].ticket_id == ticket.ticket_id
        assert expired[0].status == ReviewStatus.EXPIRED

    def test_expiry_for_assigned_tickets(self) -> None:
        engine = OversightEngine(max_review_time_ms=500)
        ticket = engine.submit_for_review("rcpt-1", "block", {})
        engine.assign(ticket.ticket_id, "reviewer")
        now_ns = ticket.submitted_at_ns + 1_000_000_000  # 1s later
        expired = engine.check_expired(now_ns=now_ns)
        assert len(expired) == 1
        assert expired[0].status == ReviewStatus.EXPIRED

    def test_expiry_does_not_affect_resolved(self) -> None:
        engine = OversightEngine(max_review_time_ms=1)
        ticket = engine.submit_for_review("rcpt-1", "block", {})
        engine.assign(ticket.ticket_id, "reviewer")
        engine.approve(ticket.ticket_id, "reviewer", "OK")
        now_ns = ticket.submitted_at_ns + 10_000_000_000  # way past timeout
        expired = engine.check_expired(now_ns=now_ns)
        assert len(expired) == 0
        approved = engine.get_queue(ReviewStatus.APPROVED)
        assert len(approved) == 1

    def test_expiry_does_not_affect_already_expired(self) -> None:
        engine = OversightEngine(max_review_time_ms=1000)
        ticket = engine.submit_for_review("rcpt-1", "block", {})
        now_ns = ticket.submitted_at_ns + 10_000_000_000
        expired1 = engine.check_expired(now_ns=now_ns)
        expired2 = engine.check_expired(now_ns=now_ns + 10_000_000_000)
        assert len(expired1) == 1
        assert len(expired2) == 0  # already expired, not re-marked

    def test_queue_reflects_expired_status(self) -> None:
        engine = OversightEngine(max_review_time_ms=100)
        ticket = engine.submit_for_review("rcpt-1", "block", {})
        now_ns = ticket.submitted_at_ns + 1_000_000_000
        engine.check_expired(now_ns=now_ns)
        assert len(engine.get_queue(ReviewStatus.PENDING)) == 0
        assert len(engine.get_queue(ReviewStatus.EXPIRED)) == 1


# --------------------------------------------------------------------------- #
#  Auto-escalation
# --------------------------------------------------------------------------- #


class TestAutoEscalation:
    """Test auto-trigger of human review based on risk score."""

    def test_auto_escalate_at_threshold(self) -> None:
        engine = OversightEngine(auto_escalate_risk_threshold=0.7)
        assert engine.should_auto_escalate(0.7) is True

    def test_auto_escalate_above_threshold(self) -> None:
        engine = OversightEngine(auto_escalate_risk_threshold=0.7)
        assert engine.should_auto_escalate(0.71) is True
        assert engine.should_auto_escalate(0.99) is True
        assert engine.should_auto_escalate(1.0) is True

    def test_no_escalate_below_threshold(self) -> None:
        engine = OversightEngine(auto_escalate_risk_threshold=0.7)
        assert engine.should_auto_escalate(0.69) is False
        assert engine.should_auto_escalate(0.0) is False

    def test_auto_escalate_integration(self) -> None:
        """High-risk request: auto-escalate path from engine decision to review."""
        engine = OversightEngine(auto_escalate_risk_threshold=0.5)
        risk_score = 0.85
        if engine.should_auto_escalate(risk_score):
            ticket = engine.submit_for_review(
                "rcpt-high-risk", "block", {"risk_score": risk_score}
            )
            assert ticket.status == ReviewStatus.PENDING
            assert engine.get_pending_count() == 1


# --------------------------------------------------------------------------- #
#  Queue management
# --------------------------------------------------------------------------- #


class TestQueueManagement:
    """Test queue queries and filtering."""

    def test_get_queue_all(self) -> None:
        engine = OversightEngine()
        t1 = engine.submit_for_review("r1", "block", {})
        t2 = engine.submit_for_review("r2", "allow", {})
        all_tickets = engine.get_queue()
        assert len(all_tickets) == 2
        assert t1 in all_tickets
        assert t2 in all_tickets

    def test_get_queue_filter_by_status(self) -> None:
        engine = OversightEngine()
        t1 = engine.submit_for_review("r1", "block", {})
        t2 = engine.submit_for_review("r2", "allow", {})
        engine.assign(t2.ticket_id, "reviewer")

        pending = engine.get_queue(ReviewStatus.PENDING)
        assigned = engine.get_queue(ReviewStatus.ASSIGNED)
        assert len(pending) == 1
        assert len(assigned) == 1
        assert pending[0].ticket_id == t1.ticket_id
        assert assigned[0].ticket_id == t2.ticket_id

    def test_get_queue_empty_status(self) -> None:
        engine = OversightEngine()
        assert engine.get_queue(ReviewStatus.APPROVED) == []
        assert engine.get_queue(ReviewStatus.DENIED) == []
        assert engine.get_queue(ReviewStatus.OVERRIDDEN) == []
        assert engine.get_queue(ReviewStatus.EXPIRED) == []

    def test_get_pending_count(self) -> None:
        engine = OversightEngine()
        assert engine.get_pending_count() == 0
        t1 = engine.submit_for_review("r1", "block", {})
        assert engine.get_pending_count() == 1
        engine.assign(t1.ticket_id, "reviewer")
        assert engine.get_pending_count() == 1  # assigned still counts
        engine.approve(t1.ticket_id, "reviewer")
        assert engine.get_pending_count() == 0

    def test_get_pending_count_after_deny(self) -> None:
        engine = OversightEngine()
        t1 = engine.submit_for_review("r1", "allow", {})
        engine.assign(t1.ticket_id, "reviewer")
        engine.deny(t1.ticket_id, "reviewer")
        assert engine.get_pending_count() == 0

    def test_get_pending_count_after_override(self) -> None:
        engine = OversightEngine()
        t1 = engine.submit_for_review("r1", "block", {})
        engine.assign(t1.ticket_id, "reviewer")
        engine.override(t1.ticket_id, "reviewer", "allow", "business need")
        assert engine.get_pending_count() == 0

    def test_get_pending_count_after_expiry(self) -> None:
        engine = OversightEngine(max_review_time_ms=1)
        t1 = engine.submit_for_review("r1", "block", {})
        assert engine.get_pending_count() == 1
        engine.check_expired(now_ns=t1.submitted_at_ns + 10_000_000_000)
        assert engine.get_pending_count() == 0


# --------------------------------------------------------------------------- #
#  ReviewQueue dataclass helpers
# --------------------------------------------------------------------------- #


class TestReviewQueueHelpers:
    """Test the convenience methods on ReviewQueue."""

    def test_default_construction(self) -> None:
        queue = ReviewQueue()
        assert queue.tickets == []
        assert queue.max_review_time_ms == 300_000

    def test_pending_filter(self) -> None:
        queue = ReviewQueue()
        t1 = ReviewTicket(
            ticket_id="t1", status=ReviewStatus.PENDING,
            request_id="r1", receipt_id="rcpt-1",
            system_decision="block", context_summary={}, submitted_at_ns=1,
        )
        t2 = ReviewTicket(
            ticket_id="t2", status=ReviewStatus.APPROVED,
            request_id="r2", receipt_id="rcpt-2",
            system_decision="allow", context_summary={}, submitted_at_ns=2,
            decided_at_ns=3, human_decision="approve",
        )
        queue.tickets = [t1, t2]
        assert queue.pending() == [t1]
        assert queue.resolved() == [t2]
        assert queue.expired() == []

    def test_assigned_filter(self) -> None:
        queue = ReviewQueue()
        t = ReviewTicket(
            ticket_id="t1", status=ReviewStatus.ASSIGNED,
            request_id="r1", receipt_id="rcpt-1",
            system_decision="block", context_summary={}, submitted_at_ns=1,
            assigned_to="reviewer-bob",
        )
        queue.tickets = [t]
        assert queue.assigned() == [t]
        assert queue.pending() == []

    def test_expired_filter(self) -> None:
        queue = ReviewQueue()
        t = ReviewTicket(
            ticket_id="t1", status=ReviewStatus.EXPIRED,
            request_id="r1", receipt_id="rcpt-1",
            system_decision="block", context_summary={}, submitted_at_ns=1,
        )
        queue.tickets = [t]
        assert queue.expired() == [t]


# --------------------------------------------------------------------------- #
#  ReviewTicket frozen equality
# --------------------------------------------------------------------------- #


class TestReviewTicketEquality:
    """Frozen dataclasses get auto-generated __eq__."""

    def test_equal_tickets(self) -> None:
        t1 = ReviewTicket(
            ticket_id="t1", status=ReviewStatus.PENDING,
            request_id="r1", receipt_id="rcpt-1",
            system_decision="block", context_summary={}, submitted_at_ns=1,
        )
        t2 = ReviewTicket(
            ticket_id="t1", status=ReviewStatus.PENDING,
            request_id="r1", receipt_id="rcpt-1",
            system_decision="block", context_summary={}, submitted_at_ns=1,
        )
        assert t1 == t2
        # Note: frozen dataclass with dict field is not hashable (dict is unhashable)

    def test_different_tickets(self) -> None:
        t1 = ReviewTicket(
            ticket_id="t1", status=ReviewStatus.PENDING,
            request_id="r1", receipt_id="rcpt-1",
            system_decision="block", context_summary={}, submitted_at_ns=1,
        )
        t2 = ReviewTicket(
            ticket_id="t2", status=ReviewStatus.PENDING,
            request_id="r1", receipt_id="rcpt-1",
            system_decision="block", context_summary={}, submitted_at_ns=1,
        )
        assert t1 != t2


# --------------------------------------------------------------------------- #
#  End-to-end workflow
# --------------------------------------------------------------------------- #


class TestEndToEndWorkflow:
    """Complete workflows matching real-world usage."""

    def test_full_approve_workflow(self) -> None:
        engine = OversightEngine()
        ticket = engine.submit_for_review(
            "rcpt-1", "block", {"user": "alice", "action": "delete"}
        )
        engine.assign(ticket.ticket_id, "reviewer-bob")
        result = engine.approve(ticket.ticket_id, "reviewer-bob", "Confirmed by manager")

        assert result.status == ReviewStatus.APPROVED
        assert result.human_decision == "approve"
        assert engine.get_pending_count() == 0
        assert len(engine.get_queue(ReviewStatus.APPROVED)) == 1

    def test_full_override_workflow(self) -> None:
        engine = OversightEngine()
        ticket = engine.submit_for_review(
            "rcpt-1", "escalate", {"user": "bob", "action": "admin_access"}
        )
        engine.assign(ticket.ticket_id, "senior-reviewer")
        result = engine.override(
            ticket.ticket_id,
            "senior-reviewer",
            "allow",
            "Emergency access approved by CISO",
        )

        assert result.status == ReviewStatus.OVERRIDDEN
        assert result.system_decision == "escalate"
        assert result.override_effect == "allow"
        assert result.human_decision == "override"
        assert engine.get_pending_count() == 0
        assert len(engine.get_queue(ReviewStatus.OVERRIDDEN)) == 1

    def test_full_deny_workflow(self) -> None:
        engine = OversightEngine()
        ticket = engine.submit_for_review(
            "rcpt-1", "allow", {"user": "eve", "action": "data_export"}
        )
        engine.assign(ticket.ticket_id, "reviewer-alice")
        result = engine.deny(ticket.ticket_id, "reviewer-alice", "GDPR violation risk")

        assert result.status == ReviewStatus.DENIED
        assert result.human_decision == "deny"
        assert engine.get_pending_count() == 0
        assert len(engine.get_queue(ReviewStatus.DENIED)) == 1

    def test_mixed_queue(self) -> None:
        engine = OversightEngine()
        t1 = engine.submit_for_review("r1", "block", {})  # stays pending
        t2 = engine.submit_for_review("r2", "allow", {})
        engine.assign(t2.ticket_id, "r1")
        engine.approve(t2.ticket_id, "r1")
        t3 = engine.submit_for_review("r3", "escalate", {})
        engine.assign(t3.ticket_id, "r2")
        engine.deny(t3.ticket_id, "r2", "no")
        t4 = engine.submit_for_review("r4", "block", {})
        engine.assign(t4.ticket_id, "r3")
        engine.override(t4.ticket_id, "r3", "allow", "emergency")

        assert engine.get_pending_count() == 1  # t1
        assert len(engine.get_queue(ReviewStatus.PENDING)) == 1
        assert len(engine.get_queue(ReviewStatus.APPROVED)) == 1
        assert len(engine.get_queue(ReviewStatus.DENIED)) == 1
        assert len(engine.get_queue(ReviewStatus.OVERRIDDEN)) == 1
        assert len(engine.get_queue()) == 4

    def test_expiry_workflow(self) -> None:
        engine = OversightEngine(max_review_time_ms=500)
        t1 = engine.submit_for_review("r1", "block", {})
        engine.assign(t1.ticket_id, "reviewer")
        # Don't act — let it expire
        now_ns = t1.submitted_at_ns + 1_000_000_000
        expired = engine.check_expired(now_ns=now_ns)
        assert len(expired) == 1
        assert expired[0].status == ReviewStatus.EXPIRED
        assert engine.get_pending_count() == 0
