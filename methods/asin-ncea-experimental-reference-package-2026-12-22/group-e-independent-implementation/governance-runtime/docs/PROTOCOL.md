# AI Governance Runtime — Protocol Specification

**Protocol Version:** 1.0  
**Receipt Format Version:** 1.0  
**Package Version:** 1.0.0  
**Status:** Stable

---

## Table of Contents

1. [Protocol Version](#1-protocol-version)
2. [Evidence Model](#2-evidence-model)
3. [Claim Boundaries](#3-claim-boundaries)
4. [Security Assumptions](#4-security-assumptions)
5. [Receipt Format](#5-receipt-format)
6. [Chain Integrity](#6-chain-integrity)
7. [Versioning](#7-versioning)
8. [Replay Protocol](#8-replay-protocol)

---

## 1. Protocol Version

This document specifies Protocol Version **1.0** of the AI Governance Runtime.

Protocol version 1.0 defines:
- The evidence model for governance claims
- The exact format of cryptographic receipts
- The hash chain mechanism for tamper-evident audit trails
- The replay protocol for independent decision verification
- The security assumptions under which the protocol guarantees hold

All implementations claiming conformance to Protocol 1.0 must satisfy every requirement in this document. Extensions are permitted only through explicit version negotiation or as undefined-behaviour additions that do not alter the guarantees of the core protocol.

---

## 2. Evidence Model

### 2.1 Principle: Every Claim Must Be Backed by Evidence

In the AI Governance Runtime, **every claim the system makes about a decision must be backed by verifiable evidence**. Claims without evidence are invalid.

This principle ensures that the governance process is fully auditable and that disputes about past decisions can be resolved with cryptographic certainty.

### 2.2 Evidence Types

Four evidence types are defined:

| Evidence Type | Description | Produced By | Verified By |
|--------------|-------------|-------------|-------------|
| `receipt` | Cryptographic receipt containing SHA-256 hash and chain linkage | `ReceiptEngine.issue()` | `ReceiptEngine.verify()` |
| `evaluation` | Policy evaluation record with matched rule, context snapshot, and evaluation ID | `PolicyEvaluator.evaluate()` | `ReplayEngine.replay()` |
| `audit_log` | Structured log entry recording the decision and enforcement action | `EnforcementEngine.decide()` | External log analysis |
| `human_attestation` | Signed record of human review for escalated decisions | Escalation handler | Signature verification (future) |

### 2.3 Evidence Hierarchy

The evidence types form a hierarchy of strength:

```
receipt (strongest)
  └── evaluation
       ├── context_snapshot
       ├── matched_rule_id
       ├── policy_id + policy_version
       └── timestamp_ns
  └── enforcement_action
  └── chain_linkage

human_attestation (for escalations only)
  └── signed review record
```

A `receipt` subsumes the `evaluation` evidence because the receipt embeds the evaluation's key fields (`evaluation_id`, `policy_id`, `policy_version`, `matched_rule_id`, `context_summary`, `timestamp_ns`). Therefore, verifying a receipt implicitly verifies that an evaluation occurred.

### 2.4 Evidence Binding

Evidence is bound to its context through cryptographic hashing:

- **Receipt hash** = `SHA-256(canonical_json(receipt_fields_excluding_hash_and_signature))`
- **Evaluation ID** = `SHA-256(canonical_json(sorted_context) | policy_id | timestamp_ns)[:16]`
- **Chain hash** = `SHA-256(concatenation_of_all_receipt_hashes_in_order)`

These bindings ensure that evidence cannot be repudiated or transferred to a different context without detection.

---

## 3. Claim Boundaries

### 3.1 What Constitutes a Claim

A **claim** is any assertion the runtime makes about a governance decision. Claims are atomic, verifiable statements.

### 3.2 Valid Claims

The following are valid claims with their required evidence:

| Claim | Required Evidence | Verification Method |
|-------|-------------------|---------------------|
| "Action X was allowed at time T" | `receipt` with `enforcement_action == "allow"` and `timestamp_ns == T` | `ReceiptEngine.verify(receipt)` + timestamp check |
| "Action Y was blocked at time T" | `receipt` with `enforcement_action == "block"` | `ReceiptEngine.verify(receipt)` |
| "Action Z was escalated at time T" | `receipt` with `enforcement_action == "escalate"` + optional `human_attestation` | `ReceiptEngine.verify(receipt)` + attestation check |
| "Policy P was in effect at time T" | `receipt` with `policy_id == P.id` and `policy_version == P.version` + chain membership | `ReceiptChainManager.verify_chain()` |
| "Decision D was deterministic" | `receipt` + `evaluation` context | `ReplayEngine.replay(receipt)` produces `VERIFIED` with fidelity 1.0 |
| "The audit trail is intact" | `receipt_chain` | `ReceiptChainManager.verify_chain()` returns `True` |

### 3.3 Invalid Claims

The following claims are **invalid** because they lack evidence or make assertions outside the protocol scope:

| Invalid Claim | Reason |
|--------------|--------|
| "The agent intended to do X" | The runtime has no access to agent intent; only action requests are evaluated |
| "The human reviewer approved the escalation" | Out of scope unless a `human_attestation` evidence is present and verified |
| "The policy was fair" | The runtime does not evaluate policy fairness; it only enforces the configured rules |
| "The decision was correct" | "Correctness" is subjective; the protocol guarantees determinism, not correctness |
| "The receipt was generated by a specific runtime instance" | Receipts contain no instance-identifying information (by design) |

### 3.4 Claim Examples

**Valid claim with full evidence trail:**

```json
{
  "claim": "Action read-public-api was allowed at 2024-01-15T10:30:00Z",
  "evidence": {
    "type": "receipt",
    "receipt_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
    "evaluation_id": "deadbeef12345678",
    "enforcement_action": "allow",
    "policy_id": "data-access",
    "policy_version": "1.0.0",
    "matched_rule_id": "allow-public",
    "timestamp_ns": 1705317000000000000,
    "receipt_hash": "abc123...",
    "previous_receipt_hash": "def456...",
    "verified": true
  }
}
```

**Invalid claim (no evidence):**

```json
{
  "claim": "The agent was acting in good faith",
  "evidence": null,
  "status": "INVALID — claim makes an assertion about agent intent, which is outside the protocol scope"
}
```

---

## 4. Security Assumptions

The guarantees of Protocol 1.0 hold under the following assumptions. If any assumption is violated, the corresponding guarantee may fail.

### 4.1 SHA-256 Collision Resistance

**Assumption:** It is computationally infeasible to find two distinct inputs that produce the same SHA-256 hash.

**Implication:** An attacker cannot forge a receipt that verifies as authentic but contains different content than the original.

**Failure mode:** If SHA-256 collisions become computationally feasible (e.g., via quantum computing or cryptanalytic breakthrough), an attacker could replace a receipt's content while preserving its hash. Receipts should be upgraded to a stronger hash function before this occurs.

### 4.2 Append-Only Chains

**Assumption:** The receipt chain storage is append-only. Receipts can only be added, never deleted, reordered, or modified.

**Implication:** The audit trail is complete. Any gap in the sequence indicates tampering.

**Failure mode:** If an attacker gains write access to chain storage, they could delete receipts or reorder them, breaking the chain links. Protect chain storage with filesystem or database permissions. Store chains on append-only media (WORM storage) for high-assurance deployments.

### 4.3 Policy Immutability

**Assumption:** Policies are immutable. Once created with a given `(id, version)` pair, a policy's rules never change.

**Implication:** Replays produce identical results because the policy evaluated during replay is bit-for-bit identical to the policy evaluated originally.

**Failure mode:** If a policy is modified in place without a version change, replays will produce different results, causing `MISMATCH` status. Enforce policy immutability by storing policies in version-controlled repositories or append-only databases.

### 4.4 Clock Monotonicity

**Assumption:** The system clock does not go backwards between evaluations.

**Implication:** Evaluation IDs are unique within a policy (except for the infinitesimal probability of a SHA-256 collision).

**Failure mode:** If the clock jumps backwards, two evaluations of the same context against the same policy could produce the same evaluation ID. This does not compromise security but may confuse downstream systems. Use monotonic clocks (`time.monotonic_ns()`) if wall-clock uniqueness is critical.

### 4.5 Trusted Escalation Handler

**Assumption:** The escalation handler callback is trusted and operates correctly.

**Implication:** ESCALATE decisions reliably reach human reviewers.

**Failure mode:** If the escalation handler fails silently, escalated actions may hang indefinitely without human review. Escalation handlers should include their own retry, logging, and alerting mechanisms. This is out of scope for the core protocol.

### 4.6 Secure Key Storage (Future)

**Assumption (future):** When the `signature` field is populated, the signing key is stored in a hardware security module (HSM) or secure keystore.

**Implication:** Receipts are non-repudiable — the signing party cannot plausibly deny having issued the receipt.

**Current status:** The `signature` field is a placeholder. Receipts are integrity-protected but not signed.

---

## 5. Receipt Format

### 5.1 Field Specification

A Receipt is an immutable data structure with the following fields:

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `receipt_id` | `str` (UUID) | Yes | Unique identifier for this receipt (UUID4) |
| `evaluation_id` | `str` | Yes | Links to the evaluation that produced this decision |
| `enforcement_action` | `str` | Yes | `"allow"` \| `"block"` \| `"escalate"` |
| `policy_id` | `str` | Yes | Identifier of the policy that made the decision |
| `policy_version` | `str` | Yes | Version of the policy (semantic versioning recommended) |
| `matched_rule_id` | `str \| None` | Yes | ID of the rule that triggered the decision, or `None` if default effect applied |
| `context_summary` | `dict` | Yes | Sanitized snapshot of the evaluation context |
| `timestamp_ns` | `int` | Yes | Nanoseconds since Unix epoch when evaluation occurred |
| `receipt_hash` | `str` (hex) | Yes | SHA-256 hash of the canonical receipt content |
| `previous_receipt_hash` | `str \| None` | No | Hash of the previous receipt in the chain (`None` for the first receipt) |
| `version` | `str` | Yes | Receipt format version; always `"1.0"` for Protocol 1.0 |
| `signature` | `str \| None` | No | Cryptographic signature placeholder (future use) |
| `metadata` | `dict` | Yes | Additional metadata (e.g., reason string); may be empty |

### 5.2 Type Constraints

- `receipt_id` must be a valid UUID4 string (36 characters with hyphens, or 32 hex characters).
- `enforcement_action` must be exactly one of: `"allow"`, `"block"`, `"escalate"`. No other values are valid.
- `receipt_hash` must be a 64-character lowercase hexadecimal string (32 bytes * 2 hex chars).
- `previous_receipt_hash`, if present, must also be a 64-character lowercase hexadecimal string.
- `timestamp_ns` must be a positive integer representing nanoseconds since the Unix epoch (1970-01-01T00:00:00Z).
- `version` must be exactly `"1.0"`.
- `context_summary` and `metadata` must be JSON-serializable dictionaries.

### 5.3 Example Receipt (JSON)

```json
{
  "receipt_id": "f47ac10b-58cc-4372-a567-0e02b2c3d479",
  "evaluation_id": "a3f9e2d8c1b70456",
  "enforcement_action": "allow",
  "policy_id": "data-access",
  "policy_version": "1.0.0",
  "matched_rule_id": "allow-public",
  "context_summary": {
    "action": {
      "resource_type": "public_api",
      "target": "/api/v1/status",
      "type": "read"
    },
    "agent": {
      "id": "agent-42",
      "trust_level": "external"
    },
    "request": {
      "rate_per_minute": 50
    }
  },
  "timestamp_ns": 1705317000123456789,
  "receipt_hash": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
  "previous_receipt_hash": "d2a5f369e1c49b3f8a0d76c42e8a1f305c67b9d4821a4e5f6b0c7d8e9f0a1b2c",
  "version": "1.0",
  "signature": null,
  "metadata": {
    "reason": "Policy 'data-access' allowed the action."
  }
}
```

### 5.4 Receipt Serialization

For wire transfer or file storage, receipts are serialized as JSON. The canonical form used for hashing follows these rules:

1. Dictionary keys are sorted recursively at all nesting levels.
2. No insignificant whitespace (use `separators=(",", ":")`).
3. Unicode characters are not escaped (`ensure_ascii=False`).
4. The `receipt_hash` and `signature` fields are **excluded** from the hash input.
5. `None` values are included as `null` in JSON.

---

## 6. Chain Integrity

### 6.1 Chain Structure

The receipt chain is an ordered sequence of Receipt objects where each receipt (except the first) contains the hash of the previous receipt. This creates a cryptographic linkage that binds all receipts together in order.

```
Genesis Receipt              Receipt N                  Receipt N+1
+----------------+           +----------------+          +----------------+
| receipt_id: R0 |           | receipt_id: RN |          | receipt_id:...|
| prev_hash: None|           | prev_hash: H(N-1)        | prev_hash: HN |
| hash: H0       |---------->| hash: HN       |--------->| hash: H(N+1) |
+----------------+           +----------------+          +----------------+
```

### 6.2 Hash Chain Linkage

For each receipt at position `i` in the chain:

```
if i == 0:
    receipt.previous_receipt_hash = None
else:
    receipt.previous_receipt_hash = chain[i - 1].receipt_hash
```

The `receipt_hash` is recomputed after the `previous_receipt_hash` is set, so the hash covers the linkage.

### 6.3 Verification Procedure

Chain verification is a two-pass process:

**Pass 1 — Internal Integrity:**

```
for each receipt in chain:
    expected_hash = SHA-256(canonicalize(receipt_without_hash_field))
    if expected_hash != receipt.receipt_hash:
        return False  # Receipt tampered
```

**Pass 2 — Link Integrity:**

```
for i from 1 to len(chain) - 1:
    expected_prev = chain[i - 1].receipt_hash
    if chain[i].previous_receipt_hash != expected_prev:
        return False  # Chain link broken
return True
```

Both passes must succeed for the chain to be considered valid.

### 6.4 Chain Hash

The aggregate chain hash is computed as:

```
chain_hash = SHA-256(concatenation_of_all_receipt_hashes_in_order)
```

This provides a single value that represents the state of the entire chain. Changing any receipt changes the chain hash.

### 6.5 Tamper Detection Scenarios

| Tampering Action | Detection Mechanism |
|-----------------|---------------------|
| Modify a receipt's content | Pass 1 fails — internal hash mismatch |
| Replace a receipt entirely | Pass 1 fails — hash mismatch |
| Remove a receipt from the chain | Pass 2 fails — link breaks for the next receipt |
| Insert a fake receipt | Pass 2 fails — previous hash does not match |
| Reorder receipts | Pass 2 fails — hash links no longer align |
| Modify the first receipt | Pass 1 fails; also all subsequent Pass 2 checks fail |

---

## 7. Versioning

### 7.1 Version Dimensions

Four version numbers are relevant to Protocol 1.0:

| Version | Value | Scope | Change Triggers |
|---------|-------|-------|----------------|
| **Protocol version** | `"1.0"` | The protocol specification itself | Breaking changes to evidence model, receipt format, or verification procedure |
| **Receipt format version** | `"1.0"` | The Receipt data structure | Adding/removing fields, changing hash algorithm |
| **Policy version** | Per-policy (e.g., `"1.0.0"`) | Individual policy documents | Rule changes, default effect changes, metadata changes |
| **API version** | Follows package version (`1.0.0`) | Python SDK and CLI interface | Method signature changes, new public methods, CLI command changes |

### 7.2 Version Compatibility

| Receipt Format Version | Protocol Version | Compatible? |
|----------------------|------------------|-------------|
| `"1.0"` | `"1.0"` | Yes (baseline) |
| `"1.0"` | `"1.1"` | Yes (forward compatible) |
| `"1.1"` | `"1.0"` | No (unknown fields) |

Receipts from future format versions will fail verification on Protocol 1.0 implementations due to unrecognized fields in the canonicalization process.

### 7.3 Version Negotiation

There is no explicit version negotiation in Protocol 1.0. Version compatibility is determined by the `version` field in receipts:

- Receivers inspect `receipt.version` before attempting verification.
- If `receipt.version != "1.0"`, the receiver must either upgrade its implementation or reject the receipt.

Future protocol versions may introduce a handshake or capability discovery mechanism.

### 7.4 Upgrade Path

To upgrade from Protocol 1.0 to a future version:

1. New protocol version document is published.
2. Implementations are updated to support the new version.
3. During a transition period, implementations may accept both old and new versions.
4. Old-version receipts remain valid and verifiable under the old protocol rules.

---

## 8. Replay Protocol

### 8.1 Purpose

The Replay Protocol allows a third party — who did not participate in the original decision — to independently verify that a governance decision was correct. This is the foundation of auditability and trust in the system.

### 8.2 Replay Inputs

To replay a decision, the auditor needs:

| Input | Required | Source |
|-------|----------|--------|
| `receipt` | Yes | The receipt to verify |
| `policy` (id + version) | Yes | Retrieved via `policy_source(policy_id, policy_version)` |
| `context` | Conditional | `full_context` if available, otherwise `receipt.context_summary` |

The auditor does **not** need:
- Access to the original runtime instance
- The original agent's state
- Credentials or authentication tokens
- The exact same software version (any Protocol 1.0 compliant implementation suffices)

### 8.3 Replay Procedure

```
replay(receipt, full_context=None):
    # Step 1: Verify receipt integrity
    if not ReceiptEngine.verify(receipt):
        return ReplayReport(status=CORRUPTED, fidelity=0.0,
                           mismatches=["Hash verification failed"])

    # Step 2: Fetch the exact policy version
    policy = policy_source(receipt.policy_id, receipt.policy_version)
    if policy is None:
        return ReplayReport(status=INCOMPLETE, fidelity=0.0,
                           mismatches=["Policy not found"])

    # Step 3: Build evaluation context
    context = full_context if full_context is not None else receipt.context_summary

    # Step 4: Re-run evaluation deterministically
    evaluator = PolicyEvaluator([policy])
    replayed_result = evaluator.evaluate(context)

    # Step 5: Compare outcomes
    fidelity, mismatches = compare(receipt, replayed_result)

    # Step 6: Return report
    if fidelity == 1.0:
        return ReplayReport(status=VERIFIED, fidelity=1.0)
    else:
        return ReplayReport(status=MISMATCH, fidelity=fidelity,
                           mismatches=mismatches)
```

### 8.4 Fidelity Scoring

Fidelity is computed as:

```
penalties = 0
mismatches = []

if receipt.enforcement_action != replayed.decision.value:
    penalties += 1
    mismatches += ["Decision mismatch"]

if receipt.matched_rule_id != replayed.matched_rule_id:
    penalties += 1
    mismatches += ["Rule mismatch"]

if receipt.policy_id != replayed.policy_id:
    penalties += 1
    mismatches += ["Policy ID mismatch"]

if receipt.policy_version != replayed.policy_version:
    penalties += 1
    mismatches += ["Version mismatch"]

fidelity = max(0.0, 1.0 - penalties * 0.25)
```

| Fidelity | Meaning |
|----------|---------|
| `1.0` | Perfect match — decision is fully verified |
| `0.75` | One field mismatched — likely a minor inconsistency |
| `0.50` | Two fields mismatched — significant discrepancy |
| `0.25` | Three fields mismatched — major discrepancy |
| `0.0` | All fields mismatched or receipt corrupted/incomplete |

### 8.5 Replay Status Outcomes

| Status | Condition | Meaning |
|--------|-----------|---------|
| `VERIFIED` | `fidelity == 1.0` | The replay exactly matches the original decision |
| `MISMATCH` | `0.0 < fidelity < 1.0` | The replay differs from the original in one or more fields |
| `CORRUPTED` | Receipt hash verification failed | The receipt has been tampered with |
| `INCOMPLETE` | Policy not found | Cannot replay because the policy is unavailable |

### 8.6 Batch Replay

Multiple receipts can be replayed in batch:

```
batch_replay(receipts):
    return [replay(r) for r in receipts]
```

Each receipt is replayed independently. There is no cross-receipt dependency in replay.

### 8.7 Third-Party Verification Workflow

A typical third-party audit workflow:

1. **Auditor receives a receipt** from the system operator.
2. **Auditor obtains the policy** that was in effect at the time of the decision. This may come from:
   - A policy archive maintained by the operator
   - A version control system (Git commit hash)
   - An immutable policy store
3. **Auditor runs replay** using any Protocol 1.0 compliant implementation.
4. **Auditor inspects the `ReplayReport`**:
   - If `status == VERIFIED` and `fidelity == 1.0`, the decision is cryptographically verified.
   - If `status == MISMATCH`, the auditor investigates which fields differ.
   - If `status == CORRUPTED`, the receipt was tampered with.
   - If `status == INCOMPLETE`, the policy archive is incomplete.

### 8.8 Replay Independence

The Replay Protocol is designed to be **implementation-independent**:

- A receipt produced by a Python implementation can be replayed by a Rust, Go, or JavaScript implementation.
- The only requirements are: (a) SHA-256 support, (b) canonical JSON serialization, (c) the policy rules.
- This property ensures that the governance system does not create vendor lock-in. The audit trail outlives the implementation.

---

## Appendix A: Canonical JSON Specification

The canonical JSON form used for receipt hashing follows RFC 8785 (JSON Canonicalization Scheme) principles:

1. **Object keys are sorted lexicographically** (Unicode code point order).
2. **Sorting is recursive** — applies at all nesting levels.
3. **No insignificant whitespace** — compact representation.
4. **No Unicode escapes** — raw UTF-8.
5. **Numbers are represented as-is** — no leading zeros, no trailing decimal points.
6. **Null values are included** — serialized as `null`.

Example:

```python
import json

def canonicalize(obj: dict) -> bytes:
    def sort_keys(o):
        if isinstance(o, dict):
            return {k: sort_keys(v) for k, v in sorted(o.items())}
        elif isinstance(o, list):
            return [sort_keys(item) for item in o]
        return o
    return json.dumps(sort_keys(obj), sort_keys=True,
                      ensure_ascii=False, separators=(",", ":")).encode("utf-8")
```

---

## Appendix B: Glossary

| Term | Definition |
|------|------------|
| **Receipt** | A tamper-evident cryptographic record of a governance decision |
| **Chain** | An ordered sequence of linked receipts |
| **Evaluation** | The process of matching a context against policy rules |
| **Enforcement** | The process of converting an evaluation result to an action |
| **Replay** | The process of reconstructing a decision from a receipt |
| **Fidelity** | A score from 0.0 to 1.0 measuring how closely a replay matches the original |
| **Escalation** | Routing a decision to a human reviewer |
| **Ticket** | A time-bound permit to execute an allowed action |
| **Context** | A dictionary describing an action request |
| **Claim** | An assertion made by the runtime about a decision |
| **Evidence** | Verifiable data that backs a claim |

---

*End of Protocol Specification*
