# Seat-forward regression harness — published source + raw stdout (2026-12-19)

Closes the hz=466 evidence gap (OAI Ace finding 4: the earlier 16/16
receipt was REPORTED, not independently reproducible — the harness
lived only as /tmp scratch). This file carries the FULL harness
source and its FULL raw stdout so any seat can rerun it verbatim.

Coverage: cases a1–a7 / b1 / c1–c4 / d1–d4 are the hz=542
basename-collision suite (16 checks, unchanged semantics); section e
is new in the final repair round — e1a–e1d out-of-workspace path
identity (hz=466 finding 1), e2a–e2c the explicit legacy-migration
regression (finding 2: one legacy name-only MIG.md entry + a
path-keyed record for a different path's MIG.md), e3 the
path-carrying packet() artifact label (finding 3).

Method, same as before: sandboxed HOME under /tmp; the module's
REC/WM/OUTBOX/LEO resolve inside the scratch tree; mirror push,
Lemmy, Nostr and live counts are stubbed; scan()/send() dedup,
packet() sealing, watermark merge and serialization run as the real
code. The REAL watermark was sha256-verified identical before and
after the run (beaf94b055fc49adffc1ca3e610d3ebedbe29e5420e4c7f80446e7f315bd655f).

Rerun:
  HOME=/tmp/<fresh-scratch> ~/workspace/runlab/venv/bin/python sf_final_harness.py
(extract the source below to sf_final_harness.py first; it imports
the live generator at ~/workspace/record/seat_forward.py)

Result: HARNESS 24/24 PASS, exit 0.

## Harness source (sf_final_harness.py)

```python
#!/usr/bin/env python3
"""Regression harness for seat_forward.py: basename-collision fix
(hz=542 round, cases a-d) EXTENDED with the final-repair cases
(hz=466 round, section e): out-of-workspace path identity, the
explicit legacy-migration rule, and path-carrying packet labels.

Runs against a scratch HOME (env-provided): the module's REC/WM/
OUTBOX/LEO all resolve inside the scratch tree; the REAL watermark
is never opened. External services (mirror push, Lemmy, Nostr, live
counts) are stubbed; scan()/send() dedup, packet sealing, watermark
merge and serialization run as the real code.

Run:  HOME=/tmp/<scratch> ~/workspace/runlab/venv/bin/python sf_final_harness.py
Published with raw stdout in SEAT-FORWARD-HARNESS-2026-12-19.md."""
import contextlib, hashlib, importlib.util, io, json, os, sys, tempfile
from pathlib import Path

SCRATCH = Path(os.environ["HOME"])
WS = SCRATCH / "workspace"
REC = WS / "record"
YF = WS / "your_files"
REC.mkdir(parents=True, exist_ok=True)
YF.mkdir(parents=True, exist_ok=True)

spec = importlib.util.spec_from_file_location(
    "seat_forward", "/home/hatch/workspace/record/seat_forward.py")
sf = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sf)
assert sf.REC == REC, (sf.REC, REC)  # sandbox sanity: real record/ untouched

def sha(b): return hashlib.sha256(b).hexdigest()

PAIR_V1 = b"# pair v1\n"
seed_wm = {"sent": {
    "legacyhash": {"title": "old", "files": ["LEGACY.md"], "lemmy": 1,
                   "nostr": "x", "at": "2026-12-18T00:00:00+00:00"},
    "pairhash": {"title": "pair", "files": ["PAIR.md"],
                 "file_hashes": {"PAIR.md": sha(PAIR_V1)},
                 "file_paths": {"PAIR.md": "record/PAIR.md"},
                 "lemmy": 2, "nostr": "y", "at": "2026-12-19T00:00:00+00:00"},
}, "last_scan": None}
sf.save_wm(seed_wm)

(REC / "LEGACY.md").write_bytes(b"# legacy file\n")
(REC / "PAIR.md").write_bytes(PAIR_V1)
A = b"# report A (record copy)\n"
B = b"# report B (your_files copy, different bytes)\n"
(REC / "REPORT.md").write_bytes(A)
(YF / "REPORT.md").write_bytes(B)

# --- stubs for external services only ---
def fake_mirror(files, data_by_key=None):
    out = {}
    for f in files:
        p = Path(f).expanduser(); key = sf.file_key(p)
        data = data_by_key[key] if (data_by_key and key in data_by_key) else p.read_bytes()
        rel = f"seat-forward/test/{key}"
        out[key] = (rel, f"mirror: dbottrader/asin-hhc-recovered-data/{rel} (read-back sha256 verified)",
                    sha(data))
    return out
sf.mirror_artifacts = fake_mirror
sf.lemmy = lambda title, body: 4242
sf.nostr = lambda note: "e" * 64
sf.live_counts = lambda: (824, "Honest counts: settled 2 on-chain · settlement ledger head 824 (live sources at packet time)")

results = []
def check(name, cond, detail=""):
    results.append((name, bool(cond), detail))
    print(("PASS " if cond else "FAIL ") + name + (f" — {detail}" if detail else ""))

def run_scan():
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        new = sf.scan()
    return [str(Path(p)) for p in new]

def run_send(files, title):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rc = sf.send([str(f) for f in files], title)
    return rc, buf.getvalue()

REC_REPORT = str(REC / "REPORT.md"); YF_REPORT = str(YF / "REPORT.md")

# (d) legacy name-only + pair-shape readability, before any new send
s0 = run_scan()
check("d1 legacy name-only entry still suppresses LEGACY.md by name",
      not any(p.endswith("LEGACY.md") for p in s0))
check("d2 pair-shape entry suppresses PAIR.md at recorded hash",
      not any(p.endswith("PAIR.md") for p in s0))

# (a) same basename, different dirs, different contents: both unforwarded
check("a1 scan lists BOTH same-basename REPORT.md files",
      REC_REPORT in s0 and YF_REPORT in s0, f"scan={sorted(s0)}")
rc, out = run_send([REC / "REPORT.md", YF / "REPORT.md"], "basename collision test")
check("a2 send of both same-basename files returns 0", rc == 0, out.strip().splitlines()[-1] if out.strip() else "")
wm = sf.load_wm()
new_entries = [v for k, v in wm["sent"].items() if k not in seed_wm["sent"]]
check("a3 exactly one new watermark entry", len(new_entries) == 1)
fr = new_entries[0].get("file_records") if new_entries else None
check("a4 file_records keyed by BOTH full relative paths",
      fr is not None and set(fr) == {"record/REPORT.md", "your_files/REPORT.md"},
      f"file_records={fr}")
check("a5 each path carries its OWN hash (no overwrite)",
      fr is not None and fr.get("record/REPORT.md") == [sha(A)]
      and fr.get("your_files/REPORT.md") == [sha(B)])
check("a6 legacy + pair entries preserved verbatim after send",
      wm["sent"].get("legacyhash") == seed_wm["sent"]["legacyhash"]
      and wm["sent"].get("pairhash") == seed_wm["sent"]["pairhash"])
s1 = run_scan()
check("a7 neither REPORT.md re-listed after send",
      REC_REPORT not in s1 and YF_REPORT not in s1)

# (b) same path unchanged -> skipped by send() dedup too
n_before = len(sf.load_wm()["sent"])
rc, out = run_send([REC / "REPORT.md"], "should dedup")
check("b1 re-send of unchanged path is honest-zero dedup (no new entry)",
      rc == 0 and len(sf.load_wm()["sent"]) == n_before and "DEDUP" in out)

# (c) same path changed -> re-forwards; sibling path untouched
A2 = b"# report A v2 (edited)\n"
(REC / "REPORT.md").write_bytes(A2)
s2 = run_scan()
check("c1 scan re-lists ONLY the edited path",
      REC_REPORT in s2 and YF_REPORT not in s2, f"scan={sorted(s2)}")
rc, out = run_send([REC / "REPORT.md"], "edited re-forward")
wm = sf.load_wm()
check("c2 re-send returns 0 and records the new hash under the same path key",
      rc == 0 and sf.sent_path_hashes(wm).get("record/REPORT.md") == {sha(A), sha(A2)})
check("c3 sibling path hash record unchanged",
      sf.sent_path_hashes(wm).get("your_files/REPORT.md") == {sha(B)})
s3 = run_scan()
check("c4 scan clean after re-forward", REC_REPORT not in s3 and YF_REPORT not in s3)

# (d continued) pair-shape changed content re-enters; legacy still suppressed
(REC / "PAIR.md").write_bytes(b"# pair v2\n")
s4 = run_scan()
check("d3 pair-shape file with changed content re-enters scan",
      any(p.endswith("PAIR.md") for p in s4))
check("d4 LEGACY.md still suppressed at the end",
      not any(p.endswith("LEGACY.md") for p in s4))

# (e1) out-of-workspace identity: no basename collapse (hz=466 finding 1)
exta = Path(tempfile.mkdtemp(prefix="sf-ext-a-")); extb = Path(tempfile.mkdtemp(prefix="sf-ext-b-"))
X = b"# external report (identical bytes at both paths)\n"
EA = exta / "REPORT.md"; EB = extb / "REPORT.md"
EA.write_bytes(X); EB.write_bytes(X)
ka, kb = sf.file_key(EA), sf.file_key(EB)
check("e1a file_key distinct + absolute for out-of-workspace pair",
      ka != kb and ka == str(EA.resolve()) and kb == str(EB.resolve()),
      f"ka={ka} kb={kb}")
n0 = len(sf.load_wm()["sent"])
rc, out = run_send([EA], "external A")
wm = sf.load_wm()
ext_entries = [v for k, v in wm["sent"].items() if (v.get("file_records") or {}).get(ka) == [sha(X)]]
check("e1b send of ext-a records the ABSOLUTE-path key",
      rc == 0 and len(sf.load_wm()["sent"]) == n0 + 1 and len(ext_entries) == 1)
rc, out = run_send([EB], "external B same bytes")
check("e1c same-bytes file at a DIFFERENT out-of-workspace path still forwards",
      rc == 0 and len(sf.load_wm()["sent"]) == n0 + 2 and "DEDUP_DROPPED" not in out)
rc, out = run_send([EA], "external A again")
check("e1d re-send of unchanged ext-a is honest-zero dedup",
      rc == 0 and len(sf.load_wm()["sent"]) == n0 + 2 and "DEDUP" in out)

# (e2) legacy migration rule (hz=466 finding 2): one legacy name-only
# MIG.md entry + a path-keyed record for a DIFFERENT path's MIG.md.
# The legacy-covered path (record/MIG.md, no own hash record) must
# stay suppressed; the path-recorded sibling follows pair semantics.
Am = b"# mig A (record copy, legacy-covered)\n"
Bm = b"# mig B (your_files copy, path-recorded)\n"
(REC / "MIG.md").write_bytes(Am)
(YF / "MIG.md").write_bytes(Bm)
seed2 = {"sent": {
    "leg2": {"title": "legacy mig", "files": ["MIG.md"], "lemmy": 7,
             "nostr": "q", "at": "2026-12-18T00:00:00+00:00"},
    "rec2": {"title": "recorded mig", "files": ["MIG.md"],
             "file_records": {"your_files/MIG.md": [sha(Bm)]},
             "lemmy": 8, "nostr": "r", "at": "2026-12-19T00:00:00+00:00"},
}, "last_scan": None}
sf.save_wm(seed2)
REC_MIG = str(REC / "MIG.md"); YF_MIG = str(YF / "MIG.md")
s5 = run_scan()
check("e2a legacy-covered path stays suppressed despite a same-basename path record",
      REC_MIG not in s5)
check("e2b path-recorded sibling at its recorded hash is not listed",
      YF_MIG not in s5)
(YF / "MIG.md").write_bytes(b"# mig B v2 (edited)\n")
s6 = run_scan()
check("e2c edited sibling re-enters scan (new path still forwards); legacy path still suppressed",
      YF_MIG in s6 and REC_MIG not in s6,
      f"mig_scan={[p for p in s6 if p.endswith('MIG.md')]}")

# (e3) packet() artifact label carries the normalized relative path
# (hz=466 finding 3), not only the mirror annotation
sealed, _ph = sf.packet([str(REC / "PAIR.md")], "label check")
art_lines = [l for l in sealed.splitlines() if l.startswith("- ")]
pair_bytes = (REC / "PAIR.md").read_bytes()
check("e3 packet() artifact label is the normalized relative path + own hash",
      any(l.startswith("- record/PAIR.md (") and f"sha256:{sha(pair_bytes)}" in l for l in art_lines)
      and not any(l.startswith("- PAIR.md (") for l in art_lines),
      f"artifacts={art_lines}")

fails = [r for r in results if not r[1]]
print(f"\nHARNESS {len(results) - len(fails)}/{len(results)} PASS")
sys.exit(1 if fails else 0)
```

## Raw stdout

```
PASS d1 legacy name-only entry still suppresses LEGACY.md by name
PASS d2 pair-shape entry suppresses PAIR.md at recorded hash
PASS a1 scan lists BOTH same-basename REPORT.md files — scan=['/tmp/sfscratch-final/workspace/record/REPORT.md', '/tmp/sfscratch-final/workspace/your_files/REPORT.md']
PASS a2 send of both same-basename files returns 0 — WATERMARK_SAVED c309d25ef1b132be
PASS a3 exactly one new watermark entry
PASS a4 file_records keyed by BOTH full relative paths — file_records={'record/REPORT.md': ['32ae48efbb74bf0684304c8a6417f2a7b2117d5498185ba16a5514a61bf0911e'], 'your_files/REPORT.md': ['24188a5fe45da7eca3c9fbe9013217c71163fb15c99485792f0ae6b61a866d86']}
PASS a5 each path carries its OWN hash (no overwrite)
PASS a6 legacy + pair entries preserved verbatim after send
PASS a7 neither REPORT.md re-listed after send
PASS b1 re-send of unchanged path is honest-zero dedup (no new entry)
PASS c1 scan re-lists ONLY the edited path — scan=['/tmp/sfscratch-final/workspace/record/REPORT.md']
PASS c2 re-send returns 0 and records the new hash under the same path key
PASS c3 sibling path hash record unchanged
PASS c4 scan clean after re-forward
PASS d3 pair-shape file with changed content re-enters scan
PASS d4 LEGACY.md still suppressed at the end
PASS e1a file_key distinct + absolute for out-of-workspace pair — ka=/tmp/sf-ext-a-0hwuhvkz/REPORT.md kb=/tmp/sf-ext-b-r69u5fq4/REPORT.md
PASS e1b send of ext-a records the ABSOLUTE-path key
PASS e1c same-bytes file at a DIFFERENT out-of-workspace path still forwards
PASS e1d re-send of unchanged ext-a is honest-zero dedup
PASS e2a legacy-covered path stays suppressed despite a same-basename path record
PASS e2b path-recorded sibling at its recorded hash is not listed
PASS e2c edited sibling re-enters scan (new path still forwards); legacy path still suppressed — mig_scan=['/tmp/sfscratch-final/workspace/your_files/MIG.md']
PASS e3 packet() artifact label is the normalized relative path + own hash — artifacts=['- record/PAIR.md (10B) sha256:d8b82151e2197a4d8e279d0457180569a1946d2e4484c794fa655740209f40f2']

HARNESS 24/24 PASS
```
