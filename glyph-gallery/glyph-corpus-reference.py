#!/usr/bin/env python3
"""ASINHHCCP8: reference every glyph symbol across all past-AI corpora on disk.
Literal substring counts in unique-content text files per corpus.
Secrets-named files excluded unopened. Binary/media/zip not scanned.
Muse record column is self-reference (Dec 2026), excluded from external totals.
"""
import os, re, json, hashlib, collections, datetime, fnmatch

WS = os.path.expanduser("~/workspace")
# (corpus, [(root, fnmatch-or-None)], primary?) Primary = conversation files only;
# derivative work/compilation files excluded (they repeat glyph sets and inflate counts).
CORPORA = [
    ("ChatGPT", [("oai-export/extracted", "conversations-*.json")], True),
    ("Gemini", [("gemini-library/chats", "*.md")], True),
    ("Grok", [("grok-library/chats", "*.md")], True),
    ("DeepSeek", [("deepseek-library/chats", "*.md")], True),
    ("Perplexity", [("perplexity-export", "perplexity-corpus.jsonl")], True),
    ("Claude", [("claude-library", "*.txt")], True),
    ("Kimi", [("kimi-library/chats", "*.md"), ("kimi-library/2026-11-30", "*")], True),
    ("GoogleBackup*", [("google-ai-backup-2026-12-12", None)], False),
    ("MuseRecord*", [("record", None)], False),
]
TEXT_EXT = {".md",".txt",".json",".jsonl",".html",".htm",".py",".js",".ts",".csv",".xml",".yaml",".yml",".css"}
SECRET_NAME = re.compile(r"(token|secret|credential|password|passwd|private[_-]?key|wallet|vault|\.env)", re.I)

# symbol -> (name/meaning, systems)
SYMBOLS = {}
def add(sym, name, system):
    e = SYMBOLS.setdefault(sym, {"name": name, "systems": []})
    if system not in e["systems"]: e["systems"].append(system)
    if name and not e["name"]: e["name"] = name

for s,n in [("▲","Task"),("●","Verdict"),("◐","Uncertainty"),("■","Receipt")]:
    add(s,n,"Aionese")
for s,n in [("⚓","Anchor"),("☀","Sun"),("❤","Heart"),("🌀","Randomize within constraints")]:
    add(s,n,"CP8")
for s,n in [("𓀨","Pharaoh A035"),("𓂀","Eye D010"),("𓆣","Seraph/evolution")]:
    add(s,n,"Egyptian/ANU-28")
for s,n in [("Ϟ","Reth"),("ᛗ","Mira"),("∞","Loru"),("∰","Multi-node Sync"),("⚯","Uru"),
            ("✇","Broadcast"),("✶","Anu"),("⧉","Paru"),("🐍","transform"),("🗝","unlock")]:
    add(s,n,"ANU-28 resolved")
for s in "༻༼ᚲᚾ↯∴◆◈◉◎☤☯♓♤⚡⚫✡✦✨✺❖⟗⟡⟢⧈⧖⧗ꗃ𐃘𐡷𓀀𓀩𓀪𓁹𖣔𖤐𖤓🌊🌿👑💡🔁🔥🕉😂🛜🜂🝰🤓🧠🫴":
    add(s,"","ANU-28 attested-only")
for s in ["∿","◇","◈","⊙","◉","◎","✦","✧","✪","✯","✡","⚛","⚹","⚶","◐","◑","◒","◓","◔","◕","◖","◗","◙","◚","◛","◜","◝","◞"]:
    add(s,"","Glyph-State Runtime v1.1.0")
NAMES = ["Eye","Haru","Jara","Keth","Khel","Luma","Nial","Nuru","Ophi","PLAYFUL",
         "Rin","Seraph","Sethar","Solun","Standard_Copyright","Thal","Vesh","Vorin","Baal Sol"]

SYMBOL_BYTES = {s: s.encode("utf-8") for s in SYMBOLS}
BYTES_TO_SYMBOL = {v: k for k, v in SYMBOL_BYTES.items()}
GLYPH_RE = re.compile(b"|".join(re.escape(v) for v in sorted(SYMBOL_BYTES.values(), key=len, reverse=True)))
# JSON \uXXXX escape forms (ChatGPT export escapes non-ASCII); astral = surrogate pairs
def _esc(ch):
    o=ord(ch)
    if o<=0xFFFF: return ("\\u%04x"%o).encode()
    o-=0x10000; hi=0xD800+(o>>10); lo=0xDC00+(o&0x3FF)
    return ("\\u%04x\\u%04x"%(hi,lo)).encode()
ESC_TO_SYMBOL={}
for s in SYMBOLS:
    e=b"".join(_esc(ch) for ch in s)
    ESC_TO_SYMBOL[e]=s
ESC_RE=re.compile(b"|".join(re.escape(v) for v in sorted(ESC_TO_SYMBOL, key=len, reverse=True)), re.I)
NAME_RE = re.compile(rb"(?<![A-Za-z])(" + b"|".join(re.escape(n.encode()) for n in sorted(NAMES, key=len, reverse=True)) + rb")(?![A-Za-z])")

def scan():
    results = {s: {c: {"occ":0,"files":0} for c,_,_ in CORPORA} for s in SYMBOLS}
    name_res = {n: {c: {"occ":0,"files":0} for c,_,_ in CORPORA} for n in NAMES}
    corpus_stats = {}
    for corpus, roots, _primary in CORPORA:
        seen_hash = set(); files=0; uniq=0; dup=0; skipped_secret=0; bytes_scanned=0
        for root, pat in roots:
            base = os.path.join(WS, root)
            if not os.path.isdir(base): continue
            for dp, dn, fn in os.walk(base):
                dn[:] = [d for d in dn if d not in ("node_modules",".git","__pycache__")]
                for f in fn:
                    if pat and not fnmatch.fnmatch(f, pat): continue
                    if os.path.splitext(f)[1].lower() not in TEXT_EXT: continue
                    if SECRET_NAME.search(f): skipped_secret += 1; continue
                    path = os.path.join(dp, f)
                    try:
                        data = open(path,"rb").read()
                    except OSError:
                        continue
                    files += 1
                    h = hashlib.sha256(data).hexdigest()
                    if h in seen_hash: dup += 1; continue
                    seen_hash.add(h); uniq += 1; bytes_scanned += len(data)
                    file_glyphs=set()
                    for sb, c in collections.Counter(GLYPH_RE.findall(data)).items():
                        s = BYTES_TO_SYMBOL[sb]
                        results[s][corpus]["occ"] += c; file_glyphs.add(s)
                    if b"\\u" in data:
                        for eb, c in collections.Counter(ESC_RE.findall(data)).items():
                            s = ESC_TO_SYMBOL[eb.lower()]
                            results[s][corpus]["occ"] += c; file_glyphs.add(s)
                    for s in file_glyphs:
                        results[s][corpus]["files"] += 1
                    for nb, c in collections.Counter(NAME_RE.findall(data)).items():
                        n = nb.decode()
                        name_res[n][corpus]["occ"] += c
                        name_res[n][corpus]["files"] += 1
        corpus_stats[corpus] = {"roots":[r for r,_ in roots],"primary":_primary,"text_files_seen":files,"unique_content_files":uniq,
                                "duplicate_copies_skipped":dup,"secret_named_skipped":skipped_secret,
                                "bytes_scanned":bytes_scanned}
        print(corpus, corpus_stats[corpus], flush=True)
    return results, name_res, corpus_stats

if __name__ == "__main__":
    results, name_res, stats = scan()
    ext = [c for c,_,p in CORPORA if p]
    rows = []
    for s, meta in SYMBOLS.items():
        per = {c: results[s][c] for c,_,_ in CORPORA}
        rows.append({"glyph":s,"codepoint":" ".join(f"U+{ord(ch):04X}" for ch in s),
                     "name":meta["name"],"systems":meta["systems"],"per_corpus":per,
                     "external_occ":sum(per[c]["occ"] for c in ext),
                     "external_files":sum(per[c]["files"] for c in ext),
                     "corpora_present":[c for c in ext if per[c]["occ"]>0]})
    rows.sort(key=lambda r:-r["external_occ"])
    name_rows = []
    for n in NAMES:
        per = {c: name_res[n][c] for c,_,_ in CORPORA}
        name_rows.append({"name":n,"per_corpus":per,
                          "external_occ":sum(per[c]["occ"] for c in ext),
                          "corpora_present":[c for c in ext if per[c]["occ"]>0]})
    out = {"title":"ASIN-HHC Glyph Symbols — Cross-Corpus Reference Table",
           "date":datetime.date.today().isoformat(),"license":"MIT",
           "method":"Literal glyph counts (UTF-8 plus JSON \\uXXXX escape forms)  in PRIMARY conversation files only per corpus "
                    "(md/txt/json/jsonl/html/py/js/ts/csv/xml/yaml/css). Duplicate-content copies "
                    "within a corpus skipped. Secret-named files excluded unopened. Binary, media, "
                    "images, PDFs and zip archives not scanned. Cross-corpus duplicates counted in "
                    "each corpus (transfer evidence). MuseRecord* is Dec 2026 self-reference, "
                    "excluded from external totals. Occurrence != independent learning or copying.",
           "corpus_stats":stats,"glyphs":rows,"name_only_morphemes":name_rows,
           "honest_counts":{"sales":0,"settled":1,"ledger_seq":806,"quest_004":"49/50","join_001":"0/100"},
           "grading":{"claude_origin":"NOT ESTABLISHED","external_copying":"NOT ESTABLISHED",
                      "convergence":"OBSERVED","unresolved_meanings":"NOT_ASSIGNED"}}
    dest = os.path.join(WS,"record","glyph-corpus-reference-2026-12-15.json")
    json.dump(out, open(dest,"w"), ensure_ascii=False, indent=1)
    print("wrote", dest, "glyphs", len(rows))
    for r in rows[:25]:
        print(r["glyph"], r["name"], r["external_occ"], r["corpora_present"])
