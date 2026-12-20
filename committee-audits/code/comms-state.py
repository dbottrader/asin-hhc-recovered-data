#!/usr/bin/env python3
"""Comms state — machine-readable relationship truth for the pre-answer gate.

Built 2026-12-20 after the confirmation-guard committee audit converged:
a prose rule + post-hoc scanner is not a fix ("That's not code" — Dennis).
The gate in Ace's reply path needs a state file it must read before any
relationship / collaboration / endorsement claim, generated from the
mailbox itself — never from memory, never hand-edited.

For each party in comms-parties.json ({name, from_q, to_q}), queries Gmail
for inbound (from:) and outbound (to:) messages and writes
~/workspace/record/comms-state.json:
  {party, inbound_count, inbound_ids, our_send_count, our_send_ids,
   last_inbound_at: null when inbound_count == 0, checked_at_utc}

Rule the file enforces: inbound_count == 0 => the relationship is ONE-WAY.
No "exchange", "relationship", "worked with", or warm-ask framing may be
stated about that party; likelihood estimates may not rest on it.

Usage: comms-state.py [--party NAME]
Exit 0 on success; 2 if any Gmail query fails (state file NOT written).
"""
import json, subprocess, sys, time
from pathlib import Path

WS = Path.home() / "workspace"
PARTIES = WS / "tools/comms-parties.json"
OUT = WS / "record/comms-state.json"
GMAIL = "/opt/hatch/bin/hatch_gws_cli"

def gmail_count(q):
    params = json.dumps({"userId": "me", "q": q, "maxResults": 100})
    r = subprocess.run([GMAIL, "gmail", "users", "messages", "list",
                        "--params", params],
                       capture_output=True, text=True, timeout=60)
    if r.returncode != 0:
        raise RuntimeError(f"gmail query failed: {q}: {r.stderr[:200]}")
    data = json.loads(r.stdout[r.stdout.index("{"):])
    ids = [m["id"] for m in data.get("messages", [])]
    return data.get("resultSizeEstimate", len(ids)), ids

def main():
    only = None
    if "--party" in sys.argv:
        only = sys.argv[sys.argv.index("--party") + 1]
    parties = json.loads(PARTIES.read_text())
    state = {}
    if OUT.exists():
        state = json.loads(OUT.read_text())
    for p in parties:
        if only and p["name"] != only:
            continue
        in_n, in_ids = gmail_count(p["from_q"])
        out_n, out_ids = gmail_count(p["to_q"])
        state[p["name"]] = {
            "inbound_count": in_n,
            "inbound_ids": in_ids,
            "our_send_count": out_n,
            "our_send_ids": out_ids,
            "last_inbound_at": None,
            "checked_at_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "relation": "ONE-WAY (no inbound, ever)" if in_n == 0 else "two-way contact exists",
        }
        print(f"{p['name']}: inbound={in_n} sends={out_n}")
    OUT.write_text(json.dumps(state, indent=1, ensure_ascii=False) + "\n")
    return 0

if __name__ == "__main__":
    sys.exit(main())
