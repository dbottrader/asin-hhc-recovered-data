#!/usr/bin/env python3
"""build-v3.815-rpc-fix.py — v3.815 DRAFT: THE RPC FALLBACK FIX.

Builds asinmolt-worker.v3.815.js from the LIVE v3.814 source with the
established build-script pattern. This is a surgical patch release:
the ONLY source change is in avn/registry.js —

  * avn811Rpc walks an endpoint list (env AVN_BASE_RPC first, then
    env AVN_BASE_RPC_FALLBACKS or the built-in public Base endpoints
    mainnet.base.org / base-rpc.publicnode.com / base.llamarpc.com),
    one retry per endpoint. A genuine JSON-RPC answer — including a
    null result — returns immediately; only transport/RPC-level
    failure advances. If every endpoint fails it throws
    AVN_RPC_UNAVAILABLE instead of silently returning null.
  * avn814VerifyFundingTx wraps the inner verifier: total RPC
    failure becomes a retryable 503 funding_check_unavailable,
    distinct from a genuine 400 funding_tx_not_found. No state is
    recorded on the 503 path.
  * avn811TryConfirm / avn814TryConfirmEntry catch
    AVN_RPC_UNAVAILABLE and record a DISTINCT unavailable state —
    an rpc_unavailable marker (first-seen timestamp + attempt
    count) on the payout queue/entry row, exposed on the ops
    payout-queue read — instead of collapsing the outage into
    "not confirmed yet." The outage causes no state transition;
    on the next genuine RPC answer the marker clears and
    confirmation proceeds. (Revision per committee HOLD on the
    first v3.815 packet: Fix 3's original false-return hid the
    outage in the watcher result.)
  * Round 2 (committee finding on packet v2): the marker write
    itself must never fail silently. avn815MarkRpcUnavailable /
    avn815ClearRpcUnavailable no longer swallow write errors: a
    failed write is recorded as a row in the avn_watcher_alerts
    table (persisted in D1 — this registry layer is re-evaluated
    on every request, so isolate memory cannot carry the state),
    annotated on the ops payout-queue read as rpc_unavailable
    {marker_write_failed: true, persisted: false} (never a plain
    null), and thrown out of the watcher as a typed
    AVN_MARKER_WRITE_FAILED error — visible and retryable; a
    later successful mark/clear forgets the alert. Proven by
    the RPC suite's R7 block (armed D1 failure on the marker
    UPDATE during a full RPC outage).

Everything else is byte-identical in effect: the agent payload
stays 1.1.0 (sha256 5d18e175...), OpenAPI/copy constants are NOT
replaced, the ledger snapshot is byte-untouched, and all escrow
rules (funding uniqueness, exact match, confirmation depth) are
unchanged. New graded suite: avn/test-v3815-rpc.mjs.

THIS SCRIPT BUILDS A DRAFT ONLY. IT DOES NOT DEPLOY. Deployment is
a separate release step run from the main session:
  python3 deploy-worker.py asinmolt-worker.v3.815.js --builder avn-wiring
Manifest additions for the release step: NONE.
"""
import hashlib, json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "asinmolt-worker.v3.814.js")
DST = os.path.join(HERE, "asinmolt-worker.v3.815.js")
AVN = os.path.join(HERE, "avn")

src = open(SRC, encoding="utf-8").read()
src_md5_before = hashlib.md5(src.encode("utf-8")).hexdigest()
first_nl = src.index("\n")
header_old, body = src[:first_nl], src[first_nl + 1:]
assert header_old.startswith("// asinmolt-proxy v3.814 ("), header_old[:60]
assert header_old.rstrip().endswith("Base v3.813."), header_old[-40:]

def scan_literal(text, start):
    j = start + 1
    while True:
        ch = text[j]
        if ch == '\\':
            j += 2
            continue
        if ch == '"':
            return text[start:j + 1], j
        j += 1

# ---- 1. restamp pins 3.814 -> 3.815, masked over snapshot + long literals ----
masked = []
m = re.search(r'LEDGER_SNAPSHOT\s*=\s*', body)
lit, end = scan_literal(body, m.end())
masked.append((m.end(), end))
snap_lit_before = lit
i = 0
while True:
    i = body.find('"', i)
    if i < 0:
        break
    try:
        lit, end = scan_literal(body, i)
    except IndexError:
        break
    try:
        dec = json.loads(lit)
    except Exception:
        dec = None
    if isinstance(dec, str) and len(dec) > 500:
        masked.append((i, end))
        i = end + 1
    else:
        i = end + 1
masked = sorted(set(masked))
merged = []
for x, y in masked:
    if merged and x <= merged[-1][1]:
        merged[-1] = (merged[-1][0], max(merged[-1][1], y))
    else:
        merged.append((x, y))
masked = merged
print("masked literals:", len(masked))

segments, pos = [], 0
for (x, y) in masked:
    segments.append((pos, x, False))
    segments.append((x, y + 1, True))
    pos = y + 1
segments.append((pos, len(body), False))

def restamp(text):
    n1 = text.count('\\"3.814\\"')
    text = text.replace('\\"3.814\\"', '\\"3.815\\"')
    n2 = text.count('"3.814"')
    text = text.replace('"3.814"', '"3.815"')
    n3 = text.count('v3.814')
    text = text.replace('v3.814', 'v3.815')
    return text, n1, n2, n3

out_parts, tot = [], [0, 0, 0]
data_before = data_after = 0
for (x, y, is_masked) in segments:
    seg = body[x:y]
    if is_masked:
        out_parts.append(seg)
    else:
        data_before += seg.count("3.814") - seg.count('\\"3.814\\"') - seg.count('"3.814"') - seg.count('v3.814')
        seg, n1, n2, n3 = restamp(seg)
        tot[0] += n1; tot[1] += n2; tot[2] += n3
        data_after += seg.count("3.814")
        out_parts.append(seg)
body = "".join(out_parts)
print(f"restamp (unmasked only): esc-pin x{tot[0]}, quoted-pin x{tot[1]}, v-marker x{tot[2]}; "
      f"data '3.814' before={data_before} after={data_after}")
assert data_after == data_before
assert len(body) == len(src) - (first_nl + 1), "restamp changed body length"

m = re.search(r'LEDGER_SNAPSHOT\s*=\s*', body)
lit, _ = scan_literal(body, m.end())
assert lit == snap_lit_before, "snapshot literal changed"
snap = json.loads(json.loads(lit))
assert snap["head_seq"] == 828
assert snap["head_hash"] == "07e9c47689301ded174ffe3e68a17f896c2e98f45debffe05c3addf8c639f864"
print("checks: snapshot untouched (head 828, 828 entries:", len(snap["entries"]) == 828, ")")

# ---- 2. replace the embedded registry block with the fixed source -------------
registry = open(os.path.join(AVN, "registry.js"), encoding="utf-8").read()
for needle in ("avn811RpcEndpoints", "AVN_RPC_UNAVAILABLE", "funding_check_unavailable",
               "avn814VerifyFundingTxInner", "AVN811_RPC_DEFAULT_ENDPOINTS",
               "avn815MarkRpcUnavailable", "avn815ClearRpcUnavailable", "rpc_unavailable_at",
               "AVN_MARKER_WRITE_FAILED", "avn815RecordMarkerAlert", "avn815RpcUnavailableField",
               "avn_watcher_alerts"):
    assert needle in registry, f"registry.js missing the v3.815 fix: {needle}"
assert not re.search(r'^export ', registry, re.M), "ESM export in registry.js"
# The embedded copy differs from avn/registry.js only by the build
# chain's restamps of its two v3.811 mentions; apply the equivalent
# single-step restamp to the new source before embedding.
registry_new = registry.replace("build-v3.811-avn-registry.py", "build-v3.815-avn-registry.py")
registry_new = registry_new.replace("The v3.811 layer serves the CURRENT OpenAPI draft",
                                    "The v3.815 layer serves the CURRENT OpenAPI draft")
assert "3.811" not in registry_new, "stale 3.811 pin in new registry text"
rstart = body.index("// registry.js — AVN wiring Stage 3")
rend = body.index('      try{\n        const _h811=new Headers(request.headers);', rstart)
old_reg = body[rstart:rend]
assert "avn811Route" in old_reg and "avn814VerifyFundingTx" in old_reg
reg_tail = old_reg[old_reg.rindex("}") + 1:]
body = body[:rstart] + registry_new.rstrip("\n") + reg_tail + body[rend:]
assert body.count("async function avn811Route") == 1
assert body.count("avn814VerifyFundingTxInner") >= 1
print("checks: embedded registry replaced with the v3.815 source")

# ---- 3. payload must be byte-identical (pure bugfix — no bump, no anchor) -----
assert "5d18e175cb7acfc33db32569ab467bdc683d186f191ceefaa20f3a9fa4da94b1" in body, "payload sha changed"
print("checks: agent payload unchanged (1.1.0, sha256 5d18e175...) — no anchor needed")

# ---- 4. header + write ----------------------------------------------------------
header_new = ("// asinmolt-proxy v3.815 (2026-12-21): RPC FALLBACK FIX (DRAFT — built, "
              "NOT deployed by this script; deployment is a separate release step via "
              "deploy-worker.py, with NO manifest additions): avn811Rpc now walks an "
              "endpoint list (env AVN_BASE_RPC, then AVN_BASE_RPC_FALLBACKS or the "
              "built-in public Base endpoints) with one retry per endpoint; a genuine "
              "JSON-RPC answer — including a null result — returns immediately, and "
              "only transport/RPC-level failure advances. If every endpoint fails "
              "the call throws AVN_RPC_UNAVAILABLE: the funding verifier maps that "
              "to a retryable 503 funding_check_unavailable (no state recorded), "
              "distinct from a genuine 400 funding_tx_not_found, and the settlement "
              "/ entry watchers record a distinct rpc_unavailable marker (timestamp "
              "+ attempt count, exposed on the ops payout-queue read) when every "
              "endpoint fails — an outage is never collapsed into 'not confirmed "
              "yet', causes no state transition, and the marker clears on the next "
              "genuine RPC answer. A failed marker write is never silent either: "
              "it throws AVN_MARKER_WRITE_FAILED out of the watcher and the ops "
              "read annotates the row marker_write_failed instead of a plain null. "
              "Fixes the live defect that stranded job_20261221_9f098a's confirmed "
              "funding tx (0xc8e3c11d...) behind a false funding_tx_not_found. "
              "Agent payload UNCHANGED at 1.1.0 (sha256 5d18e175...) — no anchor. "
              "Snapshot byte-untouched (828 entries, head 07e9c476...). All version "
              "pins restamped. "
              "Base v3.814.")
out = header_new + "\n" + body
with open(DST, "w", encoding="utf-8") as f:
    f.write(out)
print("wrote", DST, len(out), "chars")
assert hashlib.md5(open(SRC, encoding="utf-8").read().encode("utf-8")).hexdigest() == src_md5_before
print("checks: v3.814 source byte-untouched (md5", src_md5_before + ")")
