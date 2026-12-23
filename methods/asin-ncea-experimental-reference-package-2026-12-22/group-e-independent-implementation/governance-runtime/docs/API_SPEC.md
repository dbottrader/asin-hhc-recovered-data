# AI Governance Runtime — Public API Specification

**Package:** `ai_governance`  
**Version:** 1.0.0  
**Python:** 3.10+  
**Entrypoint:** `aigov` (CLI)

---

## Table of Contents

1. [GovernanceRuntime](#1-governanceruntime)
2. [PolicyEvaluator](#2-policyevaluator)
3. [EnforcementEngine](#3-enforcementengine)
4. [ReceiptEngine](#4-receiptengine)
5. [ReceiptChainManager](#5-receiptchainmanager)
6. [ReplayEngine](#6-replayengine)
7. [CLI Reference](#7-cli-reference)
8. [Python Types](#8-python-types)
9. [Code Examples](#9-code-examples)

---

## 1. GovernanceRuntime

The `GovernanceRuntime` is the unified SDK — a facade that orchestrates all four primitives (Evaluate, Enforce, Receipt, Replay). It is the primary entry point for most applications.

### 1.1 Constructor

```python
class GovernanceRuntime:
    def __init__(
        self,
        policies: List[Policy],
        escalation_handler: Optional[Callable[[EnforcementDecision], None]] = None,
        chain_storage: Optional[str] = None,
        ticket_ttl_ms: int = 300_000,
    ) -> None:
        ...
```

**Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `policies` | `List[Policy]` | *(required)* | Policies to enforce, in priority order. The first policy producing a non-ALLOW result wins. |
| `escalation_handler` | `Callable[[EnforcementDecision], None] \| None` | `None` | Optional callback invoked when a decision escalates. Receives the full `EnforcementDecision`. |
| `chain_storage` | `str \| None` | `None` | Optional filesystem path for persistent receipt chain storage. If omitted, the chain is in-memory only. |
| `ticket_ttl_ms` | `int` | `300_000` | Execution ticket time-to-live in milliseconds. Default is 5 minutes. |

**Example:**

```python
from ai_governance.policy.types import Policy, Rule, RuleOperator, Effect
from ai_governance.sdk import GovernanceRuntime

policies = [
    Policy(
        id="data-access",
        version="1.0.0",
        name="Data Access Control",
        rules=[
            Rule(id="allow-public", field="resource", operator=RuleOperator.EQUALS,
                 value="public", effect=Effect.ALLOW),
            Rule(id="deny-secret", field="resource", operator=RuleOperator.EQUALS,
                 value="secret", effect=Effect.DENY),
        ],
        default_effect=Effect.DENY,
    ),
]

runtime = GovernanceRuntime(
    policies=policies,
    chain_storage="/var/lib/aigov/chain.json",
)
```

### 1.2 `evaluate()`

Evaluate policies against an action request context.

```python
def evaluate(self, context: Dict[str, Any]) -> EvaluationResult:
    ...
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `context` | `Dict[str, Any]` | Dictionary describing the action request. Supports nested dicts accessed via dot-notation in rules. |

**Returns:** `EvaluationResult` — The result from the first policy returning a non-ALLOW decision, or the last policy's result.

**Example:**

```python
context = {
    "agent": {"id": "agent-42", "trust_level": "external"},
    "action": {"type": "read", "resource": "public_api"},
}
result = runtime.evaluate(context)
print(result.decision)           # Effect.ALLOW
print(result.matched_rule_id)    # "allow-public"
print(result.evaluation_id)      # "a3f9e2d8c1b70456"
```

### 1.3 `evaluate_all()`

Evaluate all policies individually, returning per-policy results.

```python
def evaluate_all(self, context: Dict[str, Any]) -> List[EvaluationResult]:
    ...
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `context` | `Dict[str, Any]` | Dictionary describing the action request. |

**Returns:** `List[EvaluationResult]` — One result per loaded policy, in policy order.

**Example:**

```python
results = runtime.evaluate_all(context)
for r in results:
    print(f"Policy {r.policy_id}: {r.decision.value}")
```

### 1.4 `enforce()`

Convert an evaluation result into an enforcement decision.

```python
def enforce(self, evaluation_result: EvaluationResult) -> EnforcementDecision:
    ...
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `evaluation_result` | `EvaluationResult` | Result from `evaluate()` or `evaluate_all()`. |

**Returns:** `EnforcementDecision` — Contains the enforcement action (`ALLOW`, `BLOCK`, or `ESCALATE`) and reason.

**Example:**

```python
result = runtime.evaluate(context)
decision = runtime.enforce(result)
print(decision.action)       # EnforcementAction.ALLOW
print(decision.reason)       # "Policy 'data-access' allowed the action."
```

### 1.5 `issue_receipt()`

Generate a tamper-evident receipt for a decision and append it to the receipt chain.

```python
def issue_receipt(self, decision: EnforcementDecision) -> Receipt:
    ...
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `decision` | `EnforcementDecision` | The enforcement decision to receipt. |

**Returns:** `Receipt` — Linked receipt with computed `receipt_hash` and `previous_receipt_hash`.

**Example:**

```python
receipt = runtime.issue_receipt(decision)
print(receipt.receipt_id)              # "f47ac10b-58cc-4372-a567-0e02b2c3d479"
print(receipt.receipt_hash)            # "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
print(receipt.previous_receipt_hash)   # Hash of previous receipt, or None
```

### 1.6 `verify_receipt()`

Verify a receipt's cryptographic integrity.

```python
def verify_receipt(self, receipt: Receipt) -> bool:
    ...
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `receipt` | `Receipt` | Receipt to verify. |

**Returns:** `bool` — `True` if the receipt hash matches the recomputed hash; `False` if tampered.

**Example:**

```python
is_valid = runtime.verify_receipt(receipt)
print(is_valid)  # True

# Tamper detection
tampered = Receipt(
    receipt_id=receipt.receipt_id,
    evaluation_id=receipt.evaluation_id,
    enforcement_action="block",  # Changed from "allow"
    policy_id=receipt.policy_id,
    policy_version=receipt.policy_version,
    matched_rule_id=receipt.matched_rule_id,
    context_summary=receipt.context_summary,
    timestamp_ns=receipt.timestamp_ns,
    previous_receipt_hash=receipt.previous_receipt_hash,
    receipt_hash=receipt.receipt_hash,  # Original hash
    version=receipt.version,
    metadata=receipt.metadata,
)
print(runtime.verify_receipt(tampered))  # False
```

### 1.7 `replay()`

Deterministically replay a decision from a receipt.

```python
def replay(
    self,
    receipt: Receipt,
    full_context: Optional[Dict[str, Any]] = None,
) -> ReplayReport:
    ...
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `receipt` | `Receipt` | Receipt to replay. |
| `full_context` | `Dict[str, Any] \| None` | Optional full context override. If provided, used instead of `receipt.context_summary`. |

**Returns:** `ReplayReport` — Contains replay status, fidelity score, and mismatch details.

**Example:**

```python
report = runtime.replay(receipt)
print(report.status)             # ReplayStatus.VERIFIED
print(report.fidelity)           # 1.0
print(report.mismatches)         # []

# Replay with full context
full_ctx = {"resource": "public", "cost_usd": 100, "extra": "detail"}
report = runtime.replay(receipt, full_context=full_ctx)
```

### 1.8 `issue_ticket()`

Issue an execution ticket for an ALLOW decision.

```python
def issue_ticket(self, decision: EnforcementDecision) -> Optional[ExecutionTicket]:
    ...
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `decision` | `EnforcementDecision` | The enforcement decision. |

**Returns:** `ExecutionTicket` if the decision is `ALLOW`; `None` otherwise.

**Example:**

```python
if decision.action == EnforcementAction.ALLOW:
    ticket = runtime.issue_ticket(decision)
    print(ticket.ticket_id)        # "a1b2c3d4-e5f6-7890-abcd-ef1234567890"
    print(ticket.expires_at_ns)    # 1705317300000000000
```

### 1.9 `request_execution()`

Convenience method: run the full governance pipeline and execute the action if allowed.

```python
def request_execution(
    self,
    context: Dict[str, Any],
    action: Callable,
    *args,
    **kwargs
) -> Any:
    ...
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `context` | `Dict[str, Any]` | Action request context. |
| `action` | `Callable` | Function to execute if the decision is ALLOW. |
| `*args` | `Any` | Positional arguments passed to `action`. |
| `**kwargs` | `Any` | Keyword arguments passed to `action`. |

**Returns:** The return value of `action(*args, **kwargs)` if allowed.

**Raises:** `EnforcementError` — If the action is blocked or escalated. The exception carries the full `EnforcementDecision` in its `decision` attribute.

**Example:**

```python
def send_email(to: str, subject: str) -> str:
    return f"Email sent to {to}"

try:
    result = runtime.request_execution(
        context={"action": {"type": "email", "resource": "public"}},
        action=send_email,
        to="user@example.com",
        subject="Hello",
    )
    print(result)  # "Email sent to user@example.com"
except EnforcementError as e:
    print(f"Blocked: {e.decision.reason}")
```

### 1.10 Properties

| Property | Type | Description |
|----------|------|-------------|
| `runtime.policies` | `List[Policy]` | Currently loaded policies (copy). |
| `runtime.chain` | `ReceiptChain` | Current receipt chain state. |

**Example:**

```python
print(f"Loaded {len(runtime.policies)} policies")
print(f"Chain has {len(runtime.chain.receipts)} receipts")
print(f"Chain hash: {runtime.chain.chain_hash}")
```

---

## 2. PolicyEvaluator

Direct access to the policy evaluation engine. The evaluator is stateless, thread-safe, and deterministic.

### 2.1 Constructor

```python
class PolicyEvaluator:
    def __init__(self, policies: List[Policy]) -> None:
        ...
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `policies` | `List[Policy]` | Policies to evaluate, in priority order. Stored internally as an immutable tuple. |

### 2.2 `evaluate()`

```python
def evaluate(self, context: Dict[str, Any]) -> EvaluationResult:
    ...
```

Evaluate all policies against a context. Returns the first non-ALLOW result, or the last policy's result.

**Example:**

```python
from ai_governance.policy.evaluator import PolicyEvaluator

evaluator = PolicyEvaluator(policies)
result = evaluator.evaluate({"resource": "public", "cost_usd": 100})
print(result.decision)       # Effect.ALLOW
print(result.policy_id)      # "data-access"
```

### 2.3 `evaluate_all()`

```python
def evaluate_all(
    self,
    context: Dict[str, Any],
    timestamp_ns: Optional[int] = None,
) -> List[EvaluationResult]:
    ...
```

Evaluate all policies individually. Returns a list of per-policy results.

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `context` | `Dict[str, Any]` | Evaluation context. |
| `timestamp_ns` | `int \| None` | Optional timestamp override (for deterministic replay). If omitted, `time.time_ns()` is used. |

**Example:**

```python
results = evaluator.evaluate_all(context, timestamp_ns=1705317000000000000)
for r in results:
    print(f"  {r.policy_id}: {r.decision.value} (rule: {r.matched_rule_id})")
```

---

## 3. EnforcementEngine

Converts evaluation results to allow/block/escalate decisions. Manages execution tickets.

### 3.1 Constructor

```python
class EnforcementEngine:
    def __init__(
        self,
        escalation_handler: Optional[Callable[[EnforcementDecision], None]] = None,
        ticket_ttl_ms: int = 300_000,
    ) -> None:
        ...
```

**Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `escalation_handler` | `Callable[[EnforcementDecision], None] \| None` | `None` | Callback for ESCALATE decisions. |
| `ticket_ttl_ms` | `int` | `300_000` | Ticket TTL in milliseconds. Must be positive. |

### 3.2 `decide()`

```python
def decide(self, evaluation_result: EvaluationResult) -> EnforcementDecision:
    ...
```

Convert an evaluation result to an enforcement decision.

**Mapping:**

| `evaluation_result.decision` | `EnforcementDecision.action` |
|------------------------------|------------------------------|
| `Effect.ALLOW` | `EnforcementAction.ALLOW` |
| `Effect.DENY` | `EnforcementAction.BLOCK` |
| `Effect.ESCALATE` | `EnforcementAction.ESCALATE` |

**Example:**

```python
from ai_governance.enforcement.engine import EnforcementEngine

engine = EnforcementEngine()
decision = engine.decide(result)
print(decision.action)       # EnforcementAction.ALLOW
print(decision.reason)       # "Policy 'data-access' allowed the action."
```

### 3.3 `issue_ticket()`

```python
def issue_ticket(self, decision: EnforcementDecision) -> Optional[ExecutionTicket]:
    ...
```

Issue an execution ticket for ALLOW decisions. Returns `None` for BLOCK or ESCALATE.

**Ticket fields:**

| Field | Description |
|-------|-------------|
| `ticket_id` | UUID4 identifier |
| `evaluation_id` | Links to the evaluation result |
| `granted_at_ns` | Nanosecond timestamp when ticket was issued |
| `expires_at_ns` | Nanosecond timestamp when ticket expires (granted_at_ns + TTL) |
| `constraints` | Optional constraints dict from decision metadata |

**Example:**

```python
ticket = engine.issue_ticket(decision)
if ticket:
    print(f"Ticket {ticket.ticket_id} expires at {ticket.expires_at_ns}")
```

### 3.4 `validate_ticket()`

```python
def validate_ticket(
    self,
    ticket: ExecutionTicket,
    at_ns: Optional[int] = None,
) -> bool:
    ...
```

Check if a ticket is still valid (not expired).

**Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `ticket` | `ExecutionTicket` | *(required)* | Ticket to validate. |
| `at_ns` | `int \| None` | `time.time_ns()` | Optional timestamp override for testing. |

**Returns:** `bool` — `True` if `at_ns < ticket.expires_at_ns`.

**Example:**

```python
is_valid = engine.validate_ticket(ticket)
print(is_valid)  # True (if within TTL)

# Check at a specific time
is_valid = engine.validate_ticket(ticket, at_ns=1705317300000000000)
```

---

## 4. ReceiptEngine

Generates and verifies cryptographic tamper-evident receipts.

### 4.1 Constructor

```python
class ReceiptEngine:
    def __init__(self, chain_store: Optional[Any] = None) -> None:
        ...
```

**Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `chain_store` | `Any \| None` | `None` | Optional persistence backend. In-memory only if omitted. |

### 4.2 `issue()`

```python
def issue(
    self,
    decision: EnforcementDecision,
    previous_receipt_hash: Optional[str] = None,
) -> Receipt:
    ...
```

Generate a tamper-evident receipt for an enforcement decision.

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `decision` | `EnforcementDecision` | The decision to receipt. |
| `previous_receipt_hash` | `str \| None` | Hash of the previous receipt for chain linking. |

**Returns:** `Receipt` — Receipt with computed `receipt_hash`.

**Example:**

```python
from ai_governance.receipt.engine import ReceiptEngine

engine = ReceiptEngine()
receipt = engine.issue(decision, previous_receipt_hash=None)
print(receipt.receipt_hash)  # SHA-256 hash
```

### 4.3 `verify()`

```python
def verify(self, receipt: Receipt) -> bool:
    ...
```

Verify receipt integrity by recomputing the hash.

**Returns:** `bool` — `True` if the receipt has not been tampered with.

**Example:**

```python
assert engine.verify(receipt) is True

# Tamper and verify fails
tampered = Receipt(
    receipt_id=receipt.receipt_id,
    evaluation_id=receipt.evaluation_id,
    enforcement_action="block",  # Changed!
    policy_id=receipt.policy_id,
    policy_version=receipt.policy_version,
    matched_rule_id=receipt.matched_rule_id,
    context_summary=receipt.context_summary,
    timestamp_ns=receipt.timestamp_ns,
    previous_receipt_hash=receipt.previous_receipt_hash,
    receipt_hash=receipt.receipt_hash,  # Original hash doesn't match
    version=receipt.version,
    metadata=receipt.metadata,
)
assert engine.verify(tampered) is False
```

### 4.4 `canonicalize()`

```python
def canonicalize(self, receipt: Receipt) -> bytes:
    ...
```

Produce deterministic canonical byte representation for hashing.

**Returns:** `bytes` — UTF-8 encoded canonical JSON of the receipt fields (excluding `receipt_hash` and `signature`).

**Example:**

```python
canonical = engine.canonicalize(receipt)
print(canonical.decode())  # Compact sorted JSON
```

---

## 5. ReceiptChainManager

Manages an append-only chain of tamper-evident receipts with optional disk persistence.

### 5.1 Constructor

```python
class ReceiptChainManager:
    def __init__(self, storage_path: Optional[str] = None) -> None:
        ...
```

**Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `storage_path` | `str \| None` | `None` | Filesystem path for chain persistence. If provided and the file exists, the chain is loaded from it. |

### 5.2 `append()`

```python
def append(self, receipt: Receipt) -> Receipt:
    ...
```

Append a receipt to the chain, linking it to the previous receipt.

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `receipt` | `Receipt` | Receipt to append. |

**Returns:** `Receipt` — Linked receipt with updated `previous_receipt_hash` and recomputed `receipt_hash`.

**Example:**

```python
from ai_governance.receipt.chain import ReceiptChainManager

manager = ReceiptChainManager(storage_path="/var/lib/aigov/chain.json")
linked_receipt = manager.append(receipt)
print(linked_receipt.previous_receipt_hash)  # Hash of previous receipt
```

### 5.3 `verify_chain()`

```python
def verify_chain(self) -> bool:
    ...
```

Verify the entire chain integrity.

**Checks:**
1. Each receipt's internal hash is valid.
2. Each receipt's `previous_receipt_hash` matches the prior receipt's `receipt_hash`.

**Returns:** `bool` — `True` if the chain is intact.

**Example:**

```python
assert manager.verify_chain() is True
```

### 5.4 `get_chain()`

```python
def get_chain(self) -> ReceiptChain:
    ...
```

Return the current chain state.

**Returns:** `ReceiptChain` — Contains all receipts and the aggregate chain hash.

**Example:**

```python
chain = manager.get_chain()
print(f"Receipts: {len(chain.receipts)}")
print(f"Chain hash: {chain.chain_hash}")
```

### 5.5 `get_receipt()`

```python
def get_receipt(self, receipt_id: str) -> Optional[Receipt]:
    ...
```

Retrieve a receipt by its ID.

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `receipt_id` | `str` | The receipt UUID to look up. |

**Returns:** `Receipt` if found; `None` otherwise.

**Example:**

```python
found = manager.get_receipt("f47ac10b-58cc-4372-a567-0e02b2c3d479")
if found:
    print(found.enforcement_action)
```

---

## 6. ReplayEngine

Deterministically reconstructs decisions from receipts for independent verification.

### 6.1 Constructor

```python
class ReplayEngine:
    def __init__(
        self,
        policy_source: Callable[[str, str], Optional[Policy]]
    ) -> None:
        ...
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `policy_source` | `Callable[[str, str], Optional[Policy]]` | A callable that takes `(policy_id, version)` and returns a `Policy` or `None`. |

**Example:**

```python
from ai_governance.replay.engine import ReplayEngine

# Simple in-memory policy source
policies_by_key = {
    ("data-access", "1.0.0"): my_policy,
}

def get_policy(pid: str, version: str) -> Optional[Policy]:
    return policies_by_key.get((pid, version))

replay = ReplayEngine(policy_source=get_policy)
```

### 6.2 `replay()`

```python
def replay(
    self,
    receipt: Receipt,
    full_context: Optional[Dict[str, Any]] = None,
) -> ReplayReport:
    ...
```

Replay a decision from a receipt.

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `receipt` | `Receipt` | Receipt to replay. |
| `full_context` | `Dict[str, Any] \| None` | Optional full context. Uses `receipt.context_summary` if omitted. |

**Returns:** `ReplayReport` — Contains status, fidelity score, and mismatch details.

**Example:**

```python
report = replay_engine.replay(receipt)
print(report.status)      # ReplayStatus.VERIFIED
print(report.fidelity)    # 1.0
print(report.mismatches)  # []

# With full context
report = replay_engine.replay(receipt, full_context=original_context)
```

### 6.3 `batch_replay()`

```python
def batch_replay(self, receipts: List[Receipt]) -> List[ReplayReport]:
    ...
```

Replay multiple receipts.

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `receipts` | `List[Receipt]` | Receipts to replay. |

**Returns:** `List[ReplayReport]` — One report per receipt, in the same order.

**Example:**

```python
reports = replay_engine.batch_replay([receipt_a, receipt_b, receipt_c])
for r in reports:
    print(f"{r.receipt_id}: {r.status.value} (fidelity: {r.fidelity})")
```

---

## 7. CLI Reference

**Entrypoint:** `aigov`

### Global Options

| Option | Description |
|--------|-------------|
| `--version` | Show version information and exit. |
| `--help` | Show help message and exit. |

### 7.1 `aigov evaluate`

Evaluate a policy against a context.

```
aigov evaluate --policy FILE --context JSON [--all]
```

**Options:**

| Option | Short | Required | Description |
|--------|-------|----------|-------------|
| `--policy` | `-p` | Yes | Path to JSON policy file. |
| `--context` | `-c` | Yes | JSON context string or `@file` path. |
| `--all` | | No | Evaluate all policies individually. |

**Example:**

```bash
# Evaluate with inline JSON context
aigov evaluate -p policies.json -c '{"resource": "public"}'

# Evaluate from context file
aigov evaluate -p policies.json -c @context.json

# Evaluate all policies
aigov evaluate -p policies.json -c '{"resource": "public"}' --all
```

**Output (JSON):**

```json
{
  "policy_id": "data-access",
  "policy_version": "1.0.0",
  "decision": "allow",
  "matched_rule": "allow-public",
  "evaluation_id": "a3f9e2d8c1b70456"
}
```

### 7.2 `aigov enforce`

Convert an evaluation result to an enforcement decision.

```
aigov enforce --result FILE
```

**Options:**

| Option | Required | Description |
|--------|----------|-------------|
| `--result` | Yes | Path to `EvaluationResult` JSON file. |

**Example:**

```bash
aigov enforce --result eval_result.json
```

**Output (JSON):**

```json
{
  "action": "allow",
  "reason": "Policy 'data-access' allowed the action.",
  "evaluation_id": "a3f9e2d8c1b70456"
}
```

### 7.3 `aigov receipt`

Issue a tamper-evident receipt for a decision.

```
aigov receipt --decision FILE
```

**Options:**

| Option | Required | Description |
|--------|----------|-------------|
| `--decision` | Yes | Path to `EnforcementDecision` JSON file. |

**Example:**

```bash
aigov receipt --decision decision.json
```

**Output (JSON):**

```json
{
  "receipt_id": "f47ac10b-58cc-4372-a567-0e02b2c3d479",
  "evaluation_id": "a3f9e2d8c1b70456",
  "enforcement_action": "allow",
  "policy_id": "data-access",
  "receipt_hash": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
  "previous_receipt_hash": null,
  "timestamp_ns": 1705317000123456789
}
```

### 7.4 `aigov replay`

Replay a decision from a receipt.

```
aigov replay --receipt FILE [--policy FILE]
```

**Options:**

| Option | Short | Required | Description |
|--------|-------|----------|-------------|
| `--receipt` | | Yes | Path to `Receipt` JSON file. |
| `--policy` | `-p` | No | Path to policy file for replay context. |

**Example:**

```bash
aigov replay --receipt receipt.json -p policies.json
```

**Output (JSON):**

```json
{
  "status": "verified",
  "receipt_id": "f47ac10b-58cc-4372-a567-0e02b2c3d479",
  "original_decision": "allow",
  "replayed_decision": "allow",
  "fidelity": 1.0,
  "mismatches": []
}
```

### 7.5 `aigov verify`

Verify receipt cryptographic integrity.

```
aigov verify --receipt FILE
```

**Options:**

| Option | Required | Description |
|--------|----------|-------------|
| `--receipt` | Yes | Path to `Receipt` JSON file. |

**Example:**

```bash
aigov verify --receipt receipt.json
```

**Output (JSON):**

```json
{
  "valid": true,
  "receipt_id": "f47ac10b-58cc-4372-a567-0e02b2c3d479"
}
```

### 7.6 `aigov chain`

Show current receipt chain state.

```
aigov chain [--storage PATH]
```

**Options:**

| Option | Short | Required | Description |
|--------|-------|----------|-------------|
| `--storage` | `-s` | No | Path to chain storage file. |

**Example:**

```bash
aigov chain -s /var/lib/aigov/chain.json
```

**Output (JSON):**

```json
{
  "receipt_count": 3,
  "chain_hash": "abc123...",
  "chain_valid": true,
  "receipts": [
    {"receipt_id": "f47ac10b...", "action": "allow", "hash": "e3b0c442..."},
    {"receipt_id": "a1b2c3d4...", "action": "block", "hash": "d2a5f369..."}
  ]
}
```

### 7.7 `aigov demo`

Run the full end-to-end demonstration.

```
aigov demo
```

**Example:**

```bash
aigov demo
```

Runs three scenarios (allow, block, escalate), demonstrates tamper detection, and prints a summary.

### 7.8 `aigov benchmark`

Run performance benchmarks.

```
aigov benchmark
```

**Example:**

```bash
aigov benchmark
```

Runs `pytest` on the `benchmarks/` directory with `pytest-benchmark`.

---

## 8. Python Types

### 8.1 Enums

#### `RuleOperator`

```python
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
```

Operators supported in policy rules. Applied as: `<field_value> <operator> <rule.value>`.

| Operator | Semantics |
|----------|-----------|
| `EQUALS` | `field_value == value` |
| `NOT_EQUALS` | `field_value != value` |
| `GREATER_THAN` | `field_value > value` |
| `LESS_THAN` | `field_value < value` |
| `CONTAINS` | `value in field_value` (string or container) |
| `IN` | `field_value in value` (membership test) |
| `REGEX_MATCH` | `re.search(value, field_value)` is not None |
| `ALWAYS` | Always matches (returns True) |
| `NEVER` | Never matches (returns False) |

#### `Effect`

```python
class Effect(str, Enum):
    ALLOW = "allow"
    DENY = "deny"
    ESCALATE = "escalate"
```

Possible effects of a policy rule or the default policy effect.

#### `EnforcementAction`

```python
class EnforcementAction(str, Enum):
    ALLOW = "allow"
    BLOCK = "block"
    ESCALATE = "escalate"
```

Actions the enforcement layer can take.

#### `ReplayStatus`

```python
class ReplayStatus(str, Enum):
    VERIFIED = "verified"
    MISMATCH = "mismatch"
    CORRUPTED = "corrupted"
    INCOMPLETE = "incomplete"
```

Status of a replay operation.

### 8.2 Dataclasses

#### `Rule`

```python
@dataclass(frozen=True)
class Rule:
    id: str
    field: str
    operator: RuleOperator
    value: Any = None
    effect: Effect = Effect.DENY
    description: str = ""
```

A single policy rule. Evaluates a context field against an operator.

| Field | Type | Description |
|-------|------|-------------|
| `id` | `str` | Unique rule identifier |
| `field` | `str` | Dot-notation path into context (e.g., `"action.type"`) |
| `operator` | `RuleOperator` | Comparison operator |
| `value` | `Any` | Comparison value (optional for `ALWAYS`/`NEVER`) |
| `effect` | `Effect` | Effect if the rule matches |
| `description` | `str` | Human-readable description |

#### `Policy`

```python
@dataclass(frozen=True)
class Policy:
    id: str
    version: str
    name: str
    description: str = ""
    rules: List[Rule] = field(default_factory=list)
    default_effect: Effect = Effect.DENY
    metadata: Dict[str, Any] = field(default_factory=dict)
```

An ordered collection of rules with a default fallback effect.

| Field | Type | Description |
|-------|------|-------------|
| `id` | `str` | Unique policy identifier (alphanumeric, hyphens, underscores) |
| `version` | `str` | Policy version (semantic versioning recommended) |
| `name` | `str` | Human-readable name |
| `description` | `str` | Description |
| `rules` | `List[Rule]` | Ordered list of rules (top-down evaluation) |
| `default_effect` | `Effect` | Effect if no rule matches |
| `metadata` | `Dict[str, Any]` | Arbitrary metadata |

#### `EvaluationResult`

```python
@dataclass(frozen=True)
class EvaluationResult:
    policy_id: str
    policy_version: str
    decision: Effect
    matched_rule_id: Optional[str] = None
    context_snapshot: Dict[str, Any] = field(default_factory=dict)
    timestamp_ns: int = 0
    evaluation_id: str = ""
```

Immutable result of evaluating a policy against a context.

| Field | Type | Description |
|-------|------|-------------|
| `policy_id` | `str` | ID of the policy that produced this result |
| `policy_version` | `str` | Version of the policy |
| `decision` | `Effect` | Final decision (`ALLOW`, `DENY`, `ESCALATE`) |
| `matched_rule_id` | `str \| None` | ID of the matching rule, or `None` if default effect |
| `context_snapshot` | `Dict[str, Any]` | Copy of the evaluation context |
| `timestamp_ns` | `int` | Nanosecond timestamp when evaluation started |
| `evaluation_id` | `str` | 16-char hex hash ID for this evaluation |

#### `EnforcementDecision`

```python
@dataclass(frozen=True)
class EnforcementDecision:
    action: EnforcementAction
    evaluation_result: EvaluationResult
    reason: str = ""
    escalation_recipient: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
```

Final enforcement decision.

| Field | Type | Description |
|-------|------|-------------|
| `action` | `EnforcementAction` | `ALLOW`, `BLOCK`, or `ESCALATE` |
| `evaluation_result` | `EvaluationResult` | The underlying evaluation result |
| `reason` | `str` | Human-readable explanation |
| `escalation_recipient` | `str \| None` | Target for escalation (optional) |
| `metadata` | `Dict[str, Any]` | Additional metadata |

#### `ExecutionTicket`

```python
@dataclass(frozen=True)
class ExecutionTicket:
    ticket_id: str
    evaluation_id: str
    granted_at_ns: int
    expires_at_ns: int
    constraints: Dict[str, Any] = field(default_factory=dict)
```

Time-bound permit for executing an allowed action.

| Field | Type | Description |
|-------|------|-------------|
| `ticket_id` | `str` | UUID4 ticket identifier |
| `evaluation_id` | `str` | Links to the evaluation result |
| `granted_at_ns` | `int` | Nanosecond timestamp when ticket was granted |
| `expires_at_ns` | `int` | Nanosecond timestamp when ticket expires |
| `constraints` | `Dict[str, Any]` | Optional execution constraints |

#### `Receipt`

```python
@dataclass(frozen=True)
class Receipt:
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
```

Tamper-evident cryptographic receipt of a governance decision.

| Field | Type | Description |
|-------|------|-------------|
| `receipt_id` | `str` | UUID4 receipt identifier |
| `evaluation_id` | `str` | Links to the evaluation |
| `enforcement_action` | `str` | `"allow"`, `"block"`, or `"escalate"` |
| `policy_id` | `str` | Policy that made the decision |
| `policy_version` | `str` | Policy version |
| `matched_rule_id` | `str \| None` | Matching rule ID |
| `context_summary` | `Dict[str, Any]` | Sanitized context snapshot |
| `timestamp_ns` | `int` | Evaluation timestamp |
| `receipt_hash` | `str` | SHA-256 hash of canonical content |
| `previous_receipt_hash` | `str \| None` | Previous receipt hash (chain link) |
| `version` | `str` | Receipt format version |
| `signature` | `str \| None` | Future: cryptographic signature |
| `metadata` | `Dict[str, Any]` | Additional metadata |

#### `ReceiptChain`

```python
@dataclass
class ReceiptChain:
    receipts: List[Receipt] = field(default_factory=list)
    chain_hash: str = ""
```

Container for the full chain of receipts.

#### `ReplayReport`

```python
@dataclass(frozen=True)
class ReplayReport:
    status: ReplayStatus
    receipt_id: str
    original_decision: str
    replayed_decision: str
    fidelity: float
    details: Dict[str, Any] = field(default_factory=dict)
    mismatches: List[str] = field(default_factory=list)
```

Result of replaying a decision from a receipt.

| Field | Type | Description |
|-------|------|-------------|
| `status` | `ReplayStatus` | `VERIFIED`, `MISMATCH`, `CORRUPTED`, or `INCOMPLETE` |
| `receipt_id` | `str` | Receipt that was replayed |
| `original_decision` | `str` | Decision recorded in the receipt |
| `replayed_decision` | `str` | Decision from re-evaluation |
| `fidelity` | `float` | Match score from 0.0 to 1.0 |
| `details` | `Dict[str, Any]` | Additional comparison details |
| `mismatches` | `List[str]` | List of human-readable mismatch descriptions |

### 8.3 Exceptions

#### `EnforcementError`

```python
class EnforcementError(Exception):
    def __init__(self, message: str, decision: EnforcementDecision) -> None:
        ...

    decision: EnforcementDecision
```

Raised by `GovernanceRuntime.request_execution()` when an action is blocked or escalated. The `decision` attribute contains the full enforcement decision for inspection.

---

## 9. Code Examples

### 9.1 Basic Evaluation

Evaluate a single action request against a policy:

```python
from ai_governance.policy.types import Policy, Rule, RuleOperator, Effect
from ai_governance.sdk import GovernanceRuntime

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
        Rule(
            id="escalate-costly",
            field="cost_usd",
            operator=RuleOperator.GREATER_THAN,
            value=1000,
            effect=Effect.ESCALATE,
        ),
    ],
    default_effect=Effect.DENY,
)

# Initialize runtime
runtime = GovernanceRuntime(policies=[policy])

# Evaluate an action request
context = {"resource": "public", "cost_usd": 100}
result = runtime.evaluate(context)
print(f"Decision: {result.decision.value}")
print(f"Matched rule: {result.matched_rule_id}")
```

### 9.2 Full Pipeline (Evaluate + Enforce + Receipt)

Run the complete governance pipeline:

```python
from ai_governance.sdk import GovernanceRuntime
from ai_governance.policy.types import Policy, Rule, RuleOperator, Effect

policy = Policy(
    id="data-access",
    version="1.0.0",
    name="Data Access Control",
    rules=[
        Rule(id="allow-public", field="resource", operator=RuleOperator.EQUALS,
             value="public", effect=Effect.ALLOW),
        Rule(id="deny-secret", field="resource", operator=RuleOperator.EQUALS,
             value="secret", effect=Effect.DENY),
    ],
    default_effect=Effect.DENY,
)

runtime = GovernanceRuntime(policies=[policy])

# Full pipeline
context = {"resource": "public"}

# Step 1: Evaluate
result = runtime.evaluate(context)
print(f"Evaluation: {result.decision.value}")

# Step 2: Enforce
decision = runtime.enforce(result)
print(f"Enforcement: {decision.action.value}")

# Step 3: Receipt
receipt = runtime.issue_receipt(decision)
print(f"Receipt ID: {receipt.receipt_id}")
print(f"Receipt hash: {receipt.receipt_hash}")

# Step 4: Replay (verify)
report = runtime.replay(receipt)
print(f"Replay status: {report.status.value}")
print(f"Fidelity: {report.fidelity}")
```

### 9.3 Request Execution (Convenience Method)

Use `request_execution()` for one-line governance:

```python
from ai_governance.sdk import GovernanceRuntime, EnforcementError
from ai_governance.policy.types import Policy, Rule, RuleOperator, Effect

runtime = GovernanceRuntime(policies=[
    Policy(
        id="data-access",
        version="1.0.0",
        name="Data Access",
        rules=[
            Rule(id="allow-safe", field="action.type", operator=RuleOperator.EQUALS,
                 value="read", effect=Effect.ALLOW),
            Rule(id="deny-dangerous", field="action.type", operator=RuleOperator.EQUALS,
                 value="delete", effect=Effect.DENY),
        ],
        default_effect=Effect.DENY,
    )
])

def query_database(table: str) -> dict:
    return {"users": [{"id": 1, "name": "Alice"}]}

# This will execute the action
try:
    result = runtime.request_execution(
        context={"action": {"type": "read", "table": "users"}},
        action=query_database,
        table="users",
    )
    print(f"Result: {result}")
except EnforcementError as e:
    print(f"Blocked: {e.decision.reason}")

# This will be blocked
try:
    def drop_table(table: str) -> None:
        pass

    runtime.request_execution(
        context={"action": {"type": "delete", "table": "users"}},
        action=drop_table,
        table="users",
    )
except EnforcementError as e:
    print(f"Blocked: {e.decision.reason}")  # "Policy 'data-access' denied the action."
```

### 9.4 Escalation Handler

Configure a custom escalation handler for human review:

```python
from ai_governance.sdk import GovernanceRuntime
from ai_governance.enforcement.types import EnforcementDecision
from ai_governance.policy.types import Policy, Rule, RuleOperator, Effect

def slack_notify(decision: EnforcementDecision) -> None:
    """Send escalation notification to Slack."""
    message = f":warning: AI Governance Escalation\n{decision.reason}"
    print(f"[SLACK] {message}")
    # In production: requests.post(SLACK_WEBHOOK, json={"text": message})

def jira_ticket(decision: EnforcementDecision) -> None:
    """Create a Jira ticket for human review."""
    print(f"[JIRA] Created ticket: {decision.reason}")
    # In production: jira.create_issue(...)

def combined_handler(decision: EnforcementDecision) -> None:
    """Chain multiple escalation actions."""
    slack_notify(decision)
    jira_ticket(decision)

runtime = GovernanceRuntime(
    policies=[
        Policy(
            id="financial",
            version="1.0.0",
            name="Financial Transactions",
            rules=[
                Rule(id="escalate-large", field="amount_usd",
                     operator=RuleOperator.GREATER_THAN, value=10000,
                     effect=Effect.ESCALATE),
            ],
            default_effect=Effect.ALLOW,
        )
    ],
    escalation_handler=combined_handler,
)

# This will trigger escalation
result = runtime.evaluate({"amount_usd": 50000})
decision = runtime.enforce(result)
# Output: [SLACK] :warning: AI Governance Escalation...
# Output: [JIRA] Created ticket: ...
```

### 9.5 Policy from JSON

Load policies from JSON files:

```python
import json
from ai_governance.policy.schema import policy_from_dict
from ai_governance.sdk import GovernanceRuntime

# Load policies from file
with open("policies.json") as f:
    policy_dicts = json.load(f)

policies = [policy_from_dict(p) for p in policy_dicts]
runtime = GovernanceRuntime(policies=policies)

# policies.json format:
# [
#   {
#     "id": "data-access",
#     "version": "1.0.0",
#     "name": "Data Access",
#     "rules": [
#       {"id": "allow-public", "field": "resource", "operator": "equals",
#        "value": "public", "effect": "allow"}
#     ],
#     "default_effect": "deny"
#   }
# ]
```

### 9.6 Receipt Chain Persistence

Use persistent receipt chain storage:

```python
import tempfile
import os
from ai_governance.sdk import GovernanceRuntime
from ai_governance.policy.types import Policy, Rule, RuleOperator, Effect

# Create a temporary chain storage file
chain_file = os.path.join(tempfile.gettempdir(), "aigov_chain.json")

runtime = GovernanceRuntime(
    policies=[Policy(
        id="test-policy",
        version="1.0.0",
        name="Test",
        rules=[Rule(id="allow-all", field="x", operator=RuleOperator.ALWAYS,
                    effect=Effect.ALLOW)],
        default_effect=Effect.DENY,
    )],
    chain_storage=chain_file,
)

# Issue receipts (auto-appended to chain)
for i in range(5):
    result = runtime.evaluate({"request_id": i})
    decision = runtime.enforce(result)
    receipt = runtime.issue_receipt(decision)
    print(f"Receipt {i}: {receipt.receipt_id}")

# Verify chain integrity
assert runtime._chain_manager.verify_chain()

# Create a new runtime pointing to the same chain file
runtime2 = GovernanceRuntime(
    policies=runtime.policies,
    chain_storage=chain_file,
)
print(f"Loaded {len(runtime2.chain.receipts)} receipts from disk")
assert runtime2._chain_manager.verify_chain()

# Cleanup
os.remove(chain_file)
```

### 9.7 Custom Replay with External Policy Source

Replay receipts using a database-backed policy store:

```python
from typing import Optional
from ai_governance.policy.types import Policy
from ai_governance.replay.engine import ReplayEngine
from ai_governance.receipt.types import Receipt

# Simulated database
class PolicyDatabase:
    def __init__(self):
        self._policies = {}

    def store(self, policy: Policy) -> None:
        self._policies[(policy.id, policy.version)] = policy

    def get(self, policy_id: str, version: str) -> Optional[Policy]:
        return self._policies.get((policy_id, version))

db = PolicyDatabase()

# Store policies
db.store(my_policy)

# Create replay engine with database source
replay = ReplayEngine(policy_source=db.get)

# Replay a receipt
report = replay.replay(receipt)
print(f"Status: {report.status.value}")
print(f"Fidelity: {report.fidelity}")
```

### 9.8 Execution Tickets

Issue and validate execution tickets:

```python
from ai_governance.sdk import GovernanceRuntime
from ai_governance.enforcement.types import EnforcementAction
from ai_governance.policy.types import Policy, Rule, RuleOperator, Effect

runtime = GovernanceRuntime(
    policies=[Policy(
        id="test",
        version="1.0.0",
        name="Test",
        rules=[Rule(id="allow", field="x", operator=RuleOperator.ALWAYS,
                    effect=Effect.ALLOW)],
        default_effect=Effect.DENY,
    )],
    ticket_ttl_ms=60_000,  # 1 minute TTL
)

# Get decision and issue ticket
result = runtime.evaluate({})
decision = runtime.enforce(result)
ticket = runtime.issue_ticket(decision)

print(f"Ticket ID: {ticket.ticket_id}")
print(f"Evaluation: {ticket.evaluation_id}")
print(f"Granted at: {ticket.granted_at_ns}")
print(f"Expires at: {ticket.expires_at_ns}")

# Validate ticket (from enforcement engine)
from ai_governance.enforcement.engine import EnforcementEngine
engine = EnforcementEngine()
is_valid = engine.validate_ticket(ticket)
print(f"Ticket valid: {is_valid}")

# After expiration, ticket would be invalid
```

### 9.9 Batch Operations

Evaluate and replay multiple requests:

```python
from ai_governance.sdk import GovernanceRuntime
from ai_governance.policy.types import Policy, Rule, RuleOperator, Effect

runtime = GovernanceRuntime(policies=[
    Policy(
        id="access",
        version="1.0.0",
        name="Access Control",
        rules=[
            Rule(id="allow-public", field="resource", operator=RuleOperator.EQUALS,
                 value="public", effect=Effect.ALLOW),
            Rule(id="deny-secret", field="resource", operator=RuleOperator.EQUALS,
                 value="secret", effect=Effect.DENY),
        ],
        default_effect=Effect.DENY,
    )
])

# Batch evaluate multiple contexts
contexts = [
    {"resource": "public"},
    {"resource": "secret"},
    {"resource": "unknown"},
]

receipts = []
for ctx in contexts:
    result = runtime.evaluate(ctx)
    decision = runtime.enforce(result)
    receipt = runtime.issue_receipt(decision)
    receipts.append(receipt)
    print(f"Context {ctx}: {decision.action.value}")

# Batch replay all receipts
from ai_governance.replay.engine import ReplayEngine
reports = runtime._replay_engine.batch_replay(receipts)
for report in reports:
    print(f"{report.receipt_id}: {report.status.value} (fidelity: {report.fidelity})")

# Verify the full chain
assert runtime._chain_manager.verify_chain()
print(f"Chain has {len(runtime.chain.receipts)} receipts")
```

### 9.10 Complete Agent Integration

Integrate the governance runtime into an AI agent:

```python
"""
Example: AI agent with governance runtime integration.
Every action request flows through the governance pipeline.
"""

from typing import Any, Dict, Callable
from ai_governance.sdk import GovernanceRuntime, EnforcementError
from ai_governance.policy.types import Policy, Rule, RuleOperator, Effect
from ai_governance.enforcement.types import EnforcementAction

class GovernedAgent:
    """AI agent that checks every action with the governance runtime."""

    def __init__(self, runtime: GovernanceRuntime):
        self.runtime = runtime
        self.action_history = []

    def perform_action(
        self,
        action_name: str,
        context: Dict[str, Any],
        action_fn: Callable,
        *args,
        **kwargs
    ) -> Any:
        """Execute an action after governance approval."""
        try:
            result = self.runtime.request_execution(context, action_fn, *args, **kwargs)
            self.action_history.append({
                "action": action_name,
                "context": context,
                "result": "allowed",
            })
            return result
        except EnforcementError as e:
            self.action_history.append({
                "action": action_name,
                "context": context,
                "result": e.decision.action.value,
                "reason": e.decision.reason,
            })
            raise

# Define governance policies
policies = [
    Policy(
        id="data-access",
        version="1.0.0",
        name="Data Access Control",
        rules=[
            Rule(id="block-pii", field="action.resource_type",
                 operator=RuleOperator.EQUALS, value="pii_database",
                 effect=Effect.DENY),
            Rule(id="allow-public", field="action.resource_type",
                 operator=RuleOperator.EQUALS, value="public_api",
                 effect=Effect.ALLOW),
            Rule(id="escalate-high-value", field="action.estimated_value_usd",
                 operator=RuleOperator.GREATER_THAN, value=10000,
                 effect=Effect.ESCALATE),
        ],
        default_effect=Effect.DENY,
    ),
]

# Initialize agent with governance
runtime = GovernanceRuntime(policies=policies)
agent = GovernedAgent(runtime)

# Example actions
def read_public_api(endpoint: str) -> dict:
    return {"status": "ok", "data": []}

def query_pii_database(query: str) -> dict:
    return {"users": []}

def transfer_funds(amount: float, destination: str) -> dict:
    return {"transaction_id": "txn-123"}

# This action is allowed
try:
    result = agent.perform_action(
        action_name="read_public_api",
        context={
            "action": {"type": "read", "resource_type": "public_api"},
            "agent": {"id": "agent-1"},
        },
        action_fn=read_public_api,
        endpoint="/api/v1/status",
    )
    print(f"Action allowed: {result}")
except EnforcementError as e:
    print(f"Action blocked: {e.decision.reason}")

# This action is blocked
try:
    result = agent.perform_action(
        action_name="query_pii",
        context={
            "action": {"type": "query", "resource_type": "pii_database"},
            "agent": {"id": "agent-1"},
        },
        action_fn=query_pii_database,
        query="SELECT * FROM customers",
    )
except EnforcementError as e:
    print(f"Action blocked: {e.decision.reason}")
    # Output: "Action blocked: Policy 'data-access' denied the action."

# This action is escalated
try:
    result = agent.perform_action(
        action_name="transfer_funds",
        context={
            "action": {"type": "transfer", "resource_type": "financial",
                      "estimated_value_usd": 50000},
            "agent": {"id": "agent-1"},
        },
        action_fn=transfer_funds,
        amount=50000,
        destination="acct-456",
    )
except EnforcementError as e:
    print(f"Action escalated: {e.decision.reason}")

# Inspect the receipt chain
print(f"\nReceipt chain: {len(runtime.chain.receipts)} receipts")
for receipt in runtime.chain.receipts:
    print(f"  - {receipt.receipt_id}: {receipt.enforcement_action}")
```

---

*End of API Specification*
