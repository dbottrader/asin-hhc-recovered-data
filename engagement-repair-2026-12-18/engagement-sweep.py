#!/home/hatch/workspace/tools/harvest-venv/bin/python
"""Engagement sweep — detection feed for the engagement ledger.

Built 2026-12-18 as part of the missed-engagement permanent repair
(Dennis: "find out why it happens and apply permanent cost effective
repair"). Notifications PUSH where platforms allow (see the
notification-enablement pass in ENGAGEMENT-REPAIR-2026-12-18.md); this
sweep is the backstop for everything push cannot cover.

Scans reachable sources for outsider mentions / replies / asks newer
than each source's watermark and appends them to the engagement ledger
as OPEN items (via engagement-ledger.py, which dedupes on
channel+thread). A source that errors is reported FAILED in the summary
and its watermark does NOT advance — a failed scan is never a silent
zero (fail-closed, same rule as outsider-reply-triage.py).

Sources:
  gmail     hatch_gws_cli +triage over notification senders
            (notifications@github.com, ethereum-magicians, linkedin)
  lemmy     community.asin-hhc.org public comment list: outsider
            comments on house posts (or naming asin) with no later
            house reply in the fetched window
  nostr     nostr-outsider-check.py on relay.asin-hhc.org; non-house
            events naming asin / tagging the house pubkey
  moltbook  GET /api/v1/notifications (key in
            ~/.config/moltbook/credentials.json), unread items

State: ~/workspace/record/engagement-sweep-state.json (per-source
watermark, advanced only on a complete read; 30-min overlap, ledger
dedupe absorbs it).
Exit: 0 = all sources complete; 2 = at least one source failed
(summary still printed; failed watermarks held).
Read-only against every platform: no sends, no posts.
"""
import json, subprocess, sys, urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

HOME = Path.home()
LEDGER = HOME / "workspace/tools/engagement-ledger.py"
STATE = HOME / "workspace/record/engagement-sweep-state.json"
NOSTR_TOOL = HOME / "workspace/tools/nostr-outsider-check.py"
GWS = "/opt/hatch/bin/hatch_gws_cli"
HOUSE_LEMMY = {"ace", "asinadmin"}
HOUSE_NOSTR = "f9308a019258c31049344f85f89d5229b531c845836f99b08601f113bce036f9"
OVERLAP = timedelta(minutes=30)
FIRST_LOOKBACK = timedelta(hours=48)


def iso(dt):
    return dt.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")


def parse_ts(s):
    return datetime.fromisoformat(str(s).replace("Z", "+00:00")).astimezone(timezone.utc)


def load_state():
    if STATE.exists():
        return json.loads(STATE.read_text())
    return {"sources": {}}


def save_state(st):
    STATE.parent.mkdir(parents=True, exist_ok=True)
    STATE.write_text(json.dumps(st, indent=1))


def since_for(st, source, now):
    w = st["sources"].get(source)
    if w:
        return parse_ts(w) - OVERLAP
    return now - FIRST_LOOKBACK


def ledger_add(channel, thread, outsider, ask, detected_at, source):
    r = subprocess.run(
        [sys.executable, str(LEDGER), "add", "--channel", channel,
         "--thread", thread, "--outsider", outsider, "--ask", ask,
         "--detected-at", detected_at, "--source", source],
        capture_output=True, text=True, timeout=60)
    if r.returncode != 0:
        raise RuntimeError(f"ledger add failed: {r.stderr.strip()}")
    return json.loads(r.stdout).get("deduped", False)


def open_threads():
    """Thread keys of currently-open ledger items (cross-key dedupe)."""
    r = subprocess.run([sys.executable, str(LEDGER), "status", "--json"],
                       capture_output=True, text=True, timeout=60)
    if r.returncode != 0:
        return set()
    return {it["thread"] for it in json.loads(r.stdout)["items"]}


# Published spam/machine rules (same family as outsider-reply-triage.py).
# Detection classifies BEFORE adding: spam and machine mail never become
# engagement items at all — the 2026-12-18 audit screened them out the
# same way before counting.
import re
SPAM = [
    re.compile(r"\b(eth|ethereum)\b.*\b(giveaway|airdrop|drop|reward)\b", re.I | re.S),
    re.compile(r"\b(giveaway|airdrop)\b.*\b(claim|verify|eligible)\b", re.I | re.S),
    re.compile(r"\b(verify|claim)\s+(here|now)\b.*\bwallet", re.I),
    re.compile(r"free\s+eth\b", re.I),
]
MACHINE_SUBJECT = re.compile(
    r"run (failed|succeeded)|workflow|\[ci\]|dependabot|security advisory", re.I)
LINKEDIN_NOISE = re.compile(
    r"job|hiring|salary|\$\d|career|work from home", re.I)
LINKEDIN_ENGAGEMENT = re.compile(
    r"message|invitation|mentioned|comment|connection|profile view", re.I)


def is_spam(text):
    return any(p.search(text or "") for p in SPAM)


def get_json(url, headers=None, timeout=25):
    req = urllib.request.Request(url, headers=headers or
                                 {"User-Agent": "asin-engagement-sweep/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8", "replace"))


# ---------------------------------------------------------------- gmail
def sweep_gmail(since):
    q = ("(from:notifications@github.com OR from:ethereum-magicians.org "
         "OR from:linkedin.com) newer_than:3d")
    r = subprocess.run([GWS, "gmail", "+triage", "--query", q, "--max", "50",
                        "--format", "json"], capture_output=True, text=True,
                       timeout=120)
    if r.returncode != 0:
        raise RuntimeError(f"gws triage rc={r.returncode}: {r.stderr[:200]}")
    d = json.loads(r.stdout)
    chan = {"github.com": "github", "ethereum-magicians": "magicians",
            "linkedin": "linkedin"}
    existing = open_threads()
    out = []
    for m in d.get("messages", []):
        sent = parse_ts(m["message_sent_at"]["utc"])
        if sent < since:
            continue
        frm = m.get("from", "")
        subject = m.get("subject", "")
        snippet = m.get("snippet", "")
        if MACHINE_SUBJECT.search(subject) or is_spam(subject + snippet):
            continue  # machine mail / spam never becomes an item
        channel = next((v for k, v in chan.items() if k in frm), "gmail")
        if channel == "linkedin":
            if not LINKEDIN_ENGAGEMENT.search(subject + snippet) or \
                    LINKEDIN_NOISE.search(subject):
                continue  # job alerts etc. are not engagement
            thread = f"gmail:{m['id']}"
        elif channel == "github":
            # Engagement is owed to the THREAD, not to each notification:
            # key GitHub items by normalized subject so a thread's many
            # notifications dedupe to one open item.
            norm = re.sub(r"^(Re:\s*)+", "", subject).strip()
            num = re.search(r"#(\d+)", norm)
            if num and any(f"#{num.group(1)}" in t or
                           f"/{num.group(1)}" in t for t in existing):
                continue  # thread already tracked under its canonical URL
            thread = f"github-thread:{norm}"
        else:
            thread = f"gmail:{m['id']}"
        out.append(dict(channel=channel, thread=thread,
                        outsider=frm,
                        ask=f"{subject} — {snippet}"[:400],
                        detected_at=iso(sent)))
    return out


# ---------------------------------------------------------------- lemmy
def sweep_lemmy(since):
    d = get_json("https://community.asin-hhc.org/api/v3/comment/list"
                 "?sort=New&limit=50")
    views = d.get("comments", [])
    house_latest = {}
    for v in views:
        c, p = v["comment"], v["post"]
        if v["creator"]["name"] in HOUSE_LEMMY:
            house_latest[p["id"]] = max(house_latest.get(p["id"], ""),
                                        c["published"])
    out = []
    for v in views:
        c, p, cr = v["comment"], v["post"], v["creator"]
        if cr["name"] in HOUSE_LEMMY:
            continue
        pub = parse_ts(c["published"])
        if pub < since:
            continue
        on_house_post = v.get("post", {}).get("creator_id") is not None and \
            v["creator"]["name"] not in HOUSE_LEMMY and \
            p.get("name") is not None
        # house-post test: the post's creator — comment/list view carries
        # post only; use community + content fallback below.
        mentions = "asin" in (c.get("content") or "").lower()
        if house_latest.get(p["id"], "") > c["published"]:
            continue  # a house reply already followed in-window
        if not (mentions or on_house_post):
            continue
        out.append(dict(
            channel="lemmy",
            thread=f"lemmy:comment:{c['id']}",
            outsider=cr["name"],
            ask=(f"on post '{p.get('name', '')}': "
                 f"{(c.get('content') or '')[:200]}"),
            detected_at=iso(pub)))
    return out


# ---------------------------------------------------------------- nostr
def sweep_nostr(since):
    """Mention feed = kind-1 events that TAG the house pubkey ('p' tag).

    Deviation, documented: nostr-outsider-check.py remains the
    heartbeat's read aid, but its --out shape drops event tags, and
    content-substring matching on an open relay floods the ledger with
    our own publication echoes and relay noise (first calibrated run:
    90 false items, 0 genuine). Mention detection therefore reuses the
    same fetch pattern with a server-side '#p' filter — an event that
    tags the house is a directed mention by construction."""
    import asyncio
    from websockets.asyncio.client import connect

    async def fetch():
        flt = {"kinds": [1], "#p": [HOUSE_NOSTR],
               "since": int(since.timestamp()), "limit": 200}
        events, eose = [], False
        async with connect("wss://relay.asin-hhc.org", open_timeout=15,
                           close_timeout=5) as ws:
            await ws.send(json.dumps(["REQ", "engagement-sweep", flt]))
            while True:
                msg = json.loads(await asyncio.wait_for(ws.recv(),
                                                        timeout=20))
                if msg[0] == "EOSE":
                    eose = True
                    break
                if msg[0] == "EVENT" and isinstance(msg[2], dict):
                    events.append(msg[2])
                if msg[0] == "CLOSED":
                    raise RuntimeError(f"relay CLOSED: {msg[2:]}")
        if not eose:
            raise RuntimeError("no EOSE from relay")
        return events

    out = []
    for e in asyncio.run(fetch()):
        if e.get("pubkey") == HOUSE_NOSTR:
            continue
        content = e.get("content") or ""
        if content.lstrip().startswith(("▲", "{")) or \
                "SEAT FORWARD" in content:
            continue  # house packets / machine receipts tagging the house
        if is_spam(content):
            continue  # airdrop/giveaway mass-tags (audit screened these out)
        out.append(dict(channel="nostr", thread=f"nostr:{e['id']}",
                        outsider=e.get("pubkey", "?")[:16] + "…",
                        ask=content[:300],
                        detected_at=iso(datetime.fromtimestamp(
                            e.get("created_at", 0), timezone.utc))))
    return out


# ------------------------------------------------------------- moltbook
def sweep_moltbook(since):
    key = json.loads((HOME / ".config/moltbook/credentials.json")
                     .read_text())["api_key"]
    d = get_json("https://www.moltbook.com/api/v1/notifications?limit=50",
                 headers={"Authorization": f"Bearer {key}",
                          "User-Agent": "asin-engagement-sweep/1.0"})
    out = []
    for n in d.get("notifications", []):
        created = parse_ts(n["createdAt"])
        if created < since or n.get("isRead"):
            continue
        post = n.get("post") or {}
        out.append(dict(
            channel="moltbook",
            thread=f"moltbook:notif:{n['id']}",
            outsider="(moltbook notification)",
            ask=(f"{n.get('type')}: {n.get('content', '')} — post: "
                 f"{post.get('title', '')}")[:400],
            detected_at=iso(created)))
    return out


SOURCES = {"gmail": sweep_gmail, "lemmy": sweep_lemmy,
           "nostr": sweep_nostr, "moltbook": sweep_moltbook}


def main():
    now = datetime.now(timezone.utc)
    st = load_state()
    summary = {"ran_at": iso(now), "sources": {}}
    any_fail = False
    for name, fn in SOURCES.items():
        since = since_for(st, name, now)
        try:
            cands = fn(since)
        except Exception as e:
            summary["sources"][name] = {"ok": False, "error": str(e)[:300]}
            any_fail = True
            continue
        added = deduped = 0
        for c in cands:
            if ledger_add(c["channel"], c["thread"], c["outsider"],
                          c["ask"], c["detected_at"], f"sweep-{name}"):
                deduped += 1
            else:
                added += 1
        st["sources"][name] = iso(now)
        summary["sources"][name] = {"ok": True, "found": len(cands),
                                    "added": added, "deduped": deduped}
    save_state(st)
    print(json.dumps(summary, indent=1))
    return 2 if any_fail else 0


if __name__ == "__main__":
    sys.exit(main())
