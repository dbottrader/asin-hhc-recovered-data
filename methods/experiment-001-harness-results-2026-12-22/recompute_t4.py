#!/usr/bin/env python3
"""T4 GPU run — local CPU-route recompute (VERIFIER-1 leg).

Runs the REAL packaged module asin_ncea_v2.0_hardened.py (sha256 verified
against the package MANIFEST.sha256 before this run) on the identical fixed
input used by the Colab T4 run of 2026-12-22, and compares every hash.
"""
import hashlib
import importlib.util
import json
import sys

import numpy as np

MOD_PATH = ("/home/hatch/workspace/ncea-experiment/package/"
            "group-b-cryptographic-architecture/asin_ncea_v2.0_hardened.py")
MOD_SHA256 = "03ed06171912c009dcaf4eaaaad57dd7bd20d3e88db21a7e7e7d449c4be55bb1"

raw = open(MOD_PATH, "rb").read()
actual = hashlib.sha256(raw).hexdigest()
assert actual == MOD_SHA256, f"module hash mismatch: {actual}"
print(f"MODULE sha256 verified vs MANIFEST: {actual}")

spec = importlib.util.spec_from_file_location("asin_ncea_v2_hardened", MOD_PATH)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
print(f"GPU_MODE={mod.GPU_MODE} PLATFORM_SYNC={mod.PLATFORM_SYNC}")

PHI = (0.1, 0.5, 1.0)
CHUNK = bytes(range(64))
PT = b"EXP001-GPU-TEST-ASIN-NCEA-v2.0-0123456789"
SYSID = "ASIN-NCEA-EXP001"
SEED_CLAIMED = "be7f4ac1c957c1df492918a19884fc47aa1f49ce0cfcaa49d7836c7c88960214"

out = {}

# --- 1. superposition_key (t built exactly as _process_chunk builds it, idx 0)
t = mod.xp.arange(len(CHUNK), dtype=mod.FP_TYPE) * mod.TIME_INCREMENT + 0 * mod.CHUNK_SIZE * mod.TIME_INCREMENT
k = mod.superposition_key(t, phi_adjust=PHI)
k_bytes = mod.xp.asnumpy(k).tobytes() if mod.GPU_MODE else k.tobytes()
out["superposition_key"] = {
    "sha256": hashlib.sha256(k_bytes).hexdigest(),
    "first8": list(k_bytes[:8]),
}

# --- 2. _process_chunk(0, chunk, phi)
arr = mod._process_chunk(0, CHUNK, PHI)
arr_bytes = mod.xp.asnumpy(arr).tobytes() if mod.GPU_MODE else arr.tobytes()
out["process_chunk"] = {
    "sha256": hashlib.sha256(arr_bytes).hexdigest(),
    "first16_hex": arr_bytes[:16].hex(),
    "sum": int(np.frombuffer(arr_bytes, dtype=np.uint8).sum()),
}

# --- 3. seed identity checks
hs = mod.harmonic_seed(SYSID)
out["harmonic_seed(system_id)"] = hs.hex()
out["harmonic_seed == claimed seed"] = hs.hex() == SEED_CLAIMED
out["sha256(b'exp001-fixed-seed-2026-12-22')"] = hashlib.sha256(
    b"exp001-fixed-seed-2026-12-22").hexdigest()

# --- 4. encrypt candidates
def h(b):
    return hashlib.sha256(b).hexdigest()

cands = {}
ct_a, _, _ = mod.encrypt_harmonic(PT, SYSID, {"last_jitter_us": 0.0})
cands["encrypt_harmonic jitter=0"] = ct_a
ct_b, _, _ = mod.encrypt_harmonic(PT, SYSID, {"last_jitter_us": 10000.0})
cands["encrypt_harmonic jitter=10000 (phi=(0.1,0.5,1.0))"] = ct_b

for label, seed in (("claimed seed be7f4ac1", bytes.fromhex(SEED_CLAIMED)),
                    ("sha256(fixed-seed-string)", hashlib.sha256(b"exp001-fixed-seed-2026-12-22").digest()),
                    ("harmonic_seed(system_id)", hs)):
    cipher = mod.init_chacha(seed)
    stream = cipher.encrypt(PT)
    a = mod._process_chunk(0, stream, PHI)
    ab = mod.xp.asnumpy(a).tobytes() if mod.GPU_MODE else a.tobytes()
    cands[f"manual init_chacha[{label}] + _process_chunk(phi)"] = ab

out["encrypt_candidates"] = {k: h(v) for k, v in cands.items()}
TARGET_CT = "bc6b7871f52e99dc486369b2e322f5b27dd45f0e226eac7a1be072bfc5e255e8"
out["encrypt_target"] = TARGET_CT
out["encrypt_match"] = [k for k, v in cands.items() if h(v) == TARGET_CT]

# --- 5. round-trip on the matching candidate
rt = {}
for k in out["encrypt_match"]:
    ct = cands[k]
    if k.startswith("encrypt_harmonic"):
        back, _, _ = mod.decrypt_harmonic(ct, SYSID,
                                          {"last_jitter_us": 0.0 if "jitter=0" in k else 10000.0})
    else:
        seed_label = k.split("[")[1].split("]")[0]
        seed = {"claimed seed be7f4ac1": bytes.fromhex(SEED_CLAIMED),
                "sha256(fixed-seed-string)": hashlib.sha256(b"exp001-fixed-seed-2026-12-22").digest(),
                "harmonic_seed(system_id)": hs}[seed_label]
        a = mod._process_chunk(0, ct, PHI)
        ab = mod.xp.asnumpy(a).tobytes() if mod.GPU_MODE else a.tobytes()
        cipher = mod.init_chacha(seed)
        back = cipher.decrypt(ab)
    rt[k] = {"roundtrip": back == PT, "sha256": h(back)}
out["roundtrip"] = rt

print(json.dumps(out, indent=2))
