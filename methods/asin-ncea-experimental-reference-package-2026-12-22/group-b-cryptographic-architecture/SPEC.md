# SPEC.md — AI Governance Runtime (v1)

## 1. Overview

Vendor-neutral AI governance runtime providing four primitives:
1. **Evaluate** — Deterministic policy evaluation against an action request.
2. **Enforce** — Allow or block execution; support human escalation.
3. **Issue Receipt** — Generate a tamper-evident cryptographic record of every decision.
4. **Replay** — Deterministically reconstruct the decision from a receipt + inputs.

Language: Python 3.10+
Package: `ai_governance`
Entrypoint: `aigov` (CLI)

---

## 2. Directory Structure

```
ai-governance-runtime/
├── ai_governance/                 # Main Python package
│   ├── __init__.py               # Package version, public exports
│   ├── policy/                   # Policy Engine
│   │   ├── __init__.py
│   │   ├── schema.py             # Policy JSON schema + validation
│   │   ├── evaluator.py          # Deterministic policy evaluation
│   │   └── types.py              # Policy dataclasses
│   ├── enforcement/              # Enforcement Layer
│   │   ├── __init__.py
│   │   ├── engine.py             # Allow/block/escalate logic
│   │   └── types.py              # Decision types
│   ├── receipt/                  # Receipt Engine
│   │   ├── __init__.py
│   │   ├── engine.py             # Receipt generation
│   │   ├── chain.py              # Tamper-evident chain
│   │   └── types.py              # Receipt dataclasses
│   ├── replay/                   # Replay Engine
│   │   ├── __init__.py
│   │   ├── engine.py             # Deterministic reconstruction
│   │   └── types.py              # Replay report types
│   ├── sdk.py                    # Unified SDK (facade over all modules)
│   └── cli.py                    # Click-based CLI
├── benchmarks/                   # Performance benchmarks
│   ├── __init__.py
│   └── test_latency.py
├── demo/                         # End-to-end demonstration
│   ├── demo.py                   # Main demo script
│   └── demo_policies.json        # Sample policies
├── tests/                        # Unit + integration tests
│   ├── test_policy.py
│   ├── test_enforcement.py
│   ├── test_receipt.py
│   ├── test_replay.py
│   └── test_integration.py
├── docs/                         # Documentation
│   ├── ARCHITECTURE.md           # System architecture
│   ├── PROTOCOL.md               # Protocol specification (joint ownership)
│   └── API_SPEC.md               # Public API specification
├── README.md                     # Developer onboarding
├── setup.py                      # Package setup
├── pyproject.toml                # Modern Python packaging + tools config
└── requirements.txt
```

---

## 3. Module Specifications

### 3.1 Policy Engine (`ai_governance.policy`)

#### 3.1.1 Data Types (`types.py`)

```python
from dataclasses import dataclass, field
from typing import Dict, List, Any, Optional
from enum import Enum

class RuleOperator(str, Enum):
    EQUALS = "equals"
    NOT_EQUALS = "not_equals"
    GREATER_THAN = "greater_than"
    LESS_THAN = "less_than"
    CONTAINS = "contains"
    IN = "in"
    REGEX_MATCH = "regex_match"
    ALWAYS = "always"
    NEVER = "never"

class Effect(str, Enum):
    ALLOW = "allow"
    DENY = "deny"
    ESCALATE = "escalate"   # Human review required

@dataclass(frozen=True)
class Rule:
    """A single policy rule."""
    id: str
    field: str              # Dot-notation path into context, e.g., "action.type"
    operator: RuleOperator
    value: Any = None       # Comparison value (optional for always/never)
    effect: Effect = Effect.DENY
    description: str = ""

@dataclass(frozen=True)
class Policy:
    """A policy is an ordered list of rules evaluated top-down."""
    id: str
    version: str
    name: str
    description: str = ""
    rules: List[Rule] = field(default_factory=list)
    default_effect: Effect = Effect.DENY  # If no rule matches
    metadata: Dict[str, Any] = field(default_factory=dict)

@dataclass(frozen=True)
class EvaluationResult:
    """Result of evaluating a policy against a context."""
    policy_id: str
    policy_version: str
    decision: Effect        # Final decision
    matched_rule_id: Optional[str] = None  # Which rule triggered
    context_snapshot: Dict[str, Any] = field(default_factory=dict)
    timestamp_ns: int = 0   # nanoseconds since epoch for determinism
    evaluation_id: str = ""  # Unique ID for this evaluation
```

#### 3.1.2 Schema (`schema.py`)

```python
def validate_policy_json(policy_dict: dict) -> None:
    """Validate a raw dict against the policy JSON schema.
    Raises ValueError with descriptive message if invalid."""
    ...

def policy_from_dict(policy_dict: dict) -> Policy:
    """Convert validated dict to Policy object."""
    ...

def policy_to_dict(policy: Policy) -> dict:
    """Serialize Policy to dict."""
    ...

# JSON Schema constant
POLICY_JSON_SCHEMA = {
    "$schema": "http://json-schema.org/draft-07/schema#",
    "type": "object",
    "required": ["id", "version", "name"],
    "properties": {
        "id": {"type": "string", "pattern": "^[a-zA-Z0-9_-]+$"},
        "version": {"type": "string"},
        "name": {"type": "string"},
        "description": {"type": "string"},
        "rules": {
            "type": "array",
            "items": {
                "type": "object",
                "required": ["id", "field", "operator"],
                "properties": {
                    "id": {"type": "string"},
                    "field": {"type": "string"},
                    "operator": {"enum": ["equals", "not_equals", "greater_than", "less_than",
                                         "contains", "in", "regex_match", "always", "never"]},
                    "value": {},  # any type
                    "effect": {"enum": ["allow", "deny", "escalate"]},
                    "description": {"type": "string"}
                }
            }
        },
        "default_effect": {"enum": ["allow", "deny", "escalate"]},
        "metadata": {"type": "object"}
    }
}
```

#### 3.1.3 Evaluator (`evaluator.py`)

```python
class PolicyEvaluator:
    """Deterministic policy evaluator. Thread-safe. No external state."""

    def __init__(self, policies: List[Policy]):
        """Initialize with an ordered list of policies."""
        ...

    def evaluate(self, context: Dict[str, Any]) -> EvaluationResult:
        """Evaluate all policies against the given context.
        Returns the first non-ALLOW result, or final ALLOW if all pass.
        Deterministic: same context always produces same result.
        """
        ...

    def evaluate_all(self, context: Dict[str, Any]) -> List[EvaluationResult]:
        """Evaluate all policies, return per-policy results."""
        ...

def _resolve_field(context: Dict[str, Any], field: str) -> Any:
    """Resolve dot-notation field path from context dict.
    E.g., 'action.type' -> context['action']['type']
    Returns None if path doesn't exist.
    """
    ...

def _apply_operator(field_value: Any, operator: RuleOperator, compare_value: Any) -> bool:
    """Apply the operator. Must be deterministic."""
    ...
```

**Determinism requirements:**
- Rules evaluated in list order.
- First matching rule's effect is returned.
- If no rule matches, `default_effect` is returned.
- `timestamp_ns` is captured at evaluation start.
- `evaluation_id` = SHA-256 of (sorted context items + policy_id + timestamp_ns) hex-truncated to 16 chars.

---

### 3.2 Enforcement Layer (`ai_governance.enforcement`)

#### 3.2.1 Data Types (`types.py`)

```python
from dataclasses import dataclass, field
from typing import Dict, Any, Optional, Callable
from enum import Enum

class EnforcementAction(str, Enum):
    ALLOW = "allow"
    BLOCK = "block"
    ESCALATE = "escalate"   # Hand to human

@dataclass(frozen=True)
class EnforcementDecision:
    """Final enforcement decision."""
    action: EnforcementAction
    evaluation_result: EvaluationResult  # From policy engine
    reason: str = ""
    escalation_recipient: Optional[str] = None  # For ESCALATE
    metadata: Dict[str, Any] = field(default_factory=dict)

@dataclass(frozen=True)
class ExecutionTicket:
    """Ticket granted when action is ALLOWed. Must be presented to execute."""
    ticket_id: str
    evaluation_id: str
    granted_at_ns: int
    expires_at_ns: int  # TTL for ticket validity
    constraints: Dict[str, Any] = field(default_factory=dict)
```

#### 3.2.2 Engine (`engine.py`)

```python
class EnforcementEngine:
    """Converts evaluation results into enforcement decisions."""

    def __init__(
        self,
        escalation_handler: Optional[Callable[[EnforcementDecision], None]] = None,
        ticket_ttl_ms: int = 300_000,  # 5 min default
    ):
        ...

    def decide(self, evaluation_result: EvaluationResult) -> EnforcementDecision:
        """Convert evaluation result to enforcement decision.
        effect=ALLOW -> action=ALLOW
        effect=DENY  -> action=BLOCK
        effect=ESCALATE -> action=ESCALATE (calls escalation_handler if set)
        """
        ...

    def issue_ticket(self, decision: EnforcementDecision) -> Optional[ExecutionTicket]:
        """Issue an execution ticket for ALLOW decisions. Returns None for BLOCK/ESCALATE."""
        ...

    def validate_ticket(self, ticket: ExecutionTicket, at_ns: Optional[int] = None) -> bool:
        """Check if ticket is still valid (not expired)."""
        ...
```

---

### 3.3 Receipt Engine (`ai_governance.receipt`)

#### 3.3.1 Data Types (`types.py`)

```python
from dataclasses import dataclass, field
from typing import Dict, List, Any, Optional

@dataclass(frozen=True)
class Receipt:
    """Tamper-evident cryptographic receipt of a governance decision."""
    receipt_id: str           # Unique receipt identifier
    version: str = "1.0"      # Receipt format version
    evaluation_id: str        # Links to evaluation
    enforcement_action: str   # "allow" | "block" | "escalate"
    policy_id: str
    policy_version: str
    matched_rule_id: Optional[str]
    context_summary: Dict[str, Any]  # Sanitized snapshot of evaluation context
    timestamp_ns: int
    previous_receipt_hash: Optional[str]  # For chain integrity
    receipt_hash: str         # SHA-256 of this receipt's canonical content
    signature: Optional[str]  # Placeholder for future HSM/keystore signing
    metadata: Dict[str, Any] = field(default_factory=dict)

@dataclass(frozen=True)
class ReceiptChain:
    """Chain of receipts for tamper-evident audit trail."""
    receipts: List[Receipt] = field(default_factory=list)
    chain_hash: str = ""      # Hash of the full chain
```
```

#### 3.3.2 Receipt Engine (`engine.py`)

```python
class ReceiptEngine:
    """Generates cryptographic receipts for governance decisions."""

    def __init__(self, chain_store: Optional[Any] = None):
        """chain_store: optional persistence backend. In-memory default."""
        ...

    def issue(
        self,
        decision: EnforcementDecision,
        previous_receipt_hash: Optional[str] = None,
    ) -> Receipt:
        """Generate a tamper-evident receipt for a decision.
        receipt_hash = SHA-256(canonical_json(receipt_fields_excluding_hash_and_signature))
        """
        ...

    def verify(self, receipt: Receipt) -> bool:
        """Verify receipt integrity by recomputing the hash.
        Returns True if receipt has not been tampered with.
        """
        ...

    def canonicalize(self, receipt: Receipt) -> bytes:
        """Produce canonical byte representation for hashing.
        Deterministic: same receipt always produces same bytes.
        """
        ...
```

#### 3.3.3 Chain (`chain.py`)

```python
class ReceiptChainManager:
    """Manages a tamper-evident chain of receipts."""

    def __init__(self, storage_path: Optional[str] = None):
        """If storage_path is provided, persist chain to disk.
        Otherwise in-memory only."""
        ...

    def append(self, receipt: Receipt) -> Receipt:
        """Append receipt to chain, linking previous hash.
        Returns receipt with updated previous_receipt_hash.
        """
        ...

    def verify_chain(self) -> bool:
        """Verify entire chain integrity.
        Each receipt's previous_receipt_hash must match prior receipt's receipt_hash.
        Returns True if chain is intact.
        """
        ...

    def get_chain(self) -> ReceiptChain:
        """Return current chain state."""
        ...

    def get_receipt(self, receipt_id: str) -> Optional[Receipt]:
        ...
```

---

### 3.4 Replay Engine (`ai_governance.replay`)

#### 3.4.1 Data Types (`types.py`)

```python
from dataclasses import dataclass, field
from typing import Dict, List, Any
from enum import Enum

class ReplayStatus(str, Enum):
    VERIFIED = "verified"       # Replay matches original exactly
    MISMATCH = "mismatch"       # Replay differs from recorded outcome
    CORRUPTED = "corrupted"     # Receipt failed integrity check
    INCOMPLETE = "incomplete"   # Missing policy or context

@dataclass(frozen=True)
class ReplayReport:
    """Result of a replay operation."""
    status: ReplayStatus
    receipt_id: str
    original_decision: str
    replayed_decision: str
    fidelity: float           # 0.0 - 1.0 match score
    details: Dict[str, Any] = field(default_factory=dict)
    mismatches: List[str] = field(default_factory=list)
```
```

#### 3.4.2 Replay Engine (`engine.py`)

```python
class ReplayEngine:
    """Deterministically reconstruct decisions from receipts."""

    def __init__(self, policy_source: Any):
        """policy_source: callable or object that can retrieve policies by (id, version).
        Signature: get_policy(policy_id: str, version: str) -> Optional[Policy]
        """
        ...

    def replay(
        self,
        receipt: Receipt,
        full_context: Optional[Dict[str, Any]] = None,
    ) -> ReplayReport:
        """Replay a decision from a receipt.

        If full_context is provided, use it. Otherwise use context_summary from receipt.
        Reconstructs the policy, re-runs evaluation, compares outcomes.

        Returns ReplayReport with fidelity score and any mismatches.
        """
        ...

    def batch_replay(self, receipts: List[Receipt]) -> List[ReplayReport]:
        """Replay multiple receipts, return reports."""
        ...

    def _fidelity_score(
        self,
        original: Receipt,
        replayed: EvaluationResult,
    ) -> float:
        """Calculate fidelity score 0.0-1.0.
        1.0 = perfect match on decision, rule, policy.
        <1.0 = partial match with details in mismatches.
        """
        ...
```

---

### 3.5 SDK (`ai_governance.sdk`)

```python
class GovernanceRuntime:
    """Unified SDK — facade over all four primitives.
    Typical usage:
        rt = GovernanceRuntime(policies=[...])
        result = rt.evaluate(context)
        decision = rt.enforce(result)
        receipt = rt.issue_receipt(decision)
        report = rt.replay(receipt)  # Verify
    """

    def __init__(
        self,
        policies: List[Policy],
        escalation_handler: Optional[Callable] = None,
        chain_storage: Optional[str] = None,
        ticket_ttl_ms: int = 300_000,
    ):
        ...

    def evaluate(self, context: Dict[str, Any]) -> EvaluationResult:
        """Primitive 1: Evaluate policy against context."""
        ...

    def enforce(self, evaluation_result: EvaluationResult) -> EnforcementDecision:
        """Primitive 2: Convert evaluation to enforcement action."""
        ...

    def issue_receipt(self, decision: EnforcementDecision) -> Receipt:
        """Primitive 3: Generate tamper-evident receipt."""
        ...

    def replay(self, receipt: Receipt, full_context: Optional[Dict[str, Any]] = None) -> ReplayReport:
        """Primitive 4: Deterministically replay decision."""
        ...

    def request_execution(
        self,
        context: Dict[str, Any],
        action: Callable,
    ) -> Any:
        """Convenience: evaluate -> enforce -> issue_receipt -> if allowed, execute action.
        Returns action result or raises EnforcementError.
        """
        ...
```

---

### 3.6 CLI (`ai_governance.cli`)

Entrypoint: `aigov`

Commands:
```bash
aigov evaluate --policy FILE --context JSON    # Evaluate policy
aigov enforce --result FILE                    # Make enforcement decision
aigov receipt --decision FILE                  # Issue receipt
aigov replay --receipt FILE [--context FILE]   # Replay decision
aigov verify --receipt FILE                    # Verify receipt integrity
aigov chain --storage PATH                     # Show receipt chain
aigov demo                                     # Run full demo
aigov benchmark                                # Run benchmarks
```

---

## 4. Protocol Specification (Joint Ownership)

### 4.1 Evidence Model

Every claim must be backed by evidence. Evidence types:
- `receipt`: A cryptographic receipt (primary)
- `evaluation`: Policy evaluation record
- `audit_log`: Structured log entry
- `human_attestation`: Signed human review record

### 4.2 Claim Boundaries

A **claim** is any assertion the runtime makes about a decision:
- "Action X was allowed at time T" — backed by receipt
- "Policy P was in effect at time T" — backed by policy version + receipt chain
- "Decision was deterministic" — backed by replay verification

Claims without evidence are invalid.

### 4.3 Security Assumptions

1. **Receipt integrity**: SHA-256 collision resistance.
2. **Chain integrity**: Receipt chain is append-only; tampering breaks chain hash.
3. **Policy immutability**: Policies are versioned; never mutate in place.
4. **Clock monotonicity**: System clock must not go backwards between evaluations.
5. **Human escalation**: Escalation handler is trusted; out of scope to verify.

### 4.4 Versioning

- Receipt format version: "1.0"
- Policy version: semantic versioning per policy
- API version: follows package version
- Protocol version: "1.0"

---

## 5. Benchmarks

### 5.1 Latency Benchmarks

```python
# benchmarks/test_latency.py
# Uses pytest-benchmark

def test_evaluate_latency(benchmark):
    """Policy evaluation must complete in < 1ms for 100 rules."""
    ...

def test_enforce_latency(benchmark):
    """Enforcement decision in < 0.1ms."""
    ...

def test_receipt_generation_latency(benchmark):
    """Receipt generation in < 1ms."""
    ...

def test_receipt_verification_latency(benchmark):
    """Receipt verification in < 1ms."""
    ...

def test_replay_latency(benchmark):
    """Full replay in < 2ms."""
    ...

def test_end_to_end_latency(benchmark):
    """Evaluate + enforce + receipt + replay < 5ms."""
    ...
```

### 5.2 Replay Fidelity Benchmarks

```python
def test_replay_fidelity_100_percent():
    """Replay fidelity must be 1.0 for uncorrupted receipts."""
    ...

def test_chain_integrity_detection():
    """Chain verification must detect any tampered receipt."""
    ...
```

---

## 6. Demo Script

```python
# demo/demo.py — Full demonstration

Steps:
1. Load sample policies (demo_policies.json)
2. Simulate agent action request (context dict)
3. Runtime.evaluate(context) -> EvaluationResult
4. Runtime.enforce(result) -> EnforcementDecision
5. Runtime.issue_receipt(decision) -> Receipt
6. Print receipt JSON
7. Runtime.replay(receipt) -> ReplayReport
8. Print replay report — verify 100% fidelity
9. Intentionally tamper with receipt copy
10. Show verification failure
11. Print chain state
12. Print benchmark summary
```

---

## 7. Interface Contracts Summary

| Module | Input | Output | Deterministic |
|--------|-------|--------|--------------|
| PolicyEvaluator.evaluate | Policy[] + context dict | EvaluationResult | Yes |
| EnforcementEngine.decide | EvaluationResult | EnforcementDecision | Yes |
| EnforcementEngine.issue_ticket | EnforcementDecision | ExecutionTicket | Yes |
| ReceiptEngine.issue | EnforcementDecision + prev_hash | Receipt | Yes |
| ReceiptEngine.verify | Receipt | bool | Yes |
| ReceiptChainManager.append | Receipt | Receipt (linked) | Yes |
| ReplayEngine.replay | Receipt + optional context | ReplayReport | Yes |
| GovernanceRuntime.request_execution | context + callable | result or error | Yes |

---

## 8. Integration Points

1. **Agent -> Runtime**: Agent calls `GovernanceRuntime.evaluate()` before action.
2. **Runtime -> Agent**: Returns decision + ticket; agent presents ticket to execute.
3. **Runtime -> Receipt Chain**: Every decision appends to chain.
4. **Auditor -> Replay**: Third party replays receipt to verify decision.
5. **Human -> Escalation**: escalation_handler callback for human review.
