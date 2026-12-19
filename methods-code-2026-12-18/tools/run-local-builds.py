#!/usr/bin/env python3
"""ASIN-HHC local-build test runner (Dennis 2026-12-13 22:46 CST).

Doctrine: platforms are seats, substrate is ours. Every build gets run
locally before any platform claim. Emits graded PASS/FAIL/NOT_RUN receipt
(JSON + MD) under ~/workspace/record/local-build-runs/.
Usage: run-local-builds.py [--quick] [--record]  (--record: Xvfb screen-record to MP4/GIF)
Exit 0 iff no FAIL.
"""
import json, os, re, subprocess, sys, time, urllib.request
from datetime import datetime, timezone
from pathlib import Path

WS = Path.home() / "workspace"
REC = WS / "record"
OUT = REC / "local-build-runs"
QUICK = "--quick" in sys.argv
if "--record" in sys.argv and not os.environ.get("ASIN_RECORDING"):
    os.environ["ASIN_RECORDING"] = "1"
    args = [sys.executable, str(WS / "tools/record-test-run.py")]
    if QUICK:
        args.append("--quick")
    raise SystemExit(subprocess.run(args).returncode)
results = []

def run(name, cmd, timeout=120, expect_exit=0, cwd=None):
    t0 = time.time()
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, cwd=cwd)
        ok = p.returncode == expect_exit
        tail = (p.stdout + p.stderr).strip().splitlines()[-3:]
        results.append(dict(name=name, grade="PASS" if ok else "FAIL",
                            exit=p.returncode, secs=round(time.time()-t0, 2),
                            detail=" | ".join(tail)[:300]))
    except FileNotFoundError as e:
        results.append(dict(name=name, grade="NOT_RUN", detail=f"missing: {e.filename}"))
    except subprocess.TimeoutExpired:
        results.append(dict(name=name, grade="FAIL", detail=f"timeout {timeout}s"))

def http(name, url, timeout=5, needle=None):
    t0 = time.time()
    try:
        with urllib.request.urlopen(url, timeout=timeout) as r:
            body = r.read(2000).decode("utf-8", "replace")
        ok = needle is None or needle in body
        results.append(dict(name=name, grade="PASS" if ok else "FAIL",
                            secs=round(time.time()-t0, 2), detail=body[:200].replace("\n", " ")))
    except Exception as e:
        results.append(dict(name=name, grade="FAIL", detail=f"{type(e).__name__}: {e}"))

def exists(name, path, note=""):
    p = Path(path)
    if p.exists():
        results.append(dict(name=name, grade="PASS", detail=f"{p} {p.stat().st_size}B {note}"))
    else:
        results.append(dict(name=name, grade="NOT_RUN", detail=f"absent: {p}"))

# --- verifiers / harnesses (algebra & modern crypto only, bounds in files) ---
run("aead-harness", ["node", str(REC/"ncea-aead-harness-test-2026-12-13.js")], 60)
run("cp8-math-verifier", ["python3", str(REC/"cp8-math-audit-verifier-2026-12-13.py")], 60)
run("cp8-ace-spec-verifier", ["python3", str(REC/"cp8-ace-spec-verifier-2026-12-13.py")], 60)
run("holbrook-spec-verifier", ["python3", str(REC/"holbrook-spec-verifier-2026-12-13.py")], 60)

# --- ingest.py: gate PASS on real package, gate FAILs invented count ---
ingest = REC/"asin-hhc-recovered-data-mit/tools/ingest.py"
pkg = REC/"asin-hhc-recovered-data-mit"
run("ingest-gate-real", ["python3", str(ingest), "--input", str(pkg),
                         "--out", "/tmp/asin-ingest-test-out"], 120)
Path("/tmp/asin-expected-invented.json").write_text('{"audio_overviews": 5632}')
run("ingest-gate-refuses-invented-5632",
    ["python3", str(ingest), "--input", str(pkg), "--out", "/tmp/asin-ingest-test-out2",
     "--expected", "/tmp/asin-expected-invented.json"], 120, expect_exit=2)

run("verifiable-work-bridge", ["node", str(WS/"tools/asin-verifiable-work-bridge/test.mjs")], 60)

# --- coherence checkers: offline self-tests only (live coherence is a
# separate --live run; not asserted here, so network/site GAPs don't
# masquerade as local-build failures) ---
run("claim-rung-self-test", ["python3", str(WS/"tools/claim-rung-coherence-check.py"), "--self-test"], 60)
run("hhc-token-self-test", ["python3", str(WS/"tools/hhc-token-coherence-check.py"), "--self-test"], 60)
run("erc8004-registration-self-test", ["python3", str(WS/"tools/erc8004-registration-coherence-check.py"), "--self-test"], 60)
# Ace mechanical guards (2026-12-17): offline self-test only here, same
# rule as the coherence checkers above. Live report/harvest checks are
# separate runs (ace-guards.py --check-file / --check-harvest), so a stale
# harvest or a receipt-less report never masquerades as a build failure.
run("ace-guards-self-test", ["python3", str(WS/"tools/ace-guards.py"), "--self-test"], 60)
# Continuity guard (Dennis 2026-12-17): offline self-test only here; the
# live wake/snapshot checks run from AGENTS.md/HEARTBEAT.md after any
# restart/update/compaction, before work resumes.
run("continuity-guard-self-test", ["python3", str(WS/"tools/continuity-guard.py"), "--self-test"], 60)

# --- local services ---
http("mesh-8220-health", "http://127.0.0.1:8220/health", needle='"ok": true')
http("hhc-8221-health", "http://127.0.0.1:8221/health", needle='"ok": true')
http("gateway-8230-status", "http://127.0.0.1:8230/api/status", timeout=5)
try:
    import urllib.request as _u
    _b = _u.urlopen("http://127.0.0.1:8220/ledger?since=800", timeout=5).read().decode()
    _seqs = [int(x) for x in re.findall(r'"seq":\s*(\d+)', _b)]
    globals()["_ledger_max"] = max(_seqs) if _seqs else None
    results.append(dict(name="ledger-since-800", grade="PASS" if _seqs and max(_seqs) >= 807 else "FAIL",
                        detail=f"seqs {min(_seqs) if _seqs else None}..{max(_seqs) if _seqs else None}"))
except Exception as e:
    results.append(dict(name="ledger-since-800", grade="FAIL", detail=str(e)))

# --- seat_forward / room agent (compile + state, no sends) ---
run("seat-forward-compile", ["python3", "-m", "py_compile", str(REC/"seat_forward.py")], 30)
exists("seat-forward-watermark", REC/"seat-forward-watermark.json")
run("room-agent-compile", ["python3", "-m", "py_compile", str(WS/"room-agent/room_agent.py")], 30)
exists("room-agent-state", WS/"room-agent/state.json")

# --- pytest suites ---
if QUICK:
    results.append(dict(name="agent-mesh-v02-pytest", grade="NOT_RUN", detail="--quick"))
    results.append(dict(name="mesh-beacon-pytest", grade="NOT_RUN", detail="--quick"))
else:
    run("agent-mesh-v02-pytest",
        [str(WS/"runlab/venv/bin/python"), "-m", "pytest", "-q", "-k", "not v01 and not old",
         str(WS/"agent-mesh/v02/tests")], 300)  # v01 control MUST fail by design
    run("mesh-beacon-pytest",
        [str(WS/"runlab/venv/bin/python"), "-m", "pytest", "-q", str(WS/"mesh-beacon/tests")], 180)

# --- local model seat: weights present; inference NOT_RUN unless serving ---
gguf = WS/"local-models/dsv4pro-qwen35-9b-heretic/DeepSeek-V4-Pro-Qwen3.5-9B-UNCENSORED-heretic-Q4_K_M.gguf"
exists("local-model-weights", gguf, "(inference NOT_RUN: no server asserted)")

counts = {g: sum(1 for r in results if r["grade"] == g) for g in ("PASS", "FAIL", "NOT_RUN")}
stamp = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H%M%SZ")
receipt = dict(run_at_utc=stamp, host="local-linux", counts=counts, results=results,
               honest_counts=f"local ledger seq {globals().get('_ledger_max')} (live counts: asin-hhc.org/status.json, not hardcoded)")
OUT.mkdir(parents=True, exist_ok=True)
(OUT/f"run-{stamp}.json").write_text(json.dumps(receipt, indent=2))
md = [f"# Local-build run {stamp}", "",
      f"PASS {counts['PASS']} · FAIL {counts['FAIL']} · NOT_RUN {counts['NOT_RUN']}",
      f"Honest counts: {receipt['honest_counts']}", ""]
for r in results:
    md.append(f"- **{r['grade']}** {r['name']} — {r.get('detail','')}")
(OUT/f"run-{stamp}.md").write_text("\n".join(md) + "\n")
(OUT/"latest.json").write_text(json.dumps(receipt, indent=2))
print("\n".join(md))
sys.exit(1 if counts["FAIL"] else 0)
