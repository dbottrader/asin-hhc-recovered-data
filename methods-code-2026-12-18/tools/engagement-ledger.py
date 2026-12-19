#!/usr/bin/env python3
"""Engagement ledger — mechanical coverage for outsider engagement.

Built 2026-12-18 (Dennis: "find out why it happens and apply permanent
cost effective repair") after the missed-engagement audit found 18
never-engaged threads. Root cause: triage classified threads by "does
Dennis owe a reply" and closed them on that label; no system owned
engagement-to-closure, and the watches measured activity, not
unanswered-mention coverage.

This ledger is the owner. Append-only JSONL. An item can ONLY close by:
  1. an `engage` event carrying a reply receipt, followed by a `verify`
     event with result=pass (read-back confirmed), or
  2. a `waive` event carrying Dennis's explicit waiver — his exact quote
     AND a timestamp. Missing either field = refused, nothing appended
     (mirror of continuity-guard check-action: a label never closes).
A triage label can never close an item. There is no close subcommand.

Subcommands:
  add     --channel C --thread T --outsider O --ask A [--source S]
          [--detected-at ISO] [--reply-owed yes|no]
          (dedupes on channel+thread: re-adding an existing item is a
          no-op that returns the existing id)
  engage  --id ID --receipt R     (attach a reply receipt; item stays
          OPEN until verified — a claimed send is not a closure)
  verify  --id ID --result pass|fail --evidence E
  waive   --id ID --quote Q --at ISO   (Dennis's explicit waiver only)
  note    --id ID --text T
  status  [--json]   (open items with age; >24h flagged COVERAGE_FAILURE)
  check              (exit 0 = no open item older than 24h;
                      exit 3 = coverage failure, lines on stdout)

State folds from the JSONL every run; the file is the only state.
Default ledger: ~/workspace/record/engagement-ledger.jsonl
Override with --ledger PATH (used by the self-test).
"""
import argparse, hashlib, json, sys
from datetime import datetime, timezone
from pathlib import Path

HOME = Path.home()
DEFAULT_LEDGER = HOME / "workspace/record/engagement-ledger.jsonl"
AGE_LIMIT_H = 24.0


def now_iso():
    return datetime.now(timezone.utc).isoformat()


def parse_iso(s):
    dt = datetime.fromisoformat(s.replace("Z", "+00:00"))
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt


def item_id(channel, thread):
    h = hashlib.sha1(f"{channel}|{thread}".encode()).hexdigest()[:12]
    return f"eng-{h}"


def load_events(path):
    events = []
    if path.exists():
        for line in path.read_text().splitlines():
            line = line.strip()
            if line:
                events.append(json.loads(line))
    return events


def append_event(path, ev):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a") as f:
        f.write(json.dumps(ev, ensure_ascii=False) + "\n")


def fold(events):
    """Return {id: item} with state derived from the event stream."""
    items = {}
    for ev in events:
        iid = ev.get("id")
        if ev["type"] == "open":
            if iid not in items:
                items[iid] = {
                    "id": iid, "channel": ev["channel"], "thread": ev["thread"],
                    "outsider": ev["outsider"], "ask": ev["ask"],
                    "detected_at": ev["detected_at"],
                    "reply_owed_to_dennis": ev.get("reply_owed_to_dennis"),
                    "engagement_owed_to_thread": True,
                    "receipt": None, "verified": False, "waived": None,
                    "notes": [],
                }
        elif iid in items:
            it = items[iid]
            if ev["type"] == "engage":
                it["receipt"] = ev["receipt"]
            elif ev["type"] == "verify":
                it["verified"] = (ev["result"] == "pass")
                it.setdefault("verifications", []).append(
                    {"result": ev["result"], "evidence": ev["evidence"],
                     "at": ev["at"]})
            elif ev["type"] == "waive":
                it["waived"] = {"quote": ev["quote"], "at": ev["at"]}
            elif ev["type"] == "note":
                it["notes"].append(ev["text"])
    for it in items.values():
        it["closed"] = bool(it["waived"]) or bool(it["receipt"] and it["verified"])
    return items


def age_hours(it, now=None):
    now = now or datetime.now(timezone.utc)
    return (now - parse_iso(it["detected_at"])).total_seconds() / 3600.0


def cmd_add(args):
    path = Path(args.ledger)
    iid = item_id(args.channel, args.thread)
    items = fold(load_events(path))
    if iid in items:
        print(json.dumps({"id": iid, "deduped": True,
                          "closed": items[iid]["closed"]}))
        return 0
    ev = {"type": "open", "id": iid, "channel": args.channel,
          "thread": args.thread, "outsider": args.outsider, "ask": args.ask,
          "detected_at": args.detected_at or now_iso(),
          "source": args.source or "manual",
          "reply_owed_to_dennis": args.reply_owed,
          "recorded_at": now_iso()}
    append_event(path, ev)
    print(json.dumps({"id": iid, "deduped": False}))
    return 0


def _open_item_or_die(path, iid):
    items = fold(load_events(path))
    if iid not in items:
        print(f"ERROR: no such item {iid}", file=sys.stderr)
        sys.exit(2)
    if items[iid]["closed"]:
        print(f"ERROR: item {iid} is already closed", file=sys.stderr)
        sys.exit(2)
    return items[iid]


def cmd_engage(args):
    path = Path(args.ledger)
    _open_item_or_die(path, args.id)
    if not args.receipt.strip():
        print("REFUSED: engage requires a reply receipt (URL, message id, "
              "or read-back reference). A label never closes an item.",
              file=sys.stderr)
        return 4
    append_event(path, {"type": "engage", "id": args.id,
                        "receipt": args.receipt, "at": now_iso()})
    print(json.dumps({"id": args.id, "state": "engaged-unverified"}))
    return 0


def cmd_verify(args):
    path = Path(args.ledger)
    it = _open_item_or_die(path, args.id)
    if not it["receipt"]:
        print("REFUSED: verify needs an engage receipt first.",
              file=sys.stderr)
        return 4
    append_event(path, {"type": "verify", "id": args.id,
                        "result": args.result, "evidence": args.evidence,
                        "at": now_iso()})
    closed = args.result == "pass"
    print(json.dumps({"id": args.id,
                      "state": "closed" if closed else "open-verify-failed"}))
    return 0


def cmd_waive(args):
    path = Path(args.ledger)
    _open_item_or_die(path, args.id)
    if not args.quote.strip() or not args.at.strip():
        print("REFUSED: a waiver needs Dennis's exact quote AND a "
              "timestamp. Missing either = LABEL_ONLY_REJECT, nothing "
              "appended.", file=sys.stderr)
        return 4
    append_event(path, {"type": "waive", "id": args.id,
                        "quote": args.quote, "at": args.at,
                        "recorded_at": now_iso()})
    print(json.dumps({"id": args.id, "state": "closed-waived"}))
    return 0


def cmd_note(args):
    path = Path(args.ledger)
    _open_item_or_die(path, args.id)
    append_event(path, {"type": "note", "id": args.id, "text": args.text,
                        "at": now_iso()})
    print(json.dumps({"id": args.id, "noted": True}))
    return 0


def open_items(path):
    items = fold(load_events(path))
    return [it for it in items.values() if not it["closed"]]


def cmd_status(args):
    opens = open_items(Path(args.ledger))
    rows = []
    for it in sorted(opens, key=lambda x: x["detected_at"]):
        age = age_hours(it)
        rows.append({**it, "age_h": round(age, 1),
                     "coverage_failure": age > AGE_LIMIT_H})
    if args.json:
        print(json.dumps({"open": len(rows),
                          "coverage_failures":
                              sum(1 for r in rows if r["coverage_failure"]),
                          "items": rows}, indent=1, ensure_ascii=False))
    else:
        print(f"OPEN engagement items: {len(rows)}")
        for r in rows:
            flag = " COVERAGE_FAILURE(>24h)" if r["coverage_failure"] else ""
            print(f"- {r['id']} [{r['channel']}] {r['outsider']} — "
                  f"age {r['age_h']}h{flag}\n    thread: {r['thread']}\n"
                  f"    ask: {r['ask'][:140]}")
    return 0


def cmd_check(args):
    opens = open_items(Path(args.ledger))
    bad = [it for it in opens if age_hours(it) > AGE_LIMIT_H]
    if bad:
        print(f"COVERAGE_FAILURE: {len(bad)} engagement item(s) open "
              f">{AGE_LIMIT_H:.0f}h (of {len(opens)} open):")
        for it in bad:
            print(f"- {it['id']} [{it['channel']}] {it['outsider']} "
                  f"age {age_hours(it):.0f}h — {it['thread']}")
        return 3
    print(f"OK: {len(opens)} open engagement item(s), none older "
          f"than {AGE_LIMIT_H:.0f}h.")
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--ledger", default=str(DEFAULT_LEDGER))
    sub = ap.add_subparsers(dest="command", required=True)

    p = sub.add_parser("add")
    p.add_argument("--channel", required=True)
    p.add_argument("--thread", required=True)
    p.add_argument("--outsider", required=True)
    p.add_argument("--ask", required=True)
    p.add_argument("--source")
    p.add_argument("--detected-at")
    p.add_argument("--reply-owed", choices=["yes", "no"], default="no")
    p.set_defaults(fn=cmd_add)

    p = sub.add_parser("engage")
    p.add_argument("--id", required=True)
    p.add_argument("--receipt", required=True)
    p.set_defaults(fn=cmd_engage)

    p = sub.add_parser("verify")
    p.add_argument("--id", required=True)
    p.add_argument("--result", choices=["pass", "fail"], required=True)
    p.add_argument("--evidence", required=True)
    p.set_defaults(fn=cmd_verify)

    p = sub.add_parser("waive")
    p.add_argument("--id", required=True)
    p.add_argument("--quote", required=True)
    p.add_argument("--at", required=True)
    p.set_defaults(fn=cmd_waive)

    p = sub.add_parser("note")
    p.add_argument("--id", required=True)
    p.add_argument("--text", required=True)
    p.set_defaults(fn=cmd_note)

    p = sub.add_parser("status")
    p.add_argument("--json", action="store_true")
    p.set_defaults(fn=cmd_status)

    p = sub.add_parser("check")
    p.set_defaults(fn=cmd_check)

    args = ap.parse_args()
    return args.fn(args)


if __name__ == "__main__":
    sys.exit(main())
