import hashlib
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path
from coincurve import PrivateKey, PublicKeyXOnly

TARGET_DIR = Path(".")
OUTPUT_FILE = TARGET_DIR / "PROVENANCE_RECEIPT.json"
EXCLUDE = {"PROVENANCE_RECEIPT.json", ".DS_Store", "seal_payload.py"}

def canonical_json(data: dict) -> bytes:
    return json.dumps(data, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")

def hash_file(filepath: Path) -> str:
    h = hashlib.sha256()
    with open(filepath, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()

def build_and_sign(privkey_hex: str):
    sk = PrivateKey.from_hex(privkey_hex)
    xonly_pk = sk.public_key_xonly.format().hex()

    records = []
    for root, dirs, files in os.walk(TARGET_DIR):
        dirs.sort()
        files.sort()
        for fname in files:
            if fname in EXCLUDE or fname.startswith("."):
                continue
            fpath = Path(root) / fname
            records.append({
                "path": fpath.as_posix(),
                "bytes": fpath.stat().st_size,
                "sha256": hash_file(fpath)
            })

    # Binary Merkle leaf chaining over sorted path:digest pairs
    # (asin-hhc.provenance.v1 construction — a chained accumulator, NOT the
    # RFC 9162 file-integrity tree, which is a separate published canon.)
    merkle_acc = hashlib.sha256(b"ASIN-HHC-PROVENANCE-V1").digest()
    for r in records:
        leaf = hashlib.sha256(f"{r['path']}:{r['sha256']}".encode("utf-8")).digest()
        merkle_acc = hashlib.sha256(merkle_acc + leaf).digest()
    merkle_root = merkle_acc.hex()

    core_payload = {
        "schema": "asin-hhc.provenance.v1",
        "payload_id": "workflow-pipeline-payload-2026-12-22",
        "repository": "https://github.com/dbottrader/asin-hhc-recovered-data",
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "file_count": len(records),
        "merkle_root_sha256": merkle_root,
        "artifacts": records
    }

    digest_to_sign = hashlib.sha256(canonical_json(core_payload)).digest()
    sig_hex = sk.sign_schnorr(digest_to_sign).hex()

    # Immediate self-verification gate
    pk_verify = PublicKeyXOnly(bytes.fromhex(xonly_pk))
    assert pk_verify.verify(bytes.fromhex(sig_hex), digest_to_sign), "Schnorr self-verification failed"

    receipt = {
        **core_payload,
        "signature": {
            "scheme": "BIP-340-schnorr-secp256k1",
            "pubkey_x_only": xonly_pk,
            "signed_digest_sha256": digest_to_sign.hex(),
            "sig": sig_hex
        }
    }

    with open(OUTPUT_FILE, "w", encoding="utf-8") as out:
        json.dump(receipt, out, indent=2)
    print(f"[SEALED] {OUTPUT_FILE} | Root: {merkle_root} | PubKey: {xonly_pk}")

if __name__ == "__main__":
    key = os.environ.get("ASIN_HHC_PRIVKEY_HEX")
    if not key:
        sys.exit("ERROR: Set ASIN_HHC_PRIVKEY_HEX environment variable (64-char hex).")
    build_and_sign(key.strip())
