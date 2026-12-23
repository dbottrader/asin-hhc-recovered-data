
import json
import hashlib

def canonical_bytes(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")

def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()
