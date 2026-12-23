# AI Governance Runtime

A vendor-neutral AI governance runtime that makes probabilistic AI systems **auditable**, **enforceable**, **replayable**, and **human-accountable** with minimal integration overhead.

> **Infrastructure, not a foundation model.** This project provides the governance layer that sits between AI agents and the actions they request — evaluating every decision against policy, enforcing outcomes, cryptographically receipting results, and enabling third-party replay verification.

---

## Four Primitives

| Primitive | Purpose | Target Latency |
|-----------|---------|---------------|
| **Evaluate** | Deterministic policy evaluation | < 1ms (100 rules) |
| **Enforce** | Allow, block, or escalate execution | < 0.1ms |
| **Issue Receipt** | Generate tamper-evident cryptographic record | < 1ms |
| **Replay** | Deterministically reconstruct the decision | < 2ms |

---

## Quick Start

### Installation

```bash
git clone <repository>
cd ai-governance-runtime
pip install -e ".[dev]"
```

### Run the Demo

```bash
aigov demo
```

This demonstrates all four primitives with three scenarios: allowed, blocked, and escalated actions — plus tamper detection and chain verification.

### Run Tests

```bash
# Unit + integration tests
python -m pytest tests/ -v

# Performance benchmarks
python -m pytest benchmarks/ -v --benchmark-only
```

### Programmatic Usage

```python
from ai_governance.sdk import GovernanceRuntime
from ai_governance.policy.types import Policy, Rule, RuleOperator, Effect

# Define a policy
policy = Policy(
    id="data-access",
    version="1.0.0",
    name="Data Access Control",
    rules=[
        Rule(
            id="allow-public",
            field="resource",
            operator=RuleOperator.EQUALS,
            value="public",
            effect=Effect.ALLOW,
        ),
        Rule(
            id="deny-secret",
            field="resource",
            operator=RuleOperator.EQUALS,
            value="secret",
            effect=Effect.DENY,
        ),
    ],
    default_effect=Effect.DENY,
)

# Initialize runtime
runtime = GovernanceRuntime(policies=[policy])

# Evaluate an action request
context = {"resource": "public", "agent": "agent-42"}
result = runtime.evaluate(context)
print(f"Decision: {result.decision.value}")  # "allow"

# Enforce
decision = runtime.enforce(result)

# Issue tamper-evident receipt
receipt = runtime.issue_receipt(decision)
print(f"Receipt hash: {receipt.receipt_hash}")

# Third-party replay verification
report = runtime.replay(receipt)
print(f"Replay: {report.status.value}, fidelity: {report.fidelity}")
```

### CLI Usage

```bash
# Evaluate a policy
aigov evaluate --policy policies.json --context '{"resource":"public"}'

# Verify a receipt
aigov verify --receipt receipt.json

# Replay a decision
aigov replay --receipt receipt.json --policy policies.json

# Show receipt chain
aigov chain

# Run benchmarks
aigov benchmark
```

---

## Architecture

```
Agent Request
    │
    ▼
┌─────────────────────────────────────────────────────────────┐
│                    GovernanceRuntime                          │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐  │
│  │ Evaluate │──│ Enforce  │──│ Receipt  │──│  Replay  │  │
│  │          │  │          │  │          │  │          │  │
│  │ Policy   │  │ ALLOW/   │  │ SHA-256  │  │ Fidelity │  │
│  │Evaluator │  │BLOCK/    │  │  Hash    │  │  Verify  │  │
│  │          │  │ESCALATE  │  │  Chain   │  │          │  │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘  │
└─────────────────────────────────────────────────────────────┘
    │
    ▼
Receipt Chain (append-only, tamper-evident)
```

See [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) for full details.

---

## Repository Structure

```
ai-governance-runtime/
├── ai_governance/              # Core package
│   ├── policy/                  # Policy Engine
│   │   ├── types.py             # Data models (Rule, Policy, EvaluationResult)
│   │   ├── schema.py            # JSON schema validation
│   │   └── evaluator.py         # Deterministic evaluator
│   ├── enforcement/             # Enforcement Layer
│   │   ├── types.py             # Decision, Ticket models
│   │   └── engine.py            # Allow/block/escalate logic
│   ├── receipt/                 # Receipt Engine
│   │   ├── types.py             # Receipt, ReceiptChain models
│   │   ├── engine.py            # SHA-256 receipt generation
│   │   └── chain.py             # Tamper-evident chain manager
│   ├── replay/                  # Replay Engine
│   │   ├── types.py             # ReplayReport model
│   │   └── engine.py            # Deterministic reconstruction
│   ├── sdk.py                   # Unified SDK (all 4 primitives)
│   ├── cli.py                   # Command-line interface
│   └── demo.py                  # End-to-end demonstration
├── tests/                       # Unit + integration tests
├── benchmarks/                  # Performance benchmarks
├── docs/                        # Documentation
│   ├── ARCHITECTURE.md          # System architecture
│   ├── PROTOCOL.md              # Protocol specification (joint ownership)
│   └── API_SPEC.md              # Public API reference
├── README.md                    # This file
├── setup.py
├── pyproject.toml
└── requirements.txt
```

---

## Benchmarks (Sample)

Run on a standard development machine:

| Operation | Mean Latency | Target | Status |
|-----------|-------------|--------|--------|
| Evaluate (100 rules) | ~15 μs | < 1ms | **18× faster** |
| Enforce decision | ~2.2 μs | < 0.1ms | **45× faster** |
| Receipt generation | ~67 μs | < 1ms | **15× faster** |
| Receipt verification | ~19 μs | < 1ms | **53× faster** |
| Replay | ~41 μs | < 2ms | **49× faster** |
| **Full pipeline** | **~128 μs** | **< 5ms** | **39× faster** |
| Replay fidelity | **100%** | **100%** | **PASS** |

---

## Engineering Principles

1. **Intelligence proposes. Governance evaluates.** The runtime never makes decisions — it evaluates them against policy.
2. **Humans retain authority.** ESCALATE routes decisions to human review.
3. **Every important action is receipted.** Cryptographic receipts create an audit trail.
4. **Every receipt is replayable.** Third parties can independently verify any decision.
5. **Every claim is backed by evidence.** No assertions without proof.

---

## Charters

| Area | Owner | Key Deliverables |
|------|-------|-----------------|
| **Runtime** | Ryan | SDK, policy engine, enforcement, replay, benchmarks |
| **Platform** | Dennis | Repo structure, docs, provenance workflow, onboarding, UI |
| **Joint** | Both | Protocol spec, evidence model, security, versioning, roadmap |

---

## Protocol Specification

The protocol defines:
- **Evidence model**: Every claim must be backed by a receipt, evaluation record, audit log, or human attestation
- **Receipt format**: SHA-256 hashed, chain-linked, version "1.0"
- **Security assumptions**: Collision-resistant hashing, append-only chains, immutable policies
- **Replay protocol**: Deterministic reconstruction with fidelity scoring

See [`docs/PROTOCOL.md`](docs/PROTOCOL.md) for the complete specification.

---

## API Reference

See [`docs/API_SPEC.md`](docs/API_SPEC.md) for complete API documentation with type signatures, parameters, and code examples for all public interfaces.

---

## License

Apache 2.0

---

> *"Hold yourselves to the same standard you are proposing for the software — make every major architectural claim earn its place through a working prototype, reproducible benchmarks, and independent review."*
