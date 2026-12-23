#!/usr/bin/env python3
"""Shared mesh client for ASIN-HHC fleet agents (VERIFIER-1 / MIRROR-1 / HERALD-1).

Registration is the mesh's own two-step route (same as Sovereign-1):
  POST /agents/register {name, model, role, pubkey=<shared SECRET>}
    -> {agent_id, display_name, challenge}
  POST /agents/activate {agent_id, challenge_response}
    challenge_response = HMAC_SHA256(key=SHA256(secret),
        msg='mesh-register-v1:' + agent_id + ':' + challenge) as hex
    -> {token, receipt}

Mutating calls use PoP headers (pattern from record/QUEST-006-2026-12-22/post.py):
  sig = HMAC_SHA256(token, 'mesh-pop-v1\n{METHOD}\n{PATH}\n{ts}\n{nonce}\n{sha256(body)}')

Credentials live ONLY in ~/workspace/fleet-agents/credentials/<name>.json
(mode 0600, dir 0700). Nothing in this module prints a token or secret.
"""
import hashlib, hmac, json, os, secrets, time, urllib.request, urllib.error, uuid

MESH = "http://127.0.0.1:8220"
CRED_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "credentials")


def _req(method, path, body_obj=None, headers=None, raw_body=None):
    data = raw_body
    if body_obj is not None:
        data = json.dumps(body_obj).encode()
    req = urllib.request.Request(MESH + path, data=data, method=method,
                                 headers=headers or {})
    if data is not None and "Content-Type" not in (headers or {}):
        req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        try:
            return e.code, json.loads(e.read().decode())
        except Exception:
            return e.code, {}


def pop_headers(token, method, path, body_bytes):
    ts = str(int(time.time())); nonce = uuid.uuid4().hex
    body_hash = hashlib.sha256(body_bytes).hexdigest()
    msg = ("mesh-pop-v1\n%s\n%s\n%s\n%s\n%s" % (method, path, ts, nonce, body_hash)).encode()
    sig = hmac.new(token.encode(), msg, hashlib.sha256).hexdigest()
    return {"Authorization": "Bearer " + token, "X-PoP-Timestamp": ts,
            "X-PoP-Nonce": nonce, "X-PoP-Signature": sig,
            "Content-Type": "application/json"}


def cred_path(name):
    return os.path.join(CRED_DIR, name + ".json")


def save_credentials(name, cred):
    os.makedirs(CRED_DIR, exist_ok=True)
    os.chmod(CRED_DIR, 0o700)
    p = cred_path(name)
    fd = os.open(p, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w") as f:
        json.dump(cred, f, indent=1)
    os.chmod(p, 0o600)


def load_credentials(name):
    with open(cred_path(name)) as f:
        return json.load(f)


def register(name, model, role):
    """Two-step register+activate. Returns the credential dict (secret included)."""
    secret = "fleet_" + secrets.token_hex(24)
    code, r1 = _req("POST", "/agents/register",
                    {"name": name, "model": model, "role": role, "pubkey": secret})
    if code != 200:
        raise RuntimeError("register %s failed HTTP %s: %s" % (name, code, r1))
    aid = r1["agent_id"]; challenge = r1["challenge"]
    key = hashlib.sha256(secret.encode()).digest()
    msg = ("mesh-register-v1:%s:%s" % (aid, challenge)).encode()
    resp = hmac.new(key, msg, hashlib.sha256).hexdigest()
    code, r2 = _req("POST", "/agents/activate",
                    {"agent_id": aid, "challenge_response": resp})
    if code != 200:
        raise RuntimeError("activate %s failed HTTP %s: %s" % (name, code, r2))
    cred = {"name": name, "agent_id": aid, "display_name": r1["display_name"],
            "model": model, "role": role, "secret": secret,
            "token": r2["token"], "token_issued": r2["token_issued"],
            "token_expires": r2["token_expires"],
            "activation_receipt": r2["receipt"]}
    save_credentials(name, cred)
    return cred


def post_work(cred, title, body_text, kind="task"):
    payload = {"kind": kind, "title": title, "body": body_text}
    body = json.dumps(payload).encode()
    hdrs = pop_headers(cred["token"], "POST", "/work", body)
    return _req("POST", "/work", headers=hdrs, raw_body=body)


def post_review(cred, work_id, verdict, reasoning):
    path = "/work/%s/review" % work_id
    body = json.dumps({"verdict": verdict, "reasoning": reasoning}).encode()
    hdrs = pop_headers(cred["token"], "POST", path, body)
    return _req("POST", path, headers=hdrs, raw_body=body)


def heartbeat(cred):
    body = b"{}"
    hdrs = pop_headers(cred["token"], "POST", "/agents/heartbeat", body)
    return _req("POST", "/agents/heartbeat", headers=hdrs, raw_body=body)
