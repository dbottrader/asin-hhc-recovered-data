# AI Governance Runtime — Architecture Document

**Version:** 1.0.0  
**Protocol Version:** 1.0  
**Last Updated:** 2024

---

## Table of Contents

1. [System Overview](#1-system-overview)
2. [Design Principles](#2-design-principles)
3. [Component Architecture](#3-component-architecture)
4. [Module Descriptions](#4-module-descriptions)
5. [Data Flow](#5-data-flow)
6. [Security Model](#6-security-model)
7. [Extensibility](#7-extensibility)

---

## 1. System Overview

The AI Governance Runtime is a vendor-neutral governance layer for AI agents. It provides a deterministic, tamper-evident, and auditable mechanism for controlling what actions an AI agent may execute. The runtime is built around **four primitives** that form a complete governance pipeline:

| Primitive | Purpose | Description |
|-----------|---------|-------------|
| **Evaluate** | Policy evaluation | Deterministically evaluate policies against an action request context |
| **Enforce** | Execution control | Convert evaluation results into allow, block, or escalate decisions |
| **Issue Receipt** | Cryptographic record | Generate a tamper-evident SHA-256 receipt of every decision |
| **Replay** | Decision verification | Deterministically reconstruct and verify any decision from its receipt |

The runtime sits between an AI agent and the external world. Every action request flows through the governance pipeline, producing an immutable audit trail that third parties can independently verify.

### Key Characteristics

- **Deterministic**: Same inputs always produce the same outputs (given the same timestamp)
- **Tamper-evident**: Every receipt is cryptographically bound to its content and the previous receipt
- **Minimal overhead**: Sub-millisecond evaluation latency; sub-5ms end-to-end pipeline
- **Vendor-neutral**: No dependency on cloud providers, specific AI frameworks, or proprietary services
- **Thread-safe**: All core engines are stateless and safe for concurrent use

---

## 2. Design Principles

### 2.1 Determinism

Every operation in the governance runtime is deterministic. Given the same policy set, context, and timestamp, the evaluation result is identical across invocations and across machines. This property is essential for the Replay primitive: any third party must be able to reconstruct the exact same decision.

Determinism is enforced by:
- Immutable policy and rule definitions (`frozen=True` dataclasses)
- Ordered rule evaluation (top-down, first match wins)
- Canonical JSON serialization with sorted keys for hashing
- Explicit nanosecond timestamps captured at evaluation start

### 2.2 Immutability

Policies, rules, receipts, and decisions are all immutable data structures. Once created, they cannot be modified. This eliminates an entire class of bugs related to shared mutable state and ensures that the audit trail is internally consistent.

Immutability is implemented via:
- `frozen=True` dataclasses throughout the codebase
- Tuple storage for policy lists (not mutable lists)
- Receipts that capture a snapshot of the evaluation context at decision time
- Versioned policies — policies are never mutated in place; new versions are created instead

### 2.3 Tamper Evidence

Every governance decision produces a cryptographic receipt. The receipt contains a SHA-256 hash computed over a canonical representation of the receipt's content. If any field in the receipt is altered, the hash no longer matches, and verification fails.

Receipts are optionally chained: each receipt includes the hash of the previous receipt, forming a linked hash chain. Tampering with any receipt in the chain breaks all subsequent links.

### 2.4 Minimal Integration Overhead

The runtime is designed to be dropped into existing agent architectures with minimal effort:

```python
# Typical integration takes fewer than 10 lines of code
runtime = GovernanceRuntime(policies=my_policies)
result = runtime.evaluate(action_context)
decision = runtime.enforce(result)
if decision.action == EnforcementAction.ALLOW:
    execute_action()
```

The `request_execution()` convenience method collapses the entire pipeline into a single call:

```python
result = runtime.request_execution(context, execute_action)
```

---

## 3. Component Architecture

### 3.1 High-Level Component Diagram

```
+-------------------------------------------------------------------+
|                         AGENT                                      |
|  (AI Agent generates action request)                               |
+----------------------------+---------------------------------------+
                             |
                             v
+----------------------------+---------------------------------------+
|                  GovernanceRuntime (SDK)                           |
|  Unified facade over all four primitives                           |
|  - evaluate()    -> EvaluationResult                               |
|  - enforce()     -> EnforcementDecision                            |
|  - issue_receipt() -> Receipt (auto-appended to chain)             |
|  - replay()      -> ReplayReport                                   |
|  - request_execution() -> result or EnforcementError               |
+----+-----------+-----------+-----------+---------------------------+
     |           |           |           |
     v           v           v           v
+----+---+ +----+---+ +----+-----+ +----+-----+
| Policy | |Enforce | | Receipt  | |  Replay  |
|Evalua- | |  ment  | |  Engine  | |  Engine  |
|  tor   | | Engine | |          | |          |
+----+---+ +----+---+ +----+-----+ +----+-----+
     |           |           |
     |           |           v
     |           |     +-----+------+
     |           |     |   Chain     |
     |           |     |  Manager    |
     |           |     +-----+------+
     |           |           |
     v           v           v
+----+-----------+-----------+-------+
|         Receipt Chain              |
|  Append-only tamper-evident log    |
+------------------------------------+
```

### 3.2 Data Flow for Each Primitive

#### Primitive 1: Evaluate

```
Agent                                          PolicyEvaluator
  |                                                  |
  |  context = {                                     |
  |    "action.type": "read",                        |
  |    "action.resource": "pii_db"                   |
  |  }                                               |
  |------------------------------------------------->|
  |                                                  |  1. Capture timestamp_ns
  |                                                  |  2. For each policy:
  |                                                  |     a. For each rule:
  |                                                  |        - Resolve field from context
  |                                                  |        - Apply operator
  |                                                  |        - If match: take effect, stop
  |                                                  |     b. No match: take default_effect
  |                                                  |  3. Compute evaluation_id (SHA-256)
  |  EvaluationResult                               |
  |  { policy_id, decision, matched_rule_id, ... }  |
  |<-------------------------------------------------|
  |                                                  |
```

#### Primitive 2: Enforce

```
Agent                                          EnforcementEngine
  |                                                  |
  |  EvaluationResult                                |
  |------------------------------------------------->|
  |                                                  |  1. Map Effect → EnforcementAction:
  |                                                  |     ALLOW    → ALLOW
  |                                                  |     DENY     → BLOCK
  |                                                  |     ESCALATE → ESCALATE
  |                                                  |  2. Build reason string
  |                                                  |  3. Call escalation_handler if ESCALATE
  |                                                  |
  |  EnforcementDecision                             |
  |  { action, evaluation_result, reason }          |
  |<-------------------------------------------------|
  |                                                  |
  |  issue_ticket()                                  |
  |------------------------------------------------->|
  |                                                  |  1. If ALLOW: generate ExecutionTicket
  |                                                  |     with UUID, TTL
  |                                                  |  2. If BLOCK/ESCALATE: return None
  |  ExecutionTicket (or None)                       |
  |<-------------------------------------------------|
```

#### Primitive 3: Issue Receipt

```
Agent           ReceiptEngine           ReceiptChainManager
  |                   |                         |
  | EnforcementDecision                     |
  |------------------>|                       |
  |                   |  1. Extract fields    |
  |                   |  2. Canonicalize JSON |
  |                   |  3. Compute SHA-256   |
  |                   |  4. Build Receipt     |
  |  Receipt          |                       |
  |<------------------|                       |
  |                   | Receipt               |
  |                   |---------------------->|
  |                   |                       |  1. Get previous receipt hash
  |                   |                       |  2. Link: set previous_receipt_hash
  |                   |                       |  3. Recompute hash with link
  |                   |                       |  4. Append to chain
  |                   | Linked Receipt        |
  |<------------------------------------------|
```

#### Primitive 4: Replay

```
Auditor           ReplayEngine           PolicyEvaluator
  |                   |                         |
  | Receipt           |                         |
  |------------------>|                         |
  |                   |  1. Verify receipt hash |
  |                   |     (tamper check)      |
  |                   |  2. Look up policy      |
  |                   |  3. Build context       |
  |                   |  4. Re-run evaluation   |
  |                   |------------------------>|
  |                   |                         |
  |                   | EvaluationResult        |
  |                   |<------------------------|
  |                   |  5. Compare outcomes    |
  |                   |  6. Compute fidelity    |
  | ReplayReport      |                         |
  |<------------------|                         |
  | { status, fidelity, mismatches }            |
```

---

## 4. Module Descriptions

### 4.1 `ai_governance.policy` — Policy Engine

**Responsibility:** Deterministic policy evaluation against action request contexts.

**Key Classes:**

| Class | Purpose |
|-------|---------|
| `RuleOperator` | Enum of supported comparison operators (`equals`, `greater_than`, `contains`, etc.) |
| `Effect` | Enum of rule outcomes: `ALLOW`, `DENY`, `ESCALATE` |
| `Rule` | Single policy rule: field path + operator + value + effect |
| `Policy` | Ordered collection of rules with a default fallback effect |
| `EvaluationResult` | Immutable result of policy evaluation |
| `PolicyEvaluator` | Stateless, thread-safe evaluator engine |

**Design Decisions:**

- **Top-down evaluation:** Rules are evaluated in list order. The first matching rule's effect is returned. This is predictable and easy to reason about.
- **Dot-notation field access:** Context fields are accessed via dot notation (`action.type` maps to `context["action"]["type"]`). This allows policies to inspect nested context structures without requiring complex query syntax.
- **Evaluation ID as content hash:** Each `EvaluationResult` receives a unique 16-character hex evaluation ID computed as `SHA-256(sorted_context | policy_id | timestamp_ns)[:16]`. This binds the evaluation to its inputs and timing.
- **Thread safety via immutability:** The evaluator stores policies as a tuple (immutable) and produces frozen dataclass outputs. No locks are needed.

### 4.2 `ai_governance.enforcement` — Enforcement Layer

**Responsibility:** Convert evaluation results into concrete allow/block/escalate actions. Manage execution tickets.

**Key Classes:**

| Class | Purpose |
|-------|---------|
| `EnforcementAction` | Enum: `ALLOW`, `BLOCK`, `ESCALATE` |
| `EnforcementDecision` | Final decision linking an action to its evaluation result |
| `ExecutionTicket` | Time-bound permit for executing an allowed action |
| `EnforcementEngine` | Converts evaluations to decisions; issues and validates tickets |

**Design Decisions:**

- **1:1 effect-to-action mapping:** `ALLOW → ALLOW`, `DENY → BLOCK`, `ESCALATE → ESCALATE`. This deterministic mapping means the enforcement layer adds no ambiguity.
- **Escalation handler injection:** ESCALATE decisions trigger an optional callback, allowing integration with ticketing systems, Slack, email, or human review queues. The handler is out-of-band; it does not block the decision.
- **Time-bound tickets:** Execution tickets carry a TTL (default 5 minutes). This prevents stale approvals from being replayed. Ticket validation is a simple timestamp comparison.
- **UUID ticket IDs:** Ticket IDs are UUID4, ensuring global uniqueness without coordination.

### 4.3 `ai_governance.receipt` — Receipt Engine

**Responsibility:** Generate tamper-evident cryptographic receipts. Maintain a linked hash chain of all receipts.

**Key Classes:**

| Class | Purpose |
|-------|---------|
| `Receipt` | Immutable cryptographic record of a governance decision |
| `ReceiptChain` | Container for the full chain of receipts |
| `ReceiptEngine` | Generates and verifies individual receipts |
| `ReceiptChainManager` | Manages append-only chain with optional disk persistence |

**Design Decisions:**

- **Hash excludes hash and signature:** The receipt hash is computed over all fields *except* `receipt_hash` and `signature`. This allows verification without circular dependency.
- **Canonical JSON for hashing:** Receipts are canonicalized via `json.dumps(payload, sort_keys=True, ensure_ascii=False, separators=(",", ":"))` to ensure bit-for-bit determinism across platforms.
- **Recursive key sorting:** Nested dictionaries in `context_summary` and `metadata` are recursively sorted to guarantee canonical form regardless of insertion order.
- **Chain linking via previous hash:** Each receipt in the chain includes the `receipt_hash` of the previous receipt. Removing, inserting, or modifying any receipt breaks the chain.
- **Atomic disk writes:** Chain persistence uses write-to-temp + atomic rename (`os.replace`) to prevent corruption during crashes.
- **UUID receipt IDs:** Each receipt receives a UUID4 identifier for unique reference.

### 4.4 `ai_governance.replay` — Replay Engine

**Responsibility:** Deterministically reconstruct decisions from receipts for independent verification.

**Key Classes:**

| Class | Purpose |
|-------|---------|
| `ReplayStatus` | Enum: `VERIFIED`, `MISMATCH`, `CORRUPTED`, `INCOMPLETE` |
| `ReplayReport` | Detailed replay result with fidelity score and mismatch list |
| `ReplayEngine` | Replays receipts and produces reports |

**Design Decisions:**

- **Policy source injection:** The replay engine accepts a callable `get_policy(policy_id, version) -> Optional[Policy]`. This decouples the engine from any specific policy storage backend.
- **Full context override:** Replays use `context_summary` stored in the receipt by default, but callers can provide `full_context` to replay with richer data.
- **Fidelity scoring:** Replay fidelity is computed as `1.0 - (penalties * 0.25)`, where each mismatch (decision, rule, policy ID, version) incurs a 0.25 penalty. A perfect replay scores 1.0 (100%).
- **Four distinct status outcomes:** `VERIFIED` (perfect match), `MISMATCH` (different outcome), `CORRUPTED` (receipt tampered), `INCOMPLETE` (policy unavailable). This gives auditors precise information about what went wrong.

### 4.5 `ai_governance.sdk` — Unified SDK

**Responsibility:** Provide a single entry point that orchestrates all four primitives.

**Key Classes:**

| Class | Purpose |
|-------|---------|
| `GovernanceRuntime` | Facade over PolicyEvaluator, EnforcementEngine, ReceiptEngine, ReceiptChainManager, and ReplayEngine |
| `EnforcementError` | Exception raised when `request_execution()` blocks or escalates |

**Design Decisions:**

- **Internal composition:** The runtime owns all sub-engines and wires them together. Users never need to instantiate engines individually.
- **Auto-wired policy source:** The runtime builds a closure that looks up policies in the loaded policy list, passing it to the ReplayEngine automatically.
- **Auto-chain append:** `issue_receipt()` automatically appends to the chain manager. Users do not need to manage chain linking manually.
- **`request_execution()` as atomic pipeline:** This convenience method runs the full pipeline and either returns the action's result or raises `EnforcementError` with the full decision attached.

### 4.6 `ai_governance.cli` — Command-Line Interface

**Responsibility:** Provide shell access to all primitives for scripting, CI/CD, and operational workflows.

**Entrypoint:** `aigov`

**Commands:** `evaluate`, `enforce`, `receipt`, `replay`, `verify`, `chain`, `demo`, `benchmark`

**Design Decisions:**

- **Click framework:** Built on the Click library for robust argument parsing, help text, and error handling.
- **JSON I/O:** All commands accept and emit JSON, enabling easy composition with `jq`, shell pipes, and other tools.
- **File and inline input:** Context can be passed as a JSON string or loaded from a file via `@path` syntax.

---

## 5. Data Flow

### 5.1 Step-by-Step: Evaluate

1. **Agent constructs context** — A dictionary describing the requested action (e.g., `{"action": {"type": "read", "resource": "pii_db"}}`).
2. **Agent calls `GovernanceRuntime.evaluate(context)`** — The runtime delegates to `PolicyEvaluator.evaluate()`.
3. **Evaluator captures `timestamp_ns`** — Current nanosecond timestamp for deterministic replay.
4. **Evaluator iterates policies** — For each policy, iterates rules top-down:
   - Resolve the rule's `field` from the context using dot notation.
   - Apply the rule's `operator` against the `value`.
   - If the operator matches, the rule's `effect` becomes the policy decision. Stop evaluating rules for this policy.
   - If no rule matches, the policy's `default_effect` is used.
5. **Evaluator returns first non-ALLOW** — Policies are checked in order. The first policy returning `DENY` or `ESCALATE` wins. If all return `ALLOW`, the last policy's result is returned.
6. **Output: `EvaluationResult`** — Contains `policy_id`, `policy_version`, `decision`, `matched_rule_id`, `context_snapshot`, `timestamp_ns`, and `evaluation_id`.

### 5.2 Step-by-Step: Enforce

1. **Agent passes `EvaluationResult` to `GovernanceRuntime.enforce()`** — Delegates to `EnforcementEngine.decide()`.
2. **Engine maps Effect to EnforcementAction:**
   - `Effect.ALLOW` → `EnforcementAction.ALLOW`
   - `Effect.DENY` → `EnforcementAction.BLOCK`
   - `Effect.ESCALATE` → `EnforcementAction.ESCALATE`
3. **Engine constructs reason string** — Human-readable explanation referencing the triggering policy.
4. **If ESCALATE, call handler** — The optional `escalation_handler` callback is invoked.
5. **Output: `EnforcementDecision`** — Contains `action`, `evaluation_result`, and `reason`.
6. **(Optional) Issue ticket** — If action is `ALLOW`, `issue_ticket()` generates an `ExecutionTicket` with a UUID and TTL.

### 5.3 Step-by-Step: Issue Receipt

1. **Agent passes `EnforcementDecision` to `GovernanceRuntime.issue_receipt()`** — Delegates to `ReceiptEngine.issue()`, then `ReceiptChainManager.append()`.
2. **ReceiptEngine extracts fields** — `evaluation_id`, `policy_id`, `policy_version`, `matched_rule_id`, `context_summary`, `timestamp_ns`, `enforcement_action`.
3. **ReceiptEngine generates UUID** — `receipt_id` is a UUID4.
4. **ReceiptEngine canonicalizes** — Produces deterministic JSON bytes (sorted keys, no whitespace).
5. **ReceiptEngine computes SHA-256** — Hash of canonical JSON = `receipt_hash`.
6. **ChainManager links to previous** — Sets `previous_receipt_hash` to the last receipt's hash (or `None` for the first receipt).
7. **ChainManager recomputes hash** — The hash is recomputed with the chain link included.
8. **ChainManager appends and persists** — Receipt is added to the chain. If `storage_path` is set, the chain is atomically written to disk.
9. **Output: linked `Receipt`** — Fully formed receipt with `receipt_hash` and `previous_receipt_hash`.

### 5.4 Step-by-Step: Replay

1. **Auditor passes `Receipt` to `ReplayEngine.replay()`** — Can provide `full_context` override.
2. **ReplayEngine verifies receipt integrity** — Calls `ReceiptEngine.verify()`. If hash mismatch → status `CORRUPTED`, fidelity 0.0.
3. **ReplayEngine fetches policy** — Calls `policy_source(receipt.policy_id, receipt.policy_version)`. If not found → status `INCOMPLETE`, fidelity 0.0.
4. **ReplayEngine builds context** — Uses `full_context` if provided, otherwise `receipt.context_summary`.
5. **ReplayEngine re-runs evaluation** — Instantiates a `PolicyEvaluator` with the fetched policy and calls `evaluate(context)`.
6. **ReplayEngine compares outcomes** — Compares decision, matched rule, policy ID, and policy version between receipt and replayed result.
7. **ReplayEngine computes fidelity** — `1.0` minus 0.25 per mismatch.
8. **Output: `ReplayReport`** — Contains `status` (`VERIFIED` or `MISMATCH`), `fidelity` (0.0–1.0), and `mismatches` list.

---

## 6. Security Model

### 6.1 Threat Model

The runtime defends against the following threats:

| Threat | Mitigation |
|--------|-----------|
| **Receipt tampering** | SHA-256 hash; any field modification invalidates the hash |
| **Chain tampering** | Linked hash chain; modifying any receipt breaks all subsequent links |
| **Replay of old approvals** | Execution tickets carry TTL; expired tickets are rejected |
| **Policy bypass via mutation** | Policies are immutable; versioned policies prevent silent changes |
| **Non-deterministic evaluation** | Ordered rule evaluation; canonical serialization; explicit timestamps |

### 6.2 Hash Chain Mechanics

The receipt chain uses a linked hash structure similar to a blockchain (without consensus or mining):

```
Receipt 0                    Receipt 1                    Receipt 2
+----------+                 +----------+                 +----------+
| receipt  |                 | receipt  |                 | receipt  |
| _id      |                 | _id      |                 | _id      |
| ...      |                 | ...      |                 | ...      |
| prev:None|                 | prev:Hash|                 | prev:Hash|
| hash:H0  |---------------> | 0        |---------------> | 1        |
|          |                 | hash:H1  |                 | hash:H2  |
+----------+                 +----------+                 +----------+
```

Chain verification checks two invariants:
1. **Internal integrity:** For each receipt, `recompute_hash(receipt) == receipt.receipt_hash`
2. **Link integrity:** For each receipt at index `i > 0`, `receipt[i].previous_receipt_hash == receipt[i-1].receipt_hash`

If either invariant fails, the chain is compromised.

### 6.3 Security Assumptions

The security of the system rests on the following assumptions:

1. **SHA-256 collision resistance:** An attacker cannot produce two different receipts with the same hash.
2. **Append-only chains:** The chain storage is append-only. An attacker who can delete or reorder receipts breaks the audit trail.
3. **Policy immutability:** Policies are never modified in place. If a policy changes, a new version is created. The replay engine fetches policies by `(id, version)` pair.
4. **Clock monotonicity:** The system clock does not go backwards between evaluations. Backward clock jumps could cause duplicate evaluation IDs in high-frequency scenarios.
5. **Trusted escalation handler:** The escalation handler is trusted. Compromise of the escalation channel is out of scope.

### 6.4 Limitations

- **No signature yet:** The `signature` field is a placeholder for future HSM/keystore integration. Receipts are integrity-protected but not non-repudiable.
- **Single-node chain:** The chain manager runs on a single node. Multi-node replication is the operator's responsibility.
- **Context sanitization:** The full context is captured in `context_snapshot`. Operators should ensure sensitive fields (passwords, tokens) are not present in the context dictionary, or are redacted before evaluation.

---

## 7. Extensibility

### 7.1 Adding New Operators

To add a new rule operator (e.g., `starts_with`):

1. **Add the enum value** in `ai_governance/policy/types.py`:

```python
class RuleOperator(str, Enum):
    # ... existing operators ...
    STARTS_WITH = "starts_with"
```

2. **Add the implementation** in `ai_governance/policy/evaluator.py`:

```python
def _apply_operator(field_value: Any, operator: RuleOperator, compare_value: Any) -> bool:
    # ... existing operators ...
    elif operator == RuleOperator.STARTS_WITH:
        if isinstance(field_value, str) and isinstance(compare_value, str):
            return field_value.startswith(compare_value)
        return False
```

3. **Update the JSON schema** in `ai_governance/policy/schema.py`:

```python
"operator": {
    "enum": ["equals", "not_equals", ..., "starts_with"]
}
```

4. **Add tests** in `tests/test_policy.py`.

No other modules need changes. The evaluator is the single point of operator implementation.

### 7.2 Adding New Policies

Policies are data, not code. To add a new policy:

```python
new_policy = Policy(
    id="my-policy",
    version="1.0.0",
    name="My Policy",
    rules=[
        Rule(id="rule-1", field="action.type", operator=RuleOperator.EQUALS,
             value="dangerous", effect=Effect.DENY),
    ],
    default_effect=Effect.ALLOW,
)
runtime = GovernanceRuntime(policies=[new_policy])
```

Policies can be loaded from JSON files:

```python
import json
from ai_governance.policy.schema import policy_from_dict

with open("policies.json") as f:
    policies = [policy_from_dict(p) for p in json.load(f)]
```

### 7.3 Adding Storage Backends

The `ReceiptChainManager` currently supports in-memory and file-based storage. To add a database backend:

1. **Subclass or wrap `ReceiptChainManager`:**

```python
class DatabaseChainManager(ReceiptChainManager):
    def __init__(self, db_connection):
        self._db = db_connection
        # Override storage_path to disable file operations
        self._storage_path = None

    def _save_to_disk(self):
        # Persist to database instead of file
        for receipt in self._receipts:
            self._db.insert_receipt(receipt)

    def _load_from_disk(self):
        # Load from database
        self._receipts = self._db.load_all_receipts()
```

2. **Inject into the runtime:**

```python
runtime = GovernanceRuntime(policies=policies)
runtime._chain_manager = DatabaseChainManager(db_conn)
```

A cleaner approach (future) would be to define an abstract `ChainStore` protocol and inject it through the constructor.

### 7.4 Custom Escalation Handlers

The escalation handler is a simple callable:

```python
def my_escalation_handler(decision: EnforcementDecision) -> None:
    # Send to Slack
    slack.post(f"Escalation: {decision.reason}")
    # Create Jira ticket
    jira.create_issue(summary="AI Governance Escalation", description=...)
    # Page on-call
    pagerduty.trigger_incident(decision.reason)

runtime = GovernanceRuntime(
    policies=policies,
    escalation_handler=my_escalation_handler,
)
```

The handler runs synchronously within the `decide()` call but should perform non-blocking operations or delegate to background workers.

### 7.5 Custom Policy Sources for Replay

For production deployments, policies may be stored in a database, object storage, or version control. Provide a custom policy source:

```python
def policy_from_database(policy_id: str, version: str) -> Optional[Policy]:
    row = db.query("SELECT * FROM policies WHERE id = ? AND version = ?",
                   policy_id, version)
    if row:
        return policy_from_dict(json.loads(row["json"]))
    return None

runtime = GovernanceRuntime(policies=policies)
# Replace the replay engine's policy source
runtime._replay_engine = ReplayEngine(policy_source=policy_from_database)
```

---

*End of Architecture Document*
