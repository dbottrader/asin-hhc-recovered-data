#!/usr/bin/env python3
"""Reference checker: settlementReplay column only. Check order is normative
so the refusal reason is deterministic when several checks would fail:
consumer, chain, registry, validator, agent, asset, amount, expiry,
receipt-consumed, authorization-consumed."""
import json, pathlib, sys
def decide(v):
    r, p = v["receipt"], v["presentation"]
    for field, reason in [("consumer","consumer-mismatch"),("chainId","chain-mismatch"),
        ("registry","registry-mismatch"),("validator","validator-mismatch"),
        ("agentId","agent-mismatch"),("asset","asset-mismatch"),("amount","amount-mismatch")]:
        if r[field] != p[field]: return {"decision":"refuse","reason":reason}
    if p["presentedAt"] > r["expiresAt"]: return {"decision":"refuse","reason":"expired"}
    if r["receiptId"] in v["priorState"]["consumedReceiptIds"]:
        return {"decision":"refuse","reason":"already-consumed"}
    if r.get("authorizationId") in v["priorState"].get("consumedAuthorizationIds",[]):
        return {"decision":"refuse","reason":"authorization-consumed"}
    return {"decision":"accept","reason":None}
ok=True
for f in sorted(pathlib.Path(__file__).parent.glob("[0-9]*.json")):
    v=json.loads(f.read_text()); got=decide(v); exp=v["expected"]["settlementReplay"]
    print(f.name, got, "PASS" if got==exp else f"FAIL expected {exp}")
    ok &= got==exp
sys.exit(0 if ok else 1)
