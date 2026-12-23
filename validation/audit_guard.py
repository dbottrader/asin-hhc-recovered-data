import hashlib
import json
import time
from pathlib import Path
from coincurve import PublicKeyXOnly

MAX_CLOCK_SKEW_SEC = 30

def canonical_bytes(obj: dict) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")

def verify_envelope(envelope: dict, last_seen_seq: int, expected_domain: str = "asin-hhc.org") -> bool:
    """
    Validates canonical payload binding, monotonic sequence, TTL window,
    domain separation, and BIP-340 x-only secp256k1 signature.

    NOTE (scope): this guard verifies the provenance-layer signed envelope
    format defined alongside asin-hhc.provenance.v1. ASNB/3 coordination
    envelopes are a different layer: they are sealed with a hash-chain
    checksum (tamper-evidence only) and are NOT Schnorr-signed; do not run
    ASNB/3 traffic through this verifier expecting signature checks.
    """
    required_fields = {"domain", "seq", "issued_at", "expires_at", "pubkey_x_only", "payload", "sig"}
    missing = required_fields - set(envelope.keys())
    if missing:
        raise ValueError(f"Envelope missing required fields: {sorted(missing)}")

    # 1. Domain separation prevents cross-protocol replay
    if envelope["domain"] != expected_domain:
        raise ValueError(f"Domain mismatch: expected {expected_domain}, got {envelope['domain']}")

    # 2. Strict monotonic sequence guard
    seq = envelope["seq"]
    if not isinstance(seq, int) or seq <= last_seen_seq:
        raise ValueError(f"Replay or out-of-order seq: {seq} <= {last_seen_seq}")

    # 3. Bounded temporal validity window
    now = int(time.time())
    if envelope["issued_at"] > now + MAX_CLOCK_SKEW_SEC:
        raise ValueError("Envelope issued_at is in the future beyond clock skew tolerance")
    if now > envelope["expires_at"]:
        raise ValueError("Envelope expired")

    # 4. Reconstruct canonical signable body (excluding sig)
    signable = {k: v for k, v in envelope.items() if k != "sig"}
    digest = hashlib.sha256(canonical_bytes(signable)).digest()

    pk = PublicKeyXOnly(bytes.fromhex(envelope["pubkey_x_only"]))
    if not pk.verify(bytes.fromhex(envelope["sig"]), digest):
        raise ValueError("Invalid BIP-340 Schnorr signature")

    return True

def assert_safe_artifact_path(base_dir: Path, target_rel_path: str) -> Path:
    """Blocks directory traversal (../) and symlink escapes during workflow replay."""
    resolved_base = base_dir.resolve()
    candidate = (resolved_base / target_rel_path).resolve()
    if resolved_base not in candidate.parents and candidate != resolved_base:
        raise PermissionError(f"Path traversal blocked: {target_rel_path}")
    return candidate
