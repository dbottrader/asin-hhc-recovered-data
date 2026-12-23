
import json
from pathlib import Path
from .canonical import sha256_bytes

def _crypto():
    try:
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
        from cryptography.hazmat.primitives import serialization
        return Ed25519PrivateKey, serialization
    except ImportError as e:
        raise RuntimeError("Install requirements.txt for Ed25519 support") from e

def keygen(out_dir):
    Ed25519PrivateKey, serialization = _crypto()
    p = Path(out_dir); p.mkdir(parents=True, exist_ok=True)
    key = Ed25519PrivateKey.generate()
    priv = key.private_bytes(serialization.Encoding.Raw, serialization.PrivateFormat.Raw,
                             serialization.NoEncryption())
    pub = key.public_key().public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw)
    (p/"private.key").write_text(priv.hex()+"\n")
    (p/"public.key").write_text(pub.hex()+"\n")
    try: (p/"private.key").chmod(0o600)
    except OSError: pass
    return {"public_key_hex": pub.hex(), "fingerprint": sha256_bytes(pub)}

def verify_manifest_signature(manifest_bytes, sig_path, trusted_key_hex=None):
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
    sig = json.loads(Path(sig_path).read_text("utf-8"))
    if sig.get("algorithm") != "Ed25519":
        return {"status":"UNSUPPORTED_SIGNATURE"}
    pub = bytes.fromhex(sig["public_key_hex"])
    if trusted_key_hex and pub.hex() != trusted_key_hex.lower():
        return {"status":"WRONG_KEY", "fingerprint":sha256_bytes(pub)}
    try:
        Ed25519PublicKey.from_public_bytes(pub).verify(bytes.fromhex(sig["signature_hex"]), manifest_bytes)
        return {"status":"MATCH", "fingerprint":sha256_bytes(pub),
                "trust": "PINNED" if trusted_key_hex else "SELF_ASSERTED_KEY_ONLY"}
    except Exception:
        return {"status":"REJECT", "fingerprint":sha256_bytes(pub)}

def sign_manifest(manifest_path, private_key_path, output_path):
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
    raw = bytes.fromhex(Path(private_key_path).read_text().strip())
    key = Ed25519PrivateKey.from_private_bytes(raw)
    data = Path(manifest_path).read_bytes()
    pub = key.public_key().public_bytes_raw()
    sig = key.sign(data)
    Path(output_path).write_text(json.dumps({"algorithm":"Ed25519","public_key_hex":pub.hex(),
        "signature_hex":sig.hex()}, sort_keys=True, separators=(",",":"))+"\n")
