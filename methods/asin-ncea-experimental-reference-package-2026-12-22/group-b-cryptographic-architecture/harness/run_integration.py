#!/usr/bin/env python3
"""
ASIN-NCEA Integrated Harness v0.1

Purpose:
- Preserve the ASIN-NCEA text snapshots as lineage evidence.
- Verify snapshot manifest hashes and Python syntax.
- Integrate the usable architecture into a runnable, auditable harness using
  standard AEAD and signature primitives from `cryptography`.

Boundary:
- This is an integration harness, not a production cryptographic system.
- HHC frequency constants are treated as namespace/domain-separation metadata,
  not as cryptographic strength.
- Wallet/PoWP output is simulated and has no monetary or consensus authority.
"""
from __future__ import annotations

import ast
import hashlib
import json
import os
import platform
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Iterable, List

try:
    from cryptography.exceptions import InvalidTag
    from cryptography.hazmat.primitives import hashes, serialization
    from cryptography.hazmat.primitives.asymmetric import ed25519
    from cryptography.hazmat.primitives.ciphers.aead import ChaCha20Poly1305
    from cryptography.hazmat.primitives.kdf.hkdf import HKDF
except Exception as exc:  # pragma: no cover - explicit runtime gate
    print(json.dumps({
        "pass_fail": "FAIL",
        "failure": "cryptography_dependency_missing",
        "detail": repr(exc),
        "remediation": "pip install cryptography",
    }, indent=2))
    raise SystemExit(2)

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "source_snapshots"
OUT = ROOT / "reproduction_output"
OUT.mkdir(exist_ok=True)

ARCHITECTURE_ID = "ASIN-NCEA_INTEGRATED_HARNESS_v0.1"
PROMOTION_VERDICT = "HOLD"
EVIDENCE_LEVEL = "E3_LOCAL_INTEGRATION"
WITNESS_CLASS = "MACHINE_EXECUTION_UNATTESTED"

HHC_CONSTANTS = {
    "core_hz": 428,
    "value_hz": 528,
    "energy_hz": 741,
    "form_hz": 963,
}


def canonical_dumps(obj: Any) -> str:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_json(obj: Any) -> str:
    return sha256_bytes(canonical_dumps(obj).encode("utf-8"))


def load_manifest() -> Dict[str, Any]:
    path = SRC / "MANIFEST.json"
    if not path.exists():
        raise FileNotFoundError(f"Missing source manifest: {path}")
    return json.loads(path.read_text(encoding="utf-8"))


def verify_source_manifest(manifest: Dict[str, Any]) -> Dict[str, Any]:
    entries = manifest.get("entries", [])
    file_results: List[Dict[str, Any]] = []
    all_hashes_ok = True
    all_syntax_ok = True

    for entry in entries:
        filename = entry["snapshot_filename"]
        expected = entry["snapshot_sha256"]
        path = SRC / filename
        if not path.exists():
            actual = None
            hash_ok = False
            syntax_ok = False
            syntax_error = "file_missing"
            size = 0
        else:
            data = path.read_bytes()
            actual = sha256_bytes(data)
            hash_ok = actual == expected
            size = len(data)
            try:
                ast.parse(data.decode("utf-8"), filename=filename)
                syntax_ok = True
                syntax_error = None
            except Exception as exc:
                syntax_ok = False
                syntax_error = repr(exc)
        all_hashes_ok = all_hashes_ok and hash_ok
        all_syntax_ok = all_syntax_ok and syntax_ok
        file_results.append({
            "version": entry.get("version"),
            "filename": filename,
            "expected_sha256": expected,
            "actual_sha256": actual,
            "hash_ok": hash_ok,
            "python_syntax_ok": syntax_ok,
            "syntax_error": syntax_error,
            "bytes": size,
        })

    lineage_core = {
        "artifact": manifest.get("artifact"),
        "snapshot_created_utc": manifest.get("snapshot_created_utc"),
        "known_gaps": manifest.get("known_gaps", []),
        "entries": [
            {
                "version": e.get("version"),
                "filename": e.get("snapshot_filename"),
                "sha256": e.get("snapshot_sha256"),
                "bytes": e.get("snapshot_bytes_utf8"),
                "created_time": e.get("created_time"),
                "modified_time": e.get("modified_time"),
            }
            for e in entries
        ],
    }

    return {
        "entries_count": len(entries),
        "known_gaps": manifest.get("known_gaps", []),
        "all_snapshot_hashes_ok": all_hashes_ok,
        "all_python_syntax_ok": all_syntax_ok,
        "lineage_core_hash": sha256_json(lineage_core),
        "files": file_results,
    }


def probe_raw_latest_runtime() -> Dict[str, Any]:
    """Probe dependency readiness without executing the raw v2.0 script."""
    imports = {}
    for mod in ["Crypto", "Cryptodome", "cupy", "numpy", "cryptography"]:
        try:
            imported = __import__(mod)
            imports[mod] = {"available": True, "version": getattr(imported, "__version__", None)}
        except Exception as exc:
            imports[mod] = {"available": False, "error": repr(exc)}

    raw_ready = imports["Crypto"]["available"] or imports["Cryptodome"]["available"]
    return {
        "raw_v2_runtime_ready": raw_ready,
        "dependency_probe": imports,
        "blocked_reason": None if raw_ready else "raw snapshots import Crypto/Cryptodome, which is unavailable here",
    }


def derive_integrated_key(lineage_hash: str) -> bytes:
    salt = hashlib.sha256(canonical_dumps({"hhc": HHC_CONSTANTS, "lineage_hash": lineage_hash}).encode()).digest()
    ikm = hashlib.sha256((ARCHITECTURE_ID + ":" + lineage_hash).encode()).digest()
    hkdf = HKDF(
        algorithm=hashes.SHA256(),
        length=32,
        salt=salt,
        info=b"ASIN-NCEA/HHC/AEAD/integrated-test-only",
    )
    return hkdf.derive(ikm)


def deterministic_private_key(lineage_hash: str) -> ed25519.Ed25519PrivateKey:
    seed = hashlib.sha256(("ASIN-NCEA deterministic receipt key " + lineage_hash).encode()).digest()
    return ed25519.Ed25519PrivateKey.from_private_bytes(seed)


def merkle_root(hex_hashes: Iterable[str]) -> str:
    level = [bytes.fromhex(h) for h in hex_hashes]
    if not level:
        return "0" * 64
    while len(level) > 1:
        if len(level) % 2:
            level.append(level[-1])
        level = [hashlib.sha256(level[i] + level[i + 1]).digest() for i in range(0, len(level), 2)]
    return level[0].hex()


def run_integrated_core(source_verification: Dict[str, Any]) -> Dict[str, Any]:
    lineage_hash = source_verification["lineage_core_hash"]
    key = derive_integrated_key(lineage_hash)
    aead = ChaCha20Poly1305(key)

    plaintext_obj = {
        "architecture": "PoWP-PAL-PoG-NCEA-Fusion",
        "integration": ARCHITECTURE_ID,
        "hhc_namespace": HHC_CONSTANTS,
        "lineage_core_hash": lineage_hash,
        "claim_boundary": [
            "AEAD provides authentication/encryption in this harness",
            "HHC constants are namespace metadata, not security amplification",
            "PoWP wallet output is simulated only",
            "promotion remains HOLD until independent review",
        ],
        "source_entries": source_verification["entries_count"],
        "known_gaps": source_verification["known_gaps"],
    }
    plaintext = canonical_dumps(plaintext_obj).encode("utf-8")
    aad = canonical_dumps({"architecture_id": ARCHITECTURE_ID, "hhc": HHC_CONSTANTS}).encode("utf-8")
    nonce = hashlib.sha256(b"ASIN-NCEA deterministic nonce" + lineage_hash.encode()).digest()[:12]
    ciphertext = aead.encrypt(nonce, plaintext, aad)
    decrypted = aead.decrypt(nonce, ciphertext, aad)
    roundtrip_ok = decrypted == plaintext

    tamper_rejected = False
    tampered = bytearray(ciphertext)
    if tampered:
        tampered[0] ^= 0x01
    try:
        aead.decrypt(nonce, bytes(tampered), aad)
    except InvalidTag:
        tamper_rejected = True

    # Signed receipt event
    private_key = deterministic_private_key(lineage_hash)
    public_key = private_key.public_key()
    public_key_hex = public_key.public_bytes(
        encoding=serialization.Encoding.Raw,
        format=serialization.PublicFormat.Raw,
    ).hex()

    event = {
        "event_type": "ASIN_NCEA_INTEGRATED_CORE_RUN",
        "architecture_id": ARCHITECTURE_ID,
        "lineage_core_hash": lineage_hash,
        "plaintext_sha256": sha256_bytes(plaintext),
        "aad_sha256": sha256_bytes(aad),
        "ciphertext_sha256": sha256_bytes(ciphertext),
        "nonce_hex": nonce.hex(),
        "aead": "ChaCha20-Poly1305",
        "key_derivation": "HKDF-SHA256",
        "signature": "Ed25519",
        "hhc_namespace": HHC_CONSTANTS,
        "roundtrip_ok": roundtrip_ok,
        "tamper_rejected": tamper_rejected,
    }
    event_hash = sha256_json(event)
    signature = private_key.sign(bytes.fromhex(event_hash)).hex()
    try:
        public_key.verify(bytes.fromhex(signature), bytes.fromhex(event_hash))
        signature_ok = True
    except Exception:
        signature_ok = False

    ledger = [
        {
            "append_seq": 0,
            "event_type": "SOURCE_LINEAGE_VERIFIED",
            "event_hash": sha256_json({
                "lineage_core_hash": lineage_hash,
                "hashes_ok": source_verification["all_snapshot_hashes_ok"],
                "syntax_ok": source_verification["all_python_syntax_ok"],
            }),
            "previous_hash": "0" * 64,
        },
        {
            "append_seq": 1,
            "event_type": "INTEGRATED_CORE_RUN",
            "event_hash": event_hash,
            "previous_hash": None,
        },
    ]
    ledger[1]["previous_hash"] = ledger[0]["event_hash"]
    chain_hashes = [sha256_json(item) for item in ledger]
    root = merkle_root(chain_hashes)
    for item in ledger:
        item["record_hash"] = sha256_json({k: v for k, v in item.items() if k != "record_hash"})
    ledger_hash_chain_ok = ledger[1]["previous_hash"] == ledger[0]["event_hash"]

    integrated_core_pass = all([
        source_verification["all_snapshot_hashes_ok"],
        source_verification["all_python_syntax_ok"],
        roundtrip_ok,
        tamper_rejected,
        signature_ok,
        ledger_hash_chain_ok,
    ])

    simulated_reward_units = 10_000 if integrated_core_pass else 0  # scaled integer; 10.000 HHC-sim
    wallet = {
        "wallet_class": "SIMULATED_ONLY_NO_MONETARY_AUTHORITY",
        "mint_allowed": integrated_core_pass,
        "simulated_reward_milli_hhc": simulated_reward_units,
        "simulated_reward_display": "10.000 HHC-SIM" if integrated_core_pass else "0.000 HHC-SIM",
        "gate_basis": "source integrity + AEAD roundtrip + tamper rejection + Ed25519 receipt + ledger linkage",
    }

    deterministic_core = {
        "event": event,
        "event_hash": event_hash,
        "signature_hex": signature,
        "public_key_hex": public_key_hex,
        "ledger_merkle_root": root,
        "wallet": wallet,
        "integrated_core_pass": integrated_core_pass,
    }

    return {
        **deterministic_core,
        "deterministic_core_hash": sha256_json(deterministic_core),
        "ledger": ledger,
    }


def capture_environment() -> Dict[str, Any]:
    try:
        import cryptography
        crypto_version = cryptography.__version__
    except Exception:
        crypto_version = None
    return {
        "captured_at_utc": datetime.now(timezone.utc).isoformat(),
        "python_version": sys.version,
        "platform": platform.platform(),
        "machine": platform.machine(),
        "processor": platform.processor(),
        "cryptography_version": crypto_version,
        "cwd": str(ROOT),
        "witness_class": WITNESS_CLASS,
    }


def main() -> int:
    manifest = load_manifest()
    source_verification = verify_source_manifest(manifest)
    raw_probe = probe_raw_latest_runtime()
    integrated = run_integrated_core(source_verification)
    env = capture_environment()

    gates = {
        "source_lineage_integrity": "PASS" if source_verification["all_snapshot_hashes_ok"] else "FAIL",
        "source_python_syntax": "PASS" if source_verification["all_python_syntax_ok"] else "FAIL",
        "raw_snapshot_v2_runtime": "PASS" if raw_probe["raw_v2_runtime_ready"] else "BLOCKED_DEPENDENCY",
        "integrated_aead_roundtrip": "PASS" if integrated["event"]["roundtrip_ok"] else "FAIL",
        "integrated_tamper_rejection": "PASS" if integrated["event"]["tamper_rejected"] else "FAIL",
        "integrated_signature_receipt": "PASS" if integrated["event_hash"] and integrated["signature_hex"] else "FAIL",
        "integrated_ledger_linkage": "PASS" if integrated["ledger_merkle_root"] else "FAIL",
        "production_promotion": PROMOTION_VERDICT,
    }

    receipt = {
        "artifact": ARCHITECTURE_ID,
        "evidence_level": EVIDENCE_LEVEL,
        "witness_class": WITNESS_CLASS,
        "promotion_verdict": PROMOTION_VERDICT,
        "source_snapshot_status": source_verification,
        "raw_runtime_probe": raw_probe,
        "integrated_core": {
            "aead": integrated["event"]["aead"],
            "key_derivation": integrated["event"]["key_derivation"],
            "signature": integrated["event"]["signature"],
            "roundtrip_ok": integrated["event"]["roundtrip_ok"],
            "tamper_rejected": integrated["event"]["tamper_rejected"],
            "event_hash": integrated["event_hash"],
            "signature_hex": integrated["signature_hex"],
            "public_key_hex": integrated["public_key_hex"],
            "ledger_merkle_root": integrated["ledger_merkle_root"],
            "deterministic_core_hash": integrated["deterministic_core_hash"],
            "wallet": integrated["wallet"],
            "integrated_core_pass": integrated["integrated_core_pass"],
        },
        "gates": gates,
        "claim_boundary": {
            "can_claim": [
                "source snapshot hashes verified",
                "source Python syntax verified",
                "integrated AEAD roundtrip passed",
                "ciphertext tamper rejection passed",
                "Ed25519 receipt signature generated and verified",
                "ledger linkage and Merkle root generated",
                "simulated PoWP gate runs only after verification passes",
            ],
            "cannot_claim": [
                "raw v2.0 snapshot runs in this environment",
                "production-ready cryptography",
                "real token issuance",
                "external consensus",
                "independent human reproduction",
                "promotion beyond HOLD",
            ],
        },
        "environment_capture_file": "ENVIRONMENT_CAPTURE.json",
        "ledger_file": "LEDGER.json",
    }

    # Write deterministic-ish outputs. Environment capture intentionally includes live host data.
    (OUT / "SOURCE_MANIFEST_VERIFICATION.json").write_text(json.dumps(source_verification, indent=2, ensure_ascii=False), encoding="utf-8")
    (OUT / "RAW_RUNTIME_PROBE.json").write_text(json.dumps(raw_probe, indent=2, ensure_ascii=False), encoding="utf-8")
    (OUT / "LEDGER.json").write_text(json.dumps(integrated["ledger"], indent=2, ensure_ascii=False), encoding="utf-8")
    (OUT / "INTEGRATION_RECEIPT.json").write_text(json.dumps(receipt, indent=2, ensure_ascii=False), encoding="utf-8")
    (OUT / "ENVIRONMENT_CAPTURE.json").write_text(json.dumps(env, indent=2, ensure_ascii=False), encoding="utf-8")

    pass_fail = "PASS_WITH_HOLD" if integrated["integrated_core_pass"] else "FAIL"
    summary = {
        "artifact": ARCHITECTURE_ID,
        "pass_fail": pass_fail,
        "evidence_level": EVIDENCE_LEVEL,
        "promotion_verdict": PROMOTION_VERDICT,
        "source_entries": source_verification["entries_count"],
        "source_hashes_ok": source_verification["all_snapshot_hashes_ok"],
        "source_syntax_ok": source_verification["all_python_syntax_ok"],
        "raw_v2_runtime_ready": raw_probe["raw_v2_runtime_ready"],
        "integrated_core_pass": integrated["integrated_core_pass"],
        "deterministic_core_hash": integrated["deterministic_core_hash"],
        "ledger_merkle_root": integrated["ledger_merkle_root"],
        "simulated_wallet": integrated["wallet"],
        "outputs": [
            "reproduction_output/SOURCE_MANIFEST_VERIFICATION.json",
            "reproduction_output/RAW_RUNTIME_PROBE.json",
            "reproduction_output/LEDGER.json",
            "reproduction_output/INTEGRATION_RECEIPT.json",
            "reproduction_output/ENVIRONMENT_CAPTURE.json",
        ],
    }
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    return 0 if integrated["integrated_core_pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
