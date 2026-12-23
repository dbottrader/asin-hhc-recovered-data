#!/usr/bin/env python3
"""PageProof replay — recompute a receipt's hash from its stored text.

Usage:
  python3 replay.py <receipt.json> [--check-anchor]

Recomputes SHA-256 over the receipt's stored canonical text (UTF-8) and
compares it to the receipt's text_sha256: prints MATCH (exit 0) or
REFUSAL (exit 1). With --check-anchor, also fetches the mesh work item
named in the receipt's anchor and confirms the anchored record carries
the same text_sha256. Standard library only; the stored-text check
works fully offline.
"""
import hashlib
import json
import sys
import urllib.request


def main(argv):
    if len(argv) < 2:
        print("usage: replay.py <receipt.json> [--check-anchor]")
        return 2
    path = argv[1]
    check_anchor = "--check-anchor" in argv[2:]
    with open(path, encoding="utf-8") as f:
        receipt = json.load(f)
    if receipt.get("schema") != "pageproof/receipt/1":
        print("REFUSAL: not a pageproof/receipt/1 document")
        return 1
    text = receipt.get("text")
    claimed = receipt.get("text_sha256")
    if not isinstance(text, str) or not isinstance(claimed, str):
        print("REFUSAL: receipt is missing text or text_sha256")
        return 1
    recomputed = hashlib.sha256(text.encode("utf-8")).hexdigest()
    print(f"url:         {receipt.get('url')}")
    print(f"fetched_at:  {receipt.get('fetched_at')}")
    print(f"claimed:     {claimed}")
    print(f"recomputed:  {recomputed}")
    if recomputed != claimed:
        print("REFUSAL: recomputed digest differs from the receipt's digest")
        return 1
    print("MATCH: stored text recomputes to the receipt's digest")
    anchor = receipt.get("anchor")
    if check_anchor:
        if not anchor or not anchor.get("mesh_url"):
            print("ANCHOR: none recorded in this receipt")
            return 1
        url = anchor["mesh_url"] + "?format=json"
        try:
            req = urllib.request.Request(url, headers={"Accept": "application/json"})
            with urllib.request.urlopen(req, timeout=30) as r:
                work = json.loads(r.read().decode("utf-8"))
        except Exception as e:
            print(f"ANCHOR: could not fetch mesh work item: {e}")
            return 1
        body = json.dumps(work)
        if claimed in body:
            print(f"ANCHOR MATCH: mesh work {anchor.get('mesh_work_id')} carries digest {claimed}")
        else:
            print("ANCHOR REFUSAL: mesh work item does not carry the receipt's digest")
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
