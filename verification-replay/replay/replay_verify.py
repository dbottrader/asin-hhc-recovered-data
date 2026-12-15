#!/usr/bin/env python3
"""ASIN-HHC independent ledger replay verifier (MIT).

Recomputes a hash-chained ledger from genesis and emits MATCH / REFUSAL.
Input: JSONL, one entry per line: {seq, ts, actor, kind, payload, prev_hash, hash}
Hash canon v1: sha256(json.dumps({ts,actor,kind,payload,prev_hash},
  sort_keys=True, separators=(',',':'), ensure_ascii=True))
Legacy seq 1-15 (v0-compat): prev_hash linkage checked, hash not recomputed
(pre-canon); disclosed in output, never silently passed.
Usage: replay_verify.py ledger.jsonl [--head SEQ:HASH] ; exit 0 MATCH, 1 REFUSAL.
No network, no keys, stdlib only — a stranger can run this.
"""
import hashlib, json, sys

LEGACY_MAX = 15

def canon_hash(e):
    body = {k: e[k] for k in ("ts", "actor", "kind", "payload", "prev_hash")}
    return hashlib.sha256(json.dumps(body, sort_keys=True,
        separators=(",", ":"), ensure_ascii=True).encode()).hexdigest()

def verify(entries, head=None):
    fails, legacy = [], 0
    prev = None
    for i, e in enumerate(entries, 1):
        if e.get("seq") != i:
            fails.append(f"seq gap: expected {i} got {e.get('seq')}"); break
        if prev is not None and e.get("prev_hash") != prev:
            fails.append(f"seq {i}: prev_hash link break")
        if i <= LEGACY_MAX:
            legacy += 1
        elif canon_hash(e) != e.get("hash"):
            fails.append(f"seq {i}: hash mismatch recomputed {canon_hash(e)} != stored {e.get('hash')}")
        prev = e.get("hash")
    if head and entries:
        seq, h = head.split(":", 1)
        if int(seq) != entries[-1]["seq"] or h != entries[-1]["hash"]:
            fails.append(f"head mismatch: claimed {head} actual {entries[-1]['seq']}:{entries[-1]['hash']}")
    return {"verdict": "REFUSAL" if fails else "MATCH", "entries": len(entries),
            "legacy_linkage_only": legacy, "failures": fails,
            "head": f"{entries[-1]['seq']}:{entries[-1]['hash']}" if entries else None,
            "bound": "Replay proves record unaltered after writing; not that initial record was true."}

if __name__ == "__main__":
    path = sys.argv[1]
    head = sys.argv[sys.argv.index("--head") + 1] if "--head" in sys.argv else None
    entries = [json.loads(l) for l in open(path) if l.strip()]
    r = verify(entries, head)
    print(json.dumps(r, indent=2))
    sys.exit(0 if r["verdict"] == "MATCH" else 1)
