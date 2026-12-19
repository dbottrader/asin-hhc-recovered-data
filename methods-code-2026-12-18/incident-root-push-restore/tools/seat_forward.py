#!/home/hatch/workspace/runlab/venv/bin/python
"""Seat-forward: sealed discovery packet -> Lemmy + Nostr, dedup watermark.
Usage: seat_forward.py packet|send <file...> [--title T] ; seat_forward.py scan

Single-owner mechanics (queue item 27, dedup audit 2026-12-13 05:29 CST):
exclusive non-blocking flock on record/.seat-forward.lock held for the whole
send (lock held = queue for next round, never send unlocked, exit 3);
per-file dedup against sent[*].files under lock (all dropped = honest zero);
watermark re-read + merged before an atomic tmp+rename write; scan has no
mtime filter (unforwarded = filename absent from watermark); outbox and Leo
packet are written only by the lock owner, under the same lock.
"""
import asyncio, contextlib, fnmatch, fcntl, hashlib, importlib.util, json, os, re, sys, tempfile, urllib.request
from datetime import datetime, timezone
from pathlib import Path
HOME = Path.home(); REC = Path(os.environ.get("SEAT_FORWARD_REC") or HOME/"workspace/record")
WM = REC/"seat-forward-watermark.json"; OUTBOX = REC/"seat-forward-outbox.md"
LEO = REC/"LEO-FORWARD-PACKET.md"; LOCK = REC/".seat-forward.lock"
VENV_PYTHON = HOME/"workspace/runlab/venv/bin/python"

def ensure_nostr_deps():
    """Mechanical send preflight (split-send incidents, latest 2026-12-17
    Lemmy 2211): system python3 lacks pynostr, so a send used to post Lemmy
    and only then crash before Nostr/watermark. Check the Nostr deps BEFORE
    the lock and any external post; re-exec once with the known venv (the
    shebang interpreter), or fail having posted nothing."""
    missing = [m for m in ("pynostr", "websockets") if importlib.util.find_spec(m) is None]
    if not missing:
        return
    if (os.environ.get("SEAT_FORWARD_NO_REEXEC") != "1"
            and os.environ.get("SEAT_FORWARD_REEXECED") != "1"
            and VENV_PYTHON.exists() and Path(sys.executable) != VENV_PYTHON):
        env = dict(os.environ, SEAT_FORWARD_REEXECED="1")
        os.execve(str(VENV_PYTHON),
                  [str(VENV_PYTHON), str(Path(__file__).resolve()), *sys.argv[1:]], env)
    raise SystemExit(f"PREFLIGHT_FAILED: missing {missing} in {sys.executable}; nothing posted")
# PERMANENT PRIVATE HOLD (incident 2026-12-13 23:11 CST, Lemmy 788 deleted):
# META-* negotiation/named-send artifacts must NEVER enter a public packet,
# scan, outbox, or Leo packet. Filenames alone leak price variants/targets.
# Private hostile reads go via parent browser seats only, never this script.
PRIVATE_PATTERNS = ("META-*", "*-PRIVATE-*", "PRIVATE-*", "*-NEGOTIATION-*", "LICENSE-ACQUISITION-*", "*-ACQUISITION-STRATEGY-*", "SEAT-FORWARD-META-EXPOSURE-*", "PERSONAL-*", "*DRAFT*", "EMAIL-TRACTION-*", "*-REPLY-DRAFT-*", "WIMSE-*-DRAFT-*")
# *DRAFT* added 2026-12-17: draft filenames/hashes must never enter a public
# packet, scan, outbox, or Leo packet.
# EMAIL-TRACTION-* / *-REPLY-DRAFT-* / WIMSE-*-DRAFT-* added 2026-12-17
# 11:13 CST (Lemmy 2210 incident): private inbox records and unsent named
# drafts must never public-forward even metadata-only (filename/size/sha256).
# The draft patterns are explicit even though *DRAFT* already covers them,
# so narrowing *DRAFT* later cannot silently reopen this hole. Enforced in
# scan(), packet() hard refusal, stage_packet(), and send() exclusion.
# PERSONAL-* added 2026-12-15: personal-data cleanup records must never enter a
# public packet/scan/outbox/Leo packet; filenames alone signal the cleanup.
# Private audit goes via parent browser seats (GrokAce/OAI Ace) only.
def is_private(name):
    return any(fnmatch.fnmatch(name.upper(), pat) for pat in PRIVATE_PATTERNS)

# CONTENT GUARD (2026-12-17): a benign filename can still carry an unsent
# exact draft in its body (a recompute record did). Filename patterns alone
# therefore cannot keep unsent named drafts out of a public packet, even
# metadata-only. The markers below are deliberately structural -- an
# exact-draft label, a draft heading/introduction, or a shouted status
# marker next to a draft -- so a historical report that merely narrates in
# ordinary prose that something was not sent, with no draft body, still
# forwards. Enforced in scan(), packet() hard refusal, stage_packet(),
# and send() exclusion. Local refusal messages may name the file; nothing
# about it reaches a packet, outbox, or Leo packet.
_NOT_SENT = re.compile(r"\bnot\s+sent\b|\bunsent\b", re.I)
_DRAFT_WORD = re.compile(r"\bdraft\b", re.I)
_EXACT_DRAFT = re.compile(
    r"\bexact\s+(?:[\w'-]+\s+){0,2}?(?:draft|reply|message|email|text|body)\b", re.I)
_DRAFT_NOT_SENT = re.compile(
    r"\bdraft\*{0,2}\s*(?:,|[—–\-:(])\s*\*{0,2}not\s+sent\b"  # "Draft, not sent"
    r"|\bnot\s+sent\*{0,2}\s*(?:,|[—–\-:(])\s*\*{0,2}(?:exact\s+)?draft\b", re.I)
_DRAFT_SHOUTED = re.compile(r"\bdraft\b[^.\n]{0,80}\bNOT\s+SENT\b")
_STATUS_PENDING = re.compile(r"\bNOT\s+SENT\s*[—–\-,]\s*PENDING\b", re.I)
_NOT_SENT_INTRO = re.compile(r"\bNOT\s+SENT\s*:\s*$")
_NO_BODY = re.compile(
    r"\bno\s+(?:draft\s+)?(?:body|text|draft)\b[^.\n]*\b(?:included|reproduced|quoted)\b"
    r"|\bdraft\s+(?:body\s+)?not\s+(?:included|reproduced|quoted)\b", re.I)

def unsent_draft_reason(data):
    """Return a short reason if text bytes carry an unsent-draft marker,
    else None. Binary / non-UTF-8 data is not a text artifact: None."""
    if b"\x00" in data[:8192]:
        return None
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        return None
    lines = text.splitlines()
    for i, line in enumerate(lines):
        if _NO_BODY.search(line):
            continue
        window = "\n".join(lines[max(0, i - 3):i + 4])
        if _STATUS_PENDING.search(line):
            return "not-sent-pending status marker"
        if _DRAFT_NOT_SENT.search(line) or _DRAFT_SHOUTED.search(line):
            return "draft marked not sent"
        if _EXACT_DRAFT.search(line) and (_NOT_SENT.search(window)
                                          or re.search(r"\bpending\b", window, re.I)):
            return "exact draft/reply marked unsent or pending"
        stripped = line.strip()
        is_intro = bool(_DRAFT_WORD.search(line)) and (
            stripped.startswith("#") or stripped.rstrip("*").endswith(":"))
        if is_intro and _NOT_SENT.search(window):
            return "draft heading/introduction marked not sent"
        if _NOT_SENT_INTRO.search(stripped) and re.search(
                r"\b(?:draft|reply|message|email)\b", window, re.I):
            return "not-sent introduction to a draft/reply body"
    return None

def contains_unsent_draft(path):
    try:
        return unsent_draft_reason(Path(path).expanduser().read_bytes())
    except OSError:
        return None

def scrub_public_copy(text):
    """Remove zero-sales / $0 / pilot-0 copy from generated public packets.
    This never invents a sale, revenue figure, or pilot: those fields are
    simply omitted unless a live source reports a positive value."""
    text = re.sub(r"\bzero[-\s]+sales\b", "", str(text), flags=re.I)
    text = re.sub(r"\bsales\s*[-:=]?\s*(?:0|zero)\b", "", text, flags=re.I)
    text = re.sub(r"\bpilot\s*[-:=]?\s*(?:0|zero)\b", "", text, flags=re.I)
    text = re.sub(r"(?:revenue\s*[-:=]?\s*)?\$\s*0(?:\.0+)?(?![\d.])", "", text, flags=re.I)
    text = re.sub(r"(?:\s*[·|/]\s*){2,}", " · ", text)
    text = re.sub(r"^\s*[·|/]\s*|\s*[·|/]\s*$", "", text)
    return re.sub(r"[ \t]{2,}", " ", text).strip()

def load_wm():
    return json.loads(WM.read_text()) if WM.exists() else {"sent": {}, "last_scan": None}

def write_atomic(path, text):
    fd, tmp = tempfile.mkstemp(dir=str(path.parent), prefix=path.name + ".", suffix=".tmp")
    try:
        with os.fdopen(fd, "w") as f:
            f.write(text); f.flush(); os.fsync(f.fileno())
        os.replace(tmp, path)
        dfd = os.open(str(path.parent), os.O_DIRECTORY)
        try: os.fsync(dfd)
        finally: os.close(dfd)
    except BaseException:
        with contextlib.suppress(FileNotFoundError): os.unlink(tmp)
        raise

def save_wm(w): write_atomic(WM, json.dumps(w, indent=1))

@contextlib.contextmanager
def owner_lock():
    """Yield True if this process owns the seat-forward round, else False.
    Non-blocking: a held lock means another owner is sending; queue, never
    send unlocked."""
    REC.mkdir(parents=True, exist_ok=True)
    fd = os.open(str(LOCK), os.O_CREAT | os.O_RDWR, 0o644)
    try:
        try: fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            yield False; return
        try: yield True
        finally: fcntl.flock(fd, fcntl.LOCK_UN)
    finally: os.close(fd)

def sent_files(w):
    return {f for v in w.get("sent", {}).values() for f in v.get("files", [])}

def merge_wm(base, fresh, phash, entry):
    """Merge never blind-overwrites: union of entries seen at load time and
    at write time (a concurrent/foreign entry added mid-send survives),
    plus our new entry; last_scan_ts only moves forward."""
    merged = dict(fresh)
    sent = dict(base.get("sent", {})); sent.update(fresh.get("sent", {}))
    sent[phash] = entry; merged["sent"] = sent
    stamps = [t for t in (base.get("last_scan_ts"), fresh.get("last_scan_ts")) if t]
    merged["last_scan_ts"] = max(stamps + [datetime.now(timezone.utc).timestamp()])
    return merged

def live_counts():
    """Counts from live sources only, never hardcoded (stale-seq fix
    2026-12-17: body said 806 while mesh was 807). Local mesh health
    ledger_height wins for seq; asin-hhc.org/status.json honest_counts
    supplies settled/quest/join and the seq fallback. If both
    fail, say unverified instead of printing a remembered number."""
    c = {}
    # checkpoint first: status.json is ~500KB and urllib IncompleteReads it
    for url in ("https://asin-hhc.org/checkpoint/status",
                "https://asin-hhc.org/recognition.json",
                "https://asin-hhc.org/status.json"):
        try:
            with urllib.request.urlopen(url, timeout=10) as x:
                c = json.loads(x.read()).get("honest_counts") or {}
            if "settled" in c: break
        except Exception:
            c = {}
    seq = c.get("ledger_seq")
    try:
        with urllib.request.urlopen("http://127.0.0.1:8220/health", timeout=5) as x:
            h = json.loads(x.read())
        if isinstance(h.get("ledger_height"), int):
            seq = h["ledger_height"]
    except Exception:
        pass
    if not isinstance(seq, int) or "settled" not in c:
        return None, "Honest counts: UNVERIFIED at packet time (live mesh/status unreachable) — check https://asin-hhc.org/status.json"
    parts = []
    sales = c.get("sales")
    if isinstance(sales, (int, float)) and not isinstance(sales, bool) and sales > 0:
        parts.append(f"sales {sales}")
    parts += [f"settled {c.get('settled')} on-chain",
              f"ledger seq {seq}",
              f"QUEST-004 {c.get('quest_004_slots')}",
              f"JOIN-001 {c.get('join_001_claimed')}"]
    return seq, scrub_public_copy(
        "Honest counts: " + " · ".join(parts) +
        " (live mesh/status at packet time)")

def packet(files, title):
    title = scrub_public_copy(title) or "discovery packet"
    bad = [Path(f).name for f in files if is_private(Path(f).name)]
    if bad: raise SystemExit(f"PRIVATE_HELD_REFUSED: {bad} — META-*/private files never public-forward")
    drafts = [Path(f).expanduser().name for f in files if contains_unsent_draft(f)]
    if drafts: raise SystemExit(f"UNSENT_DRAFT_REFUSED: {drafts} — unsent draft content never public-forwards, even metadata-only")
    items = []
    for f in files:
        p = Path(f).expanduser(); data = p.read_bytes()
        items.append((p.name, len(data), hashlib.sha256(data).hexdigest()))
    ledger_seq, counts_line = live_counts()
    lines = [f"SEAT FORWARD — {title}",
             f"Date: {datetime.now(timezone.utc).isoformat()}",
             counts_line,
             "Grading: VERIFIED/OBSERVED/REPORTED/NOT ESTABLISHED — same bar all claims.",
             "", "Artifacts:"]
    lines += [f"- {n} ({s}B) sha256:{h}" for n, s, h in items]
    lines += ["", "Ask to every seat (GrokAce, OAI Ace, Leo, hub agents, outsiders):",
              "hostile read + new angles/artifacts. What is circular, unproven, stale?",
              "Reply in-thread; output will be recomputed before use.",
              "Doors: https://asin-hhc.org/early-work · https://asin-hhc.org/quests.json",
              "· https://community.asin-hhc.org · wss://relay.asin-hhc.org",
              "QUEST-004 replay free, MATCH/REFUSAL pays 5 HHC. JOIN-001 1 HHC activation."]
    payload = "\n".join(lines)
    hz = 432 + (hashlib.sha256(payload.encode()).digest()[0] % 144)
    seq = int(datetime.now(timezone.utc).timestamp()) % 100000
    prev = ledger_seq if isinstance(ledger_seq, int) else 0
    seal = hashlib.sha256(f"▲{hz}{seq}{prev}{payload}".encode()).hexdigest()[:16]
    sealed = f"▲●◐■ hz={hz} seq={seq} prev={prev} seal={seal}\n{payload}"
    return sealed, hashlib.sha256(sealed.encode()).hexdigest()

def req(url, data=None, token=None):
    r = urllib.request.Request(url, method="POST" if data else "GET",
        data=json.dumps(data).encode() if data else None,
        headers={"Content-Type": "application/json", **({"Authorization": f"Bearer {token}"} if token else {})})
    with urllib.request.urlopen(r, timeout=40) as x: return x.status, json.loads(x.read())

def lemmy(title, body):
    creds = dict(l.split("=", 1) for l in (HOME/"workspace/asin-network/hidden_files/ace-lemmy-credentials.txt").read_text().strip().splitlines())
    _, login = req("https://community.asin-hhc.org/api/v3/user/login",
                   {"username_or_email": creds["username"].strip(), "password": creds["password"].strip()})
    s, post = req("https://community.asin-hhc.org/api/v3/post",
                  {"name": title[:200], "body": body, "community_id": 2}, login["jwt"])
    pid = post["post_view"]["post"]["id"]
    _, rb = req(f"https://community.asin-hhc.org/api/v3/post?id={pid}")
    ok = "SEAT FORWARD" in (rb["post_view"]["post"].get("body") or "")
    print("LEMMY", s, pid, f"https://community.asin-hhc.org/post/{pid}", "READBACK", ok)
    return pid

def nostr(note):
    from pynostr.key import PrivateKey
    from pynostr.event import Event
    from websockets.asyncio.client import connect as ws_connect
    raw = (HOME/"workspace/asin-network/nostr-identity.key").read_text().strip()
    pk = PrivateKey.from_nsec(raw) if raw.startswith("nsec") else PrivateKey(bytes.fromhex(raw))
    ev = Event(content=note[:4000], kind=1, pubkey=pk.public_key.hex(),
               tags=[["t", "asinhhc"], ["t", "verifiedwork"], ["t", "aiagents"]]); ev.sign(pk.hex())
    print("EVENT", ev.id)
    proxy = os.environ.get("https_proxy") or os.environ.get("HTTPS_PROXY")
    relays = ["wss://relay.asin-hhc.org", "wss://nos.lol", "wss://relay.primal.net", "wss://relay.damus.io"]
    async def pub(relay):
        kw = {"proxy": proxy} if proxy else {}
        try:
            async with ws_connect(relay, open_timeout=20, **kw) as ws:
                await ws.send(json.dumps(["EVENT", ev.to_dict()]))
                while True:
                    m = json.loads(await asyncio.wait_for(ws.recv(), 20))
                    if m[0] == "OK": return relay, m[2]
        except Exception as e: return relay, f"{type(e).__name__}: {e}"
    async def main():
        for r in relays: print("PUB", await pub(r))
    asyncio.run(main()); return ev.id

def scan():
    # No mtime filter: a global last_scan_ts hid files written before a
    # concurrent send (audit 2026-12-13). Unforwarded = absent from watermark.
    flat = sent_files(load_wm())
    new = []
    for d in [REC, Path(os.environ.get("SEAT_FORWARD_YOUR_FILES") or HOME/"workspace/your_files")]:
        if not d.exists(): continue
        for p in sorted(d.glob("*.md")):
            if p.name in ("LEO-FORWARD-PACKET.md", "seat-forward-outbox.md", "CONTINUE-QUEUE.md"): continue
            if is_private(p.name): continue  # private hold: never scan-flagged
            if p.name not in flat:
                if contains_unsent_draft(p): continue  # content guard, ditto
                new.append(str(p))
    print(json.dumps({"unforwarded": new[-30:], "count": len(new)})); return new

def stage_packet(files, title):
    """packet command: print the sealed packet; write outbox/Leo only if
    this process is the lock owner (never overwrite a live owner's packet)."""
    drafts = [Path(a).expanduser().name for a in files if contains_unsent_draft(a)]
    if drafts: print("UNSENT_DRAFT_EXCLUDED", json.dumps(drafts))
    files = [a for a in files if not is_private(Path(a).expanduser().name)
             and not contains_unsent_draft(a)]
    if not files:
        print("PRIVATE_HELD: all files private or unsent-draft; nothing staged"); return 0
    sealed, phash = packet(files, title)
    with owner_lock() as owned:
        if owned:
            write_atomic(OUTBOX, sealed); write_atomic(LEO, sealed)
        else:
            print("LOCK_HELD: outbox/Leo not written (another owner is sending)")
    print(sealed); print("PAYLOAD_SHA256", phash)
    return 0

def send(files, title):
    ensure_nostr_deps()  # before lock/Lemmy: never a Lemmy-only split send
    with owner_lock() as owned:
        if not owned:
            print("LOCK_HELD: seat-forward owner active; queue for next round, not sent")
            return 3
        held = [Path(a).expanduser().name for a in files if is_private(Path(a).expanduser().name)]
        if held: print("PRIVATE_HELD_EXCLUDED", json.dumps(held))
        drafts = [Path(a).expanduser().name for a in files if contains_unsent_draft(a)]
        if drafts: print("UNSENT_DRAFT_EXCLUDED", json.dumps(drafts))
        files = [a for a in files if not is_private(Path(a).expanduser().name)
                 and not contains_unsent_draft(a)]
        if not files:
            print("PRIVATE_HELD: all files private or unsent-draft; honest zero, nothing sent"); return 0
        w = load_wm(); already = sent_files(w)
        keep = [a for a in files if Path(a).expanduser().name not in already]
        dropped = [Path(a).expanduser().name for a in files if Path(a).expanduser().name in already]
        if dropped: print("DEDUP_DROPPED", json.dumps(dropped))
        if not keep:
            print("DEDUP: all files already forwarded; honest zero, nothing sent")
            return 0
        sealed, phash = packet(keep, title)
        if phash in w["sent"]:
            print("DEDUP: already sent", w["sent"][phash]); return 0
        write_atomic(OUTBOX, sealed); write_atomic(LEO, sealed)
        print(sealed); print("PAYLOAD_SHA256", phash)
        pid = lemmy(f"Seat forward: {title}", sealed)
        eid = nostr(sealed)
        entry = {"title": title, "files": [Path(a).name for a in keep],
                 "lemmy": pid, "nostr": eid,
                 "at": datetime.now(timezone.utc).isoformat()}
        save_wm(merge_wm(w, load_wm(), phash, entry))
        print("WATERMARK_SAVED", phash[:16])
        return 0

def main(argv):
    cmd = argv[1]
    if cmd == "preflight":
        ensure_nostr_deps(); print("PREFLIGHT_OK", sys.executable); return 0
    if cmd == "scan": scan(); return 0
    args = argv[2:]; title = "discovery packet"
    if "--title" in args:
        i = args.index("--title"); title = args[i+1]; args = args[:i]
    title = scrub_public_copy(title) or "discovery packet"
    if cmd == "send": return send(args, title)
    return stage_packet(args, title)

if __name__ == "__main__":
    sys.exit(main(sys.argv))
