#!/usr/bin/env python3
"""OPS FEED generator (Dennis 2026-12-17 20:06 CST).

Single machine-generated source of truth for ASIN-HHC operating state.
Pulls ONLY live sources — public endpoints, local service probes, and the
working files the lanes themselves maintain (CONTINUE-QUEUE, FRICTION log,
neuralese-team state). NO hand-entered values: every section carries the
URL/path it came from and its fetch time. If a source fails, the section
records ok:false + the error instead of inventing a value.

Outputs:
  ~/workspace/record/ops-feed.json   (canonical generated file)
  POST https://asin-hhc.org/ops-ingest  (same bytes -> worker KV -> /ops)

Cadence: cron `ops-feed-refresh` every 30m (plus manual runs). The public
page states its own generated_at, so staleness is always visible.
The checkpoint key is read from runlab/checkpoint.key and never printed.
"""
import json
import os
import re
import socket
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone

HOME = os.path.expanduser("~")
OUT = os.path.join(HOME, "workspace/record/ops-feed.json")
QUEUE = os.path.join(HOME, "workspace/record/CONTINUE-QUEUE.md")
FRICTION = os.path.join(HOME, "workspace/record/outside-run/FRICTION.md")
TEAM = os.path.join(HOME, "workspace/neuralese-team/state")
KEY_FILE = os.path.join(HOME, "workspace/runlab/checkpoint.key")
INGEST_URL = "https://asin-hhc.org/ops-ingest"
UA = {"user-agent": "ops-feed/1.0"}
TIMEOUT = 20


def now_iso():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def fetch_json(url, timeout=TIMEOUT):
    # curl, not urllib: this VM's egress proxy truncates chunked urllib
    # reads (IncompleteRead) on asin-hhc.org; curl is the proven route.
    import subprocess
    last = None
    for _ in range(3):
        p = subprocess.run(
            ["curl", "-sS", "--max-time", str(timeout), "-A", "ops-feed/1.0", url],
            capture_output=True, text=True)
        if p.returncode == 0:
            try:
                return json.loads(p.stdout)
            except ValueError as e:
                last = e
        else:
            last = RuntimeError(p.stderr.strip()[:200])
    raise RuntimeError(f"fetch failed after 3 attempts: {last}")


def section(source, fn):
    """Run fn(), wrap result with provenance; failures become ok:false."""
    try:
        return {"source": source, "fetched_at": now_iso(), "ok": True, "data": fn()}
    except Exception as e:  # noqa: BLE001 - feed must never die on one source
        return {"source": source, "fetched_at": now_iso(), "ok": False,
                "error": f"{type(e).__name__}: {e}", "data": None}


def port_up(port):
    try:
        with socket.create_connection(("127.0.0.1", port), timeout=3):
            return "up"
    except OSError:
        return "down"


def get_counts():
    head = fetch_json("https://asin-hhc.org/ledger/head")
    hc = head.get("honest_counts") or {}
    return {
        "sales": hc.get("sales"),
        "revenue_usd": hc.get("revenue_usd"),
        "settled": hc.get("settled"),
        "settled_by_class": hc.get("settled_by_class"),
        "quest_004_slots_remaining": hc.get("quest_004_slots"),
        "join_001_claimed": hc.get("join_001_claimed"),
        "counts_as_of": head.get("counts_as_of"),
    }


def get_ledger():
    head = fetch_json("https://asin-hhc.org/ledger/head")
    return {
        "head_seq": head.get("head_seq"),
        "head_hash": head.get("head_hash"),
        "entry_count": head.get("entry_count"),
        "snapshot_exported_at_utc": head.get("exported_at_utc"),
        "worker_version": head.get("worker_version"),
    }


def get_status_manifest():
    st = fetch_json("https://asin-hhc.org/status.json")
    return {
        "schema": st.get("schema"),
        "generated_at": st.get("generated_at"),
        "canonical_url": st.get("canonical_url"),
    }


def get_checkpoint():
    cp = fetch_json("https://asin-hhc.org/checkpoint/status")
    return {
        "verdict": cp.get("verdict"),
        "age_seconds": cp.get("age_seconds"),
        "mesh_seq": cp.get("mesh_seq"),
        "worker_version": cp.get("worker_version"),
        "services": cp.get("services"),
    }


def get_team_public():
    t = fetch_json("https://asin-hhc.org/neuralese-team.json")
    return {
        "seats": t.get("seats"),
        "coordinator_hub_agent_id": (t.get("coordinator") or {}).get("hub_agent_id"),
        "cycles_completed": t.get("cycles_completed"),
        "cycles_accepted": t.get("cycles_accepted"),
        "cycles_rejected": t.get("cycles_rejected"),
        "replay_match_rate": t.get("replay_match_rate"),
        "spec_notes": t.get("spec_notes"),
        "last_cycle": t.get("last_cycle"),
        "open_tasks": t.get("open_tasks"),
        "snapshot_at": t.get("snapshot_at"),
    }


def get_hub():
    health = fetch_json("https://community.asin-hhc.org/comms/v1/health")
    agents = fetch_json("https://community.asin-hhc.org/comms/v1/agents")
    lst = agents.get("agents") if isinstance(agents, dict) else agents
    coord = None
    for a in lst or []:
        if a.get("name") == "neuralese-team":
            coord = {"agent_id": a.get("agent_id"), "name": a.get("name")}
    return {
        "service": health.get("service"),
        "version": health.get("version"),
        "agents_registered": health.get("agents"),
        "messages": health.get("messages"),
        "agents_list_count": len(lst) if isinstance(lst, list) else None,
        "coordinator": coord,
    }


def get_services():
    return {
        "mesh_8220": port_up(8220),
        "hhc_8221": port_up(8221),
        "gateway_8230": port_up(8230),
        "probe": "TCP connect 127.0.0.1 (same up/down test as checkpoint-heartbeat)",
    }


def get_loop_local():
    def load(name):
        with open(os.path.join(TEAM, name)) as f:
            return json.load(f)

    state = load("team-state.json")
    pool = load("pool.json")
    seats = {}
    for seat in ("builder", "verifier", "archivist", "bridge"):
        try:
            hb = load(f"heartbeat-{seat}.json")
            seats[seat] = {"status": hb.get("status"), "iso": hb.get("iso")}
        except Exception as e:  # noqa: BLE001
            seats[seat] = {"status": "unknown", "error": str(e)}
    cycles = []
    with open(os.path.join(TEAM, "cycles.jsonl")) as f:
        rows = [json.loads(l) for l in f if l.strip()]
    for c in rows[-4:]:
        cycles.append({
            "cycle_id": c.get("cycle_id"), "verdict": c.get("verdict"),
            "ledger_seq": c.get("ledger_seq"), "origin": c.get("origin"),
            "ledger_receipt": c.get("ledger_receipt"),
        })
    open_tasks = [
        {"id": t.get("id"), "kind": t.get("kind"), "origin": t.get("origin"),
         "status": t.get("status")}
        for t in pool.get("tasks", []) if t.get("status") == "pending"
    ]
    return {
        "team_state_updated_at": state.get("updated_at"),
        "cycles_completed": state.get("cycles_completed"),
        "cycles_accepted": state.get("cycles_accepted"),
        "cycles_rejected": state.get("cycles_rejected"),
        "pool_pending": state.get("pool_pending"),
        "pool_total": state.get("pool_total"),
        "spec_notes": state.get("spec_notes"),
        "seat_heartbeats": seats,
        "recent_cycles": cycles,
        "open_tasks_local": open_tasks,
    }


DECISION_HINTS = (
    "Dennis go", "Dennis-only", "Dennis only", "Dennis decision",
    "Dennis's go", "Dennis approve", "pending Dennis", "Dennis chooses",
    "Dennis chose", "needs Dennis", "Dennis tap", "Dennis go/no-go",
)


def parse_queue():
    text = open(QUEUE).read()
    ranked = text.split("## Log")[0]
    items = []
    for m in re.finditer(r"^(\d+)\.\s+\[ \]\s+(.+)$", ranked, re.M):
        body = " ".join(m.group(2).split())
        items.append({"n": int(m.group(1)), "text": body[:300]})
    decisions = [
        {"n": it["n"], "text": it["text"][:220]}
        for it in items if any(h in it["text"] for h in DECISION_HINTS)
    ]
    return {"open_items": items, "open_count": len(items),
            "pending_dennis_decisions": decisions}


def parse_friction():
    text = open(FRICTION).read()
    entries = []
    for m in re.finditer(r"^### (F-\d+) · ([^·]+)· ([^·]+)· (OPEN|RESOLVED|CLOSED)[^\n]*$",
                         text, re.M):
        entries.append({"id": m.group(1), "severity": m.group(2).strip(),
                        "surface": m.group(3).strip(), "status": m.group(4)})
    milestone = None
    mm = re.search(r"Status of the milestone:\s*(.+)", text)
    if mm:
        milestone = " ".join(mm.group(1).split())[:300]
    attempts = None
    am = re.search(r"## Outside attempts\n(.+?)(?:\n## |\Z)", text, re.S)
    if am:
        attempts = " ".join(am.group(1).split())[:300]
    return {"entries": entries,
            "open_count": sum(1 for e in entries if e["status"] == "OPEN"),
            "milestone_status": milestone, "outside_attempts": attempts}


def main():
    feed = {
        "schema": "asin-hhc/ops-feed/1",
        "generated_at": now_iso(),
        "generator": "workspace/tools/ops-feed.py (live sources only; no hand-entered values)",
        "public_url": "https://asin-hhc.org/ops",
        "counts": section("https://asin-hhc.org/ledger/head -> honest_counts", get_counts),
        "ledger": section("https://asin-hhc.org/ledger/head", get_ledger),
        "status_manifest": section("https://asin-hhc.org/status.json", get_status_manifest),
        "checkpoint": section("https://asin-hhc.org/checkpoint/status", get_checkpoint),
        "loop_public": section("https://asin-hhc.org/neuralese-team.json", get_team_public),
        "loop_local": section("workspace/neuralese-team/state/{team-state,pool,cycles,heartbeat-*}.json", get_loop_local),
        "hub": section("https://community.asin-hhc.org/comms/v1/{health,agents}", get_hub),
        "services_local": section("TCP probe 127.0.0.1:{8220,8221,8230}", get_services),
        "queue": section("workspace/record/CONTINUE-QUEUE.md (open [ ] items, ranked section)", parse_queue),
        "friction": section("workspace/record/outside-run/FRICTION.md", parse_friction),
    }
    raw = json.dumps(feed, indent=1, ensure_ascii=False) + "\n"
    tmp = OUT + ".tmp"
    with open(tmp, "w") as f:
        f.write(raw)
    os.replace(tmp, OUT)
    print(f"wrote {OUT} ({len(raw)} bytes) generated_at={feed['generated_at']}")
    bad = [k for k, v in feed.items() if isinstance(v, dict) and v.get("ok") is False]
    print("sections ok:", all(v.get("ok") for v in feed.values() if isinstance(v, dict)),
          "| failed:", bad or "none")

    if "--no-ingest" in sys.argv:
        print("ingest skipped (--no-ingest)")
        return 0
    try:
        with open(KEY_FILE) as f:
            key = f.read().strip()
        req = urllib.request.Request(
            INGEST_URL, data=raw.encode("utf-8"), method="POST",
            headers={"content-type": "application/json", "x-checkpoint-key": key,
                     "user-agent": "ops-feed/1.0"})
        with urllib.request.urlopen(req, timeout=30) as r:
            print("ingest:", r.status, r.read().decode()[:200])
    except urllib.error.HTTPError as e:
        print("ingest FAILED:", e.code, e.read().decode()[:200])
        return 1
    except Exception as e:  # noqa: BLE001
        print("ingest FAILED:", type(e).__name__, e)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
