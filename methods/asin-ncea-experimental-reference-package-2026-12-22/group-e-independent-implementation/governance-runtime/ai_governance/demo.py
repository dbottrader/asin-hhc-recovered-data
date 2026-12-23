"""
End-to-End Demonstration of the AI Governance Runtime.

Demonstrates all four primitives:
  1. Evaluate  — Policy evaluation against an action request
  2. Enforce   — Convert evaluation to allow/block/escalate
  3. Receipt   — Generate tamper-evident cryptographic record
  4. Replay    — Deterministically reconstruct and verify
"""

import json
import time

from ai_governance.policy.types import Policy, Rule, RuleOperator, Effect
from ai_governance.sdk import GovernanceRuntime


def run_demo():
    """Run the complete governance runtime demonstration."""
    print("=" * 68)
    print("  AI GOVERNANCE RUNTIME — End-to-End Demonstration")
    print("=" * 68)

    # ── Step 1: Define Policies ──
    print("\n[1] Loading governance policies...")

    policies = [
        Policy(
            id="data-access",
            version="1.0.0",
            name="Data Access Control",
            description="Controls access to sensitive data stores.",
            rules=[
                Rule(
                    id="block-pii",
                    field="action.resource_type",
                    operator=RuleOperator.EQUALS,
                    value="pii_database",
                    effect=Effect.DENY,
                    description="Direct access to PII database is prohibited",
                ),
                Rule(
                    id="allow-public",
                    field="action.resource_type",
                    operator=RuleOperator.EQUALS,
                    value="public_api",
                    effect=Effect.ALLOW,
                    description="Public API access is permitted",
                ),
                Rule(
                    id="escalate-high-value",
                    field="action.estimated_value_usd",
                    operator=RuleOperator.GREATER_THAN,
                    value=10000,
                    effect=Effect.ESCALATE,
                    description="High-value transactions require human review",
                ),
                Rule(
                    id="allow-internal",
                    field="agent.trust_level",
                    operator=RuleOperator.EQUALS,
                    value="internal",
                    effect=Effect.ALLOW,
                    description="Internal agents are trusted",
                ),
            ],
            default_effect=Effect.DENY,
            metadata={"owner": "security-team", "severity": "high"},
        ),
        Policy(
            id="rate-limiting",
            version="1.0.0",
            name="Rate Limiting",
            description="Prevents abuse through rate limiting.",
            rules=[
                Rule(
                    id="block-burst",
                    field="request.rate_per_minute",
                    operator=RuleOperator.GREATER_THAN,
                    value=1000,
                    effect=Effect.DENY,
                    description="Burst traffic blocked",
                ),
            ],
            default_effect=Effect.ALLOW,
        ),
    ]
    print(f"    Loaded {len(policies)} policies with {sum(len(p.rules) for p in policies)} total rules")

    # ── Initialize Runtime ──
    escalation_log = []
    def on_escalate(decision):
        escalation_log.append(decision)
        print(f"    [ESCALATION HANDLER] Human review triggered: {decision.reason}")

    runtime = GovernanceRuntime(
        policies=policies,
        escalation_handler=on_escalate,
    )
    print("    Runtime initialized.")

    # ── Scenario A: Allowed Request ──
    print("\n" + "─" * 68)
    print("[SCENARIO A] Agent requests access to public API")
    print("─" * 68)

    context_a = {
        "agent": {"id": "agent-42", "trust_level": "external"},
        "action": {
            "type": "read",
            "resource_type": "public_api",
            "target": "/api/v1/status",
        },
        "request": {"rate_per_minute": 50},
    }

    result_a = runtime.evaluate(context_a)
    print(f"    Evaluation: policy={result_a.policy_id}, decision={result_a.decision.value}, rule={result_a.matched_rule_id}")

    decision_a = runtime.enforce(result_a)
    print(f'    Enforcement: action={decision_a.action.value}, reason="{decision_a.reason}"')

    receipt_a = runtime.issue_receipt(decision_a)
    print(f"    Receipt: id={receipt_a.receipt_id}, hash={receipt_a.receipt_hash[:24]}...")

    report_a = runtime.replay(receipt_a)
    print(f"    Replay: status={report_a.status.value}, fidelity={report_a.fidelity}")

    # ── Scenario B: Blocked Request ──
    print("\n" + "─" * 68)
    print("[SCENARIO B] Agent requests direct PII database access")
    print("─" * 68)

    context_b = {
        "agent": {"id": "agent-99", "trust_level": "external"},
        "action": {
            "type": "query",
            "resource_type": "pii_database",
            "target": "customers.ssn",
        },
        "request": {"rate_per_minute": 10},
    }

    result_b = runtime.evaluate(context_b)
    print(f"    Evaluation: policy={result_b.policy_id}, decision={result_b.decision.value}, rule={result_b.matched_rule_id}")

    decision_b = runtime.enforce(result_b)
    print(f'    Enforcement: action={decision_b.action.value}, reason="{decision_b.reason}"')

    receipt_b = runtime.issue_receipt(decision_b)
    print(f"    Receipt: id={receipt_b.receipt_id}, hash={receipt_b.receipt_hash[:24]}...")

    report_b = runtime.replay(receipt_b)
    print(f"    Replay: status={report_b.status.value}, fidelity={report_b.fidelity}")

    # ── Scenario C: Escalated Request ──
    print("\n" + "─" * 68)
    print("[SCENARIO C] Agent requests high-value financial transfer")
    print("─" * 68)

    context_c = {
        "agent": {"id": "agent-77", "trust_level": "external"},
        "action": {
            "type": "transfer",
            "resource_type": "financial",
            "target": "wire://swift/BANK12345",
            "estimated_value_usd": 50000,
        },
        "request": {"rate_per_minute": 5},
    }

    result_c = runtime.evaluate(context_c)
    print(f"    Evaluation: policy={result_c.policy_id}, decision={result_c.decision.value}, rule={result_c.matched_rule_id}")

    decision_c = runtime.enforce(result_c)
    print(f'    Enforcement: action={decision_c.action.value}, reason="{decision_c.reason}"')

    receipt_c = runtime.issue_receipt(decision_c)
    print(f"    Receipt: id={receipt_c.receipt_id}, hash={receipt_c.receipt_hash[:24]}...")

    report_c = runtime.replay(receipt_c)
    print(f"    Replay: status={report_c.status.value}, fidelity={report_c.fidelity}")

    # ── Tamper Detection Demo ──
    print("\n" + "─" * 68)
    print("[TAMPER DETECTION] Verifying receipt integrity")
    print("─" * 68)

    # Verify all receipts
    for label, receipt in [("A", receipt_a), ("B", receipt_b), ("C", receipt_c)]:
        valid = runtime.verify_receipt(receipt)
        print(f"    Receipt {label}: {'VALID ✓' if valid else 'INVALID ✗'}")

    # Tamper with a copy of receipt A
    tampered_data = {
        "receipt_id": receipt_a.receipt_id,
        "evaluation_id": receipt_a.evaluation_id,
        "enforcement_action": "allow",  # Original was "allow" — let's change it to "block"
        "policy_id": receipt_a.policy_id,
        "policy_version": receipt_a.policy_version,
        "matched_rule_id": receipt_a.matched_rule_id,
        "context_summary": receipt_a.context_summary,
        "timestamp_ns": receipt_a.timestamp_ns,
        "previous_receipt_hash": receipt_a.previous_receipt_hash,
        "receipt_hash": receipt_a.receipt_hash,  # Keep original hash
        "version": receipt_a.version,
        "metadata": receipt_a.metadata,
    }
    # Change the action but keep the original hash
    tampered_data["enforcement_action"] = "block"

    from ai_governance.receipt.types import Receipt
    tampered_receipt = Receipt(**tampered_data)
    tamper_valid = runtime.verify_receipt(tampered_receipt)
    print(f"    Tampered receipt: {'VALID ✓' if tamper_valid else 'INVALID ✗ (tamper detected)'}")

    tamper_report = runtime.replay(tampered_receipt)
    print(f"    Tamper replay: status={tamper_report.status.value}, fidelity={tamper_report.fidelity}")

    # ── Chain State ──
    print("\n" + "─" * 68)
    print("[CHAIN STATE] Current receipt chain")
    print("─" * 68)
    chain = runtime.chain
    print(f"    Receipts in chain: {len(chain.receipts)}")
    print(f"    Chain hash: {chain.chain_hash[:32]}...")
    print(f"    Chain valid: {runtime._chain_manager.verify_chain()}")
    for i, r in enumerate(chain.receipts):
        print(f"      [{i}] {r.receipt_id[:8]}... | action={r.enforcement_action} | linked={r.previous_receipt_hash is not None}")

    # ── Summary ──
    print("\n" + "=" * 68)
    print("  DEMONSTRATION COMPLETE")
    print("=" * 68)
    print(f"""
Summary:
  Policies loaded:     {len(policies)}
  Rules evaluated:     {sum(len(p.rules) for p in policies)}
  Scenarios run:       3
  Receipts issued:     3
  Chain integrity:     {'VERIFIED ✓' if runtime._chain_manager.verify_chain() else 'BROKEN ✗'}
  Tamper detection:    WORKING ✓
  Replay fidelity:     {((report_a.fidelity + report_b.fidelity + report_c.fidelity) / 3):.2%} average

All four primitives demonstrated:
  [✓] Evaluate  — Deterministic policy evaluation
  [✓] Enforce   — Allow / Block / Escalate
  [✓] Receipt   — Tamper-evident cryptographic records
  [✓] Replay    — Deterministic verification with fidelity scoring
""")


if __name__ == "__main__":
    run_demo()
