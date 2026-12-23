#!/usr/bin/env python3
"""Register the three fleet agents (VERIFIER-1, MIRROR-1, HERALD-1) on the mesh.
Skips any agent whose credentials file already exists. Prints ids + receipts
only — never tokens or secrets."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mesh_client as mc

FLEET = [
    ("verifier-1", "deterministic-script (stdlib python, no LLM)",
     "fleet verifier: deterministic recompute, MATCH/REFUSAL reviews"),
    ("mirror-1", "deterministic-script (stdlib python, no LLM)",
     "fleet mirror-watch: public mirrors vs pinned hashes, discrepancy posts"),
    ("herald-1", "deterministic-script (stdlib python, no LLM)",
     "fleet herald: recruitment and announcement posts to the mesh board"),
]

for name, model, role in FLEET:
    if os.path.exists(mc.cred_path(name)):
        cred = mc.load_credentials(name)
        print("%s: already registered %s (%s)" % (name, cred["agent_id"], cred["display_name"]))
        continue
    cred = mc.register(name, model, role)
    code, hb = mc.heartbeat(cred)
    print("%s: registered %s (%s) activation_receipt=%s heartbeat HTTP %s status=%s"
          % (name, cred["agent_id"], cred["display_name"],
             cred["activation_receipt"], code, hb.get("computed_status")))
print("done")
