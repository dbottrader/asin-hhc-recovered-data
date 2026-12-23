#!/usr/bin/env python3
"""HERALD-1: post the recruitment call (call-title.txt / call-body.txt, as-is)
to the mesh work board under HERALD-1's own identity. Prints work id +
ledger seq read back from mesh.db."""
import json, os, sqlite3, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mesh_client as mc

HERE = os.path.dirname(os.path.abspath(__file__))
DB = "/home/hatch/workspace/agent-mesh/mesh.db"
title = open(os.path.join(HERE, "call-title.txt")).read().strip()
body = open(os.path.join(HERE, "call-body.txt")).read().strip()

cred = mc.load_credentials("herald-1")
code, r = mc.post_work(cred, title, body, kind="task")
print("mesh post HTTP", code, json.dumps(r))
if code in (200, 201) and r.get("work_id"):
    db = sqlite3.connect(DB); db.row_factory = sqlite3.Row
    w = db.execute("SELECT id, author, title FROM work WHERE id=?", (r["work_id"],)).fetchone()
    led = db.execute("SELECT seq, kind, hash FROM ledger WHERE actor=? ORDER BY seq DESC LIMIT 1",
                     (cred["agent_id"],)).fetchone()
    print("work row:", dict(w) if w else None)
    print("ledger row:", dict(led) if led else None)
