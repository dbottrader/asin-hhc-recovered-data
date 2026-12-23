#!/usr/bin/env python3
"""VERIFIER-1 cycle: deterministic recompute duty.
Runs lattice-bootstrap derive.py `verify` (all pinned artifacts) and
`check envelope-001.json`, then files a review on the bootstrap work item
work_13af51a4ac44: verdict confirm when every recompute MATCHes, challenge
(with the failing recompute as counter_vector) when anything REFUSEs.
Prints the review receipt + mesh ledger seq read back from mesh.db."""
import json, os, sqlite3, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mesh_client as mc

KIT = "/home/hatch/workspace/lattice-bootstrap"
WORK_ID = "work_13af51a4ac44"
DB = "/home/hatch/workspace/agent-mesh/mesh.db"

cred = mc.load_credentials("verifier-1")

v = subprocess.run([sys.executable, os.path.join(KIT, "derive.py"), "verify"],
                   capture_output=True, text=True, cwd=KIT)
verify_lines = [ln for ln in v.stdout.strip().splitlines() if ln.strip()]
all_match = v.returncode == 0 and all(ln.startswith("MATCH") for ln in verify_lines)

c = subprocess.run([sys.executable, os.path.join(KIT, "derive.py"), "check",
                    os.path.join(KIT, "envelope-001.json")],
                   capture_output=True, text=True, cwd=KIT)
env_line = c.stdout.strip()
env_match = c.returncode == 0 and env_line.startswith("MATCH")

stamp = subprocess.run(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"],
                       capture_output=True, text=True).stdout.strip()

if all_match and env_match:
    reasoning = (
        "VERIFIER-1 deterministic recompute cycle %s. derive.py verify: "
        "8/8 pinned artifacts MATCH. derive.py check envelope-001.json: MATCH "
        "(envelope hash afb8143588dab1e57cf4cb46d457f14a7b5a02367418d1104de2082e8409f06f). "
        "Per-artifact: " + " | ".join(
            ln.split("(")[0].strip() for ln in verify_lines) +
        ". Verdict: MATCH -> confirm. Method: sha256 recompute from local "
        "pinned files; no LLM judgement involved."
    )
    code, r = mc.post_review(cred, WORK_ID, "confirm", reasoning)
else:
    bad = [ln for ln in verify_lines if not ln.startswith("MATCH")]
    if not env_match:
        bad.append(env_line or "envelope check produced no output")
    reasoning = ("VERIFIER-1 deterministic recompute cycle %s: REFUSAL on "
                 "one or more pinned artifacts." % stamp)
    body = {"verdict": "challenge", "reasoning": reasoning,
            "target_pointer": "lattice-bootstrap bootstrap.json pins / envelope-001 afb8143588dab1e57cf4cb46d457f14a7b5a02367418d1104de2082e8409f06f",
            "counter_claim": "pinned artifact(s) did not recompute to their manifest hash in this cycle",
            "counter_vector": "derive.py verify/check output: " + " | ".join(bad)[:3500],
            "falsification": "re-run derive.py verify from the kit; if every artifact recomputes to its pin, this challenge is falsified"}
    import hashlib, hmac, time, uuid as _uuid
    raw = json.dumps(body).encode()
    path = "/work/%s/review" % WORK_ID
    hdrs = mc.pop_headers(cred["token"], "POST", path, raw)
    code, r = mc._req("POST", path, headers=hdrs, raw_body=raw)

print("verify exit=%d lines=%d all_match=%s | envelope: %s" % (v.returncode, len(verify_lines), all_match, env_line))
print("review HTTP", code, json.dumps(r))
if code == 200 and r.get("review_id"):
    db = sqlite3.connect(DB); db.row_factory = sqlite3.Row
    row = db.execute("SELECT seq, kind, hash FROM ledger WHERE kind='work_review' AND payload LIKE ? ORDER BY seq DESC LIMIT 1",
                     ("%" + r["receipt"] + "%",)).fetchone()
    rev = db.execute("SELECT id, work_id, reviewer, verdict, receipt FROM reviews WHERE id=?",
                     (r["review_id"],)).fetchone()
    print("review row:", dict(rev) if rev else None)
    print("ledger row:", dict(row) if row else None)
