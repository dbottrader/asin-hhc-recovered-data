"""
AI Governance CLI — Command-line interface for the governance runtime.

Entrypoint: aigov

Commands:
    evaluate    Evaluate a policy against a context
    enforce     Make an enforcement decision
    receipt     Issue a receipt for a decision
    replay      Replay a decision from a receipt
    verify      Verify receipt integrity
    chain       Show receipt chain
    demo        Run full demonstration
    benchmark   Run performance benchmarks
"""

import json
import sys
import time
from pathlib import Path

import click

from ai_governance.policy.schema import policy_from_dict
from ai_governance.policy.evaluator import PolicyEvaluator
from ai_governance.enforcement.engine import EnforcementEngine
from ai_governance.receipt.engine import ReceiptEngine
from ai_governance.receipt.chain import ReceiptChainManager
from ai_governance.replay.engine import ReplayEngine
from ai_governance.sdk import GovernanceRuntime


@click.group()
@click.version_option(version="1.0.0", prog_name="aigov")
def main():
    """AI Governance Runtime — Evaluate, Enforce, Receipt, Replay."""
    pass


@main.command()
@click.option("--policy", "-p", required=True, type=click.Path(exists=True),
              help="Path to JSON policy file.")
@click.option("--context", "-c", required=True, help="JSON context string or @file path.")
@click.option("--all", "evaluate_all", is_flag=True, help="Evaluate all policies individually.")
def evaluate(policy, context, evaluate_all):
    """Evaluate policy against a context."""
    policies = _load_policies(policy)
    ctx = _load_context(context)
    runtime = GovernanceRuntime(policies=policies)

    if evaluate_all:
        results = runtime.evaluate_all(ctx)
        for r in results:
            click.echo(json.dumps({
                "policy_id": r.policy_id,
                "policy_version": r.policy_version,
                "decision": r.decision.value,
                "matched_rule": r.matched_rule_id,
                "evaluation_id": r.evaluation_id,
            }, indent=2))
    else:
        result = runtime.evaluate(ctx)
        click.echo(json.dumps({
            "policy_id": result.policy_id,
            "policy_version": result.policy_version,
            "decision": result.decision.value,
            "matched_rule": result.matched_rule_id,
            "evaluation_id": result.evaluation_id,
        }, indent=2))


@main.command()
@click.option("--result", "result_file", required=True, type=click.Path(exists=True),
              help="Path to EvaluationResult JSON file.")
def enforce(result_file):
    """Convert evaluation result to enforcement decision."""
    from ai_governance.policy.types import EvaluationResult, Effect
    with open(result_file) as f:
        data = json.load(f)
    result = EvaluationResult(
        policy_id=data["policy_id"],
        policy_version=data["policy_version"],
        decision=Effect(data["decision"]),
        matched_rule_id=data.get("matched_rule_id"),
        context_snapshot=data.get("context_snapshot", {}),
        timestamp_ns=data.get("timestamp_ns", 0),
        evaluation_id=data.get("evaluation_id", ""),
    )
    engine = EnforcementEngine()
    decision = engine.decide(result)
    click.echo(json.dumps({
        "action": decision.action.value,
        "reason": decision.reason,
        "evaluation_id": result.evaluation_id,
    }, indent=2))


@main.command()
@click.option("--decision", "decision_file", required=True, type=click.Path(exists=True),
              help="Path to EnforcementDecision JSON file.")
def receipt(decision_file):
    """Issue a tamper-evident receipt for a decision."""
    from ai_governance.policy.types import EvaluationResult, Effect
    from ai_governance.enforcement.types import EnforcementDecision, EnforcementAction
    with open(decision_file) as f:
        data = json.load(f)

    eval_data = data["evaluation_result"]
    ev_result = EvaluationResult(
        policy_id=eval_data["policy_id"],
        policy_version=eval_data["policy_version"],
        decision=Effect(eval_data["decision"]),
        matched_rule_id=eval_data.get("matched_rule_id"),
        context_snapshot=eval_data.get("context_snapshot", {}),
        timestamp_ns=eval_data.get("timestamp_ns", 0),
        evaluation_id=eval_data.get("evaluation_id", ""),
    )
    decision = EnforcementDecision(
        action=EnforcementAction(data["action"]),
        evaluation_result=ev_result,
        reason=data.get("reason", ""),
    )
    engine = ReceiptEngine()
    r = engine.issue(decision)
    click.echo(json.dumps({
        "receipt_id": r.receipt_id,
        "evaluation_id": r.evaluation_id,
        "enforcement_action": r.enforcement_action,
        "policy_id": r.policy_id,
        "receipt_hash": r.receipt_hash,
        "previous_receipt_hash": r.previous_receipt_hash,
        "timestamp_ns": r.timestamp_ns,
    }, indent=2))


@main.command()
@click.option("--receipt", "receipt_file", required=True, type=click.Path(exists=True),
              help="Path to Receipt JSON file.")
@click.option("--policy", "-p", type=click.Path(exists=True),
              help="Path to policy file for replay context.")
def replay(receipt_file, policy):
    """Replay a decision from a receipt."""
    from ai_governance.receipt.types import Receipt
    with open(receipt_file) as f:
        data = json.load(f)

    r = Receipt(
        receipt_id=data["receipt_id"],
        evaluation_id=data["evaluation_id"],
        enforcement_action=data["enforcement_action"],
        policy_id=data["policy_id"],
        policy_version=data["policy_version"],
        matched_rule_id=data.get("matched_rule_id"),
        context_summary=data.get("context_summary", {}),
        timestamp_ns=data["timestamp_ns"],
        previous_receipt_hash=data.get("previous_receipt_hash"),
        receipt_hash=data["receipt_hash"],
        version=data.get("version", "1.0"),
        signature=data.get("signature"),
        metadata=data.get("metadata", {}),
    )

    policies = _load_policies(policy) if policy else []
    runtime = GovernanceRuntime(policies=policies)
    report = runtime.replay(r)

    click.echo(json.dumps({
        "status": report.status.value,
        "receipt_id": report.receipt_id,
        "original_decision": report.original_decision,
        "replayed_decision": report.replayed_decision,
        "fidelity": report.fidelity,
        "mismatches": report.mismatches,
    }, indent=2))


@main.command()
@click.option("--receipt", "receipt_file", required=True, type=click.Path(exists=True),
              help="Path to Receipt JSON file.")
def verify(receipt_file):
    """Verify receipt cryptographic integrity."""
    from ai_governance.receipt.types import Receipt
    from ai_governance.receipt.engine import ReceiptEngine
    with open(receipt_file) as f:
        data = json.load(f)

    r = Receipt(
        receipt_id=data["receipt_id"],
        evaluation_id=data["evaluation_id"],
        enforcement_action=data["enforcement_action"],
        policy_id=data["policy_id"],
        policy_version=data["policy_version"],
        matched_rule_id=data.get("matched_rule_id"),
        context_summary=data.get("context_summary", {}),
        timestamp_ns=data["timestamp_ns"],
        previous_receipt_hash=data.get("previous_receipt_hash"),
        receipt_hash=data["receipt_hash"],
        version=data.get("version", "1.0"),
        signature=data.get("signature"),
        metadata=data.get("metadata", {}),
    )
    engine = ReceiptEngine()
    valid = engine.verify(r)
    click.echo(json.dumps({"valid": valid, "receipt_id": r.receipt_id}, indent=2))


@main.command()
@click.option("--storage", "-s", help="Path to chain storage file.")
def chain(storage):
    """Show current receipt chain state."""
    cm = ReceiptChainManager(storage_path=storage)
    rc = cm.get_chain()
    click.echo(json.dumps({
        "receipt_count": len(rc.receipts),
        "chain_hash": rc.chain_hash,
        "chain_valid": cm.verify_chain(),
        "receipts": [
            {"receipt_id": r.receipt_id, "action": r.enforcement_action, "hash": r.receipt_hash[:16] + "..."}
            for r in rc.receipts
        ]
    }, indent=2))


@main.command()
def demo():
    """Run the full end-to-end demonstration."""
    from ai_governance.demo import run_demo
    run_demo()


@main.command()
def benchmark():
    """Run performance benchmarks."""
    click.echo("Running benchmarks...")
    import subprocess
    result = subprocess.run(
        [sys.executable, "-m", "pytest", "benchmarks/", "-v", "--benchmark-only"],
        capture_output=True,
        text=True,
    )
    click.echo(result.stdout)
    if result.returncode != 0:
        click.echo(result.stderr)
        sys.exit(result.returncode)


# ── Helpers ──

def _load_policies(path: str):
    """Load policies from a JSON file."""
    with open(path) as f:
        data = json.load(f)
    if isinstance(data, list):
        return [policy_from_dict(p) for p in data]
    return [policy_from_dict(data)]


def _load_context(context: str) -> dict:
    """Load context from JSON string or @file."""
    if context.startswith("@"):
        with open(context[1:]) as f:
            return json.load(f)
    return json.loads(context)


if __name__ == "__main__":
    main()
