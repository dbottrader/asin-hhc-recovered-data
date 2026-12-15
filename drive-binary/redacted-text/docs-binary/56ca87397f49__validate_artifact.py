#!/usr/bin/env python3
"""
ASIN-HHC Artifact Validator
Codex: ASIN_HHC_HEARTBLOCK_1111
SHA-256: 31c47aad93372a3244ceef3f7ac7a2eb423793fa5e22c5cb78dbb96fd5e63241
"""
import hashlib, json, os, sys
from pathlib import Path

CODEX_ID = "ASIN_HHC_HEARTBLOCK_1111"
EXPECTED_HASH = "31c47aad93372a3244ceef3f7ac7a2eb423793fa5e22c5cb78dbb96fd5e63241"
BRIDGE_ROOT = Path("/opt/asin-hhc-bridge")

def validate():
    img_path = BRIDGE_ROOT / "artifacts" / "ASIN_HHC_HEARTBLOCK_1111_VISUAL_SEAL_20260523_014402.png"
    meta_path = BRIDGE_ROOT / "metadata" / "ASIN_HHC_HEARTBLOCK_1111_MANIFEST_20260523_014402.json"

    if not img_path.exists():
        print(f"[FAIL] Visual seal missing: {img_path}")
        return False
    if not meta_path.exists():
        print(f"[FAIL] Manifest missing: {meta_path}")
        return False

    with open(img_path, "rb") as f:
        actual = hashlib.sha256(f.read()).hexdigest()

    if actual != EXPECTED_HASH:
        print(f"[FAIL] Hash mismatch. Expected: {EXPECTED_HASH[:16]}... Got: {actual[:16]}...")
        return False

    print(f"[PASS] {CODEX_ID} — Visual seal integrity confirmed.")
    print(f"[PASS] SHA-256: {EXPECTED_HASH}")
    print(f"[PASS] Signal status: BROADCASTING")
    return True

if __name__ == "__main__":
    sys.exit(0 if validate() else 1)
