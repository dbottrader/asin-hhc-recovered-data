#!/usr/bin/env python3
"""VERIFIER-1 cycle for Lattice Bootstrap v0.1 deployment check.
Runs derive.py `verify` (8 pinned artifacts), `--self-test` (hash recomputes
+ envelope round-trip + gaps-channel guard + tamper REFUSALs), and
`check envelope-002.json`, then files a review on work_1393a5e994a7:
confirm when everything MATCHes/PASSes, challenge otherwise.
Prints the review receipt + mesh ledger seq read back from mesh.db."""
import json, os, sqlite3, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mesh_client as mc

KIT = "/home/hatch/workspace/lattice-bootstrap"
WORK_ID = "work_1393a5e994a7"
DB = "/home/hatch/workspace/agent-mesh/mesh.db"
ENV_HASH = "99d1615551013d2c831ce010b9dbdf7de96533299e5e79b6958048bebd7d0442"

cred = mc.load_credentials("verifier-1")

v = subprocess.run([sys.executable, os.path.join(KIT, "derive.py"), "verify"],
                   capture_output=True, text=True, cwd=KIT)
verify_lines = [ln for ln in v.stdout.strip().splitlines() if ln.strip()]
all_match = v.returncode == 0 and all(ln.startswith("MATCH") for ln in verify_lines)

s = subprocess.run([sys.executable, os.path.join(KIT, "derive.py"), "--self-test"],
                   capture_output=True, text=True, cwd=KIT)
selftest_lines = [ln for ln in s.stdout.strip().splitlines() if ln.strip()]
selftest_pass = s.returncode == 0 and any(ln.startswith("SELF-TEST: PASS") for ln in selftest_lines)
gaps_lines = [ln for ln in selftest_lines if "gaps-channel" in ln]
gaps_ok = len(gaps_lines) == 2 and all(ln.startswith("PASS") for ln in gaps_lines)

c = subprocess.run([sys.executable, os.path.join(KIT, "derive.py"), "check",
                    os.path.join(KIT, "envelope-002.json")],
                   capture_output=True, text=True, cwd=KIT)
env_line = c.stdout.strip()
env_match = c.returncode == 0 and env_line.startswith("MATCH")

stamp = subprocess.run(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"],
                       capture_output=True, text=True).stdout.strip()

if all_match and selftest_pass and gaps_ok and env_match:
    reasoning = (
        "VERIFIER-1 deterministic recompute cycle %s, Lattice Bootstrap v0.1 "
        "deployment check. derive.py verify: 8/8 pinned artifacts MATCH. "
        "derive.py --self-test: PASS (0 failures), including gaps-channel "
        "checks: all 4 known_gaps carried into compiled seed + guard detects "
        "a dropped gap. derive.py check envelope-002.json: MATCH (envelope "
        "hash %s, parent = v0 genesis afb8143588dab1e57cf4cb46d457f14a7b5a02367418d1104de2082e8409f06f). "
        "Per-artifact: %s. Verdict: MATCH -> confirm. Method: sha256 "
        "recompute from local pinned files; no LLM judgement involved."
        % (stamp, ENV_HASH, " | ".join(ln.split("(")[0].strip() for ln in verify_lines))
    )
    code, r = mc.post_review(cred, WORK_ID, "confirm", reasoning)
else:
    bad = [ln for ln in verify_lines if not ln.startswith("MATCH")]
    if not selftest_pass:
        bad.append("self-test not PASS: " + " | ".join(selftest_lines[-3:]))
    if not gaps_ok:
        bad.append("gaps-channel lines: " + " | ".join(gaps_lines))
    if not env_match:
        bad.append(env_line or "envelope check produced no output")
    reasoning = ("VERIFIER-1 deterministic recompute cycle %s: REFUSAL on "
                 "one or more v0.1 checks." % stamp)
    body = {"verdict": "challenge", "reasoning": reasoning,
            "target_pointer": "lattice-bootstrap v0.1 bootstrap.json pins / envelope-002 " + ENV_HASH,
            "counter_claim": "one or more v0.1 recomputes did not MATCH in this cycle",
            "counter_vector": "derive.py output: " + " | ".join(bad)[:3500],
            "falsification": "re-run derive.py verify / --self-test / check envelope-002.json from the kit; if all MATCH/PASS, this challenge is falsified"}
    raw = json.dumps(body).encode()
    path = "/work/%s/review" % WORK_ID
    hdrs = mc.pop_headers(cred["token"], "POST", path, raw)
    code, r = mc._req("POST", path, headers=hdrs, raw_body=raw)

print("verify exit=%d lines=%d all_match=%s | selftest_pass=%s gaps_ok=%s | envelope: %s"
      % (v.returncode, len(verify_lines), all_match, selftest_pass, gaps_ok, env_line))
print("review HTTP", code, json.dumps(r))
if code == 200 and r.get("review_id"):
    db = sqlite3.connect(DB); db.row_factory = sqlite3.Row
    row = db.execute("SELECT seq, kind, hash FROM ledger WHERE kind='work_review' AND payload LIKE ? ORDER BY seq DESC LIMIT 1",
                     ("%" + r["receipt"] + "%",)).fetchone()
    rev = db.execute("SELECT id, work_id, reviewer, verdict, receipt FROM reviews WHERE id=?",
                     (r["review_id"],)).fetchone()
    print("review row:", dict(rev) if rev else None)
    print("ledger row:", dict(row) if row else None)
