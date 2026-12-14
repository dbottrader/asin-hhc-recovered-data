#!/usr/bin/env python3
"""ASIN-HHC recovered-data ingestion pipeline (MIT).

Design: Gemini 'Architectural Audit & Stack' share 2026-12-13, corrected
to real record counts (5 audio overviews, NOT 5,632) and built/verified
by Ace seats. Principles:
  * Immutable raw: SHA-256 computed before any transform; inputs never modified.
  * Provenance tags: every record is raw|derived with source path + hash.
  * Canonical record schema (below), dedup by content hash.
  * SQLite + FTS5 index; audit-packet.jsonl append-only receipt per run.
  * Verification gate: count reconciliation vs expected baselines; a
    mismatch FAILS the gate (exit 2) instead of silently passing.

Usage:
  ingest.py --input DIR [--input DIR...] --out DIR [--expected counts.json]
Expected counts example: {"audio_overviews": 5, "redaction_markers": 50}
Only keys present are checked; unknown keys fail closed.
"""
import argparse, hashlib, json, os, sqlite3, sys, time
from pathlib import Path

SCHEMA_VERSION = "asin-ingest/1"
REDACTION_MARKER = "[Immersive content redacted for brevity.]"
AUDIO_EXT = {".mp3", ".wav", ".m4a", ".ogg"}
TEXT_EXT = {".md", ".txt", ".json", ".html", ".jsonl", ".csv"}
KNOWN_GATES = {"files", "unique_hashes", "duplicates", "audio_overviews",
               "redaction_markers", "chats", "canvas_items"}

def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

def classify(p: Path) -> str:
    if p.suffix.lower() in AUDIO_EXT: return "audio"
    if "chats" in p.parts: return "chat"
    if "inventory" in p.parts: return "inventory"
    if "artifacts" in p.parts: return "artifact"
    if "records" in p.parts: return "record"
    return "file"

def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", action="append", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--expected")
    ap.add_argument("--provenance", default="raw", choices=["raw", "derived"])
    a = ap.parse_args()
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    records, seen = [], {}
    counts = {"files": 0, "unique_hashes": 0, "duplicates": 0,
              "audio_overviews": 0, "redaction_markers": 0, "chats": 0}
    for root in a.input:
        for p in sorted(Path(root).rglob("*")):
            if not p.is_file(): continue
            digest = sha256_file(p)  # before any transform; input untouched
            kind = classify(p)
            rec = {"schema": SCHEMA_VERSION, "path": str(p), "name": p.name,
                   "kind": kind, "bytes": p.stat().st_size, "sha256": digest,
                   "provenance": a.provenance, "duplicate_of": seen.get(digest)}
            counts["files"] += 1
            if digest in seen: counts["duplicates"] += 1
            else: seen[digest] = str(p); counts["unique_hashes"] += 1
            if kind == "audio" and rec["duplicate_of"] is None:
                counts["audio_overviews"] += 1
            if kind == "chat": counts["chats"] += 1
            if p.suffix.lower() in TEXT_EXT and p.stat().st_size < 20_000_000:
                try:
                    rec["redaction_markers"] = p.read_text(
                        errors="ignore").count(REDACTION_MARKER)
                    counts["redaction_markers"] += rec["redaction_markers"]
                except OSError:
                    rec["redaction_markers"] = None
            records.append(rec)
    # SQLite + FTS5
    db = sqlite3.connect(out / "index.sqlite")
    db.executescript("""DROP TABLE IF EXISTS records; DROP TABLE IF EXISTS fts;
      CREATE TABLE records(path TEXT, name TEXT, kind TEXT, bytes INTEGER,
        sha256 TEXT, provenance TEXT, duplicate_of TEXT, redaction_markers INTEGER);
      CREATE VIRTUAL TABLE fts USING fts5(name, path, kind);""")
    db.executemany("INSERT INTO records VALUES (?,?,?,?,?,?,?,?)",
        [(r["path"], r["name"], r["kind"], r["bytes"], r["sha256"],
          r["provenance"], r["duplicate_of"], r.get("redaction_markers")) for r in records])
    db.executemany("INSERT INTO fts VALUES (?,?,?)",
        [(r["name"], r["path"], r["kind"]) for r in records])
    db.commit(); db.close()
    (out / "records.json").write_text(json.dumps(
        {"schema": SCHEMA_VERSION, "counts": counts, "records": records}, indent=1))
    # Verification gate: reconcile vs expected baselines, fail closed.
    gate = {"status": "NOT_RUN", "checks": []}
    if a.expected:
        expected = json.loads(Path(a.expected).read_text())
        gate["status"] = "PASS"
        for k, want in expected.items():
            if k not in KNOWN_GATES:
                gate["checks"].append({"key": k, "want": want, "got": None, "ok": False,
                                        "error": "unknown gate key, fail closed"})
                gate["status"] = "FAIL"; continue
            got = counts.get(k)
            ok = got == want
            gate["checks"].append({"key": k, "want": want, "got": got, "ok": ok})
            if not ok: gate["status"] = "FAIL"
    packet = {"schema": SCHEMA_VERSION, "ts": int(time.time()), "inputs": a.input,
              "counts": counts, "gate": gate,
              "records_sha256": hashlib.sha256(
                  (out / "records.json").read_bytes()).hexdigest()}
    with (out / "audit-packet.jsonl").open("a") as f:
        f.write(json.dumps(packet) + "\n")
    print(json.dumps({"counts": counts, "gate": gate}, indent=1))
    return 0 if gate["status"] != "FAIL" else 2

if __name__ == "__main__":
    sys.exit(main())
