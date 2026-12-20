#!/usr/bin/env python3
"""Comms state — machine-readable relationship truth for the pre-answer gate.

Built 2026-12-20 after the confirmation-guard committee audit converged:
a prose rule + post-hoc scanner is not a fix ("That's not code" — Dennis).
The gate in Ace's reply path needs a state file it must read before any
relationship / collaboration / endorsement claim, generated from the
mailbox itself — never from memory, never hand-edited.

Repaired 2026-12-20 (committee round-2 cross-audit, OAI Ace + Gemini):
- last_inbound_at / last_outbound_at are now EXTRACTED from the most
  recent message's Gmail internalDate (v1 hardcoded last_inbound_at to
  null — a verified defect: Pavlo showed inbound_count 1 with a null
  timestamp).
- Message listing PAGINATES via nextPageToken (v1 stopped at
  maxResults 100). Counts are the number of IDs actually retrieved;
  Gmail's resultSizeEstimate is stored separately and never used as a
  count (it is unreliable — observed 201 for a 4-message query).
- The state file is written ATOMICALLY (temp file + os.replace).
- Per-party evidence block records the queries used and the most-recent
  message ID + timestamp in each direction. Relationship states stay
  limited to what the data supports: contact (any inbound exists) vs
  ONE-WAY. Contact is NOT collaboration, endorsement, or agreement —
  those claim classes need their own evidence and are never inferred
  from this file.

For each party in comms-parties.json ({name, from_q, to_q}), queries Gmail
for inbound (from:) and outbound (to:) messages and writes
~/workspace/record/comms-state.json:
  {party, inbound_count, inbound_ids, our_send_count, our_send_ids,
   last_inbound_at, last_outbound_at, contact_exists, evidence{...},
   checked_at_utc, relation}

Rule the file enforces: inbound_count == 0 => the relationship is ONE-WAY.
No "exchange", "relationship", "worked with", or warm-ask framing may be
stated about that party; likelihood estimates may not rest on it.

Usage: comms-state.py [--party NAME]
Exit 0 on success; 2 if any Gmail query fails (state file NOT written).
"""
import json, os, subprocess, sys, time
from pathlib import Path

WS = Path.home() / "workspace"
PARTIES = WS / "tools/comms-parties.json"
OUT = WS / "record/comms-state.json"
GMAIL = "/opt/hatch/bin/hatch_gws_cli"
PAGE_SIZE = 100
MAX_MESSAGES = 1000  # hard cap per query; truncation is reported, not hidden

def _gmail_json(args, params):
    r = subprocess.run([GMAIL, "gmail", "users", "messages"] + args +
                       ["--params", json.dumps(params)],
                       capture_output=True, text=True, timeout=60)
    if r.returncode != 0:
        raise RuntimeError(f"gmail {' '.join(args)} failed: {r.stderr[:200]}")
    return json.loads(r.stdout[r.stdout.index("{"):])

def gmail_list(q):
    """Paginate a messages.list query. Returns (ids, estimate, truncated).

    ids are newest-first (Gmail list order). The count of a party is
    len(ids) — never resultSizeEstimate.
    """
    ids, estimate, token = [], None, None
    while True:
        params = {"userId": "me", "q": q, "maxResults": PAGE_SIZE}
        if token:
            params["pageToken"] = token
        data = _gmail_json(["list"], params)
        if estimate is None:
            estimate = data.get("resultSizeEstimate")
        ids.extend(m["id"] for m in data.get("messages", []))
        token = data.get("nextPageToken")
        if not token:
            return ids, estimate, False
        if len(ids) >= MAX_MESSAGES:
            return ids, estimate, True

def gmail_internal_date(msg_id):
    """UTC ISO timestamp of a message from its Gmail internalDate (ms)."""
    data = _gmail_json(["get"], {"userId": "me", "id": msg_id,
                                  "format": "minimal"})
    ms = data.get("internalDate")
    if ms is None:
        return None
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(int(ms) / 1000))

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
        in_ids, in_est, in_trunc = gmail_list(p["from_q"])
        out_ids, out_est, out_trunc = gmail_list(p["to_q"])
        # List order is newest-first: ids[0] is the most recent message.
        last_in = gmail_internal_date(in_ids[0]) if in_ids else None
        last_out = gmail_internal_date(out_ids[0]) if out_ids else None
        state[p["name"]] = {
            "inbound_count": len(in_ids),
            "inbound_ids": in_ids,
            "our_send_count": len(out_ids),
            "our_send_ids": out_ids,
            "last_inbound_at": last_in,
            "last_outbound_at": last_out,
            "contact_exists": len(in_ids) > 0,
            "evidence": {
                "from_q": p["from_q"],
                "to_q": p["to_q"],
                "last_inbound_id": in_ids[0] if in_ids else None,
                "last_inbound_at": last_in,
                "last_outbound_id": out_ids[0] if out_ids else None,
                "last_outbound_at": last_out,
                "gmail_result_size_estimate_inbound": in_est,
                "gmail_result_size_estimate_outbound": out_est,
                "truncated_at_cap": in_trunc or out_trunc,
                "note": "contact (an inbound message exists) is not "
                        "collaboration, endorsement, or agreement; those "
                        "claims need their own evidence.",
            },
            "checked_at_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "relation": "ONE-WAY (no inbound, ever)" if not in_ids else "two-way contact exists",
        }
        print(f"{p['name']}: inbound={len(in_ids)} sends={len(out_ids)} "
              f"last_inbound_at={last_in} last_outbound_at={last_out}")
    tmp = OUT.with_name(OUT.name + ".tmp")
    tmp.write_text(json.dumps(state, indent=1, ensure_ascii=False) + "\n")
    os.replace(tmp, OUT)
    return 0

if __name__ == "__main__":
    try:
        sys.exit(main())
    except RuntimeError as e:
        print(f"ERROR: {e}", file=sys.stderr)
        sys.exit(2)
