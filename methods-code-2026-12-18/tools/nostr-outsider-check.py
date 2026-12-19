#!/home/hatch/workspace/tools/harvest-venv/bin/python
"""Nostr outsider check for heartbeat ticks: read-only REQ of kind-1 events
on relay.asin-hhc.org since a cutoff.

Why this exists: the heartbeat tick's Nostr outsider check was improvised
per tick and failed 2026-12-17 22:36 CST with "no websocket client
available on this VM" (system python3 has no websockets, node ws absent,
no nak/websocat) — recorded as a coverage gap, not a zero. This script is
the durable check: same pattern as inbound-seat-harvest.py — harvest-venv
shebang plus the _ensure_websockets() self-healing re-exec (sys.prefix
compared, NOT realpath) — so it works invoked directly, via the venv
python, or as `python3 nostr-outsider-check.py` (shebang bypassed).

Usage: nostr-outsider-check.py [--since ISO8601] [--lookback-hours N]
                               [--limit N] [--out FILE]
Prints a JSON summary {relay, since, count, complete,
events: [{id, pubkey, created_at, content}]}. With --out, also writes
the events array in the [{"id": .., "content": ..}] shape that
outsider-reply-triage.py --nostr-json consumes.
Exit: 0 = complete read from the relay (count may be an honest 0 FROM
the relay); 2 = relay error / incomplete read.
Read-only: no sends, no posts, no credentials.
"""
import argparse, asyncio, json, os, sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

HOME = Path.home()
RELAY = "wss://relay.asin-hhc.org"
MAX_PAGES = 20

def _ensure_websockets():
    """Same self-healing bootstrap as inbound-seat-harvest.py: if this
    interpreter lacks `websockets`, re-exec once under the workspace-local
    harvest venv (durable by location under ~/workspace). Compare
    sys.prefix, NOT realpath(sys.executable): the venv python is a symlink
    chain to the system interpreter, so realpath collapses both to the
    same file and the re-exec would never fire."""
    try:
        import websockets  # noqa: F401
        return
    except ImportError:
        pass
    if os.environ.get("_NOSTR_CHECK_REEXEC") == "1":
        return  # already re-exec'd once; let the check report its error
    venv_dir = HOME / "workspace/tools/harvest-venv"
    venv_py = venv_dir / "bin/python"
    if venv_py.exists() and Path(sys.prefix) != venv_dir:
        os.environ["_NOSTR_CHECK_REEXEC"] = "1"
        os.execv(str(venv_py), [str(venv_py), os.path.abspath(__file__), *sys.argv[1:]])

_ensure_websockets()

def iso(dt): return dt.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")
def parse_ts(s): return datetime.fromisoformat(str(s).replace("Z", "+00:00")).astimezone(timezone.utc)

async def _fetch(since, limit):
    """Page backwards with `until` (inclusive, deduped) until a short
    page — same completeness rule as inbound-seat-harvest.py: a full page
    that adds no new ids, or MAX_PAGES full pages, is truncation, never
    completeness."""
    from websockets.asyncio.client import connect
    by_id, until = {}, None
    for _ in range(MAX_PAGES):
        flt = {"kinds": [1], "since": int(since.timestamp()), "limit": limit}
        if until is not None: flt["until"] = until
        events, eose = [], False
        async with connect(RELAY, open_timeout=15, close_timeout=5) as ws:
            await ws.send(json.dumps(["REQ", "nostr-outsider-check", flt]))
            while True:
                msg = json.loads(await asyncio.wait_for(ws.recv(), timeout=20))
                if msg[0] == "EOSE": eose = True; break
                if msg[0] == "EVENT" and isinstance(msg[2], dict): events.append(msg[2])
                if msg[0] == "CLOSED": raise RuntimeError(f"relay CLOSED: {msg[2] if len(msg) > 2 else ''}")
        if not eose: raise RuntimeError("no EOSE from relay")
        valid = [e for e in events if e.get("id") and isinstance(e.get("created_at"), int)]
        before = len(by_id)
        by_id.update({e["id"]: e for e in valid})
        if len(events) < limit:
            return list(by_id.values()), True
        if not valid or len(by_id) == before:
            return list(by_id.values()), False
        until = min(e["created_at"] for e in valid)
    return list(by_id.values()), False

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--since", help="ISO8601 cutoff (default: --lookback-hours ago)")
    ap.add_argument("--lookback-hours", type=float, default=24)
    ap.add_argument("--limit", type=int, default=500)
    ap.add_argument("--out", help="also write [{id, content}] JSON for outsider-reply-triage.py --nostr-json")
    args = ap.parse_args()
    since = parse_ts(args.since) if args.since else datetime.now(timezone.utc) - timedelta(hours=args.lookback_hours)
    try:
        events, complete = asyncio.run(_fetch(since, args.limit))
    except Exception as e:
        print(json.dumps({"relay": RELAY, "since": iso(since), "count": None,
                          "complete": False, "error": f"{type(e).__name__}: {e}"}))
        return 2
    events = sorted((e for e in events if e["created_at"] >= int(since.timestamp())),
                    key=lambda e: e["created_at"])
    out_events = [{"id": e["id"], "pubkey": e.get("pubkey", ""),
                   "created_at": e["created_at"], "content": e.get("content", "")}
                  for e in events]
    if args.out:
        Path(args.out).write_text(json.dumps(
            [{"id": e["id"], "content": e["content"]} for e in out_events], indent=1))
    print(json.dumps({"relay": RELAY, "since": iso(since), "count": len(out_events),
                      "complete": complete, "events": out_events}, indent=1))
    return 0 if complete else 2

if __name__ == "__main__":
    sys.exit(main())
