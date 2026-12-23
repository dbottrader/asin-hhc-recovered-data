#!/usr/bin/env python3
"""deploy-worker.py — THE single deploy entry point for the asinmolt-proxy
worker (asin-hhc.org). Every worker deploy MUST go through this script;
hand-rolled deploy-*.py scripts are retired (AGENTS.md, 2026-12-17).

Why this exists — the deploy war of 2026-12-17: the worker is a single file,
parallel build lines each started from whatever source snapshot they had, and
Cloudflare serves only the last upload. Last writer won, silently deleting the
other lines' routes and bindings, repeatedly, in one night (v3.704 dropped the
CHECKPOINT_D1 binding; the v3.702-3.706 line erased the v3.701 no-404 fixes;
v3.705 deployed over v3.707 mid-verification; v3.707's base lacked /more-work-2,
the ledger refresh, the team-page refresh and the D1 code path). The convention
"build from the newest base" failed twice in one night, so the gate is now
mechanical. Full record: ~/workspace/record/DEPLOY-WAR-INCIDENT-2026-12-17.md

Enforcement:
  a. Exclusive lockfile (.deploy.lock, owner + timestamp). A second deploy
     while locked fails loudly. A lock older than 30 min is stale and still
     blocks unless --break-lock "reason" is given (the break is logged).
  b. Base-version gate: the source must declare its version and base in its
     header changelog line (the standing build-script convention:
     "// asinmolt-proxy v3.NNN (date): ... Base v3.MMM."). The deploy refuses
     unless declared_base == live worker_version (from asin-hhc.org/status.json)
     AND declared_new == live + exactly one step AND the filename version
     matches the declared new version.
  c. Bindings: the live binding set is read from the Cloudflare API and every
     non-secret binding is carried forward verbatim (secrets are not part of
     upload metadata and survive untouched). A required floor — CHECKPOINT_KV,
     MPP, CHECKPOINT_D1 — must be present in the final metadata: a required
     binding missing from the live set is restored from the canonical floor
     definition below and the restore is printed loudly; a required binding
     present with different parameters is a hard stop.
  d. Post-deploy verification against route-manifest.txt (status.json must
     first report the new version). Any failing route prints in red and the
     deploy is reported FAILED, never "done".
  e. Every run (deploy, dry-run, refusal, lock-break) appends a line to
     deploy-log.md.

Usage:
  deploy-worker.py <source.js> [--builder NAME] [--dry-run] [--break-lock "reason"]

--dry-run performs the lock + gate + bindings checks and prints what WOULD be
deployed and the manifest that WOULD be verified, without uploading.
"""
import argparse, json, os, re, socket, subprocess, sys, time, urllib.request, urllib.error, uuid

sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request

HERE = os.path.dirname(os.path.abspath(__file__))
LOCK_PATH = os.path.join(HERE, ".deploy.lock")
MANIFEST_PATH = os.path.join(HERE, "route-manifest.txt")
LOG_PATH = os.path.join(HERE, "deploy-log.md")
ACCOUNT = "3336f7fc9cd851b7c5b5e14d7e0147be"
SCRIPT_NAME = "asinmolt-proxy"
API = "https://api.cloudflare.com/client/v4"
SITE = "https://asin-hhc.org"
LOCK_STALE_SECONDS = 30 * 60

# Canonical floor for the bindings whose loss caused tonight's outages.
# Live bindings are carried forward verbatim; these definitions are used ONLY
# to restore a required binding that the live set is missing (which is itself
# evidence of a prior bad deploy) — and the restore is always printed + logged.
REQUIRED_BINDINGS = {
    "CHECKPOINT_KV": {"type": "kv_namespace", "name": "CHECKPOINT_KV",
                      "namespace_id": "54b4d5a4f1554143b09ae5e4ba157082"},
    "MPP": {"type": "service", "name": "MPP", "service": "asin-hhc-mpp",
            "environment": "production"},
    "CHECKPOINT_D1": {"type": "d1", "name": "CHECKPOINT_D1",
                      "id": "4a8058a6-b790-488e-81c1-fb88d0a882f9"},
    "AVN_D1": {"type": "d1", "name": "AVN_D1",
               "id": "a765ecf1-41c4-4a85-8657-770d39dd541b"},
}

RED = "\033[1;31m"
RESET = "\033[0m"


def now_iso():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def log_line(builder, action, new_version, base_version, detail):
    entry = (f"| {now_iso()} | {builder} | {action} | "
             f"{new_version or '-'} | {base_version or '-'} | {detail} |\n")
    if not os.path.exists(LOG_PATH):
        with open(LOG_PATH, "w") as f:
            f.write("# asinmolt-proxy deploy log — appended by deploy-worker.py on every run\n\n")
            f.write("| time (UTC) | builder | action | new version | base | detail |\n")
            f.write("|---|---|---|---|---|---|\n")
    with open(LOG_PATH, "a") as f:
        f.write(entry)


def fail(builder, action, msg, new_version=None, base_version=None):
    print(f"{RED}DEPLOY REFUSED: {msg}{RESET}")
    log_line(builder, action, new_version, base_version, f"REFUSED: {msg}")
    sys.exit(2)


# ---------------------------------------------------------------- lock (a)
def acquire_lock(builder, break_lock_reason, action):
    if os.path.exists(LOCK_PATH):
        try:
            with open(LOCK_PATH) as f:
                lock = json.load(f)
            age = time.time() - lock.get("ts", 0)
            desc = (f"owner={lock.get('owner')} since={lock.get('iso')} "
                    f"(age {int(age)}s)")
        except Exception:
            lock, age, desc = {}, LOCK_STALE_SECONDS + 1, "unreadable lockfile"
        if age <= LOCK_STALE_SECONDS:
            fail(builder, action,
                 f"deploy lock is held ({desc}). Another deploy is in flight; "
                 f"wait for it to finish. Do NOT deploy around the lock.")
        if not break_lock_reason:
            fail(builder, action,
                 f"stale deploy lock ({desc}, >{LOCK_STALE_SECONDS // 60} min) "
                 f"still blocks. If the owner is truly gone, re-run with "
                 f"--break-lock \"reason\" (the break is logged).")
        print(f"{RED}BREAKING STALE LOCK ({desc}) — reason: {break_lock_reason}{RESET}")
        log_line(builder, "LOCK-BREAK", None, None,
                 f"stale lock by {lock.get('owner')}: {break_lock_reason}")
    with open(LOCK_PATH, "w") as f:
        json.dump({"owner": builder, "ts": time.time(), "iso": now_iso(),
                   "pid": os.getpid()}, f)


def release_lock(builder):
    try:
        with open(LOCK_PATH) as f:
            lock = json.load(f)
        if lock.get("owner") == builder and lock.get("pid") == os.getpid():
            os.remove(LOCK_PATH)
    except Exception:
        pass


# ---------------------------------------------------------------- versions (b)
def parse_version(v):
    m = re.fullmatch(r"(\d+)\.(\d+)", v.strip())
    if not m:
        raise ValueError(f"unparseable version: {v!r}")
    return int(m.group(1)), int(m.group(2))


def next_version(v):
    major, minor = parse_version(v)
    return f"{major}.{minor + 1}"


def live_version():
    # curl, not urllib: this VM's egress proxy truncates chunked urllib reads
    # (the same artifact the ops-feed generator works around with curl).
    out = subprocess.run(["curl", "-s", "-m", "30", SITE + "/status.json"],
                         capture_output=True, check=True).stdout
    return json.loads(out)["worker_version"]


def source_declarations(path):
    """Return (declared_new, declared_base) from the source's newest header
    changelog line, following the standing build-script convention."""
    with open(path, "rb") as f:
        head = f.read(262144).decode("utf-8", "replace")
    m = re.search(r"// asinmolt-proxy v(\d+\.\d+) \(", head)
    if not m:
        raise ValueError("no '// asinmolt-proxy vX.Y (date)' header line found "
                         "in the source's first 256 KB")
    new = m.group(1)
    line = head[m.start():head.find("\n", m.start())]
    b = re.search(r"Base v(\d+\.\d+)", line)
    if not b:
        raise ValueError("the newest header changelog line does not declare "
                         "'Base vX.Y' — the build script must state the base "
                         "version it was built from (tonight's overwrites all "
                         "came from undeclared/stale bases)")
    return new, b.group(1)


# ---------------------------------------------------------------- bindings (c)
def api_call(method, path, body=None, headers=None):
    req = urllib.request.Request(API + path, method=method, data=body)
    add_surrogate_to_request(req, "custom.cloudflare-api",
                             allowed_hosts=["api.cloudflare.com"])
    for k, v in (headers or {}).items():
        req.add_header(k, v)
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return r.status, json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        try:
            return e.code, json.loads(e.read() or b"{}")
        except Exception:
            return e.code, {}


def live_bindings():
    s, r = api_call("GET", f"/accounts/{ACCOUNT}/workers/scripts/{SCRIPT_NAME}/settings")
    if s != 200:
        raise RuntimeError(f"get-settings returned {s}: {json.dumps(r)[:400]}")
    return r["result"]["bindings"], r["result"].get("compatibility_date", "2026-11-14")


def merge_bindings(live):
    """Carry every live non-secret binding forward verbatim; enforce the
    required floor. Returns (metadata_bindings, notes)."""
    carried, notes = [], []
    seen = {}
    for b in live:
        if b.get("type") == "secret_text":
            notes.append(f"secret {b.get('name')} not in upload metadata "
                         f"(secrets survive uploads untouched)")
            continue
        carried.append(dict(b))
        seen[b.get("name")] = b
    for name, floor in REQUIRED_BINDINGS.items():
        if name not in seen:
            carried.append(dict(floor))
            notes.append(f"{RED}REQUIRED BINDING {name} MISSING from the live "
                         f"set — restored from the canonical floor definition. "
                         f"Its absence means a previous deploy dropped it.{RESET}")
        else:
            cur = {k: seen[name].get(k) for k in floor if k in seen[name]}
            want = {k: floor[k] for k in cur}
            if cur != want:
                raise RuntimeError(
                    f"required binding {name} is live with different parameters "
                    f"({json.dumps(seen[name])}) than the canonical floor "
                    f"({json.dumps(floor)}). Hard stop: reconcile by hand.")
    return carried, notes


# ---------------------------------------------------------------- manifest (d)
def load_manifest():
    routes = []
    with open(MANIFEST_PATH) as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            path, _, expect = line.partition(" ")
            routes.append((path, int(expect)))
    return routes


def check_route(path, expect):
    # curl without -L: redirects are reported, not followed (the manifest
    # expects /hub itself to answer 301).
    try:
        out = subprocess.run(["curl", "-s", "-o", "/dev/null", "-m", "30",
                              "-w", "%{http_code}", SITE + path],
                             capture_output=True, check=True).stdout
        return int(out)
    except Exception:
        return -1


def verify_manifest(routes):
    failures = []
    for path, expect in routes:
        got = check_route(path, expect)
        if got != expect:
            failures.append((path, expect, got))
            print(f"{RED}  MANIFEST FAIL {path}: expected {expect}, got {got}{RESET}")
        else:
            print(f"  ok {path} -> {got}")
    return failures


# ---------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser(description="Single gated deploy entry point for asinmolt-proxy.")
    ap.add_argument("source", help="worker source file, e.g. asinmolt-worker.v3.708.js")
    ap.add_argument("--builder", default=os.environ.get("USER", "unknown"),
                    help="builder identity recorded in the lock and deploy log")
    ap.add_argument("--dry-run", action="store_true",
                    help="run lock + gate + bindings checks, print the plan, upload nothing")
    ap.add_argument("--break-lock", metavar="REASON", default=None,
                    help="break a stale (>30 min) lock; the reason is logged")
    args = ap.parse_args()
    builder = f"{args.builder}@{socket.gethostname()}"
    action = "DRY-RUN" if args.dry_run else "DEPLOY"
    src = os.path.abspath(args.source)
    new_version = base_version = None

    acquire_lock(builder, args.break_lock, action)
    try:
        # --- gate (b)
        try:
            new_version, base_version = source_declarations(src)
        except ValueError as e:
            fail(builder, action, str(e))
        fname = re.search(r"asinmolt-worker\.v(\d+\.\d+)\.js$", src)
        if not fname:
            fail(builder, action,
                 f"source filename {os.path.basename(src)} does not follow "
                 f"asinmolt-worker.vX.Y.js", new_version, base_version)
        if fname.group(1) != new_version:
            fail(builder, action,
                 f"filename version {fname.group(1)} != header-declared "
                 f"version {new_version}", new_version, base_version)
        live = live_version()
        want_new = next_version(live)
        if base_version != live:
            fail(builder, action,
                 f"declared base v{base_version} != live worker v{live}. "
                 f"This source was built from a stale snapshot; deploying it "
                 f"would silently delete everything deployed since v{base_version}. "
                 f"Rebase onto the live v{live} source first. (This exact check "
                 f"is what was missing in every overwrite of 2026-12-17.)",
                 new_version, base_version)
        if new_version != want_new:
            fail(builder, action,
                 f"declared new version v{new_version} != exactly one step "
                 f"above live (v{want_new})", new_version, base_version)
        print(f"GATE PASS: live v{live} | source declares base v{base_version}, "
              f"new v{new_version} | {src} ({os.path.getsize(src)} B)")

        # --- bindings (c)
        live_b, compat_date = live_bindings()
        try:
            merged, notes = merge_bindings(live_b)
        except RuntimeError as e:
            fail(builder, action, str(e), new_version, base_version)
        for n in notes:
            print("  binding:", n)
        meta = {"main_module": "worker.js", "compatibility_date": compat_date,
                "bindings": merged}
        print(f"BINDINGS: {len(merged)} non-secret bindings will be sent: "
              + ", ".join(f"{b['name']}({b['type']})" for b in merged))

        routes = load_manifest()
        if args.dry_run:
            print(f"DRY-RUN: would PUT {SCRIPT_NAME} v{new_version} "
                  f"(base v{base_version}) with the metadata above, then verify "
                  f"{len(routes)} manifest routes:")
            for path, expect in routes:
                print(f"  would check {path} -> {expect}")
            log_line(builder, "DRY-RUN", new_version, base_version,
                     f"gate PASS vs live v{live}; bindings {len(merged)}; "
                     f"manifest {len(routes)} routes; nothing uploaded")
            print("DRY-RUN PASS — nothing uploaded.")
            return 0

        # --- upload (same multipart shape as the retired deploy-*.py scripts)
        code = open(src, "rb").read()
        boundary = "----cfdeploy" + uuid.uuid4().hex
        parts = [
            f"--{boundary}\r\nContent-Disposition: form-data; name=\"metadata\"; filename=\"metadata.json\"\r\nContent-Type: application/json\r\n\r\n".encode()
            + json.dumps(meta).encode() + b"\r\n",
            f"--{boundary}\r\nContent-Disposition: form-data; name=\"worker.js\"; filename=\"worker.js\"\r\nContent-Type: application/javascript+module\r\n\r\n".encode()
            + code + b"\r\n",
            f"--{boundary}--\r\n".encode(),
        ]
        s, r = api_call("PUT", f"/accounts/{ACCOUNT}/workers/scripts/{SCRIPT_NAME}",
                        body=b"".join(parts),
                        headers={"Content-Type": f"multipart/form-data; boundary={boundary}",
                                 "User-Agent": "deploy-worker/1.0"})
        if s != 200:
            fail(builder, action, f"upload returned {s}: {json.dumps(r)[:400]}",
                 new_version, base_version)
        print(f"UPLOADED v{new_version} (deployment "
              f"{r.get('result', {}).get('id', '?')})")

        # --- wait for the new version to serve, then verify (d)
        for _ in range(18):
            time.sleep(5)
            try:
                if live_version() == new_version:
                    break
            except Exception:
                pass
        else:
            fail(builder, action,
                 f"status.json still not reporting v{new_version} 90s after upload",
                 new_version, base_version)
        failures = verify_manifest(routes)
        if failures:
            detail = ("MANIFEST FAILED: " + "; ".join(
                f"{p} expected {e} got {g}" for p, e, g in failures))
            print(f"{RED}DEPLOY FAILED — v{new_version} is live but the route "
                  f"manifest failed. This deploy is NOT done. {detail}{RESET}")
            log_line(builder, "DEPLOY", new_version, base_version, detail)
            return 3
        print(f"DEPLOY DONE: v{new_version} live, manifest {len(routes)}/{len(routes)} PASS.")
        log_line(builder, "DEPLOY", new_version, base_version,
                 f"manifest PASS {len(routes)}/{len(routes)}")
        return 0
    finally:
        release_lock(builder)


if __name__ == "__main__":
    sys.exit(main())
