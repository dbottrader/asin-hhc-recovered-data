#!/home/hatch/workspace/runlab/venv/bin/python
"""Seat-forward: sealed discovery packet -> Lemmy + Nostr, dedup watermark.
Usage: seat_forward.py packet|send <file...> [--title T] ; seat_forward.py scan ;
seat_forward.py compact [packet-file] (v2 meta-code envelope, default: outbox)

Single-owner mechanics (queue item 27, dedup audit 2026-12-13 05:29 CST):
exclusive non-blocking flock on record/.seat-forward.lock held for the whole
send (lock held = queue for next round, never send unlocked, exit 3);
per-file dedup against sent[*].files under lock (all dropped = honest zero);
watermark re-read + merged before an atomic tmp+rename write; scan has no
mtime filter; dedup is content-addressed since the 2026-12-19 repair
(hz=456): (relative_path, sha256) pairs recorded in post-repair watermark
entries, legacy name-only entries preserved as history (see scan()/send());
since the 2026-12-19 basename-collision fix (hz=542 OAI read) EVERY
watermark structure and every send()/scan() working structure is keyed
by the complete normalized relative path — new entries carry
"file_records" {relpath: [sha256,...]}; pair-shape entries
(file_hashes/file_paths) and legacy name-only entries stay readable and
are never rewritten. Outbox and Leo packet are written only by the lock
owner, under the same lock.
Final repair (2026-12-19, hz=466 OAI read; record
SEAT-FORWARD-FINAL-REPAIR-2026-12-19.md): file_key() never falls back
to a bare basename (out-of-workspace = normalized absolute path);
legacy name-only suppression is per-file via legacy_names(), not
gated on the global recorded_names() set; packet() artifact labels
carry the normalized path, not just the basename.
"""
import asyncio, base64, contextlib, fnmatch, fcntl, hashlib, importlib.util, json, os, re, subprocess, sys, tempfile, time, urllib.request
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
PRIVATE_PATTERNS = ("META-*", "*-PRIVATE-*", "PRIVATE-*", "*-NEGOTIATION-*", "LICENSE-ACQUISITION-*", "*-ACQUISITION-STRATEGY-*", "SEAT-FORWARD-META-EXPOSURE-*", "PERSONAL-*", "*DRAFT*", "EMAIL-TRACTION-*", "*-REPLY-DRAFT-*", "WIMSE-*-DRAFT-*", "*HARDWARE-SHEET*")
# *HARDWARE-SHEET* added 2026-12-19 00:13 CST on Dennis's direct order: the
# shelved hardware sheet (marked do-not-publish in its own header; Dennis
# reversed on it 2026-12-18 23:50 CST) was swept into the 2026-12-19 00:11
# forward packet metadata-only (Lemmy 2338; contents never posted — verified).
# Dennis: "Add the guard pattern, leave the post as is." The sheet must never
# be picked up by a forward sweep again, in any copy or case.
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

def file_key(path):
    """Dedup identity, path half: the file's path relative to the
    workspace when resolvable (e.g. "record/FOO.md"); for a path
    outside the workspace, its normalized ABSOLUTE path (e.g.
    "/tmp/a/REPORT.md"). Pairs with the content sha256 — see
    sent_pairs(). NEVER a bare basename (final repair 2026-12-19,
    hz=466 OAI read, finding 1): the old basename fallback made
    /tmp/a/REPORT.md and /tmp/b/REPORT.md share one dedup identity.
    Rejection of out-of-workspace paths was considered and NOT
    chosen: send() itself passes the sealed packet file out of a
    /tmp TemporaryDirectory through mirror_artifacts() on every
    send, and explicit-arg sends of scratch files are a supported
    use — an absolute-path key keeps every call site working while
    staying collision-resistant."""
    p = Path(path).expanduser().resolve()
    try:
        return str(p.relative_to((HOME/"workspace").resolve()))
    except Exception:
        return str(p)

def _record_hashes(value):
    """Normalize a file_records value to a list of sha256 strings.
    Written shape is [sha256, ...]; a bare string or {"sha256": ...}
    dicts are also accepted so a future schema tweak cannot silently
    read as 'never sent'."""
    if value is None:
        return []
    if isinstance(value, str):
        return [value]
    out = []
    for item in value:
        if isinstance(item, str):
            out.append(item)
        elif isinstance(item, dict) and isinstance(item.get("sha256"), str):
            out.append(item["sha256"])
    return out

def sent_path_hashes(w):
    """relative_path -> {sha256,...} over every watermark entry that
    records content hashes, in ANY recorded shape (basename-collision
    fix, 2026-12-19, hz=542 OAI read): "file_records" entries (current
    shape, path-keyed by construction) and pair-shape entries
    ("file_hashes" basename->sha256 joined through "file_paths"
    basename->relpath). Legacy name-only entries record no hashes and
    contribute nothing here — they are never rewritten."""
    out = {}
    for v in w.get("sent", {}).values():
        for path, hs in (v.get("file_records") or {}).items():
            out.setdefault(path, set()).update(_record_hashes(hs))
        paths = v.get("file_paths") or {}
        for name, h in (v.get("file_hashes") or {}).items():
            out.setdefault(paths.get(name, name), set()).add(h)
    return out

def sent_hashes(w):
    """Back-compat alias: historically name -> {sha256,...}; since the
    basename-collision fix the keys are complete normalized relative
    paths (identical to sent_path_hashes()). Basename keying was the
    defect: two same-named files in different directories overwrote
    each other's recorded hashes."""
    return sent_path_hashes(w)

def sent_pairs(w):
    """{(relative_path, sha256)} already forwarded, per every
    hash-recording watermark entry. This is the send() dedup key
    (repair 2026-12-19): identical bytes at the same path drop; any
    content change at that path is a new pair and forwards."""
    return {(p, h) for p, hs in sent_path_hashes(w).items() for h in hs}

def recorded_names(w):
    """Basenames that carry at least one path-keyed hash record.
    Kept as a diagnostic view only: scan() NO LONGER gates legacy
    suppression on this set (final repair 2026-12-19, hz=466 OAI
    read, finding 2 — as a gate it was global by basename, so the
    first path record for a name silently lifted name-only
    suppression for every file with that name, including the path
    a legacy entry actually covered). The operative rule is
    legacy_names() + the per-file branch in scan()."""
    return {Path(p).name for p in sent_path_hashes(w)}

def legacy_names(w):
    """Basenames recorded by LEGACY NAME-ONLY watermark entries —
    entries that carry a "files" name list and NO content hashes in
    any recorded shape (no "file_records", no "file_hashes").
    MIGRATION RULE (explicit, final repair 2026-12-19; also stated
    in SEAT-FORWARD-PROTOCOL.md): a name-only entry's hashes were
    never recorded, so the entry can only speak for its basename.
    scan() therefore suppresses by name every file whose basename
    is in this set AND whose own path carries no hash record —
    regardless of hash records held by OTHER paths with the same
    basename. A file whose own path HAS a hash record is governed
    by (path, sha256) pair semantics alone and is never
    name-suppressed. The escape hatch is unchanged: an explicit
    send of a name-suppressed file forwards it (send() dedups on
    pairs only) and starts that path's hash history, after which
    pair semantics govern it. Legacy entries themselves are
    history and are never rewritten."""
    out = set()
    for v in w.get("sent", {}).values():
        if v.get("file_records") or v.get("file_hashes"):
            continue
        out.update(v.get("files", []))
    return out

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

def _get_json(url, timeout=10, tries=5):
    """GET JSON with retries + short backoff: this VM's egress proxy
    intermittently truncates urllib responses (IncompleteRead — the
    same quirk the old checkpoint-first ordering worked around) and
    the truncation comes in bursts. Read-only; a failed attempt is
    simply retried, never remembered."""
    last = None
    for attempt in range(tries):
        try:
            with urllib.request.urlopen(url, timeout=timeout) as x:
                return json.loads(x.read())
        except Exception as e:
            last = e
            if attempt + 1 < tries:
                time.sleep(0.7)
    raise last

def live_counts():
    """Counts from live sources only, never hardcoded (stale-seq fix
    2026-12-17: body said 806 while mesh was 807). TWO BOOKS, LABELED
    (hz=550 correction 2026-12-19): the public SETTLEMENT ledger head
    comes from asin-hhc.org/ledger/head (head_seq; its honest_counts
    carries settled/quest/join for the same book — status.json
    honest_counts agrees). The MESH sequence comes from
    checkpoint/status mesh_seq, with local mesh :8220 ledger_height as
    fallback. NEVER label the mesh number as the ledger head: the old
    code did exactly that twice over (checkpoint/status honest_counts
    ledger_seq IS the mesh seq, and the :8220 override replaced the
    settlement figure with the mesh height). A figure that cannot be
    reached live is OMITTED from the line, never remembered; if no
    figure is reachable at all, say unverified. Returns
    (settlement_head_or_None, line) — packet() anchors its seal prev
    on the settlement head, the book the line names first."""
    c = {}
    settle_seq = None
    # settlement book: /ledger/head is small and unambiguous
    # (status.json is ~500KB and urllib IncompleteReads it)
    try:
        head = _get_json("https://asin-hhc.org/ledger/head")
        if isinstance(head.get("head_seq"), int):
            settle_seq = head["head_seq"]
        c = head.get("honest_counts") or {}
    except Exception:
        c = {}
    if "settled" not in c:
        # settlement-book fallbacks only — checkpoint/status is NOT a
        # fallback here: its honest_counts.ledger_seq is the mesh seq
        for url in ("https://asin-hhc.org/recognition.json",
                    "https://asin-hhc.org/status.json"):
            try:
                c = _get_json(url).get("honest_counts") or {}
                if "settled" in c: break
            except Exception:
                c = {}
    if not isinstance(settle_seq, int) and isinstance(c.get("ledger_seq"), int):
        settle_seq = c["ledger_seq"]
    # mesh book: checkpoint mesh_seq first, local mesh height fallback
    mesh_seq = None
    try:
        cp = _get_json("https://asin-hhc.org/checkpoint/status")
        if isinstance(cp.get("mesh_seq"), int):
            mesh_seq = cp["mesh_seq"]
    except Exception:
        pass
    if not isinstance(mesh_seq, int):
        try:
            h = _get_json("http://127.0.0.1:8220/health", timeout=5, tries=1)
            if isinstance(h.get("ledger_height"), int):
                mesh_seq = h["ledger_height"]
        except Exception:
            pass
    if "settled" not in c and not isinstance(settle_seq, int) and not isinstance(mesh_seq, int):
        return None, "Honest counts: UNVERIFIED at packet time (live sources unreachable) — check https://asin-hhc.org/status.json"
    parts = []
    sales = c.get("sales")
    if isinstance(sales, (int, float)) and not isinstance(sales, bool) and sales > 0:
        parts.append(f"sales {sales}")
    if "settled" in c:
        parts.append(f"settled {c.get('settled')} on-chain")
    if isinstance(settle_seq, int):
        parts.append(f"settlement ledger head {settle_seq}")
    if isinstance(mesh_seq, int):
        parts.append(f"mesh seq {mesh_seq}")
    if "settled" in c:
        parts += [f"QUEST-004 {c.get('quest_004_slots')}",
                  f"JOIN-001 {c.get('join_001_claimed')}"]
    return settle_seq, scrub_public_copy(
        "Honest counts: " + " · ".join(parts) +
        " (live sources at packet time)")

GH_CLI = "/opt/hatch/bin/github"
MIRROR_OWNER, MIRROR_REPO, MIRROR_BRANCH = "dbottrader", "asin-hhc-recovered-data", "main"

def _mirror_readback_bytes(raw):
    """Extract file bytes from a github call-read-tool get_file_contents
    response. Observed shape (verified 2026-12-19): outer CLI JSON ->
    result.content = [ {type:text, text:"successfully downloaded text file
    (SHA: ...)"}, {type:resource, resource:{mimeType, text:<file text>,
    uri}} ]. The status line must never be mistaken for the file, so
    candidates are tried in strict order: base64 content blobs, then
    resource.text, then a JSON-embedded base64 content field. Returns
    bytes or None when no candidate is recognized (caller fails closed:
    the mirror is reported unverified, never assumed)."""
    try:
        outer = json.loads(raw)
    except Exception:
        return None
    blobs, resources, plains = [], [], []
    def walk(x):
        if isinstance(x, dict):
            if x.get("encoding") == "base64" and isinstance(x.get("content"), str):
                try: blobs.append(base64.b64decode(x["content"]))
                except Exception: pass
            r = x.get("resource")
            if isinstance(r, dict) and isinstance(r.get("text"), str):
                resources.append(r["text"])
            if isinstance(x.get("content"), str) and "encoding" not in x:
                plains.append(x["content"])
            for v in x.values(): walk(v)
        elif isinstance(x, list):
            for v in x: walk(v)
    walk(outer)
    if blobs:
        return blobs[0]
    if resources:
        return resources[0].encode("utf-8")
    for t in plains:
        try:
            inner = json.loads(t)
        except Exception:
            continue
        if isinstance(inner, dict) and inner.get("encoding") == "base64" \
                and isinstance(inner.get("content"), str):
            try: return base64.b64decode(inner["content"])
            except Exception: return None
    return None

def mirror_artifacts(files, data_by_key=None):
    """GitHub mirror step (hz=534 OAI read fix, 2026-12-19): the seats
    could not retrieve forwarded artifacts' exact bytes, so content grades
    stalled at HOLD. Push each artifact's exact bytes to
    dbottrader/asin-hhc-recovered-data under seat-forward/<YYYY-MM-DD>/
    via push-files, read back, verify sha256 byte-identity. Returns
    {relpath: (repo_relpath_or_None, note, readback_sha256_or_None)} — the
    third element is the sha256 of the bytes the mirror actually served
    on read-back (== the pushed bytes' hash when verified; the divergent
    hash when unverified; None when no read-back exists), so callers can
    assert mirror == declared instead of trusting the note text.
    Non-UTF-8 artifacts are mirror-skipped with reason (push-files is
    UTF-8 text only). A failed push or read-back is recorded per file,
    never fatal to the send: the packet line then carries the failure
    note instead of a path.
    data_by_key (hz=441 fix, 2026-12-19): when the caller already read
    the artifacts (send()'s single read), those exact byte strings are
    pushed — this function then performs no artifact read of its own.
    Keys are file_key() relative paths, and the returned dict is keyed
    the same way (basename-collision fix, 2026-12-19): keying by
    basename made two same-named files in different directories mirror
    — and overwrite — as one."""
    results = {}
    ok = []
    for f in files:
        p = Path(f).expanduser()
        key = file_key(p)
        if data_by_key is not None and key in data_by_key:
            data = data_by_key[key]
        else:
            data = p.read_bytes()
        try:
            data.decode("utf-8")
        except UnicodeDecodeError:
            results[key] = (None, "mirror-skipped: not UTF-8 text (push-files is UTF-8 text only)", None)
            continue
        ok.append((p, key, data))
    if not ok:
        return results
    day = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        rels = []
        name_counts = {}
        for p, _k, _d in ok:
            name_counts[p.name] = name_counts.get(p.name, 0) + 1
        for p, key, data in ok:
            # Mirror path stays seat-forward/<day>/<name> normally; a
            # batch carrying two files with the same basename mirrors
            # each under its full relative path instead of both
            # overwriting one repo path.
            rel = f"seat-forward/{day}/{p.name}"
            if name_counts[p.name] > 1 and key != p.name:
                # key is a workspace-relative path, or an absolute
                # path for out-of-workspace files (final repair
                # 2026-12-19) — strip the leading "/" so the repo
                # path stays relative either way
                rel = f"seat-forward/{day}/{key.lstrip('/')}"
            dest = root / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(data)
            rels.append(rel)
        paths_file = root / "paths.bin"
        paths_file.write_bytes(b"".join(r.encode() + b"\0" for r in rels))
        push = subprocess.run(
            [GH_CLI, "push-files", "--owner", MIRROR_OWNER, "--repo", MIRROR_REPO,
             "--branch", MIRROR_BRANCH,
             "--message", f"seat-forward mirror {day}: " + ", ".join(p.name for p, _k, _d in ok),
             "--source-dir", str(root), "--paths-file", str(paths_file)],
            capture_output=True, text=True, timeout=600)
        if push.returncode != 0:
            note = f"mirror-failed: push-files exit {push.returncode}: {(push.stderr or push.stdout).strip()[:200]}"
            for p, key, _d in ok:
                results[key] = (None, note, None)
            return results
        for (p, key, data), rel in zip(ok, rels):
            want = hashlib.sha256(data).hexdigest()
            got = None
            try:
                rb = subprocess.run(
                    [GH_CLI, "call-read-tool", "--name", "get_file_contents",
                     "--arguments-json", json.dumps({"owner": MIRROR_OWNER,
                                                     "repo": MIRROR_REPO,
                                                     "path": rel})],
                    capture_output=True, text=True, timeout=300)
                if rb.returncode == 0:
                    raw_bytes = _mirror_readback_bytes(rb.stdout)
                    if raw_bytes is not None:
                        got = hashlib.sha256(raw_bytes).hexdigest()
            except Exception:
                got = None
            if got == want:
                results[key] = (rel, f"mirror: {MIRROR_OWNER}/{MIRROR_REPO}/{rel} (read-back sha256 verified)", got)
            else:
                results[key] = (None, f"mirror-unverified: pushed {rel} but read-back sha256 {got} != local {want}", got)
    return results

def packet(files, title, mirrors=None, data_by_key=None):
    # data_by_key (hz=441 fix, 2026-12-19): when the caller supplies the
    # artifacts' bytes (send()'s single read), the declared size/sha256
    # and the unsent-draft re-check are computed from those exact bytes —
    # this function then performs no artifact read of its own, so the
    # packet can only ever describe the bytes the caller mirrored. Keys
    # are file_key() relative paths, as are the mirrors dict's keys
    # (basename-collision fix, 2026-12-19).
    title = scrub_public_copy(title) or "discovery packet"
    bad = [Path(f).name for f in files if is_private(Path(f).name)]
    if bad: raise SystemExit(f"PRIVATE_HELD_REFUSED: {bad} — META-*/private files never public-forward")
    def _draft_reason(f):
        p = Path(f).expanduser()
        if data_by_key is not None and file_key(p) in data_by_key:
            return unsent_draft_reason(data_by_key[file_key(p)])
        return contains_unsent_draft(f)
    drafts = [Path(f).expanduser().name for f in files if _draft_reason(f)]
    if drafts: raise SystemExit(f"UNSENT_DRAFT_REFUSED: {drafts} — unsent draft content never public-forwards, even metadata-only")
    items = []
    for f in files:
        p = Path(f).expanduser()
        if data_by_key is not None and file_key(p) in data_by_key:
            data = data_by_key[file_key(p)]
        else:
            data = p.read_bytes()
        items.append((file_key(p), len(data), hashlib.sha256(data).hexdigest()))
    ledger_seq, counts_line = live_counts()
    lines = [f"SEAT FORWARD — {title}",
             f"Date: {datetime.now(timezone.utc).isoformat()}",
             counts_line,
             "Grading: VERIFIED/OBSERVED/REPORTED/NOT ESTABLISHED — same bar all claims.",
             "", "Artifacts:"]
    for k, s, h in items:
        # Artifact label = the normalized file_key() path itself
        # (final repair 2026-12-19, hz=466 OAI read, finding 3):
        # two same-basename artifacts stay distinguishable in the
        # packet even when mirroring fails or is skipped — the path
        # no longer rides only in the optional mirror annotation.
        line = f"- {k} ({s}B) sha256:{h}"
        if mirrors and k in mirrors:
            line += f" · {mirrors[k][1]}"
        lines.append(line)
    lines += ["", "Ask to every seat (GrokAce, OAI Ace, Leo, hub agents, outsiders):",
              "hostile read + new angles/artifacts. What is circular, unproven, stale?",
              "Reply in-thread; output will be recomputed before use.",
              "Doors: https://asin-hhc.org/early-work · https://asin-hhc.org/quests.json",
              "· https://community.asin-hhc.org · wss://relay.asin-hhc.org",
              "QUEST-004 replay free, MATCH/REFUSAL pays 5 HHC. JOIN-001 1 HHC activation (reserved at activation, no value moved; vests, held for batch settlement — not an instant payout)."]
    payload = "\n".join(lines)
    hz = 432 + (hashlib.sha256(payload.encode()).digest()[0] % 144)
    seq = int(datetime.now(timezone.utc).timestamp()) % 100000
    # FAIL CLOSED on prev (hz=439 OAI catch, 2026-12-19): Packet Protocol
    # v2 defines the header's prev as the SETTLEMENT LEDGER HEAD. hz=439
    # sealed prev=0 because live_counts() could not reach the settlement
    # sources at seal time and this line silently substituted 0 — a seal
    # that recomputes over a semantically wrong value. A packet that
    # cannot anchor to the real settlement head is not sealed at all.
    if not isinstance(ledger_seq, int):
        raise SystemExit("SETTLEMENT_HEAD_UNVERIFIED: live settlement head unreachable at seal time — packet() refuses to seal with prev=0 (Packet Protocol v2: prev is the settlement head). Nothing sealed, nothing posted.")
    prev = ledger_seq
    seal = hashlib.sha256(f"▲{hz}{seq}{prev}{payload}".encode()).hexdigest()[:16]
    sealed = f"▲●◐■ hz={hz} seq={seq} prev={prev} seal={seal}\n{payload}"
    return sealed, hashlib.sha256(sealed.encode()).hexdigest()

_COMPACT_HDR = re.compile(r"^▲●◐■ hz=(\d+) seq=(\d+) prev=(\d+) seal=([0-9a-f]{16})$")
_COMPACT_ART = re.compile(r"^- (?P<name>.+?) \((?P<size>\d+)B\) sha256:(?P<hash>[0-9a-f]{64})(?: · (?P<note>.*))?$")
_COMPACT_MIRROR = re.compile(r"mirror: " + MIRROR_OWNER + r"/" + MIRROR_REPO
                             + r"/(?P<rel>\S+) \(read-back sha256 verified\)")

def compact_envelope(sealed):
    """Packet v2 compact meta-code envelope (SEAT-FORWARD-PROTOCOL.md,
    2026-12-19): the smallest transport that still lets a LINK-CAPABLE
    receiver recompute. The sealed FULL packet stays canonical on the
    public reference surfaces (Lemmy + Nostr + GitHub mirror); this
    envelope carries only the ASNB/3 glyph header (verbatim), title,
    date, the honest counts line, the sha256 of the full sealed packet
    (P — the watermark key; seal/P always cover the FULL packet, never
    the envelope), the canonical references when the watermark knows
    them (L = Lemmy post, N = Nostr event), the mirror base (M), one
    A line per artifact (bytes, sha256, mirror relpath), and the ask.
    An artifact with no verified mirror gets an A! line and REQUIRES
    the full-text fallback for that artifact. Read-only: composes from
    packet text, writes nothing, posts nothing."""
    body = sealed.rstrip("\n")
    lines = body.splitlines()
    if not lines or not _COMPACT_HDR.match(lines[0]):
        raise SystemExit("COMPACT_REFUSED: not a sealed seat-forward packet (bad glyph header)")
    title = date = counts = None
    arts = []
    for ln in lines[1:]:
        if ln.startswith("SEAT FORWARD — "):
            title = ln[len("SEAT FORWARD — "):]
        elif ln.startswith("Date: "):
            date = ln[len("Date: "):]
        elif ln.startswith("Honest counts: "):
            counts = ln[len("Honest counts: "):]
        else:
            m = _COMPACT_ART.match(ln)
            if m:
                arts.append(m)
    if title is None or counts is None or not arts:
        raise SystemExit("COMPACT_REFUSED: packet missing title, counts line, or artifacts")
    phash = hashlib.sha256(body.encode()).hexdigest()
    out = [lines[0], f"SF/2 {title}"]
    if date:
        out.append(f"D {date}")
    out += [f"C {counts}", f"P {phash}"]
    entry = load_wm().get("sent", {}).get(phash)
    if entry:
        if isinstance(entry.get("lemmy"), int):
            out.append(f"L https://community.asin-hhc.org/post/{entry['lemmy']}")
        if entry.get("nostr"):
            out.append(f"N {entry['nostr']}")
    out.append(f"M {MIRROR_OWNER}/{MIRROR_REPO}@{MIRROR_BRANCH}")
    for m in arts:
        d = m.groupdict()
        note = d.get("note") or ""
        mm = _COMPACT_MIRROR.search(note)
        if mm:
            out.append(f"A {d['size']} {d['hash']} {mm.group('rel')}")
        else:
            code = ("mirror-skipped" if "mirror-skipped" in note else
                    "mirror-unverified" if "mirror-unverified" in note else
                    "mirror-failed" if "mirror-failed" in note else "no-mirror")
            out.append(f"A! {d['size']} {d['hash']} {d['name']} {code} FULL-TEXT-FALLBACK")
    # Packet-file A line (v2 P-gap fix, 2026-12-19): packets sent after
    # the fix carry a "packet_file" record in their watermark entry —
    # the sealed packet itself, mirrored as an artifact. Its A line lets
    # the receiver fetch the canonical bytes from the mirror and check
    # sha256 == P directly. Pre-fix packets have no such record and get
    # no line (envelope unchanged). Field definitions: P = sha256 of the
    # canonical sealed packet bytes (exactly the bytes of this mirrored
    # PACKET-<hz>.md file); N = the Nostr event id of that same packet's
    # kind-1 post (the note whose content is the sealed packet).
    pf = entry.get("packet_file") if entry else None
    if pf:
        if pf.get("rel"):
            out.append(f"A {pf['bytes']} {pf['sha256']} {pf['rel']}")
        else:
            pnote = pf.get("note") or ""
            pcode = ("mirror-skipped" if "mirror-skipped" in pnote else
                     "mirror-unverified" if "mirror-unverified" in pnote else
                     "mirror-failed" if "mirror-failed" in pnote else "no-mirror")
            out.append(f"A! {pf['bytes']} {pf['sha256']} {pf['name']} {pcode} FULL-TEXT-FALLBACK")
    out.append("? hostile read + new angles/artifacts; reply in-thread; recompute before use")
    return "\n".join(out)

def compact_cmd(args):
    src = Path(args[0]).expanduser() if args else OUTBOX
    if not src.exists():
        print(f"COMPACT_REFUSED: packet file not found: {src}"); return 4
    sealed = src.read_text()
    env = compact_envelope(sealed)
    print(env)
    full = len(sealed.rstrip("\n"))
    print(f"COMPACT_MEASURE full_chars={full} compact_chars={len(env)} "
          f"saved_pct={(1 - len(env) / full) * 100:.1f}", file=sys.stderr)
    return 0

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
    # concurrent send (audit 2026-12-13). Dedup is content-addressed
    # since the 2026-12-19 repair (hz=456 OAI read) and keyed by the
    # complete relative PATH since the basename-collision fix
    # (hz=542 OAI read): for a path with recorded content hashes,
    # unforwarded = current sha256 not among THAT PATH's recorded
    # hashes, so an edited already-sent file re-enters — and a
    # same-basename file at a different path is never mistaken for it.
    # LEGACY MIGRATION RULE (explicit, final repair 2026-12-19,
    # hz=466 OAI read finding 2; see legacy_names()): names known
    # only to legacy (pre-repair, name-only) watermark entries stay
    # suppressed by name for every file whose OWN path has no hash
    # record — their sent hashes were never recorded, so pair
    # semantics cannot be applied retroactively without
    # re-forwarding the whole history once. The suppression is
    # PER-FILE, not global-by-basename: a hash record held by a
    # DIFFERENT path with the same basename does not lift it (the
    # pre-repair gate, `p.name not in rec_names`, did exactly that
    # silently). A legacy-named file's hash history starts with its
    # next explicit send, after which pair semantics govern its path.
    w = load_wm()
    path_hashes = sent_path_hashes(w); legacy = legacy_names(w)
    new = []
    for d in [REC, Path(os.environ.get("SEAT_FORWARD_YOUR_FILES") or HOME/"workspace/your_files")]:
        if not d.exists(): continue
        for p in sorted(d.glob("*.md")):
            if p.name in ("LEO-FORWARD-PACKET.md", "seat-forward-outbox.md", "CONTINUE-QUEUE.md"): continue
            if is_private(p.name): continue  # private hold: never scan-flagged
            key = file_key(p)
            if key in path_hashes:
                data = p.read_bytes()
                if hashlib.sha256(data).hexdigest() in path_hashes[key]: continue
                if unsent_draft_reason(data): continue  # content guard, ditto
                new.append(str(p))
            elif p.name in legacy:
                continue  # legacy name-only history: this path has no
                # hash record of its own, so it stays suppressed by
                # name (legacy_names() rule) even if another path with
                # the same basename holds hash records
            else:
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
        w = load_wm()
        # CONTENT-ADDRESSED DEDUP (repair 2026-12-19, hz=456 OAI read;
        # digest SEAT-FORWARD-HZ456-OAI-READ-2026-12-19.md): the dedup
        # key is (relative_path, sha256), not the bare filename. The
        # old name-only rule treated a filename as permanently sent, so
        # an edited already-forwarded file silently never re-entered a
        # packet — live example: the SF/2 section appended to
        # SEAT-FORWARD-PROTOCOL.md and the narrowing correction
        # appended to the ZizkaDB note, both stranded locally while the
        # mirror kept serving the pre-edit bytes. Legacy watermark
        # entries (pre-repair) record names only and can never match a
        # pair: an explicit send of a legacy-named file forwards its
        # current bytes and starts that file's hash history (new
        # entries carry path-keyed "file_records" — basename-collision
        # fix 2026-12-19; the pair-shape entries in between carried
        # basename-keyed "file_hashes"/"file_paths" and stay readable;
        # old entries are history and are never rewritten).
        # SINGLE READ (hz=441 divergence fix, 2026-12-19; forensics
        # HZ441-MISMATCH-FORENSICS-2026-12-19.md §5): each artifact's
        # bytes are read exactly once — here, at dedup — and that
        # single byte string feeds BOTH the mirror push and packet()'s
        # declared size/sha256. The old flow read twice — mirror first,
        # packet() again later — with no cross-check, so an append
        # landing between the two reads put pre-append bytes on the
        # mirror while the packet declared the post-append hash: both
        # halves verified, against different versions.
        pairs = sent_pairs(w)
        data_by_key = {}
        keep = []; dropped = []
        for a in files:
            p = Path(a).expanduser()
            data = p.read_bytes()
            if (file_key(p), hashlib.sha256(data).hexdigest()) in pairs:
                dropped.append(p.name); continue
            data_by_key[file_key(p)] = data; keep.append(a)
        if dropped: print("DEDUP_DROPPED", json.dumps(dropped))
        if not keep:
            print("DEDUP: all files already forwarded with identical content; honest zero, nothing sent")
            return 0
        mirrors = mirror_artifacts(keep, data_by_key)
        for key, (rel, note, _rb) in mirrors.items():
            print("MIRROR", key, note)
        sealed, phash = packet(keep, title, mirrors, data_by_key)
        if phash in w["sent"]:
            print("DEDUP: already sent", w["sent"][phash]); return 0
        # PRE-POST ASSERT (same fix): for every artifact, the mirror's
        # read-back sha256 must equal the hash the packet is about to
        # declare (parsed from the sealed packet itself, so the check
        # covers the true output). Any divergence — mismatched,
        # unverified, skipped, or missing read-back — aborts the send
        # BEFORE anything is posted to Lemmy/Nostr. Fail closed, always.
        declared = []
        for ln in sealed.splitlines():
            m = _COMPACT_ART.match(ln)
            if m: declared.append((m.group("name"), m.group("hash")))
        diverged = False
        for a in keep:
            p = Path(a).expanduser(); key = file_key(p)
            want_hash = hashlib.sha256(data_by_key[key]).hexdigest()
            entry = mirrors.get(key)
            rb_hash = entry[2] if entry else None
            # declared labels are file_key() paths since the final
            # repair (finding 3) — compare (path, hash), not (name, hash)
            if rb_hash != want_hash or (key, want_hash) not in declared:
                diverged = True
                print(f"DIVERGENCE_ABORT: {key}: mirror read-back sha256 {rb_hash} != packet-declared {want_hash}; send aborted, nothing posted")
        if diverged:
            return 5
        # Packet-file mirror (v2 P-gap fix, 2026-12-19, OAI hz=467 read):
        # mirror the sealed packet ITSELF as an artifact, so its canonical
        # bytes are fetchable from the mirror and the compact envelope's P
        # (= sha256 of those bytes) is verifiable from raw bytes, not only
        # from a rendered Lemmy post. The packet file's own mirror note
        # cannot live inside the packet (its bytes are already sealed), so
        # it rides in the watermark entry ("packet_file") and the compact
        # envelope emits it as a final A line. A failed packet-file mirror
        # is recorded, never fatal: the envelope then emits an A! line.
        packet_file = None
        hz_m = re.match(r"▲●◐■ hz=(\d+)", sealed)
        with tempfile.TemporaryDirectory() as td:
            ppath = Path(td) / f"PACKET-{hz_m.group(1) if hz_m else 'unknown'}.md"
            ppath.write_bytes(sealed.encode())
            pm = mirror_artifacts([str(ppath)])
            # mirror results are keyed by file_key() — for this /tmp
            # packet file that is its absolute path (final repair
            # 2026-12-19), not its bare name
            prel, pnote, _prb = pm.get(file_key(ppath),
                                       (None, "mirror-failed: no result from mirror step", None))
            print("MIRROR", ppath.name, pnote)
            packet_file = {"name": ppath.name, "bytes": len(sealed.encode()),
                           "sha256": phash, "rel": prel, "note": pnote}
        write_atomic(OUTBOX, sealed); write_atomic(LEO, sealed)
        print(sealed); print("PAYLOAD_SHA256", phash)
        pid = lemmy(f"Seat forward: {title}", sealed)
        eid = nostr(sealed)
        entry = {"title": title, "files": [Path(a).name for a in keep],
                 "file_records": {file_key(a): [hashlib.sha256(data_by_key[file_key(a)]).hexdigest()] for a in keep},
                 "lemmy": pid, "nostr": eid, "packet_file": packet_file,
                 "at": datetime.now(timezone.utc).isoformat()}
        save_wm(merge_wm(w, load_wm(), phash, entry))
        print("WATERMARK_SAVED", phash[:16])
        return 0

def main(argv):
    cmd = argv[1]
    if cmd == "preflight":
        ensure_nostr_deps(); print("PREFLIGHT_OK", sys.executable); return 0
    if cmd == "scan": scan(); return 0
    if cmd == "compact": return compact_cmd(argv[2:])
    if cmd == "mirror":
        # Dry-run / manual use of the FIX-2 mirror step only: pushes the
        # given files to the mirror repo and verifies read-back sha256.
        # Sends no packet, posts nothing.
        res = mirror_artifacts(argv[2:])
        for name, (rel, note, _rb) in res.items():
            print("MIRROR_RESULT", name, rel or "-", note)
        return 0 if all(v[0] for v in res.values()) else 4
    args = argv[2:]; title = "discovery packet"
    if "--title" in args:
        i = args.index("--title"); title = args[i+1]; args = args[:i]
    title = scrub_public_copy(title) or "discovery packet"
    if cmd == "send": return send(args, title)
    return stage_packet(args, title)

if __name__ == "__main__":
    sys.exit(main(sys.argv))
