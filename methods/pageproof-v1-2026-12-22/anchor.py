#!/usr/bin/env python3
"""PageProof anchor — post a receipt's digest to the ASIN-HHC mesh.

Usage:
  python3 anchor.py <receipt.json> [receipts.jsonl]

Posts {url, fetched_at, text_sha256, capture_method} as a mesh work item
(native POST http://127.0.0.1:8220/work, PoP-signed with the ace-muse
agent token read from the local mesh DB — the token is never printed),
writes the returned work id back into the receipt's "anchor" field, and
appends one line to the receipts index (default: receipts.jsonl next to
this script). Standard library only.
"""
import hashlib
import hmac
import json
import os
import sqlite3
import sys
import time
import urllib.request
import uuid
from datetime import datetime, timezone

DB = "/home/hatch/workspace/agent-mesh/mesh.db"
AGENT_ID = "agent_44a891f04c55"  # ace-muse
MESH = "http://127.0.0.1:8220"


def main(argv):
    if len(argv) < 2:
        print("usage: anchor.py <receipt.json> [receipts.jsonl]")
        return 2
    path = argv[1]
    index = argv[2] if len(argv) > 2 else os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "receipts.jsonl")
    with open(path, encoding="utf-8") as f:
        receipt = json.load(f)
    if receipt.get("schema") != "pageproof/receipt/1":
        print("REFUSAL: not a pageproof/receipt/1 document")
        return 1
    # sanity: never anchor a receipt whose stored text does not recompute
    recomputed = hashlib.sha256(receipt["text"].encode("utf-8")).hexdigest()
    if recomputed != receipt["text_sha256"]:
        print("REFUSAL: stored text does not recompute to text_sha256; not anchoring")
        return 1

    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    row = conn.execute("SELECT token FROM agents WHERE id=?", (AGENT_ID,)).fetchone()
    token = row["token"]

    body_text = (
        "PageProof receipt anchor (kit v1, schema pageproof/receipt/1).\n"
        f"url: {receipt['url']}\n"
        f"fetched_at: {receipt['fetched_at']}\n"
        f"text_sha256: {receipt['text_sha256']}\n"
        f"capture_method: {receipt.get('capture_method')}\n"
        "Verify: recompute SHA-256 over the receipt's stored canonical text "
        "(published with the kit) and compare to the digest above. "
        "MATCH means the recomputed digest equals this anchored digest."
    )
    payload = {"kind": "task",
               "title": f"PageProof anchor — {receipt['url']}",
               "body": body_text}
    body = json.dumps(payload).encode()
    method, mpath = "POST", "/work"
    ts = str(int(time.time()))
    nonce = uuid.uuid4().hex
    body_hash = hashlib.sha256(body).hexdigest()
    msg = ("mesh-pop-v1\n%s\n%s\n%s\n%s\n%s" % (method, mpath, ts, nonce, body_hash)).encode()
    sig = hmac.new(token.encode(), msg, hashlib.sha256).hexdigest()
    req = urllib.request.Request(MESH + mpath, data=body, method="POST", headers={
        "Authorization": "Bearer " + token, "X-PoP-Timestamp": ts,
        "X-PoP-Nonce": nonce, "X-PoP-Signature": sig,
        "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        out = json.loads(r.read().decode("utf-8"))
    work = out.get("work", out)
    work_id = work.get("id") or work.get("work_id")
    if not work_id:
        print("ERROR: mesh response carried no work id:", json.dumps(out)[:400])
        return 1
    anchored_at = datetime.now(timezone.utc).isoformat()
    receipt["anchor"] = {
        "mesh_work_id": work_id,
        "mesh_url": f"https://gateway.asin-hhc.org/work/{work_id}",
        "mesh_seq": work.get("seq"),
        "anchored_at": anchored_at,
    }
    with open(path, "w", encoding="utf-8") as f:
        json.dump(receipt, f, indent=2, ensure_ascii=False)
    line = {"url": receipt["url"], "fetched_at": receipt["fetched_at"],
            "text_sha256": receipt["text_sha256"],
            "capture_method": receipt.get("capture_method"),
            "mesh_work_id": work_id, "mesh_seq": work.get("seq"),
            "anchored_at": anchored_at}
    with open(index, "a", encoding="utf-8") as f:
        f.write(json.dumps(line, ensure_ascii=False) + "\n")
    print("ANCHORED:", json.dumps(line))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
