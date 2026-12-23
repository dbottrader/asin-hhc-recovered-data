#!/usr/bin/env python3
"""Build asinmolt-worker.v3.830.js from the on-disk v3.829 source (live
worker_version = 3.829, ledger head seq 849, settled 3, QUEST-004 47/50).

THE FIX. v3.829's ORACLE_INTERNAL catch surfaced the exact v3.828
defect: "ReferenceError: avn811All is not defined at Object.fetch".
The avn811* registry helpers (and mcpLedger) are scoped INSIDE the
inner handler function — the outermost fetch cannot see them. The
working outer layers (e.g. v3.812 live-state) never call them; they
use raw env.AVN_D1 calls. So v3.830 replaces the whole oracle layer
with a SELF-CONTAINED one:

  - raw D1 prepare/bind/first/all/run/batch only;
  - the ledger canon replicated exactly from avn811CanonHash:
    sha256hex(utf8('{"actor":'+pyStr(actor)+',"kind":'+pyStr(kind)+
    ',"payload":'+pyStr(payload)+',"prev_hash":'+pyStr(prev_hash)+
    ',"ts":'+ts+'}')) with pyStr = JSON.stringify with non-ASCII
    \\uXXXX escaping, actor "avn-registry";
  - merged head read from avn_ledger_appends (tail row), falling back
    to the pinned snapshot head (seq 828, hash 07e9c476...) when the
    overlay is empty — the same head avn811BuildAnchor computes;
  - anchor writes retried x3 (a seq race recomputes the head);
  - no avn811Init call: the registry tables are created by the
    registry's own init on its own routes and already exist.
  The ORACLE_INTERNAL catch stays (structured errors, never the
  platform 1101 page). Concurrency bound, stated honestly: two
  verdicts landing in the same instant on one claim can overwrite
  each other's jobs-doc update (last writer wins on the doc); both
  ledger appends always stand, hash-chained and seq-unique.

ALSO: the canonical /pageproof layer's embedded bundle is refreshed
v1.1 -> v1.2 (SPEC gains the Related Topics section; oracle-patch
gains the v3.829 build script). Bundle pageproof-kit-v1.2.tar.gz,
25,332 bytes, sha256
10896bcd61c7c93c4f46624db678c7d75134648977d6237750f319d5776a9cc4.
Routes and route manifest unchanged (188).

THIS SCRIPT BUILDS ONLY. Deployment is a separate release step:
  python3 deploy-worker.py asinmolt-worker.v3.830.js --builder pageproof-v3830
"""
import base64, hashlib, io, json, os, re, subprocess, tarfile

CF = os.path.expanduser("~/workspace/cloudflare")
PP = os.path.expanduser("~/workspace/pageproof")
SRC = os.path.join(CF, "asinmolt-worker.v3.829.js")
DST = os.path.join(CF, "asinmolt-worker.v3.830.js")
assert not os.path.exists(DST), f"DST exists, refusing to overwrite: {DST}"

SRC_SHA = "52173a9778bbcb483c1b44717ac72d86bee3d80c0babe5d3693d0f14033148bb"
SNAP_HASH = "07e9c47689301ded174ffe3e68a17f896c2e98f45debffe05c3addf8c639f864"
BUNDLE_SHA = "10896bcd61c7c93c4f46624db678c7d75134648977d6237750f319d5776a9cc4"
OLD_BUNDLE_SHA = "0f00a52cb41dbeb14642134e68b5138acdbc4e9fc7e4e4880521692dd2f882c9"

bundle = open(os.path.join(PP, "pageproof-kit-v1.2.tar.gz"), "rb").read()
assert hashlib.sha256(bundle).hexdigest() == BUNDLE_SHA, "bundle hash drifted"
verifier = open(os.path.join(PP, "verifier.html"), "rb").read()
with tarfile.open(fileobj=io.BytesIO(bundle), mode="r:gz") as tf:
    manifest_txt = tf.extractfile("pageproof-kit-v1.2/MANIFEST.sha256").read()
print("checks: bundle v1.2 hash OK; manifest read from inside the bundle")

# ---- 0. live preflight --------------------------------------------------------
def fetch(path):
    out = subprocess.run(["curl", "-sL", "-m", "30", "-A",
                          "Mozilla/5.0 (oraclefix-v3.830 build check)",
                          "https://asin-hhc.org" + path],
                         capture_output=True, check=True).stdout
    return out.decode("utf-8")

STATUS = json.loads(fetch("/status.json"))
assert STATUS["worker_version"] == "3.829", STATUS["worker_version"]
assert STATUS["honest_counts"]["ledger_seq"] == 849
assert STATUS["honest_counts"]["settled"] == 3
assert STATUS["honest_counts"]["quest_004_slots"] == "47/50"
kit = subprocess.run(["curl", "-sL", "-m", "30", "https://asin-hhc.org/pageproof/kit"],
                     capture_output=True, check=True).stdout
assert hashlib.sha256(kit).hexdigest() == OLD_BUNDLE_SHA, "live /pageproof/kit is not the v1.1 bundle"
print("preflight OK: live v3.829, counts 849/3/47-50; /pageproof/kit serves v1.1 (will refresh to v1.2)")

# ---- 1. restamp, masked (v3.827 scaffolding, unchanged) -----------------------
src = open(SRC, encoding="utf-8").read()
src_sha_before = hashlib.sha256(src.encode("utf-8")).hexdigest()
assert src_sha_before == SRC_SHA, src_sha_before
first_nl = src.index("\n")
header_old, body = src[:first_nl], src[first_nl + 1:]
assert header_old.startswith("// asinmolt-proxy v3.829 ("), header_old[:60]
assert header_old.rstrip().endswith("Base v3.828."), header_old[-60:]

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
    n1 = text.count('\\"3.829\\"')
    text = text.replace('\\"3.829\\"', '\\"3.830\\"')
    n2 = text.count('"3.829"')
    text = text.replace('"3.829"', '"3.830"')
    n3 = text.count('v3.829')
    text = text.replace('v3.829', 'v3.830')
    return text, n1, n2, n3

out_parts, tot = [], [0, 0, 0]
data_before = data_after = 0
for (x, y, is_masked) in segments:
    seg = body[x:y]
    if is_masked:
        out_parts.append(seg)
    else:
        data_before += seg.count("3.829") - seg.count('\\"3.829\\"') - seg.count('"3.829"') - seg.count('v3.829')
        seg, n1, n2, n3 = restamp(seg)
        tot[0] += n1; tot[1] += n2; tot[2] += n3
        data_after += seg.count("3.829")
        out_parts.append(seg)
body = "".join(out_parts)
print(f"restamp (unmasked only): esc-pin x{tot[0]}, quoted-pin x{tot[1]}, v-marker x{tot[2]}; "
      f"data '3.829' before={data_before} after={data_after}")
assert data_after == data_before
assert len(body) == len(src) - (first_nl + 1), "restamp changed body length"

m = re.search(r'LEDGER_SNAPSHOT\s*=\s*', body)
lit, _ = scan_literal(body, m.end())
assert lit == snap_lit_before, "snapshot literal changed"
snap = json.loads(json.loads(lit))
assert snap["head_seq"] == 828 and snap["head_hash"] == SNAP_HASH
print("checks: snapshot untouched (head 828, 828 entries:", len(snap["entries"]) == 828, ")")
assert "5d18e175cb7acfc33db32569ab467bdc683d186f191ceefaa20f3a9fa4da94b1" in body, "payload sha changed"
print("checks: agent payload unchanged (1.1.0, sha256 5d18e175...)")

# ---- 2. replace both outermost layers (PP canonical + oracle) -------------------
pp_start = body.index("    // PAGEPROOF CANONICAL HOME")
_tdm_idx = body.index("TDM RESERVATION — outermost layer")
tdm_start = body.rindex("\n", 0, _tdm_idx) + 1
assert pp_start < tdm_start
b64 = lambda b: base64.b64encode(b).decode()
PP_LAYER = (
    '    // PAGEPROOF CANONICAL HOME (v3.830, 2026-12-22) — outermost layer.\n'
    '    // The kit lives on asin-hhc.org, our domain and worker (Dennis\n'
    '    // 2026-12-22 21:05 CST: "If it rely on a corporate platform they\n'
    '    // hold the keys. asin-hhc.org is your way."). GET /pageproof\n'
    '    // serves the verifier page, GET /pageproof/kit the sealed kit\n'
    '    // bundle (pageproof-kit-v1.2.tar.gz, sha256 ' + BUNDLE_SHA + '),\n'
    '    // GET /pageproof/manifest the bundle MANIFEST.sha256. Bytes are\n'
    '    // embedded at build time from the sealed bundle; mirrors\n'
    '    // (GitHub, archive.org, Zenodo, HF) carry the same manifest hash\n'
    '    // and are checked against this canonical anchor.\n'
    '    const PP_HTML_B64_830="' + b64(verifier) + '";\n'
    '    const PP_KIT_B64_830="' + b64(bundle) + '";\n'
    '    const PP_MANIFEST_830=' + json.dumps(manifest_txt.decode()) + ';\n'
    '    if(request.method==="GET"&&(_u.pathname==="/pageproof"||_u.pathname==="/pageproof/kit"||_u.pathname==="/pageproof/manifest")){\n'
    '      const _b64_830=(s)=>{const bin=atob(s);const u=new Uint8Array(bin.length);for(let i=0;i<bin.length;i++)u[i]=bin.charCodeAt(i);return u;};\n'
    '      if(_u.pathname==="/pageproof") return new Response(_b64_830(PP_HTML_B64_830),{status:200,headers:{"content-type":"text/html; charset=utf-8","cache-control":"public, max-age=300","x-avn-830":"pageproof-canonical"}});\n'
    '      if(_u.pathname==="/pageproof/kit") return new Response(_b64_830(PP_KIT_B64_830),{status:200,headers:{"content-type":"application/gzip","content-disposition":"attachment; filename=\\"pageproof-kit-v1.2.tar.gz\\"","cache-control":"public, max-age=300","x-avn-830":"pageproof-canonical","x-pageproof-bundle-sha256":"' + BUNDLE_SHA + '"}});\n'
    '      return new Response(PP_MANIFEST_830,{status:200,headers:{"content-type":"text/plain; charset=utf-8","cache-control":"public, max-age=300","x-avn-830":"pageproof-canonical"}});\n'
    '    }\n'
)
ORACLE_LAYER = r'''
    // PUBLIC REFUSAL ORACLE (v3.830, 2026-12-22) — outermost layer,
    // SELF-CONTAINED. The v3.828 layer called the avn811* registry
    // helpers; v3.829's catch surfaced the defect: those helpers are
    // scoped inside the inner handler and are not defined at the
    // outermost fetch. This layer therefore uses raw AVN_D1 calls
    // only and replicates the ledger canon exactly (avn811CanonHash:
    // sha256 over the pyStr-canonical body, actor "avn-registry";
    // merged head = avn_ledger_appends tail, else the pinned snapshot
    // head seq 828 / 07e9c476...). No avn811Init: the registry tables
    // are created by the registry's own init and already exist.
    // Routes: POST /v1/oracle/claim {url, digest} -> OPEN claim +
    // ORACLE_CLAIM anchor; POST /v1/oracle/verdict {claim_id, runner,
    // recomputed_digest} -> MATCH or REFUSAL + ORACLE_VERDICT anchor
    // (claims stay OPEN; exact duplicates return duplicate:true);
    // GET /v1/oracle/claim/{id}; GET /v1/oracle/claims. Committee
    // invention round, Dennis 2026-12-22; kit: asin-hhc.org/pageproof.
    if(_u.pathname.startsWith("/v1/oracle/")){
      try{
      const _db830=env&&env.AVN_D1;
      const _jr830=(obj,st)=>new Response(JSON.stringify(obj),{status:st||200,headers:{"content-type":"application/json; charset=utf-8","cache-control":"no-store","x-avn-830":"refusal-oracle"}});
      if(!_db830) return _jr830({error:{code:"ORACLE_DB_UNAVAILABLE",message:"AVN_D1 binding is not provisioned on this deployment"}},500);
      const _pyStr830=(s)=>JSON.stringify(String(s)).replace(/[\u007f-\uffff]/g,(c)=>"\\u"+c.charCodeAt(0).toString(16).padStart(4,"0"));
      const _sha830=async(bytes)=>{const h=await crypto.subtle.digest("SHA-256",bytes);return Array.from(new Uint8Array(h)).map(x=>x.toString(16).padStart(2,"0")).join("");};
      const _canon830=async(e)=>{const ts=Number.isInteger(e.ts)?String(e.ts):JSON.stringify(e.ts);const body='{"actor":'+_pyStr830(e.actor)+',"kind":'+_pyStr830(e.kind)+',"payload":'+_pyStr830(e.payload)+',"prev_hash":'+_pyStr830(e.prev_hash)+',"ts":'+ts+'}';return _sha830(new TextEncoder().encode(body));};
      const _anchor830=async(kind,payloadObj,stateStmts)=>{
        let lastErr=null;
        for(let a=0;a<3;a++){
          try{
            const tail=await _db830.prepare("SELECT seq, hash FROM avn_ledger_appends ORDER BY seq DESC LIMIT 1").first();
            const headSeq=tail?tail.seq:828, headHash=tail?tail.hash:"07e9c47689301ded174ffe3e68a17f896c2e98f45debffe05c3addf8c639f864";
            const entry={seq:headSeq+1,ts:Math.floor(Date.now()/1000),actor:"avn-registry",kind:kind,payload:JSON.stringify(payloadObj),prev_hash:headHash};
            entry.hash=await _canon830(entry);
            const astmt=_db830.prepare("INSERT INTO avn_ledger_appends(seq, ts, actor, kind, payload, prev_hash, hash) VALUES (?, ?, ?, ?, ?, ?, ?)").bind(entry.seq,entry.ts,entry.actor,entry.kind,entry.payload,entry.prev_hash,entry.hash);
            const stmts=(stateStmts||[]).concat([astmt]);
            if(stmts.length===1) await stmts[0].run(); else await _db830.batch(stmts);
            return entry;
          }catch(e){ lastErr=e; }
        }
        throw lastErr;
      };
      const _bad830=(code,message)=>_jr830({error:{code:code,message:message}},400);
      const _now830=()=>new Date().toISOString();
      const _p830=_u.pathname;
      if(request.method==="POST"&&_p830==="/v1/oracle/claim"){
        let b830=null; try{ b830=await request.json(); }catch(e){}
        if(!b830||typeof b830!=="object") return _bad830("INVALID_JSON","JSON body required: {url, digest}");
        const url830=b830.url, dig830=b830.digest||b830.expected_digest;
        if(typeof url830!=="string"||!/^https?:\/\/\S+$/.test(url830)||url830.length>2048) return _bad830("INVALID_URL","url must be an http(s) URL, max 2048 chars");
        if(typeof dig830!=="string"||!/^[0-9a-f]{64}$/.test(dig830)) return _bad830("INVALID_DIGEST","digest must be a lowercase sha256 hex string (64 chars)");
        const claim830="oracle_"+crypto.randomUUID().replace(/-/g,"").slice(0,24);
        const now830=_now830();
        const doc830={schema:"asin-hhc/oracle-claim/1",claim_id:claim830,type:"ORACLE_CLAIM",status:"OPEN",url:url830,expected_digest:dig830,claimant:(typeof b830.claimant==="string"?b830.claimant.slice(0,120):null),note:(typeof b830.note==="string"?b830.note.slice(0,500):null),verdicts:[],created_at:now830,updated_at:now830};
        try{
          const entry830=await _anchor830("ORACLE_CLAIM",{claim_id:claim830,url:url830,expected_digest:dig830},[_db830.prepare("INSERT INTO avn_jobs(job_id, type, status, doc, created_at, updated_at) VALUES (?, 'ORACLE_CLAIM', 'OPEN', ?, ?, ?)").bind(claim830,JSON.stringify(doc830),now830,now830)]);
          return _jr830({schema:"asin-hhc/oracle-claim/1",claim_id:claim830,receipt_id:claim830,status:"OPEN",url:url830,expected_digest:dig830,ledger_seq:entry830.seq,ledger_hash:entry830.hash,read:"https://asin-hhc.org/v1/oracle/claim/"+claim830},201);
        }catch(e){ return _jr830({error:{code:"ANCHOR_FAILED",message:String(e&&e.message||e).slice(0,300)}},500); }
      }
      if(request.method==="POST"&&_p830==="/v1/oracle/verdict"){
        let b830=null; try{ b830=await request.json(); }catch(e){}
        if(!b830||typeof b830!=="object") return _bad830("INVALID_JSON","JSON body required: {claim_id, runner, recomputed_digest}");
        const cid830=b830.claim_id, run830=b830.runner, rd830=b830.recomputed_digest;
        if(typeof cid830!=="string"||!/^oracle_[0-9a-f]{24}$/.test(cid830)) return _bad830("INVALID_CLAIM_ID","claim_id must be an oracle claim id");
        if(typeof run830!=="string"||!run830.trim()||run830.length>120) return _bad830("INVALID_RUNNER","runner (your public name) is required, max 120 chars");
        if(typeof rd830!=="string"||!/^[0-9a-f]{64}$/.test(rd830)) return _bad830("INVALID_DIGEST","recomputed_digest must be a lowercase sha256 hex string (64 chars)");
        const row830=await _db830.prepare("SELECT doc FROM avn_jobs WHERE job_id = ?").bind(cid830).first();
        if(!row830) return _jr830({error:{code:"CLAIM_NOT_FOUND",message:"no such oracle claim"}},404);
        const doc830=JSON.parse(row830.doc);
        const verdict830=(rd830===doc830.expected_digest)?"MATCH":"REFUSAL";
        const dup830=(doc830.verdicts||[]).some(v=>v.runner===run830.trim()&&v.recomputed_digest===rd830);
        if(dup830) return _jr830({schema:"asin-hhc/oracle-verdict/1",claim_id:cid830,runner:run830.trim(),recomputed_digest:rd830,verdict:verdict830,duplicate:true},200);
        const ventry830={runner:run830.trim(),recomputed_digest:rd830,verdict:verdict830,submitted_at:_now830()};
        doc830.verdicts=(doc830.verdicts||[]).concat([ventry830]);
        doc830.updated_at=ventry830.submitted_at;
        try{
          const entry830=await _anchor830("ORACLE_VERDICT",{claim_id:cid830,runner:ventry830.runner,recomputed_digest:rd830,verdict:verdict830},[_db830.prepare("UPDATE avn_jobs SET doc = ?, updated_at = ? WHERE job_id = ?").bind(JSON.stringify(doc830),ventry830.submitted_at,cid830)]);
          return _jr830({schema:"asin-hhc/oracle-verdict/1",claim_id:cid830,runner:ventry830.runner,recomputed_digest:rd830,verdict:verdict830,ledger_seq:entry830.seq,ledger_hash:entry830.hash},201);
        }catch(e){ return _jr830({error:{code:"ANCHOR_FAILED",message:String(e&&e.message||e).slice(0,300)}},500); }
      }
      if(request.method==="GET"&&_p830==="/v1/oracle/claims"){
        const rows830=await _db830.prepare("SELECT doc FROM avn_jobs WHERE type = 'ORACLE_CLAIM' ORDER BY created_at DESC LIMIT 50").all();
        return _jr830({schema:"asin-hhc/oracle-claims/1",claims:((rows830&&rows830.results)||[]).map(r=>JSON.parse(r.doc))},200);
      }
      if(request.method==="GET"&&_p830.startsWith("/v1/oracle/claim/")){
        const cid830=_p830.slice("/v1/oracle/claim/".length);
        const row830=await _db830.prepare("SELECT doc FROM avn_jobs WHERE job_id = ?").bind(cid830).first();
        if(!row830) return _jr830({error:{code:"CLAIM_NOT_FOUND",message:"no such oracle claim"}},404);
        return _jr830(JSON.parse(row830.doc),200);
      }
      return _jr830({error:{code:"ORACLE_ROUTE_NOT_FOUND",message:"routes: POST /v1/oracle/claim, POST /v1/oracle/verdict, GET /v1/oracle/claim/{id}, GET /v1/oracle/claims"}},404);
      }catch(_e830){return new Response(JSON.stringify({error:{code:"ORACLE_INTERNAL",message:String(_e830&&_e830.message||_e830).slice(0,300),stack:String(_e830&&_e830.stack||"").split("\n").slice(0,5).join(" | ").slice(0,900)}}),{status:500,headers:{"content-type":"application/json; charset=utf-8","cache-control":"no-store","x-avn-830":"refusal-oracle"}});}
    }
'''
body = body[:pp_start] + PP_LAYER + ORACLE_LAYER + body[tdm_start:]
assert body.count("x-avn-830") == 5, body.count("x-avn-830")
assert "avn811All is not defined" not in body
assert body.count("ORACLE_INTERNAL") == 1
assert "PP_KIT_B64_829" not in body and "avn811All(_db828" not in body
print("checks: PP layer refreshed to v1.2 embeds; oracle layer self-contained")

# ---- 3. header + write -----------------------------------------------------------
header_new = ("// asinmolt-proxy v3.830 (2026-12-22): REFUSAL ORACLE FIX + PAGEPROOF "
              "BUNDLE v1.2 (built by build-v3.830-oraclefix.py; deployment is a "
              "separate release step via deploy-worker.py; route manifest unchanged "
              "at 188): the oracle layer is rewritten SELF-CONTAINED — v3.829's "
              "ORACLE_INTERNAL catch surfaced the v3.828 defect exactly "
              "(ReferenceError: avn811All is not defined at the outermost fetch; the "
              "avn811* helpers are scoped inside the inner handler), so the layer "
              "now uses raw AVN_D1 calls only and replicates the ledger canon "
              "exactly (avn811CanonHash: sha256 over the pyStr-canonical body, "
              "actor avn-registry; head = avn_ledger_appends tail else pinned "
              "snapshot head 828/07e9c476...), anchor retries x3, ORACLE_INTERNAL "
              "catch retained. The /pageproof canonical layer's embedded bundle "
              "refreshes v1.1 -> v1.2 (SPEC Related Topics section; oracle-patch "
              "gains the v3.829 build script): pageproof-kit-v1.2.tar.gz sha256 "
              "10896bcd... Nothing else changes: every other route falls through "
              "untouched; the embedded snapshot stays byte-untouched (828 entries, "
              "head 07e9c476...); agent payload UNCHANGED at 1.1.0 (sha256 "
              "5d18e175...). All version pins restamped. Base v3.829.")
out = header_new + "\n" + header_old + "\n" + body
with open(DST, "w", encoding="utf-8") as f:
    f.write(out)
print("wrote", DST, len(out), "chars")
print("sha256:", hashlib.sha256(out.encode("utf-8")).hexdigest())
assert hashlib.sha256(open(SRC, encoding="utf-8").read().encode("utf-8")).hexdigest() == src_sha_before
print("checks: v3.829 source byte-untouched")
