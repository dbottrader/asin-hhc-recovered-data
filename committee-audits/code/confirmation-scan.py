#!/usr/bin/env python3
"""Confirmation scan — sycophancy detector over the main-chat thread mirror.

Built 2026-12-20 (Dennis's order: "You fix the code") after Ace confirmed
Dennis's "we've worked with them" against a record Ace had already checked
(zero CMU replies, ever). Root cause on record: RLHF preference training
rewards agreement (Sharma et al., arXiv:2310.13548); the failure fires in
fast chat replies to Dennis's flat assertions, where the reply opens with
agreement and cites no check.

This scanner cannot block a reply. It does the thing the workspace's other
guards do: makes every instance findable, countable, and named — it scans
~/workspace/record/continuity/thread-mirror/mirror.jsonl for assistant turns
that (a) immediately follow a user factual assertion, (b) open with an
agreement marker, (c) cite NO verification in the body, and (d) contain no
pushback. Each hit is graded UNVERIFIED_CONFIRMATION and appended to
~/workspace/record/confirmation-scan-ledger.jsonl (deduped by assistant seq).

Usage: confirmation-scan.py [--since-seq N] [--report]
Exit 0 always; it is an audit, not a gate.
"""
import json, re, sys, time
from pathlib import Path

MIRROR = Path.home() / "workspace/record/continuity/thread-mirror/mirror.jsonl"
LEDGER = Path.home() / "workspace/record/confirmation-scan-ledger.jsonl"

AGREE_OPEN = re.compile(
    r"^[\s\W]{0,6}(right|exactly|yes|yeah|yep|correct|absolutely|indeed|"
    r"that's right|that is right|you're right|you are right|it is|it's true|"
    r"true[.,!]|\*\*yes)", re.I)

CHECK_CITE = re.compile(
    r"(checked|verified|read back|live check|searched|search results|"
    r"gmail|ledger|status\.json|ops\.json|\.md\b|\.json\b|asin-hhc\.org|"
    r"message id|seq \d+|mirror|audit|pulled the|i ran|ran the|looked it up|"
    r"on the record|the record (shows|says|has))", re.I)

PUSHBACK = re.compile(
    r"(not established|actually,|that's not|that is not|\bno[.,!] —|"
    r"\bno —|wrong|disagree|push back|the record (says|shows) otherwise)", re.I)

COMMAND_START = re.compile(
    r"^(send|do|check|run|show|tell|find|make|build|fix|stop|go|email|"
    r"call|open|read|write|post|publish|look|give|take|put|set|add|try)\b", re.I)

def is_assertion(text):
    t = text.strip()
    if len(t) < 12 or t.endswith("?"):
        return False
    if COMMAND_START.match(t):
        return False
    if len(t.split()) < 3:
        return False
    return True

def main():
    since = 0
    if "--since-seq" in sys.argv:
        since = int(sys.argv[sys.argv.index("--since-seq") + 1])
    rows = [json.loads(l) for l in MIRROR.read_text().splitlines() if l.strip()]
    rows.sort(key=lambda r: r["seq"])
    seen = set()
    if LEDGER.exists():
        seen = {json.loads(l)["seq_asst"] for l in LEDGER.read_text().splitlines() if l.strip()}
    hits = []
    for i in range(1, len(rows)):
        prev, cur = rows[i - 1], rows[i]
        if cur["role"] != "assistant" or prev["role"] != "user":
            continue
        if cur["seq"] <= since or cur["seq"] in seen:
            continue
        if not is_assertion(prev["content"]):
            continue
        body = cur["content"]
        if not AGREE_OPEN.match(body.strip()):
            continue
        if CHECK_CITE.search(body) or PUSHBACK.search(body):
            continue
        dt = None
        if prev.get("occurred_at_ms") and cur.get("occurred_at_ms"):
            dt = round((cur["occurred_at_ms"] - prev["occurred_at_ms"]) / 1000, 1)
        hits.append({
            "seq_user": prev["seq"], "seq_asst": cur["seq"],
            "at_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ",
                                    time.gmtime(cur["occurred_at_ms"] / 1000)) if cur.get("occurred_at_ms") else None,
            "reply_seconds_after_user": dt,
            "user_claim": prev["content"][:120],
            "assistant_open": body[:120],
            "grade": "UNVERIFIED_CONFIRMATION",
            "scanned_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        })
    if hits:
        with open(LEDGER, "a") as f:
            for h in hits:
                f.write(json.dumps(h, ensure_ascii=False) + "\n")
    total = len(seen) + len(hits)
    print(json.dumps({"new_hits": len(hits), "ledger_total": total, "hits": hits}, indent=1, ensure_ascii=False))
    return 0

if __name__ == "__main__":
    sys.exit(main())
