# AI Governance Runtime — Web UI + Agent API

## What's New

The governance runtime now includes:
1. **FastAPI Backend** — REST API for all 4 primitives
2. **Web Dashboard** — Visual policy management, decision log, chain viewer
3. **Agent Playground** — Simulate agent actions and see results in real-time
4. **Self-Hosting Guide** — Run everything locally

---

## Quick Start (30 seconds)

```bash
# 1. Install dependencies
pip install click pyyaml fastapi uvicorn

# 2. Start the server
cd ai-governance-runtime
python api/main.py

# 3. Open http://localhost:8000 in your browser
```

The dashboard auto-opens with a demo mode. Click **"Self-Host"** tab, enter your API URL, and click **Connect** to switch to live mode.

---

## Agent API Reference

### Core Endpoint: Request Action Permission

```bash
POST /api/v1/agent/action
```

**Request:**
```json
{
  "agent_id": "agent-001",
  "action_type": "read",
  "resource": "public_api",
  "extras": {
    "cost_usd": 100,
    "trust_level": "external",
    "rate_per_minute": 50
  }
}
```

**Response (Allowed):**
```json
{
  "permitted": true,
  "ticket_id": "550e8400-e29b-41d4-a716-446655440000",
  "receipt_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "decision": "allow",
  "reason": "Policy 'data-access' allowed the action.",
  "policy": "data-access",
  "rule": "allow-public",
  "fidelity": 1.0,
  "latency_ms": 0.127
}
```

**Response (Blocked):**
```json
{
  "permitted": false,
  "ticket_id": null,
  "receipt_id": "b2c3d4e5-f6a7-8901-bcde-f12345678901",
  "decision": "block",
  "reason": "Policy 'data-access' denied the action.",
  "policy": "data-access",
  "rule": null,
  "fidelity": 1.0,
  "latency_ms": 0.089
}
```

### All Endpoints

| Method | Endpoint | Purpose |
|--------|----------|---------|
| `POST` | `/api/v1/evaluate` | Evaluate context against policies |
| `POST` | `/api/v1/enforce` | Evaluate + enforce (allow/block/escalate) |
| `POST` | `/api/v1/pipeline` | Full: evaluate → enforce → receipt → replay |
| `POST` | `/api/v1/agent/action` | **Agent-facing**: request permission to act |
| `POST` | `/api/v1/verify` | Verify receipt cryptographic integrity |
| `POST` | `/api/v1/replay` | Replay decision from receipt |
| `GET` | `/api/v1/chain` | Get receipt chain state |
| `GET` | `/api/v1/policies` | List all policies |
| `POST` | `/api/v1/policies` | Create or update a policy |
| `DELETE` | `/api/v1/policies/{id}` | Delete a policy |
| `GET` | `/api/v1/stats` | Runtime statistics |
| `GET` | `/api/v1/decisions` | Recent decision log |
| `GET` | `/api/v1/health` | Health check |
| `GET` | `/` | Dashboard UI |

---

## Python Agent Integration

### Option A: Direct SDK (No HTTP, same process)

```python
from ai_governance.sdk import GovernanceRuntime
from ai_governance.policy.types import Policy, Rule, RuleOperator, Effect

# Load policies
runtime = GovernanceRuntime(policies=[...])

# Before every action:
result = runtime.evaluate({
    "agent": {"id": "agent-001", "trust_level": "external"},
    "action": {"type": "read", "resource": "public_api"},
    "resource": "public_api",
    "cost_usd": 100,
})

decision = runtime.enforce(result)
if decision.action.value == "allow":
    receipt = runtime.issue_receipt(decision)
    # ... execute the action ...
else:
    raise PermissionError(decision.reason)
```

### Option B: HTTP API (Distributed, language-agnostic)

```python
import requests

API = "http://localhost:8000/api/v1"

def agent_request(agent_id, action_type, resource, **extras):
    """Request permission from the governance runtime."""
    r = requests.post(f"{API}/agent/action", json={
        "agent_id": agent_id,
        "action_type": action_type,
        "resource": resource,
        "extras": extras,
    })
    return r.json()

# Use it
result = agent_request("agent-001", "read", "public_api", cost_usd=50)
if result["permitted"]:
    print(f"ALLOWED: {result['reason']}")
    execute_action(result["ticket_id"])
else:
    print(f"DENIED: {result['reason']}")

# Later — verify the receipt independently
verify = requests.post(f"{API}/verify", json={"receipt_id": result["receipt_id"]})
print(verify.json())  # {"valid": true}

# Replay the decision
replay = requests.post(f"{API}/replay", json={"receipt_id": result["receipt_id"]})
print(replay.json())  # {"status": "verified", "fidelity": 1.0}
```

---

## Dashboard Features

| Tab | Function |
|-----|----------|
| **Dashboard** | Live stats, recent decisions table with fidelity scores |
| **Agent Playground** | Simulate actions, configure parameters, see full pipeline output |
| **Policies** | View all policies, rules, operators, effects |
| **Receipt Chain** | Visual chain viewer with hash links and integrity status |
| **API Reference** | Full endpoint documentation with curl examples |
| **Self-Host** | Setup instructions, connect to live API |

---

## Default Policies (Pre-loaded)

| Policy | Rules | Purpose |
|--------|-------|---------|
| `data-access` | 4 rules | Controls resource access, PII protection, cost escalation |
| `rate-limit` | 1 rule | Blocks burst traffic > 1000 req/min |
| `content-safety` | 2 rules | Toxicity filtering, sensitive content escalation |

---

## Architecture

```
Agent Request → FastAPI → GovernanceRuntime → PolicyEvaluator
                                                 ↓
User Dashboard ← API ← ReceiptChainManager ← ReceiptEngine
                    ← ReplayEngine ← EnforcementEngine
```

All routes share the same in-memory runtime instance — decisions made via the API appear instantly in the dashboard.

---

## Dashboard (Live Demo)

**URL:** https://mcvpwn75gxeju.kimi.page

The deployed dashboard runs in demo mode (simulated data). To see live data:
1. Start the API locally: `python api/main.py`
2. Open the dashboard → Self-Host tab
3. Enter `http://localhost:8000/api/v1` and click Connect
