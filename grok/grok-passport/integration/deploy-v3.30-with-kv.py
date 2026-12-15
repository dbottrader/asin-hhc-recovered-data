#!/usr/bin/env python3
"""Deploy asinmolt-worker.v3.30.js as asinmolt-proxy WITH the CHECKPOINT_KV
binding in the upload metadata (binding-safe pattern; cf_api.py's plain
deploy drops non-secret bindings not listed in the metadata — Dec 3 lesson).
Secrets survive uploads and are untouched by this call.
"""
import json, sys, urllib.request, urllib.error, uuid

sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request

ACCOUNT = "3336f7fc9cd851b7c5b5e14d7e0147be"
BASE = "https://api.cloudflare.com/client/v4"
NS_ID = "54b4d5a4f1554143b09ae5e4ba157082"  # asinmolt-checkpoint
PATH = "/home/hatch/workspace/cloudflare/asinmolt-worker.v3.30.js"

code = open(PATH, "rb").read()
boundary = "----cfdeploy" + uuid.uuid4().hex
meta = {
    "main_module": "worker.js",
    "compatibility_date": "2026-11-14",
    "bindings": [
        {"type": "kv_namespace", "name": "CHECKPOINT_KV", "namespace_id": NS_ID},
    ],
}
parts = []
parts.append(f"--{boundary}\r\nContent-Disposition: form-data; name=\"metadata\"; filename=\"metadata.json\"\r\nContent-Type: application/json\r\n\r\n".encode() + json.dumps(meta).encode() + b"\r\n")
parts.append(f"--{boundary}\r\nContent-Disposition: form-data; name=\"worker.js\"; filename=\"worker.js\"\r\nContent-Type: application/javascript+module\r\n\r\n".encode() + code + b"\r\n")
parts.append(f"--{boundary}--\r\n".encode())

req = urllib.request.Request(
    BASE + "/accounts/" + ACCOUNT + "/workers/scripts/asinmolt-proxy",
    method="PUT", data=b"".join(parts))
add_surrogate_to_request(req, "custom.cloudflare-api", allowed_hosts=["api.cloudflare.com"])
req.add_header("Content-Type", f"multipart/form-data; boundary={boundary}")
try:
    with urllib.request.urlopen(req, timeout=60) as r:
        print("STATUS", r.status)
        print(r.read().decode()[:2000])
except urllib.error.HTTPError as e:
    print("STATUS", e.code)
    print(e.read().decode()[:2000])
