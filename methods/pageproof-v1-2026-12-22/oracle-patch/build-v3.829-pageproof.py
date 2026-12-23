#!/usr/bin/env python3
"""Build asinmolt-worker.v3.829.js from the on-disk v3.828 source (live
worker_version = 3.828, ledger head seq 849, settled 3, QUEST-004 47/50).

Two changes, both for the PageProof build (committee invention round,
Dennis 2026-12-22, all permissions granted):

1. CANONICAL HOME (Dennis 2026-12-22 21:05 CST: "If it rely on a
   corporate platform they hold the keys. asin-hhc.org is your way."):
   one new outermost layer serving the kit from asin-hhc.org itself —
     GET /pageproof          -> the verifier page (kit verifier.html)
     GET /pageproof/kit      -> the sealed kit bundle (tar.gz download)
     GET /pageproof/manifest -> the bundle's MANIFEST.sha256
   The bytes are embedded (base64) from the sealed v1.1 bundle at build
   time: bundle pageproof-kit-v1.1.tar.gz, 21,740 bytes, sha256
   0f00a52cb41dbeb14642134e68b5138acdbc4e9fc7e4e4880521692dd2f882c9.
   GitHub/archive.org/Zenodo/HF stay mirrors; the manifest hash is the
   check against this canonical anchor.

2. ORACLE ERROR SURFACING: the v3.828 oracle block is wrapped in a
   catch that returns the thrown error as structured JSON
   (ORACLE_INTERNAL + message + stack head) instead of the platform
   1101 page. v3.828 live verification showed the oracle's D1-touching
   routes returning 1101 while validation/fallthrough answered; the
   layer + real avn811 helpers pass in a local node reproduction
   against a fake D1, so the exact live throw is surfaced by this
   catch and fixed forward.

Nothing else changes: every other route falls through untouched, the
embedded ledger snapshot stays byte-untouched, the agent payload stays
1.1.0. Manifest additions in the same change (route-manifest.txt):
/pageproof 200, /pageproof/kit 200, /pageproof/manifest 200 (185->188).

THIS SCRIPT BUILDS ONLY. Deployment is a separate release step:
  python3 deploy-worker.py asinmolt-worker.v3.829.js --builder pageproof-v3829
"""
import base64, hashlib, json, os, re, subprocess

CF = os.path.expanduser("~/workspace/cloudflare")
PP = os.path.expanduser("~/workspace/pageproof")
SRC = os.path.join(CF, "asinmolt-worker.v3.828.js")
DST = os.path.join(CF, "asinmolt-worker.v3.829.js")
assert not os.path.exists(DST), f"DST exists, refusing to overwrite: {DST}"

SRC_SHA = "00bdb8b982848fb4ba960bc7feecdd47d451ae14904a2cca5a8ecacf3c6394d6"
SNAP_HASH = "07e9c47689301ded174ffe3e68a17f896c2e98f45debffe05c3addf8c639f864"
BUNDLE_SHA = "0f00a52cb41dbeb14642134e68b5138acdbc4e9fc7e4e4880521692dd2f882c9"

bundle = open(os.path.join(PP, "pageproof-kit-v1.1.tar.gz"), "rb").read()
assert hashlib.sha256(bundle).hexdigest() == BUNDLE_SHA, "bundle hash drifted"
verifier = open(os.path.join(PP, "verifier.html"), "rb").read()
manifest_txt = open(os.path.join(PP, "MANIFEST.sha256"), "rb").read()
# the manifest embedded must be the bundle's own manifest
import tarfile, io
with tarfile.open(fileobj=io.BytesIO(bundle), mode="r:gz") as tf:
    inner_man = tf.extractfile("pageproof-kit-v1.1/MANIFEST.sha256").read()
assert inner_man == manifest_txt, "MANIFEST.sha256 != bundle manifest"
print("checks: bundle v1.1 hash + manifest match the sealed bundle")

# ---- 0. live preflight --------------------------------------------------------
def fetch(path):
    out = subprocess.run(["curl", "-sL", "-m", "30", "-A",
                          "Mozilla/5.0 (pageproof-v3.829 build check)",
                          "https://asin-hhc.org" + path],
                         capture_output=True, check=True).stdout
    return out.decode("utf-8")

STATUS = json.loads(fetch("/status.json"))
assert STATUS["worker_version"] == "3.828", STATUS["worker_version"]
assert STATUS["honest_counts"]["ledger_seq"] == 849
assert STATUS["honest_counts"]["settled"] == 3
assert STATUS["honest_counts"]["quest_004_slots"] == "47/50"
assert STATUS["honest_counts"]["join_001_claimed"] == "0/100"
code = subprocess.run(["curl", "-s", "-o", "/dev/null", "-m", "30", "-w",
                       "%{http_code}", "https://asin-hhc.org/pageproof"],
                      capture_output=True, check=True).stdout.decode()
assert code != "200", f"live /pageproof already answers 200 (status {code})"
print(f"preflight OK: live v3.828, counts 849/3/47-50; /pageproof pre-deploy status {code}")

# ---- 1. restamp, masked (v3.827 scaffolding, unchanged) -----------------------
src = open(SRC, encoding="utf-8").read()
src_sha_before = hashlib.sha256(src.encode("utf-8")).hexdigest()
assert src_sha_before == SRC_SHA, src_sha_before
first_nl = src.index("\n")
header_old, body = src[:first_nl], src[first_nl + 1:]
assert header_old.startswith("// asinmolt-proxy v3.828 ("), header_old[:60]
assert header_old.rstrip().endswith("Base v3.827."), header_old[-60:]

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
    n1 = text.count('\\"3.828\\"')
    text = text.replace('\\"3.828\\"', '\\"3.829\\"')
    n2 = text.count('"3.828"')
    text = text.replace('"3.828"', '"3.829"')
    n3 = text.count('v3.828')
    text = text.replace('v3.828', 'v3.829')
    return text, n1, n2, n3

markers_before = {k: body.count(k) for k in ("x-avn-828", "x-avn-827")}
out_parts, tot = [], [0, 0, 0]
data_before = data_after = 0
for (x, y, is_masked) in segments:
    seg = body[x:y]
    if is_masked:
        out_parts.append(seg)
    else:
        data_before += seg.count("3.828") - seg.count('\\"3.828\\"') - seg.count('"3.828"') - seg.count('v3.828')
        seg, n1, n2, n3 = restamp(seg)
        tot[0] += n1; tot[1] += n2; tot[2] += n3
        data_after += seg.count("3.828")
        out_parts.append(seg)
body = "".join(out_parts)
print(f"restamp (unmasked only): esc-pin x{tot[0]}, quoted-pin x{tot[1]}, v-marker x{tot[2]}; "
      f"data '3.828' before={data_before} after={data_after}")
assert data_after == data_before
assert len(body) == len(src) - (first_nl + 1), "restamp changed body length"
for k, v in markers_before.items():
    assert body.count(k) == v, f"marker {k} disturbed"

m = re.search(r'LEDGER_SNAPSHOT\s*=\s*', body)
lit, _ = scan_literal(body, m.end())
assert lit == snap_lit_before, "snapshot literal changed"
snap = json.loads(json.loads(lit))
assert snap["head_seq"] == 828 and snap["head_hash"] == SNAP_HASH
print("checks: snapshot untouched (head 828, 828 entries:", len(snap["entries"]) == 828, ")")
assert "5d18e175cb7acfc33db32569ab467bdc683d186f191ceefaa20f3a9fa4da94b1" in body, "payload sha changed"
print("checks: agent payload unchanged (1.1.0, sha256 5d18e175...)")

# ---- 2a. wrap the v3.828 oracle block in an error-surfacing catch -------------
ORACLE_IF = 'if(_u.pathname.startsWith("/v1/oracle/")){'
assert body.count(ORACLE_IF) == 1
oi = body.index(ORACLE_IF)
depth, started, oj = 0, False, oi
while True:
    ch = body[oj]
    if ch == '{':
        depth += 1; started = True
    elif ch == '}':
        depth -= 1
        if started and depth == 0:
            break
    oj += 1
CATCH_JS = ('}catch(_e828){return new Response(JSON.stringify({error:{code:"ORACLE_INTERNAL",'
            'message:String(_e828&&_e828.message||_e828).slice(0,300),'
            'stack:String(_e828&&_e828.stack||"").split("\\n").slice(0,5).join(" | ").slice(0,900)}}),'
            '{status:500,headers:{"content-type":"application/json; charset=utf-8","cache-control":"no-store","x-avn-828":"refusal-oracle"}});}')
body = body[:oi] + ORACLE_IF + "try{" + body[oi + len(ORACLE_IF):oj] + CATCH_JS + body[oj:]
assert body.count("ORACLE_INTERNAL") == 1
print("checks: oracle block wrapped in ORACLE_INTERNAL catch")

# ---- 2b. insert the canonical /pageproof layer ---------------------------------
def replace_once(text, old, new, label):
    assert text.count(old) == 1, f"{label}: anchor count {text.count(old)}"
    return text.replace(old, new, 1)

FETCH_HEAD = ('export default {\n'
              '  async fetch(request, env, ctx) {\n'
              '    const _u = new URL(request.url);')
b64 = lambda b: base64.b64encode(b).decode()
LAYER_JS = (
    '\n    // PAGEPROOF CANONICAL HOME (v3.829, 2026-12-22) — outermost layer.\n'
    '    // The kit lives on asin-hhc.org, our domain and worker (Dennis\n'
    '    // 2026-12-22 21:05 CST: "If it rely on a corporate platform they\n'
    '    // hold the keys. asin-hhc.org is your way."). GET /pageproof\n'
    '    // serves the verifier page, GET /pageproof/kit the sealed kit\n'
    '    // bundle (pageproof-kit-v1.1.tar.gz, sha256 ' + BUNDLE_SHA + '),\n'
    '    // GET /pageproof/manifest the bundle MANIFEST.sha256. Bytes are\n'
    '    // embedded at build time from the sealed bundle; mirrors\n'
    '    // (GitHub, archive.org, Zenodo, HF) carry the same manifest hash\n'
    '    // and are checked against this canonical anchor.\n'
    '    if(request.method==="GET"&&(_u.pathname==="/pageproof"||_u.pathname==="/pageproof/kit"||_u.pathname==="/pageproof/manifest")){\n'
    '      const _b64_829=(s)=>{const bin=atob(s);const u=new Uint8Array(bin.length);for(let i=0;i<bin.length;i++)u[i]=bin.charCodeAt(i);return u;};\n'
    '      if(_u.pathname==="/pageproof") return new Response(_b64_829(PP_HTML_B64_829),{status:200,headers:{"content-type":"text/html; charset=utf-8","cache-control":"public, max-age=300","x-avn-829":"pageproof-canonical"}});\n'
    '      if(_u.pathname==="/pageproof/kit") return new Response(_b64_829(PP_KIT_B64_829),{status:200,headers:{"content-type":"application/gzip","content-disposition":"attachment; filename=\\"pageproof-kit-v1.1.tar.gz\\"","cache-control":"public, max-age=300","x-avn-829":"pageproof-canonical","x-pageproof-bundle-sha256":"' + BUNDLE_SHA + '"}});\n'
    '      return new Response(PP_MANIFEST_829,{status:200,headers:{"content-type":"text/plain; charset=utf-8","cache-control":"public, max-age=300","x-avn-829":"pageproof-canonical"}});\n'
    '    }\n'
    '    const PP_HTML_B64_829="' + b64(verifier) + '";\n'
    '    const PP_KIT_B64_829="' + b64(bundle) + '";\n'
    '    const PP_MANIFEST_829=' + json.dumps(manifest_txt.decode()) + ';'
)
# const declarations must precede use inside the block above at runtime:
# JS const is block-scoped and NOT hoisted usable-before-declaration, so
# declare first, then the if. Rebuild the layer in that order.
LAYER_JS = (
    '\n    // PAGEPROOF CANONICAL HOME (v3.829, 2026-12-22) — outermost layer.\n'
    '    // The kit lives on asin-hhc.org, our domain and worker (Dennis\n'
    '    // 2026-12-22 21:05 CST: "If it rely on a corporate platform they\n'
    '    // hold the keys. asin-hhc.org is your way."). GET /pageproof\n'
    '    // serves the verifier page, GET /pageproof/kit the sealed kit\n'
    '    // bundle (pageproof-kit-v1.1.tar.gz, sha256 ' + BUNDLE_SHA + '),\n'
    '    // GET /pageproof/manifest the bundle MANIFEST.sha256. Bytes are\n'
    '    // embedded at build time from the sealed bundle; mirrors\n'
    '    // (GitHub, archive.org, Zenodo, HF) carry the same manifest hash\n'
    '    // and are checked against this canonical anchor.\n'
    '    const PP_HTML_B64_829="' + b64(verifier) + '";\n'
    '    const PP_KIT_B64_829="' + b64(bundle) + '";\n'
    '    const PP_MANIFEST_829=' + json.dumps(manifest_txt.decode()) + ';\n'
    '    if(request.method==="GET"&&(_u.pathname==="/pageproof"||_u.pathname==="/pageproof/kit"||_u.pathname==="/pageproof/manifest")){\n'
    '      const _b64_829=(s)=>{const bin=atob(s);const u=new Uint8Array(bin.length);for(let i=0;i<bin.length;i++)u[i]=bin.charCodeAt(i);return u;};\n'
    '      if(_u.pathname==="/pageproof") return new Response(_b64_829(PP_HTML_B64_829),{status:200,headers:{"content-type":"text/html; charset=utf-8","cache-control":"public, max-age=300","x-avn-829":"pageproof-canonical"}});\n'
    '      if(_u.pathname==="/pageproof/kit") return new Response(_b64_829(PP_KIT_B64_829),{status:200,headers:{"content-type":"application/gzip","content-disposition":"attachment; filename=\\"pageproof-kit-v1.1.tar.gz\\"","cache-control":"public, max-age=300","x-avn-829":"pageproof-canonical","x-pageproof-bundle-sha256":"' + BUNDLE_SHA + '"}});\n'
    '      return new Response(PP_MANIFEST_829,{status:200,headers:{"content-type":"text/plain; charset=utf-8","cache-control":"public, max-age=300","x-avn-829":"pageproof-canonical"}});\n'
    '    }'
)
body = replace_once(body, FETCH_HEAD, FETCH_HEAD + LAYER_JS, "v3.829 outermost layer")
assert body.count("x-avn-829") == 3, "layer marker count wrong"
assert body.count("x-avn-828") == markers_before["x-avn-828"] + 1, "oracle catch adds one x-avn-828"
print("checks: v3.829 canonical layer inserted at fetch head")

# ---- 3. header + write -----------------------------------------------------------
header_new = ("// asinmolt-proxy v3.829 (2026-12-22): PAGEPROOF CANONICAL HOME + ORACLE "
              "ERROR SURFACING (built by build-v3.829-pageproof.py; deployment is a "
              "separate release step via deploy-worker.py; route manifest gains "
              "/pageproof, /pageproof/kit, /pageproof/manifest — 185 -> 188): one new "
              "outermost layer serving the PageProof kit from asin-hhc.org itself "
              "(GET /pageproof = verifier page; GET /pageproof/kit = sealed bundle "
              "pageproof-kit-v1.1.tar.gz sha256 0f00a52c...; GET /pageproof/manifest "
              "= MANIFEST.sha256; bytes embedded at build time from the sealed "
              "bundle), per Dennis 2026-12-22 21:05 CST (canonical = asin-hhc.org; "
              "GitHub/archive.org/Zenodo/HF are mirrors carrying the manifest hash). "
              "Plus the v3.828 oracle block wrapped in an ORACLE_INTERNAL catch that "
              "returns the thrown error as structured JSON instead of the platform "
              "1101 page (v3.828 live check: D1-touching oracle routes 1101 while "
              "validation/fallthrough answered; local node repro of the layer + real "
              "avn811 helpers passes — the catch surfaces the exact live throw). "
              "Nothing else changes: every other route falls through untouched; the "
              "embedded snapshot stays byte-untouched (828 entries, head "
              "07e9c476...); agent payload UNCHANGED at 1.1.0 (sha256 5d18e175...). "
              "All version pins restamped. Base v3.828.")
out = header_new + "\n" + header_old + "\n" + body
with open(DST, "w", encoding="utf-8") as f:
    f.write(out)
print("wrote", DST, len(out), "chars")
print("sha256:", hashlib.sha256(out.encode("utf-8")).hexdigest())
assert hashlib.sha256(open(SRC, encoding="utf-8").read().encode("utf-8")).hexdigest() == src_sha_before
print("checks: v3.828 source byte-untouched")
