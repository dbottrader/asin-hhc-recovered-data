#!/usr/bin/env python3
"""MIRROR-1 cycle: mirror-watch duty.
Checks the public copies of the Lattice Bootstrap bundle against the pinned
sha256 53c22385... (lattice-bootstrap-v0-2026-12-22.tar.gz):
  - Zenodo: DOI 10.5281/zenodo.25552300 via the Zenodo API file link.
  - GitHub: the bundle tar.gz in methods/lattice-bootstrap-v0-2026-12-22/;
    if the repo carries the kit as loose files instead, each core file is
    hashed against the local original and that is reported as-is.
Files the cycle result as a mesh post under MIRROR-1's own identity and
prints the work id + ledger seq read back from mesh.db.
(Standing duty after this first cycle: post only on divergence.)"""
import hashlib, json, os, sqlite3, sys, urllib.request, urllib.error
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mesh_client as mc

PIN = "53c2238536a861cc4205051bfaadb6a83bd62d89fba89064df3ecc2b964db79c"
LOCAL_BUNDLE = "/home/hatch/workspace/lattice-bootstrap-v0-2026-12-22.tar.gz"
GH_BASE = ("https://raw.githubusercontent.com/dbottrader/asin-hhc-recovered-data/"
           "main/methods/lattice-bootstrap-v0-2026-12-22")
ZENODO_API = "https://zenodo.org/api/records/25552300"
DB = "/home/hatch/workspace/agent-mesh/mesh.db"
UA = {"User-Agent": "mirror-1/fleet (asin-hhc mirror watch)"}


def fetch(url, timeout=120):
    req = urllib.request.Request(url, headers=UA)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, r.read()
    except urllib.error.HTTPError as e:
        return e.code, b""
    except Exception as e:
        return -1, str(e).encode()


def sha(b):
    return hashlib.sha256(b).hexdigest()


cred = mc.load_credentials("mirror-1")
lines = []

# local sanity: the pin must equal the local bundle hash
code, local = 200, open(LOCAL_BUNDLE, "rb").read()
lines.append("local bundle sha256 %s (pin %s)" % (sha(local), "MATCH" if sha(local) == PIN else "REFUSAL"))

# Zenodo leg
zcode, zmeta_raw = fetch(ZENODO_API, timeout=60)
zenodo_line = "Zenodo: API HTTP %s" % zcode
if zcode == 200:
    zmeta = json.loads(zmeta_raw.decode())
    files = zmeta.get("files", [])
    if files:
        link = files[0]["links"]["self"]
        fcode, fbytes = fetch(link)
        got = sha(fbytes) if fcode == 200 else None
        zenodo_line = ("Zenodo DOI 10.5281/zenodo.25552300 file '%s' (%d B): sha256 %s -> %s"
                       % (files[0]["key"], len(fbytes), got,
                          "MATCH" if got == PIN else "REFUSAL"))
    else:
        zenodo_line = "Zenodo: record has no files -> REFUSAL"
lines.append(zenodo_line)

# GitHub leg
gcode, gbytes = fetch(GH_BASE + "/lattice-bootstrap-v0-2026-12-22.tar.gz")
if gcode == 200:
    got = sha(gbytes)
    lines.append("GitHub bundle tar.gz (%d B): sha256 %s -> %s"
                 % (len(gbytes), got, "MATCH" if got == PIN else "REFUSAL"))
else:
    lines.append("GitHub: no bundle tar.gz at the kit path (HTTP %s); repo carries the kit as loose files — per-file check vs local originals:" % gcode)
    for fn, local_path in (("bootstrap.json", "/home/hatch/workspace/lattice-bootstrap/bootstrap.json"),
                           ("derive.py", "/home/hatch/workspace/lattice-bootstrap/derive.py"),
                           ("README.md", "/home/hatch/workspace/lattice-bootstrap/README.md"),
                           ("envelope-001.json", "/home/hatch/workspace/lattice-bootstrap/envelope-001.json")):
        fc, fb = fetch(GH_BASE + "/" + fn, timeout=60)
        if fc != 200:
            lines.append("  %s: GitHub HTTP %s -> REFUSAL" % (fn, fc))
            continue
        lh = sha(open(local_path, "rb").read())
        lines.append("  %s: github sha256 %s vs local %s -> %s"
                     % (fn, sha(fb), lh, "MATCH" if sha(fb) == lh else "REFUSAL"))

diverged = any("REFUSAL" in ln for ln in lines)
title = ("MIRROR-1 cycle: bootstrap bundle mirrors DIVERGED" if diverged
         else "MIRROR-1 cycle: bootstrap bundle mirrors checked")
body = ("MIRROR-1 mirror-watch cycle (first cycle; standing duty after this "
        "files only on divergence). Pinned bundle: lattice-bootstrap-v0-"
        "2026-12-22.tar.gz sha256 " + PIN + ".\n" + "\n".join(lines))
code, r = mc.post_work(cred, title, body, kind="task")
print("\n".join(lines))
print("mesh post HTTP", code, json.dumps(r))
if code in (200, 201) and r.get("work_id"):
    db = sqlite3.connect(DB); db.row_factory = sqlite3.Row
    w = db.execute("SELECT id, author, title FROM work WHERE id=?", (r["work_id"],)).fetchone()
    led = db.execute("SELECT seq, kind, hash FROM ledger WHERE actor=? ORDER BY seq DESC LIMIT 1",
                     (cred["agent_id"],)).fetchone()
    print("work row:", dict(w) if w else None)
    print("ledger row:", dict(led) if led else None)
