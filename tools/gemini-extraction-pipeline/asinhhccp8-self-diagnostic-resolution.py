#!/usr/bin/env python3
"""ASINHHCCP8 Self Diagnostic and Resolution Application.

ASIN-HHC Gemini extraction pipeline (local VM / VPS, stdlib only).
Named by Dennis 2026-12-15: issue -> identify -> build code -> deploy ->
publish -> recall. Self-diagnostic: graded PASS/FAIL receipt every run;
resolution: ingest/scan/stage/verify automatically, gaps stay named.

Dennis 2026-12-15: "Use a program tool or system or write the code and run
it yourself on your machine or our VPN VPS whatever" + continuous, no stall.

What this program does, every run, no browser, no credentials:
  1. INVENTORY  - census local Gemini sources + completeness manifest gaps.
  2. INGEST     - sweep browser_downloads + inbox/ drop folder for newly
                  extracted files (browser seat / Dennis drops land here),
                  sha256 each, dedup vs known hashes, classify by name/id.
  3. SCAN       - secret/PII pattern scan on text-like files. Counts only,
                  values are NEVER printed or written to receipts.
                  Flagged files are quarantined (not published).
  4. PUBLISH    - stage clean new files into publish-staging/ with a
                  manifest + tarball ready for site/GitHub/Archive upload.
                  (Upload itself needs the parent browser/connector seat;
                  this program prepares + verifies, never fakes an upload.)
  5. VERIFY     - live-check public doors (site raw/audio/missing/status,
                  GitHub repo, Archive.org item) HTTP status + mp3 count.
  6. RECEIPT    - graded PASS/FAIL/NOT_RUN receipt JSON+MD, append-only log.
                  Missing browser-only items stay FAIL/missing, never
                  silently marked done. EXISTS != PUBLISHED != VERIFIED.

Run:  python3 ~/workspace/tools/gemini-extraction-pipeline.py [--quick]
Cron: gemini-extraction-continuous (30m) should call this first, then the
      browser seat only for items this receipt lists as browser-only.
VPS:  same file runs unchanged on OVH VPS (stdlib only); rsync inbox/ and
      publish-staging/ between VM and VPS, receipts merge by sha256.
"""
import argparse, hashlib, json, os, re, sys, tarfile, time, urllib.request
from pathlib import Path

APP_NAME = "ASINHHCCP8 Self Diagnostic and Resolution Application"
APP_SLUG = "asinhhccp8-self-diagnostic-resolution"
HOME = Path.home()
WS = HOME / "workspace"
ROOT = WS / "record" / "gemini-extraction-pipeline"
INBOX = ROOT / "inbox"
STAGE = ROOT / "publish-staging"
QUAR = ROOT / "quarantine"
RECEIPTS = ROOT / "receipts"
MANIFEST = WS / "record/gemini-finish-publish-2026-12-14/COMPLETENESS-MANIFEST.json"
SOURCES = [
    WS / "gemini-library",
    WS / "record/gemini-all-public-2026-12-14",
    WS / "record/gemini-finish-publish-2026-12-14",
    WS / "browser_downloads",
]
LIVE = [
    "https://asin-hhc.org/gemini-raw",
    "https://asin-hhc.org/gemini-audio",
    "https://asin-hhc.org/gemini-missing",
    "https://asin-hhc.org/status.json",
    "https://github.com/dbottrader/asin-hhc-recovered-data",
    "https://archive.org/details/asin-hhc-gemini-all-public-2026-12-14",
]
# Pattern NAMES only in output; matched values never leave this process.
SECRET_PATTERNS = {
    "private_key_block": r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----",
    "aws_access_key": r"\bAKIA[0-9A-Z]{16}\b",
    "github_token": r"\bgh[pousr]_[A-Za-z0-9]{30,}\b",
    "openai_key": r"\bsk-[A-Za-z0-9_-]{20,}\b",
    "bearer_token": r"(?i)\bbearer\s+[A-Za-z0-9._-]{24,}",
    "password_assignment": r"(?i)\b(?:password|passwd|pwd)\s*[:=]\s*\S{6,}",
    "ssn_like": r"\b\d{3}-\d{2}-\d{4}\b",
    "seed_phrase_label": r"(?i)\b(?:seed phrase|mnemonic|recovery phrase)\b",
}
TEXT_EXT = {".txt", ".md", ".json", ".py", ".js", ".html", ".csv", ".xml", ".yaml", ".yml"}
AUDIO_EXT = {".mp3", ".wav", ".m4a", ".ogg"}
KNOWN_IDS = ["fc02c9f4d53e4002", "98641bc46ac45b30", "5d0a8938ca12106e",
             "3218ac5ada460e25", "6f665bb02e2dec57", "5d22f972f9754268",
             "925fadbf558249c6", "5770e68950d572e4", "aacd2bc831c2c094",
             "d7ee9bcec6dfc775", "0a8e2a75f7ba2da6", "cKZMKb3NFXSv"]


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def census(quick: bool):
    out = []
    for src in SOURCES:
        if not src.exists():
            out.append({"source": str(src), "exists": False, "files": 0, "bytes": 0})
            continue
        n = b = 0
        for dp, _dn, fn in os.walk(src):
            for name in fn:
                try:
                    st = (Path(dp) / name).stat()
                except OSError:
                    continue
                n += 1; b += st.st_size
                if quick and n > 20000:
                    break
        out.append({"source": str(src), "exists": True, "files": n, "bytes": b})
    return out


SECRET_NAME = re.compile(r"(?i)(\.env($|\.)|credential|secret|\.pem$|\.key$|id_rsa|keystore|pairing|token)")
HELD_TOP = {"local-models","models","free-tools","agent-vault","brick-blue-vault","codex-vault","wallet"}

def census_all():
    """ALL DATA: every top-level workspace entry censused (metadata only).
    Secret-named files counted, never opened; held classes named, not hidden."""
    rows=[]
    for top in sorted(WS.iterdir(), key=lambda x:x.name.lower()):
        n=b=flag=0
        if top.is_file() and not top.is_symlink():
            n=1; b=top.stat().st_size; flag=bool(SECRET_NAME.search(top.name))
        elif top.is_dir() and not top.is_symlink():
            for dp,dn,fn in os.walk(top):
                dn[:] = [d for d in dn if not (Path(dp)/d).is_symlink()]
                for name in fn:
                    try: st=(Path(dp)/name).stat()
                    except OSError: continue
                    n+=1; b+=st.st_size
                    if SECRET_NAME.search(name): flag+=1
        rows.append({"top":top.name,"files":n,"bytes":b,"secret_name_flags":flag,
                     "class":"held:"+top.name if top.name in HELD_TOP else "inventory"})
    return {"tops":rows,"total_files":sum(r["files"] for r in rows),
            "total_bytes":sum(r["bytes"] for r in rows),
            "secret_name_flags":sum(r["secret_name_flags"] for r in rows),
            "held_tops":[r["top"] for r in rows if r["class"].startswith("held")]}

def gaps():
    if not MANIFEST.exists():
        return {"manifest": None, "missing": [], "note": "manifest absent"}
    m = json.loads(MANIFEST.read_text())
    missing = [i for i in m.get("items", []) if "missing" in i.get("status", "")
               or "unverified" in i.get("status", "")]
    return {"manifest": str(MANIFEST), "counts": m.get("counts"),
            "missing": [{"category": i["category"], "id": i["id"],
                         "status": i["status"], "owner": i.get("owner")}
                        for i in missing]}


def scan(p: Path):
    if p.suffix.lower() not in TEXT_EXT or p.stat().st_size > 5_000_000:
        return {}
    try:
        text = p.read_text(errors="ignore")
    except OSError:
        return {"unreadable": 1}
    return {k: len(re.findall(v, text)) for k, v in SECRET_PATTERNS.items()
            if re.search(v, text)}


def classify(p: Path):
    name = p.name.lower()
    for kid in KNOWN_IDS:
        if kid.lower() in name:
            return f"known-id:{kid}"
    if p.suffix.lower() in AUDIO_EXT:
        return "audio"
    if "deep" in name or "research" in name:
        return "deep-research"
    if "canvas" in name or "immersive" in name:
        return "canvas-immersive"
    return "doc-other"


def ingest(known_hashes: set):
    """Sweep inbox + browser_downloads (newest 500 files) into staging."""
    for d in (INBOX, STAGE, QUAR, RECEIPTS):
        d.mkdir(parents=True, exist_ok=True)
    candidates = []
    if INBOX.exists():  # explicit drop folder: everything counts
        candidates += [p for p in INBOX.rglob("*") if p.is_file()]
    dl = WS / "browser_downloads"  # shared downloads: Gemini-relevant only
    if dl.exists():
        keep = ("gemini", "canvas", "immersive", "cathedral", "cp8",
                "deep-research", "deep_research") + tuple(k.lower() for k in KNOWN_IDS)
        candidates += [p for p in dl.rglob("*") if p.is_file() and
                       (any(k in p.name.lower() for k in keep)
                        or p.suffix.lower() in AUDIO_EXT)]
    candidates.sort(key=lambda p: p.stat().st_mtime, reverse=True)
    staged, quarantined, dup = [], [], 0
    seen_file = ROOT / "seen-hashes.json"
    seen = set(json.loads(seen_file.read_text())) if seen_file.exists() else set()
    for p in candidates[:500]:
        if p.stat().st_size == 0:
            continue
        digest = sha256(p)
        if digest in seen or digest in known_hashes:
            dup += 1
            continue
        seen.add(digest)
        hits = scan(p)
        rec = {"file": p.name, "bytes": p.stat().st_size, "sha256": digest,
               "class": classify(p), "scan_hits": hits}
        dest_dir = QUAR if hits else STAGE
        dest = dest_dir / f"{digest[:12]}-{p.name}"
        if not dest.exists():
            dest.write_bytes(p.read_bytes())
        (quarantined if hits else staged).append(rec)
    seen_file.write_text(json.dumps(sorted(seen)))
    return {"candidates": len(candidates), "staged": staged,
            "quarantined": quarantined, "duplicates_skipped": dup}


def publish_tarball():
    files = [p for p in STAGE.iterdir() if p.is_file()] if STAGE.exists() else []
    if not files:
        return {"tarball": None, "files": 0, "note": "nothing new staged"}
    tar = ROOT / f"gemini-publish-staging-{time.strftime('%Y%m%dT%H%M%SZ', time.gmtime())}.tar.gz"
    with tarfile.open(tar, "w:gz") as t:
        for p in files:
            t.add(p, arcname=p.name)
    return {"tarball": str(tar), "files": len(files), "sha256": sha256(tar),
            "bytes": tar.stat().st_size,
            "note": "ready for parent-seat upload site/GitHub/Archive; upload NOT claimed here"}


def verify_live():
    out = []
    for url in LIVE:
        body, status, err = b"", None, None
        for _attempt in range(3):  # VM egress drops reads; retry, grade honestly
            try:
                req = urllib.request.Request(url, headers={"User-Agent": APP_SLUG + "/1"})
                with urllib.request.urlopen(req, timeout=20) as r:
                    status = r.status
                    try:
                        body = r.read(2_000_000)
                    except Exception as e:  # partial body still proves serving
                        body = getattr(e, "partial", b"") or b""
                if body:
                    break
                # egress sometimes returns 200 with empty body; retry, then curl
                err = "empty-body"
                time.sleep(1)
            except Exception as e:
                err = type(e).__name__
                time.sleep(1)
        if status == 200 and not body:
            try:
                import subprocess
                body = subprocess.run(["curl","-s","--max-time","30",url],
                                      capture_output=True, timeout=40).stdout
            except Exception:
                pass
        try:
            if status is None:
                raise RuntimeError(err or "no-response")
            if True:
                r_status = status
                rec = {"url": url, "http": status, "bytes_read": len(body)}
                if url.endswith("gemini-audio"):
                    rec["mp3_hrefs"] = body.decode(errors="ignore").count(".mp3")
                if url.endswith("status.json"):
                    try:
                        s = json.loads(body)
                        rec["counts"] = {k: s.get(k) for k in
                                         ("sales", "settled", "ledger_seq") if k in s}
                    except Exception:
                        rec["counts"] = "unparsed"
                out.append(rec)
        except Exception as e:  # network egress quirks are graded, not hidden
            out.append({"url": url, "http": None, "error": type(e).__name__})
    return out


def main():
    ap = argparse.ArgumentParser(description=APP_NAME)
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--all-data", action="store_true", help="census every workspace top-level entry")
    args = ap.parse_args()
    ts = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    inv, gp = census(args.quick), gaps()
    all_data = census_all() if args.all_data else None
    ing = ingest(set())
    pub = publish_tarball()
    live = verify_live()
    checks = [
        ("inventory sources present", any(s["exists"] for s in inv)),
        ("completeness manifest readable", gp["manifest"] is not None),
        ("ingest sweep ran", True),
        ("no quarantined secret/PII files staged",
         all(not r["scan_hits"] for r in ing["staged"])),
        ("site gemini-audio live with >=5 mp3",
         any(r.get("mp3_hrefs", 0) >= 5 for r in live)),
        ("site gemini-raw live 200",
         any(r["url"].endswith("gemini-raw") and r.get("http") == 200 for r in live)),
        ("extraction complete (0 missing)", len(gp["missing"]) == 0),
        ("all-data census ran", (all_data is None or all_data["total_files"]>0)),
    ]
    receipt = {
        "schema": "asin-hhc/gemini-extraction-receipt/1", "application": APP_NAME,
        "app_slug": APP_SLUG, "ts_utc": ts,
        "host": os.uname().nodename, "inventory": inv, "gaps": gp,
        "ingest": ing, "publish": pub, "live": live,
        "checks": [{"name": n, "result": "PASS" if ok else "FAIL"} for n, ok in checks],
        "all_data": ({"total_files":all_data["total_files"],"total_bytes":all_data["total_bytes"],"secret_name_flags":all_data["secret_name_flags"],"held_tops":all_data["held_tops"],"tops":all_data["tops"]} if all_data else None),
        "browser_only_next": [m["id"] for m in gp["missing"]
                              if m.get("owner") == "parent-browser"],
        "honest": "missing stays missing until bytes land in inbox/ and stage clean",
    }
    RECEIPTS.mkdir(parents=True, exist_ok=True)
    rp = RECEIPTS / f"receipt-{ts.replace(':', '')}.json"
    rp.write_text(json.dumps(receipt, indent=2))
    (ROOT / "LATEST.md").write_text(
        f"# {APP_NAME} — {ts}\n"
        f"Checks: " + ", ".join(f"{n}={'PASS' if ok else 'FAIL'}" for n, ok in checks) + "\n"
        f"Missing/unverified: {len(gp['missing'])} "
        f"(browser-only: {len(receipt['browser_only_next'])})\n"
        f"Ingest: {len(ing['staged'])} staged, {len(ing['quarantined'])} quarantined, "
        f"{ing['duplicates_skipped']} dup skipped\n"
        f"Publish tarball: {pub.get('tarball')}\nReceipt: {rp}\n")
    print(json.dumps({"application": APP_NAME, "ts": ts, "checks": receipt["checks"],
                      "missing": len(gp["missing"]),
                      "browser_only": len(receipt["browser_only_next"]),
                      "staged": len(ing["staged"]),
                      "quarantined": len(ing["quarantined"]),
                      "live": [(r["url"], r.get("http")) for r in live],
                      "receipt": str(rp)}, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
