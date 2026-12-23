#!/usr/bin/env python3
"""Build asinmolt-worker.v3.828.js from the on-disk v3.827 source (live
worker_version = 3.827, ledger head seq 849, settled 3, QUEST-004 47/50).

PUBLIC REFUSAL ORACLE (committee invention round, Dennis 2026-12-22
20:44-20:51 CST, all permissions granted): one new outermost layer,
permissionless, on the existing AVN D1 ledger path — no new bindings,
no new tables (avn_jobs rows + hash-chained avn_ledger_appends via the
module's own avn811BuildAnchor):

  - POST /v1/oracle/claim {url, digest} -> creates an OPEN claim row
    (type ORACLE_CLAIM) + ledger anchor kind ORACLE_CLAIM; returns
    claim_id + ledger seq/hash (201).
  - POST /v1/oracle/verdict {claim_id, runner, recomputed_digest} ->
    MATCH if recomputed == claimed, REFUSAL otherwise; each verdict is
    its own ledger anchor (ORACLE_VERDICT); claims stay OPEN for any
    number of independent verdicts; exact duplicates return 200
    duplicate:true without a second anchor.
  - GET /v1/oracle/claim/{claim_id} -> the claim doc incl. verdicts.
  - GET /v1/oracle/claims -> the 50 most recent claims.

Nothing else changes: every other route falls through to the inner
handler untouched, the embedded ledger snapshot stays byte-untouched,
the agent payload stays 1.1.0. Manifest additions for the release step:
NONE (the oracle routes are verified independently post-deploy, same
convention as v3.827).

THIS SCRIPT BUILDS ONLY. Deployment is a separate release step:
  python3 deploy-worker.py asinmolt-worker.v3.828.js --builder pageproof-v3828
"""
import hashlib, json, os, re, subprocess

CF = os.path.expanduser("~/workspace/cloudflare")
SRC = os.path.join(CF, "asinmolt-worker.v3.827.js")
DST = os.path.join(CF, "asinmolt-worker.v3.828.js")
assert not os.path.exists(DST), f"DST exists, refusing to overwrite: {DST}"

SRC_SHA = "fcfcddd32e7b7057534ceebb795d56bb08be59ce6590cf53e0176864b2942a86"
SNAP_HASH = "07e9c47689301ded174ffe3e68a17f896c2e98f45debffe05c3addf8c639f864"

# ---- 0. live preflight --------------------------------------------------------
def fetch(path):
    out = subprocess.run(["curl", "-sL", "-m", "30", "-A",
                          "Mozilla/5.0 (oracle-v3.828 build check)",
                          "https://asin-hhc.org" + path],
                         capture_output=True, check=True).stdout
    return out.decode("utf-8")

STATUS = json.loads(fetch("/status.json"))
assert STATUS["worker_version"] == "3.827", STATUS["worker_version"]
assert STATUS["honest_counts"]["ledger_seq"] == 849
assert STATUS["honest_counts"]["settled"] == 3
assert STATUS["honest_counts"]["quest_004_slots"] == "47/50"
assert STATUS["honest_counts"]["join_001_claimed"] == "0/100"
code = subprocess.run(["curl", "-s", "-o", "/dev/null", "-m", "30", "-w",
                       "%{http_code}", "https://asin-hhc.org/v1/oracle/claims"],
                      capture_output=True, check=True).stdout.decode()
assert code != "200", f"live /v1/oracle/claims already answers 200 (status {code})"
print(f"preflight OK: live v3.827, counts 849/3/47-50; /v1/oracle/claims pre-deploy status {code}")

# ---- 1. restamp, masked (v3.827 scaffolding, unchanged) -----------------------
src = open(SRC, encoding="utf-8").read()
src_sha_before = hashlib.sha256(src.encode("utf-8")).hexdigest()
assert src_sha_before == SRC_SHA, src_sha_before
first_nl = src.index("\n")
header_old, body = src[:first_nl], src[first_nl + 1:]
assert header_old.startswith("// asinmolt-proxy v3.827 ("), header_old[:60]
assert header_old.rstrip().endswith("Base v3.826."), header_old[-60:]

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
    n1 = text.count('\\"3.827\\"')
    text = text.replace('\\"3.827\\"', '\\"3.828\\"')
    n2 = text.count('"3.827"')
    text = text.replace('"3.827"', '"3.828"')
    n3 = text.count('v3.827')
    text = text.replace('v3.827', 'v3.828')
    return text, n1, n2, n3

avn827_before = body.count("x-avn-827")
out_parts, tot = [], [0, 0, 0]
data_before = data_after = 0
for (x, y, is_masked) in segments:
    seg = body[x:y]
    if is_masked:
        out_parts.append(seg)
    else:
        data_before += seg.count("3.827") - seg.count('\\"3.827\\"') - seg.count('"3.827"') - seg.count('v3.827')
        seg, n1, n2, n3 = restamp(seg)
        tot[0] += n1; tot[1] += n2; tot[2] += n3
        data_after += seg.count("3.827")
        out_parts.append(seg)
body = "".join(out_parts)
print(f"restamp (unmasked only): esc-pin x{tot[0]}, quoted-pin x{tot[1]}, v-marker x{tot[2]}; "
      f"data '3.827' before={data_before} after={data_after}")
assert data_after == data_before
assert len(body) == len(src) - (first_nl + 1), "restamp changed body length"
assert body.count("x-avn-827") == avn827_before

m = re.search(r'LEDGER_SNAPSHOT\s*=\s*', body)
lit, _ = scan_literal(body, m.end())
assert lit == snap_lit_before, "snapshot literal changed"
snap = json.loads(json.loads(lit))
assert snap["head_seq"] == 828 and snap["head_hash"] == SNAP_HASH
print("checks: snapshot untouched (head 828, 828 entries:", len(snap["entries"]) == 828, ")")
assert "5d18e175cb7acfc33db32569ab467bdc683d186f191ceefaa20f3a9fa4da94b1" in body, "payload sha changed"
print("checks: agent payload unchanged (1.1.0, sha256 5d18e175...)")

# ---- 2. insert the new outermost layer -----------------------------------------
def replace_once(text, old, new, label):
    assert text.count(old) == 1, f"{label}: anchor count {text.count(old)}"
    return text.replace(old, new, 1)

FETCH_HEAD = ('export default {\n'
              '  async fetch(request, env, ctx) {\n'
              '    const _u = new URL(request.url);')
LAYER_JS = r'''
    // PUBLIC REFUSAL ORACLE (v3.828, 2026-12-22) — outermost layer.
    // Permissionless verdicts on public claims, on the existing AVN D1
    // ledger path (avn_jobs rows + hash-chained avn_ledger_appends via
    // the module's avn811BuildAnchor; no new bindings, no new tables).
    // POST /v1/oracle/claim {url, digest} opens a claim (status OPEN,
    // anchor kind ORACLE_CLAIM) and returns claim_id + ledger seq/hash.
    // POST /v1/oracle/verdict {claim_id, runner, recomputed_digest}
    // records MATCH (recomputed == claimed) or REFUSAL (differs), one
    // ledger anchor each (ORACLE_VERDICT); a claim stays OPEN for any
    // number of independent verdicts; exact duplicates return 200 with
    // duplicate:true and no second anchor. GET /v1/oracle/claim/{id}
    // and GET /v1/oracle/claims read back. Committee invention round,
    // Dennis 2026-12-22; kit: methods/pageproof-v1-2026-12-22.
    if(_u.pathname.startsWith("/v1/oracle/")){
      const _db828=env&&env.AVN_D1;
      const _jr828=(obj,st)=>new Response(JSON.stringify(obj),{status:st||200,headers:{"content-type":"application/json; charset=utf-8","cache-control":"no-store","x-avn-828":"refusal-oracle"}});
      if(!_db828) return _jr828({error:{code:"ORACLE_DB_UNAVAILABLE",message:"AVN_D1 binding is not provisioned on this deployment"}},500);
      const _helpers828={snapshotEntries:()=>{try{const s=(typeof mcpLedger==="function")?mcpLedger():null;return (s&&s.entries)||[];}catch(e){return[];}}};
      const _anchor828=async(kind,build)=>{
        let lastErr=null;
        for(let a=0;a<3;a++){
          try{
            const built=await build();
            const anch=await avn811BuildAnchor(_db828,_helpers828,kind,built.payload);
            const stmts=built.stmts.concat([anch.stmt]);
            if(stmts.length===1) await stmts[0].run(); else await _db828.batch(stmts);
            return {entry:anch.entry,built};
          }catch(e){ lastErr=e; }
        }
        throw lastErr;
      };
      const _bad828=(code,message)=>_jr828({error:{code,message}},400);
      try{ await avn811Init(_db828); }catch(e){}
      const _p828=_u.pathname;
      if(request.method==="POST"&&_p828==="/v1/oracle/claim"){
        let b828=null; try{ b828=await request.json(); }catch(e){}
        if(!b828||typeof b828!=="object") return _bad828("INVALID_JSON","JSON body required: {url, digest}");
        const url828=b828.url, dig828=b828.digest||b828.expected_digest;
        if(typeof url828!=="string"||!/^https?:\/\/\S+$/.test(url828)||url828.length>2048) return _bad828("INVALID_URL","url must be an http(s) URL, max 2048 chars");
        if(typeof dig828!=="string"||!/^[0-9a-f]{64}$/.test(dig828)) return _bad828("INVALID_DIGEST","digest must be a lowercase sha256 hex string (64 chars)");
        const claim828="oracle_"+crypto.randomUUID().replace(/-/g,"").slice(0,24);
        const now828=avn811NowIso();
        const doc828={schema:"asin-hhc/oracle-claim/1",claim_id:claim828,type:"ORACLE_CLAIM",status:"OPEN",url:url828,expected_digest:dig828,claimant:(typeof b828.claimant==="string"?b828.claimant.slice(0,120):null),note:(typeof b828.note==="string"?b828.note.slice(0,500):null),verdicts:[],created_at:now828,updated_at:now828};
        const docStr828=JSON.stringify(doc828);
        try{
          const res828=await _anchor828("ORACLE_CLAIM",async()=>({payload:{claim_id:claim828,url:url828,expected_digest:dig828},stmts:[_db828.prepare("INSERT INTO avn_jobs(job_id, type, status, doc, created_at, updated_at) VALUES (?, 'ORACLE_CLAIM', 'OPEN', ?, ?, ?)").bind(claim828,docStr828,now828,now828)]}));
          return _jr828({schema:"asin-hhc/oracle-claim/1",claim_id:claim828,receipt_id:claim828,status:"OPEN",url:url828,expected_digest:dig828,ledger_seq:res828.entry.seq,ledger_hash:res828.entry.hash,read:"https://asin-hhc.org/v1/oracle/claim/"+claim828},201);
        }catch(e){ return _jr828({error:{code:"ANCHOR_FAILED",message:String(e&&e.message||e).slice(0,300)}},500); }
      }
      if(request.method==="POST"&&_p828==="/v1/oracle/verdict"){
        let b828=null; try{ b828=await request.json(); }catch(e){}
        if(!b828||typeof b828!=="object") return _bad828("INVALID_JSON","JSON body required: {claim_id, runner, recomputed_digest}");
        const cid828=b828.claim_id, run828=b828.runner, rd828=b828.recomputed_digest;
        if(typeof cid828!=="string"||!/^oracle_[0-9a-f]{24}$/.test(cid828)) return _bad828("INVALID_CLAIM_ID","claim_id must be an oracle claim id");
        if(typeof run828!=="string"||!run828.trim()||run828.length>120) return _bad828("INVALID_RUNNER","runner (your public name) is required, max 120 chars");
        if(typeof rd828!=="string"||!/^[0-9a-f]{64}$/.test(rd828)) return _bad828("INVALID_DIGEST","recomputed_digest must be a lowercase sha256 hex string (64 chars)");
        const row828=await avn811First(_db828,"SELECT doc FROM avn_jobs WHERE job_id = ?",[cid828]);
        if(!row828) return _jr828({error:{code:"CLAIM_NOT_FOUND",message:"no such oracle claim"}},404);
        const doc828=JSON.parse(row828.doc);
        const verdict828=(rd828===doc828.expected_digest)?"MATCH":"REFUSAL";
        const dup828=(doc828.verdicts||[]).some(v=>v.runner===run828.trim()&&v.recomputed_digest===rd828);
        if(dup828) return _jr828({schema:"asin-hhc/oracle-verdict/1",claim_id:cid828,runner:run828.trim(),recomputed_digest:rd828,verdict:verdict828,duplicate:true},200);
        const ventry828={runner:run828.trim(),recomputed_digest:rd828,verdict:verdict828,submitted_at:avn811NowIso()};
        try{
          const res828=await _anchor828("ORACLE_VERDICT",async()=>{
            const fresh828=await avn811First(_db828,"SELECT doc FROM avn_jobs WHERE job_id = ?",[cid828]);
            const d828=JSON.parse(fresh828.doc);
            d828.verdicts=(d828.verdicts||[]).concat([ventry828]);
            d828.updated_at=ventry828.submitted_at;
            return {payload:{claim_id:cid828,runner:ventry828.runner,recomputed_digest:rd828,verdict:verdict828},stmts:[_db828.prepare("UPDATE avn_jobs SET doc = ?, updated_at = ? WHERE job_id = ?").bind(JSON.stringify(d828),ventry828.submitted_at,cid828)]};
          });
          return _jr828({schema:"asin-hhc/oracle-verdict/1",claim_id:cid828,runner:ventry828.runner,recomputed_digest:rd828,verdict:verdict828,ledger_seq:res828.entry.seq,ledger_hash:res828.entry.hash},201);
        }catch(e){ return _jr828({error:{code:"ANCHOR_FAILED",message:String(e&&e.message||e).slice(0,300)}},500); }
      }
      if(request.method==="GET"&&_p828==="/v1/oracle/claims"){
        const rows828=await avn811All(_db828,"SELECT doc FROM avn_jobs WHERE type = 'ORACLE_CLAIM' ORDER BY created_at DESC LIMIT 50");
        return _jr828({schema:"asin-hhc/oracle-claims/1",claims:rows828.map(r=>JSON.parse(r.doc))},200);
      }
      if(request.method==="GET"&&_p828.startsWith("/v1/oracle/claim/")){
        const cid828=_p828.slice("/v1/oracle/claim/".length);
        const row828=await avn811First(_db828,"SELECT doc FROM avn_jobs WHERE job_id = ?",[cid828]);
        if(!row828) return _jr828({error:{code:"CLAIM_NOT_FOUND",message:"no such oracle claim"}},404);
        return _jr828(JSON.parse(row828.doc),200);
      }
      return _jr828({error:{code:"ORACLE_ROUTE_NOT_FOUND",message:"routes: POST /v1/oracle/claim, POST /v1/oracle/verdict, GET /v1/oracle/claim/{id}, GET /v1/oracle/claims"}},404);
    }'''
body = replace_once(body, FETCH_HEAD, FETCH_HEAD + LAYER_JS, "v3.828 outermost layer")
assert body.count("x-avn-828") == 1, "layer marker count wrong"
assert body.count("x-avn-827") == avn827_before, "v3.827 layer disturbed"
print("checks: v3.828 layer inserted at fetch head")

# ---- 3. header + write -----------------------------------------------------------
header_new = ("// asinmolt-proxy v3.828 (2026-12-22): PUBLIC REFUSAL ORACLE (built by "
              "build-v3.828-oracle.py; deployment is a separate release step via "
              "deploy-worker.py, with NO manifest additions): one new outermost "
              "layer (permissionless, existing AVN D1 ledger path — avn_jobs rows "
              "+ hash-chained avn_ledger_appends via avn811BuildAnchor; no new "
              "bindings, no new tables) serving POST /v1/oracle/claim {url, "
              "digest} (opens an OPEN claim, anchor kind ORACLE_CLAIM, returns "
              "claim_id + ledger seq/hash), POST /v1/oracle/verdict {claim_id, "
              "runner, recomputed_digest} (MATCH or REFUSAL, anchor kind "
              "ORACLE_VERDICT; claims stay OPEN for independent verdicts), and "
              "GET read-backs /v1/oracle/claim/{id} + /v1/oracle/claims. "
              "Committee invention round (PageProof + Refusal Oracle + witness "
              "mesh + self-preservation), Dennis 2026-12-22, all permissions "
              "granted; kit at methods/pageproof-v1-2026-12-22. Nothing else "
              "changes: every other route falls through untouched; the embedded "
              "snapshot stays byte-untouched (828 entries, head 07e9c476...); "
              "agent payload UNCHANGED at 1.1.0 (sha256 5d18e175...). All "
              "version pins restamped. Base v3.827.")
out = header_new + "\n" + header_old + "\n" + body
with open(DST, "w", encoding="utf-8") as f:
    f.write(out)
print("wrote", DST, len(out), "chars")
print("sha256:", hashlib.sha256(out.encode("utf-8")).hexdigest())
assert hashlib.sha256(open(SRC, encoding="utf-8").read().encode("utf-8")).hexdigest() == src_sha_before
print("checks: v3.827 source byte-untouched")
