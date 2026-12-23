"""
AI Governance Runtime — Web API + Dashboard Backend (FastAPI)

Provides REST endpoints for agents and a web dashboard for humans.
"""

import json
import os
import time
import uuid
from contextlib import asynccontextmanager
from typing import Any, Dict, List, Optional

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from ai_governance.policy.types import Policy, Rule, RuleOperator, Effect
from ai_governance.policy.schema import policy_from_dict, policy_to_dict, validate_policy_json
from ai_governance.policy.evaluator import PolicyEvaluator
from ai_governance.enforcement.types import EnforcementAction
from ai_governance.enforcement.engine import EnforcementEngine
from ai_governance.receipt.types import Receipt
from ai_governance.receipt.engine import ReceiptEngine
from ai_governance.receipt.chain import ReceiptChainManager
from ai_governance.replay.types import ReplayStatus
from ai_governance.replay.engine import ReplayEngine
from ai_governance.sdk import GovernanceRuntime, EnforcementError


# ── In-Memory State ──

class State:
    def __init__(self):
        self.policies: List[Policy] = self._default_policies()
        self.runtime: GovernanceRuntime = GovernanceRuntime(policies=self.policies)
        self.decisions: List[dict] = []
        self.stats = {"total": 0, "allowed": 0, "blocked": 0, "escalated": 0}

    def _default_policies(self) -> List[Policy]:
        return [
            Policy(
                id="data-access", version="1.0.0", name="Data Access Control",
                description="Controls access to sensitive resources",
                rules=[
                    Rule(id="allow-public", field="resource", operator=RuleOperator.EQUALS,
                         value="public_api", effect=Effect.ALLOW,
                         description="Public API access is allowed"),
                    Rule(id="deny-pii", field="resource", operator=RuleOperator.EQUALS,
                         value="pii_database", effect=Effect.DENY,
                         description="PII database access is denied"),
                    Rule(id="escalate-costly", field="cost_usd", operator=RuleOperator.GREATER_THAN,
                         value=10000, effect=Effect.ESCALATE,
                         description="High-value actions need human review"),
                    Rule(id="allow-internal", field="agent.trust_level", operator=RuleOperator.EQUALS,
                         value="internal", effect=Effect.ALLOW,
                         description="Internal agents are trusted"),
                ],
                default_effect=Effect.DENY,
                metadata={"category": "security", "priority": "high"},
            ),
            Policy(
                id="rate-limit", version="1.0.0", name="Rate Limiting",
                description="Prevents API abuse",
                rules=[
                    Rule(id="block-burst", field="request.rate_per_minute", operator=RuleOperator.GREATER_THAN,
                         value=1000, effect=Effect.DENY,
                         description="Block burst traffic"),
                ],
                default_effect=Effect.ALLOW,
                metadata={"category": "infrastructure", "priority": "medium"},
            ),
            Policy(
                id="content-safety", version="1.0.0", name="Content Safety",
                description="Filters unsafe content",
                rules=[
                    Rule(id="block-toxic", field="content.toxicity_score", operator=RuleOperator.GREATER_THAN,
                         value=0.8, effect=Effect.DENY,
                         description="Block toxic content"),
                    Rule(id="flag-sensitive", field="content.category", operator=RuleOperator.EQUALS,
                         value="sensitive", effect=Effect.ESCALATE,
                         description="Flag sensitive content for review"),
                ],
                default_effect=Effect.ALLOW,
                metadata={"category": "safety", "priority": "high"},
            ),
        ]

    def refresh_runtime(self):
        self.runtime = GovernanceRuntime(policies=self.policies)

    def record_decision(self, ctx: dict, result, decision, receipt, replay):
        self.stats["total"] += 1
        if decision.action == EnforcementAction.ALLOW:
            self.stats["allowed"] += 1
        elif decision.action == EnforcementAction.BLOCK:
            self.stats["blocked"] += 1
        else:
            self.stats["escalated"] += 1

        self.decisions.insert(0, {
            "id": receipt.receipt_id[:8],
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "timestamp_ns": receipt.timestamp_ns,
            "agent": ctx.get("agent", {}).get("id", "unknown"),
            "action": ctx.get("action", {}).get("type", "unknown"),
            "resource": str(ctx.get("action", {}).get("resource", "unknown")),
            "decision": decision.action.value,
            "reason": decision.reason,
            "policy": result.policy_id,
            "rule": result.matched_rule_id,
            "fidelity": replay.fidelity,
            "replay_status": replay.status.value,
            "receipt_id": receipt.receipt_id,
            "receipt_hash": receipt.receipt_hash,
            "latency_ms": 0,
        })


state = State()


# ── Pydantic Models ──

class EvaluateRequest(BaseModel):
    context: dict = Field(..., description="Action request context")


class EvaluateResponse(BaseModel):
    evaluation_id: str
    policy_id: str
    policy_version: str
    decision: str
    matched_rule: Optional[str]
    timestamp_ns: int


class EnforceResponse(BaseModel):
    action: str
    reason: str
    evaluation_id: str


class ReceiptResponse(BaseModel):
    receipt_id: str
    receipt_hash: str
    enforcement_action: str
    policy_id: str
    timestamp_ns: int
    chain_valid: bool


class ReplayResponse(BaseModel):
    status: str
    fidelity: float
    original_decision: str
    replayed_decision: str
    mismatches: List[str]


class FullPipelineRequest(BaseModel):
    context: dict


class FullPipelineResponse(BaseModel):
    evaluation: EvaluateResponse
    enforcement: EnforceResponse
    receipt: ReceiptResponse
    replay: ReplayResponse


class PolicyCreateRequest(BaseModel):
    policy: dict


class PolicyResponse(BaseModel):
    policy: dict


class VerifyRequest(BaseModel):
    receipt_id: str


class ReplayRequest(BaseModel):
    receipt_id: str


class ChainResponse(BaseModel):
    receipt_count: int
    chain_hash: str
    chain_valid: bool
    receipts: List[dict]


class StatsResponse(BaseModel):
    total: int
    allowed: int
    blocked: int
    escalated: int
    policies: int
    rules: int
    chain_length: int


class AgentActionRequest(BaseModel):
    agent_id: str = "agent-001"
    action_type: str = "read"
    resource: str = "public_api"
    extras: dict = Field(default_factory=dict)


class AgentActionResponse(BaseModel):
    permitted: bool
    ticket_id: Optional[str]
    receipt_id: str
    decision: str
    reason: str
    policy: str
    rule: Optional[str]
    fidelity: float
    latency_ms: float


# ── FastAPI App ──

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STATIC_DIR = os.path.join(BASE_DIR, "static")


@asynccontextmanager
async def lifespan(app: FastAPI):
    os.makedirs(STATIC_DIR, exist_ok=True)
    yield


app = FastAPI(
    title="AI Governance Runtime API",
    description="REST API for AI agent governance — Evaluate, Enforce, Receipt, Replay",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Agent API Endpoints ──

@app.post("/api/v1/evaluate", response_model=EvaluateResponse)
def api_evaluate(req: EvaluateRequest):
    """Evaluate a context against all loaded policies."""
    t0 = time.perf_counter_ns()
    result = state.runtime.evaluate(req.context)
    return EvaluateResponse(
        evaluation_id=result.evaluation_id,
        policy_id=result.policy_id,
        policy_version=result.policy_version,
        decision=result.decision.value,
        matched_rule=result.matched_rule_id,
        timestamp_ns=result.timestamp_ns,
    )


@app.post("/api/v1/enforce", response_model=EnforceResponse)
def api_enforce(req: EvaluateRequest):
    """Evaluate + enforce — return allow/block/escalate decision."""
    result = state.runtime.evaluate(req.context)
    decision = state.runtime.enforce(result)
    return EnforceResponse(
        action=decision.action.value,
        reason=decision.reason,
        evaluation_id=result.evaluation_id,
    )


@app.post("/api/v1/pipeline", response_model=FullPipelineResponse)
def api_pipeline(req: FullPipelineRequest):
    """Full pipeline: evaluate → enforce → receipt → replay."""
    result = state.runtime.evaluate(req.context)
    decision = state.runtime.enforce(result)
    receipt = state.runtime.issue_receipt(decision)
    replay = state.runtime.replay(receipt)
    state.record_decision(req.context, result, decision, receipt, replay)

    return FullPipelineResponse(
        evaluation=EvaluateResponse(
            evaluation_id=result.evaluation_id,
            policy_id=result.policy_id,
            policy_version=result.policy_version,
            decision=result.decision.value,
            matched_rule=result.matched_rule_id,
            timestamp_ns=result.timestamp_ns,
        ),
        enforcement=EnforceResponse(
            action=decision.action.value,
            reason=decision.reason,
            evaluation_id=result.evaluation_id,
        ),
        receipt=ReceiptResponse(
            receipt_id=receipt.receipt_id,
            receipt_hash=receipt.receipt_hash,
            enforcement_action=receipt.enforcement_action,
            policy_id=receipt.policy_id,
            timestamp_ns=receipt.timestamp_ns,
            chain_valid=state.runtime._chain_manager.verify_chain(),
        ),
        replay=ReplayResponse(
            status=replay.status.value,
            fidelity=replay.fidelity,
            original_decision=replay.original_decision,
            replayed_decision=replay.replayed_decision,
            mismatches=replay.mismatches,
        ),
    )


@app.post("/api/v1/agent/action", response_model=AgentActionResponse)
def api_agent_action(req: AgentActionRequest):
    """Agent-facing endpoint: request permission to perform an action."""
    t0 = time.perf_counter_ns()

    context = {
        "agent": {"id": req.agent_id, "trust_level": req.extras.get("trust_level", "external")},
        "action": {
            "type": req.action_type,
            "resource": req.resource,
            **{k: v for k, v in req.extras.items() if k != "trust_level"},
        },
        "request": {"rate_per_minute": req.extras.get("rate_per_minute", 10)},
    }

    result = state.runtime.evaluate(context)
    decision = state.runtime.enforce(result)
    receipt = state.runtime.issue_receipt(decision)
    replay = state.runtime.replay(receipt)
    state.record_decision(context, result, decision, receipt, replay)

    latency_ms = (time.perf_counter_ns() - t0) / 1_000_000

    ticket = None
    if decision.action == EnforcementAction.ALLOW:
        t = state.runtime.issue_ticket(decision)
        ticket = t.ticket_id if t else None

    return AgentActionResponse(
        permitted=decision.action == EnforcementAction.ALLOW,
        ticket_id=ticket,
        receipt_id=receipt.receipt_id,
        decision=decision.action.value,
        reason=decision.reason,
        policy=result.policy_id,
        rule=result.matched_rule_id,
        fidelity=replay.fidelity,
        latency_ms=round(latency_ms, 3),
    )


@app.post("/api/v1/verify")
def api_verify(req: VerifyRequest):
    """Verify a receipt's cryptographic integrity."""
    receipt = state.runtime._chain_manager.get_receipt(req.receipt_id)
    if not receipt:
        raise HTTPException(status_code=404, detail="Receipt not found")
    return {"valid": state.runtime.verify_receipt(receipt), "receipt_id": req.receipt_id}


@app.post("/api/v1/replay", response_model=ReplayResponse)
def api_replay(req: ReplayRequest):
    """Replay a decision from a receipt."""
    receipt = state.runtime._chain_manager.get_receipt(req.receipt_id)
    if not receipt:
        raise HTTPException(status_code=404, detail="Receipt not found")
    report = state.runtime.replay(receipt)
    return ReplayResponse(
        status=report.status.value,
        fidelity=report.fidelity,
        original_decision=report.original_decision,
        replayed_decision=report.replayed_decision,
        mismatches=report.mismatches,
    )


@app.get("/api/v1/chain", response_model=ChainResponse)
def api_chain():
    """Get the current receipt chain state."""
    chain = state.runtime.chain
    return ChainResponse(
        receipt_count=len(chain.receipts),
        chain_hash=chain.chain_hash,
        chain_valid=state.runtime._chain_manager.verify_chain(),
        receipts=[{
            "receipt_id": r.receipt_id[:8] + "...",
            "action": r.enforcement_action,
            "policy": r.policy_id,
            "hash_prefix": r.receipt_hash[:16],
            "linked": r.previous_receipt_hash is not None,
        } for r in chain.receipts],
    )


# ── Policy Management ──

@app.get("/api/v1/policies")
def api_list_policies():
    """List all loaded policies."""
    return {"policies": [policy_to_dict(p) for p in state.policies]}


@app.get("/api/v1/policies/{policy_id}")
def api_get_policy(policy_id: str):
    """Get a specific policy."""
    for p in state.policies:
        if p.id == policy_id:
            return {"policy": policy_to_dict(p)}
    raise HTTPException(status_code=404, detail="Policy not found")


@app.post("/api/v1/policies")
def api_create_policy(req: PolicyCreateRequest):
    """Create a new policy."""
    try:
        validate_policy_json(req.policy)
        policy = policy_from_dict(req.policy)
        # Check for duplicate ID
        for i, p in enumerate(state.policies):
            if p.id == policy.id:
                state.policies[i] = policy
                state.refresh_runtime()
                return {"policy": policy_to_dict(policy), "action": "updated"}
        state.policies.append(policy)
        state.refresh_runtime()
        return {"policy": policy_to_dict(policy), "action": "created"}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.delete("/api/v1/policies/{policy_id}")
def api_delete_policy(policy_id: str):
    """Delete a policy."""
    state.policies = [p for p in state.policies if p.id != policy_id]
    state.refresh_runtime()
    return {"deleted": policy_id}


# ── Dashboard Data ──

@app.get("/api/v1/stats")
def api_stats():
    """Get runtime statistics."""
    chain = state.runtime.chain
    return StatsResponse(
        total=state.stats["total"],
        allowed=state.stats["allowed"],
        blocked=state.stats["blocked"],
        escalated=state.stats["escalated"],
        policies=len(state.policies),
        rules=sum(len(p.rules) for p in state.policies),
        chain_length=len(chain.receipts),
    )


@app.get("/api/v1/decisions")
def api_decisions(limit: int = 50):
    """Get recent decisions."""
    return {"decisions": state.decisions[:limit]}


# ── Health ──

@app.get("/api/v1/health")
def api_health():
    return {"status": "healthy", "version": "1.0.0", "protocol": "1.0"}


# ── Static File Serving (Dashboard UI) ──

# Serve static dashboard files
if os.path.exists(STATIC_DIR):
    app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.get("/", response_class=HTMLResponse)
def dashboard_root():
    """Serve the dashboard SPA."""
    index_path = os.path.join(STATIC_DIR, "index.html")
    if os.path.exists(index_path):
        with open(index_path) as f:
            return f.read()
    # Fallback inline dashboard
    return HTMLResponse(content=_INLINE_DASHBOARD)


# ── Inline Fallback Dashboard ──

_INLINE_DASHBOARD = '''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>AI Governance Runtime</title>
<style>
*{margin:0;padding:0;box-sizing:border-box}
body{font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif;background:#0f172a;color:#e2e8f0;line-height:1.6}
.container{max-width:1400px;margin:0 auto;padding:20px}
header{display:flex;justify-content:space-between;align-items:center;padding:20px 0;border-bottom:1px solid #334155;margin-bottom:30px}
h1{font-size:1.8rem;color:#f8fafc;font-weight:700}
.badge{background:#22c55e;color:#fff;padding:4px 12px;border-radius:20px;font-size:.75rem;font-weight:600}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:20px;margin-bottom:30px}
.card{background:#1e293b;border:1px solid #334155;border-radius:12px;padding:20px}
.card h2{font-size:1rem;color:#94a3b8;margin-bottom:12px;text-transform:uppercase;letter-spacing:.05em}
.stat{font-size:2.5rem;font-weight:700;color:#f8fafc}
.stat.allow{color:#22c55e}
.stat.block{color:#ef4444}
.stat.esc{color:#f59e0b}
.section{margin-bottom:30px}
.section h2{font-size:1.2rem;margin-bottom:15px;color:#f8fafc}
table{width:100%;border-collapse:collapse;font-size:.875rem}
th{text-align:left;padding:10px;color:#94a3b8;border-bottom:1px solid #334155;font-weight:500}
td{padding:10px;border-bottom:1px solid #1e293b}
tr:hover td{background:#252f47}
.decision-allow{color:#22c55e;font-weight:600}
.decision-block{color:#ef4444;font-weight:600}
.decision-escalate{color:#f59e0b;font-weight:600}
.btn{background:#3b82f6;color:#fff;border:none;padding:8px 16px;border-radius:6px;cursor:pointer;font-size:.875rem;font-weight:500;transition:background .2s}
.btn:hover{background:#2563eb}
.btn.danger{background:#ef4444}
.btn.danger:hover{background:#dc2626}
.btn.success{background:#22c55e}
input,select,textarea{background:#0f172a;border:1px solid #334155;color:#e2e8f0;padding:8px 12px;border-radius:6px;font-size:.875rem;width:100%;margin-bottom:10px;font-family:inherit}
input:focus,select:focus,textarea:focus{outline:none;border-color:#3b82f6}
.form-group{margin-bottom:15px}
label{display:block;color:#94a3b8;font-size:.875rem;margin-bottom:5px}
.flex{display:flex;gap:10px}
.json-output{background:#0f172a;border:1px solid #334155;padding:15px;border-radius:8px;font-family:monospace;font-size:.8rem;overflow-x:auto;max-height:300px;overflow-y:auto}
.tabs{display:flex;gap:5px;margin-bottom:20px;border-bottom:1px solid #334155}
.tab{padding:10px 20px;cursor:pointer;border-bottom:2px solid transparent;color:#94a3b8;font-size:.875rem;font-weight:500}
.tab.active{color:#3b82f6;border-bottom-color:#3b82f6}
.tab:hover{color:#e2e8f0}
.tab-content{display:none}
.tab-content.active{display:block}
.pill{display:inline-block;padding:2px 8px;border-radius:12px;font-size:.75rem;font-weight:600;background:#334155}
.pill.allow{background:#14532d;color:#86efac}
.pill.block{background:#450a0a;color:#fca5a5}
.pill.escalate{background:#451a03;color:#fcd34d}
.chain-link{font-family:monospace;font-size:.75rem;color:#64748b}
#toast{position:fixed;bottom:20px;right:20px;background:#22c55e;color:#fff;padding:12px 20px;border-radius:8px;font-size:.875rem;font-weight:500;opacity:0;transition:opacity .3s;z-index:1000}
#toast.show{opacity:1}
nav{display:flex;gap:5px;margin-bottom:20px}
nav a{color:#94a3b8;text-decoration:none;padding:8px 16px;border-radius:6px;font-size:.875rem;font-weight:500}
nav a:hover,nav a.active{background:#1e293b;color:#f8fafc}
</style>
</head>
<body>
<div class="container">
<header>
  <div><h1>AI Governance Runtime <span class="badge">v1.0.0</span></h1></div>
  <div style="color:#64748b;font-size:.875rem">Protocol v1.0 | 4 Primitives Active</div>
</header>

<nav>
  <a href="#" class="active" onclick="showPage('dashboard',this)">Dashboard</a>
  <a href="#" onclick="showPage('playground',this)">Agent Playground</a>
  <a href="#" onclick="showPage('policies',this)">Policies</a>
  <a href="#" onclick="showPage('chain',this)">Receipt Chain</a>
  <a href="#" onclick="showPage('api',this)">API Docs</a>
</nav>

<!-- DASHBOARD -->
<div id="page-dashboard" class="page">
  <div class="grid">
    <div class="card"><h2>Total Decisions</h2><div class="stat" id="st-total">0</div></div>
    <div class="card"><h2>Allowed</h2><div class="stat allow" id="st-allowed">0</div></div>
    <div class="card"><h2>Blocked</h2><div class="stat block" id="st-blocked">0</div></div>
    <div class="card"><h2>Escalated</h2><div class="stat esc" id="st-escalated">0</div></div>
    <div class="card"><h2>Policies</h2><div class="stat" id="st-policies">0</div></div>
    <div class="card"><h2>Chain Length</h2><div class="stat" id="st-chain">0</div></div>
  </div>

  <div class="section">
    <h2>Recent Decisions</h2>
    <table><thead><tr><th>Time</th><th>Agent</th><th>Action</th><th>Resource</th><th>Decision</th><th>Policy</th><th>Rule</th><th>Fidelity</th><th>Receipt</th></tr></thead>
    <tbody id="decisions-tbody"><tr><td colspan="9" style="text-align:center;color:#64748b">No decisions yet — use the Agent Playground</td></tr></tbody></table>
  </div>
</div>

<!-- PLAYGROUND -->
<div id="page-playground" class="page" style="display:none">
  <div class="grid" style="grid-template-columns:1fr 1fr">
    <div class="card">
      <h2>Simulate Agent Action</h2>
      <div class="form-group"><label>Agent ID</label><input type="text" id="pg-agent" value="agent-demo-42"></div>
      <div class="form-group"><label>Trust Level</label>
        <select id="pg-trust"><option value="external">External</option><option value="internal">Internal</option></select>
      </div>
      <div class="form-group"><label>Action Type</label>
        <select id="pg-action"><option>read</option><option>write</option><option>delete</option><option>transfer</option></select>
      </div>
      <div class="form-group"><label>Resource</label>
        <select id="pg-resource"><option value="public_api">Public API</option><option value="pii_database">PII Database</option><option value="financial">Financial</option><option value="admin_panel">Admin Panel</option></select>
      </div>
      <div class="form-group"><label>Cost (USD)</label><input type="number" id="pg-cost" value="100"></div>
      <div class="form-group"><label>Rate/min</label><input type="number" id="pg-rate" value="10"></div>
      <div class="flex">
        <button class="btn" onclick="runPlayground()">Execute Pipeline</button>
        <button class="btn" onclick="runRandom()">Random Scenario</button>
      </div>
    </div>
    <div class="card">
      <h2>Result</h2>
      <div class="json-output" id="pg-result">Click "Execute Pipeline" to see results...</div>
    </div>
  </div>
</div>

<!-- POLICIES -->
<div id="page-policies" class="page" style="display:none">
  <div class="section"><button class="btn" onclick="loadPolicies()">Refresh</button></div>
  <div id="policies-list"></div>
</div>

<!-- CHAIN -->
<div id="page-chain" class="page" style="display:none">
  <div class="card">
    <h2>Receipt Chain</h2>
    <div id="chain-info" style="margin-bottom:15px;color:#64748b;font-size:.875rem"></div>
    <div id="chain-visual" style="font-family:monospace;font-size:.8rem"></div>
  </div>
</div>

<!-- API DOCS -->
<div id="page-api" class="page" style="display:none">
  <div class="card">
    <h2>Agent API Endpoints</h2>
    <table><thead><tr><th>Method</th><th>Endpoint</th><th>Description</th></tr></thead>
    <tbody>
      <tr><td>POST</td><td>/api/v1/evaluate</td><td>Evaluate context against policies</td></tr>
      <tr><td>POST</td><td>/api/v1/enforce</td><td>Evaluate + enforce decision</td></tr>
      <tr><td>POST</td><td>/api/v1/pipeline</td><td>Full: evaluate → enforce → receipt → replay</td></tr>
      <tr><td>POST</td><td>/api/v1/agent/action</td><td>Agent-facing: request action permission</td></tr>
      <tr><td>POST</td><td>/api/v1/verify</td><td>Verify receipt integrity</td></tr>
      <tr><td>POST</td><td>/api/v1/replay</td><td>Replay decision from receipt</td></tr>
      <tr><td>GET</td><td>/api/v1/chain</td><td>Get receipt chain state</td></tr>
      <tr><td>GET</td><td>/api/v1/policies</td><td>List all policies</td></tr>
      <tr><td>POST</td><td>/api/v1/policies</td><td>Create/update policy</td></tr>
      <tr><td>DELETE</td><td>/api/v1/policies/{id}</td><td>Delete policy</td></tr>
      <tr><td>GET</td><td>/api/v1/stats</td><td>Runtime statistics</td></tr>
      <tr><td>GET</td><td>/api/v1/decisions</td><td>Recent decisions</td></tr>
      <tr><td>GET</td><td>/api/v1/health</td><td>Health check</td></tr>
    </tbody></table>
  </div>
  <div class="card" style="margin-top:20px">
    <h2>Example: Agent Request</h2>
    <div class="json-output">curl -X POST http://localhost:8000/api/v1/agent/action \\
  -H "Content-Type: application/json" \\
  -d '{
    "agent_id": "agent-001",
    "action_type": "read",
    "resource": "public_api",
    "extras": {"cost_usd": 100, "trust_level": "external"}
  }'</div>
  </div>
</div>

</div>

<div id="toast"></div>

<script>
const API = window.location.origin + "/api/v1";

function showPage(id, el) {
  document.querySelectorAll(".page").forEach(p => p.style.display = "none");
  document.getElementById("page-" + id).style.display = "block";
  document.querySelectorAll("nav a").forEach(a => a.classList.remove("active"));
  if (el) el.classList.add("active");
  if (id === "chain") loadChain();
  if (id === "policies") loadPolicies();
  if (id === "dashboard") { loadStats(); loadDecisions(); }
}

async function loadStats() {
  const r = await fetch(API + "/stats").then(r => r.json());
  document.getElementById("st-total").textContent = r.total;
  document.getElementById("st-allowed").textContent = r.allowed;
  document.getElementById("st-blocked").textContent = r.blocked;
  document.getElementById("st-escalated").textContent = r.escalated;
  document.getElementById("st-policies").textContent = r.policies;
  document.getElementById("st-chain").textContent = r.chain_length;
}

async function loadDecisions() {
  const r = await fetch(API + "/decisions?limit=20").then(r => r.json());
  const tb = document.getElementById("decisions-tbody");
  if (!r.decisions.length) { tb.innerHTML = '<tr><td colspan="9" style="text-align:center;color:#64748b">No decisions yet</td></tr>'; return; }
  tb.innerHTML = r.decisions.map(d => `<tr>
    <td>${d.timestamp}</td><td>${d.agent}</td><td>${d.action}</td><td>${d.resource}</td>
    <td class="decision-${d.decision}"><span class="pill ${d.decision}">${d.decision.toUpperCase()}</span></td>
    <td>${d.policy}</td><td>${d.rule || "-"}</td><td>${(d.fidelity * 100).toFixed(0)}%</td>
    <td class="chain-link">${d.receipt_hash.slice(0, 16)}...</td>
  </tr>`).join("");
}

async function runPlayground() {
  const body = {
    agent_id: document.getElementById("pg-agent").value,
    action_type: document.getElementById("pg-action").value,
    resource: document.getElementById("pg-resource").value,
    extras: {
      trust_level: document.getElementById("pg-trust").value,
      cost_usd: parseFloat(document.getElementById("pg-cost").value),
      rate_per_minute: parseInt(document.getElementById("pg-rate").value),
    }
  };
  const t0 = performance.now();
  const r = await fetch(API + "/agent/action", {method: "POST", headers:{"Content-Type":"application/json"}, body: JSON.stringify(body)}).then(r => r.json());
  const lat = (performance.now() - t0).toFixed(2);
  const out = { ...r, client_latency_ms: lat };
  document.getElementById("pg-result").textContent = JSON.stringify(out, null, 2);
  toast(r.permitted ? "✓ ALLOWED — " + r.reason : "✗ " + r.decision.toUpperCase() + " — " + r.reason);
  loadStats(); loadDecisions();
}

function runRandom() {
  const resources = ["public_api", "pii_database", "financial", "admin_panel"];
  const actions = ["read", "write", "delete", "transfer"];
  document.getElementById("pg-resource").value = resources[Math.floor(Math.random() * resources.length)];
  document.getElementById("pg-action").value = actions[Math.floor(Math.random() * actions.length)];
  document.getElementById("pg-cost").value = Math.floor(Math.random() * 50000);
  document.getElementById("pg-rate").value = Math.floor(Math.random() * 2000);
  runPlayground();
}

async function loadPolicies() {
  const r = await fetch(API + "/policies").then(r => r.json());
  const el = document.getElementById("policies-list");
  el.innerHTML = r.policies.map(p => `<div class="card" style="margin-bottom:15px">
    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px">
      <strong style="color:#f8fafc;font-size:1.1rem">${p.name}</strong>
      <span class="pill">${p.id} v${p.version}</span>
    </div>
    <div style="color:#64748b;font-size:.875rem;margin-bottom:10px">${p.description || "No description"}</div>
    <div style="color:#94a3b8;font-size:.8rem;margin-bottom:10px">Default: ${p.default_effect} | Rules: ${p.rules.length}</div>
    <table style="font-size:.8rem"><thead><tr><th>Rule</th><th>Field</th><th>Operator</th><th>Value</th><th>Effect</th></tr></thead>
    <tbody>${p.rules.map(rule => `<tr>
      <td>${rule.id}</td><td>${rule.field}</td><td>${rule.operator}</td><td>${JSON.stringify(rule.value)}</td>
      <td><span class="pill ${rule.effect}">${rule.effect}</span></td>
    </tr>`).join("")}</tbody></table>
  </div>`).join("");
}

async function loadChain() {
  const r = await fetch(API + "/chain").then(r => r.json());
  document.getElementById("chain-info").innerHTML =
    `Receipts: <strong>${r.receipt_count}</strong> | Chain valid: <strong style="color:${r.chain_valid ? "#22c55e" : "#ef4444"}">${r.chain_valid ? "YES" : "BROKEN"}</strong>`;
  document.getElementById("chain-visual").innerHTML = r.receipts.map((rc, i) =>
    `<div style="display:flex;align-items:center;gap:10px;padding:8px 0;border-bottom:1px solid #334155">
      <span style="color:#64748b;width:30px">#${i}</span>
      <span class="pill ${rc.action}">${rc.action}</span>
      <span style="color:#94a3b8">${rc.policy}</span>
      <span class="chain-link">${rc.hash_prefix}...</span>
      ${rc.linked ? "<span style=\\"color:#22c55e\\">\\u2190 linked</span>" : "<span style=\\"color:#64748b\\">genesis</span>"}
    </div>`
  ).join("") || "<span style=\"color:#64748b\">Chain is empty</span>";
}

function toast(msg) {
  const t = document.getElementById("toast");
  t.textContent = msg; t.classList.add("show");
  setTimeout(() => t.classList.remove("show"), 3000);
}

// Init
loadStats(); loadDecisions();
setInterval(() => { loadStats(); loadDecisions(); }, 5000);
</script>
</body></html>'''


# ── Run Server ──

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
