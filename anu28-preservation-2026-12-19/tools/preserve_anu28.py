#!/usr/bin/env python3
"""ANU-28 preservation utility. Hashes and copies source files; never assigns meanings."""
import argparse, csv, hashlib, shutil, unicodedata
from pathlib import Path
from datetime import datetime, timezone

TEXT_EXTS={".txt",".md",".html",".htm",".py",".js",".json",".xml",".csv",".yaml",".yml"}
SPECIAL=set("🌸🔯🌀♾️🜂🜁🜄🜃⭕✡✶◈✇◎𖤐ꗃᛗ⚯✦∰")
def sha256(p):
    h=hashlib.sha256()
    with p.open("rb") as f:
        for b in iter(lambda:f.read(1024*1024),b""): h.update(b)
    return h.hexdigest()
def candidate(ch):
    cp=ord(ch)
    return 0x13000 <= cp <= 0x1342F or ch in SPECIAL
def write_csv(path, fields, rows):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("w",encoding="utf-8-sig",newline="") as f:
        w=csv.DictWriter(f,fieldnames=fields); w.writeheader(); w.writerows(rows)
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--input",required=True); ap.add_argument("--out",required=True)
    a=ap.parse_args(); src=Path(a.input).resolve(); out=Path(a.out).resolve()
    if not src.is_dir(): raise SystemExit(f"Input directory not found: {src}")
    originals=out/"originals"; manifests=out/"manifests"; ledgers=out/"ledgers"
    for d in (originals,manifests,ledgers): d.mkdir(parents=True,exist_ok=True)
    files=sorted(p for p in src.rglob("*") if p.is_file())
    manifest=[]; occ=[]; skipped=[]
    for p in files:
        rel=p.relative_to(src); dest=originals/rel; dest.parent.mkdir(parents=True,exist_ok=True)
        shutil.copy2(p,dest)
        src_hash=sha256(p); copied_hash=sha256(dest)
        manifest.append({"relative_path":str(rel),"sha256":src_hash,"copied_sha256":copied_hash,
          "hash_match":src_hash==copied_hash,"size_bytes":p.stat().st_size,
          "mtime_utc":datetime.fromtimestamp(p.stat().st_mtime,tz=timezone.utc).isoformat(),
          "preserved_path":str(dest)})
        if p.suffix.lower() not in TEXT_EXTS:
            skipped.append({"relative_path":str(rel),"reason":"binary_or_unclassified_extension"})
            continue
        try: txt=p.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            txt=p.read_text(encoding="utf-8",errors="replace")
        for ln,line in enumerate(txt.splitlines(),1):
            for col,ch in enumerate(line,1):
                if candidate(ch):
                    occ.append({"source_file":str(rel),"line":ln,"column":col,"glyph":ch,
                      "codepoint":f"U+{ord(ch):04X}","unicode_name":unicodedata.name(ch,"UNKNOWN"),
                      "unicode_category":unicodedata.category(ch),"source_sha256":src_hash})
    fields=list(manifest[0]) if manifest else ["relative_path","sha256","copied_sha256","hash_match","size_bytes","mtime_utc","preserved_path"]
    write_csv(manifests/"hash_manifest.csv",fields,manifest)
    write_csv(manifests/"skipped_files.csv",["relative_path","reason"],skipped)
    of=["source_file","line","column","glyph","codepoint","unicode_name","unicode_category","source_sha256"]
    write_csv(ledgers/"glyph_occurrences.csv",of,occ)
    seen={}; inv=[]
    for r in occ:
        k=(r["glyph"],r["codepoint"])
        if k not in seen:
            seen[k]=1
            inv.append({"glyph_id":f"EXTRACT-{len(inv)+1:04d}","glyph":r["glyph"],
              "codepoint":r["codepoint"],"unicode_name":r["unicode_name"],
              "unicode_category":r["unicode_category"],"first_source":r["source_file"],
              "first_line":r["line"],"meaning_status":"NOT_ASSIGNED","claimed_meaning":"",
              "notes":"Unicode identity only; no linguistic meaning inferred."})
        else: seen[k]+=1
    for r in inv: r["occurrences_in_scanned_sources"]=seen[(r["glyph"],r["codepoint"])]
    write_csv(ledgers/"extracted_glyph_inventory.csv",list(inv[0]) if inv else
      ["glyph_id","glyph","codepoint","unicode_name","unicode_category","first_source","first_line","meaning_status","claimed_meaning","notes","occurrences_in_scanned_sources"],inv)
    print(f"Files copied and hashed: {len(manifest)}; text-like scanned: {len(files)-len(skipped)}; glyph occurrences: {len(occ)}")
    if any(not x["hash_match"] for x in manifest): raise SystemExit("ERROR: copied-file hash mismatch")
if __name__=="__main__": main()
