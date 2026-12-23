
import json
import os
import tempfile
from pathlib import Path
from .canonical import canonical_bytes, sha256_bytes
from .asnb3 import verify_sender_chains

SUPPORTED = {"asnb3_jsonl"}

def _atomic_write(path, data):
    path = Path(path); path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix=".seatseed-", dir=str(path.parent))
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(data); f.flush(); os.fsync(f.fileno())
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp): os.unlink(tmp)

def _safe_path(root, rel):
    if not isinstance(rel, str) or not rel or Path(rel).is_absolute():
        raise ValueError("artifact path must be a non-empty relative path")
    p = (root / rel).resolve()
    if not p.is_relative_to(root.resolve()):
        raise ValueError("artifact path escapes bundle")
    return p

def compile_bundle(bundle_dir, out_dir, trusted_key_hex=None):
    root = Path(bundle_dir).resolve()
    manifest_path = _safe_path(root, "manifest.json")
    manifest_bytes = manifest_path.read_bytes()
    manifest = json.loads(manifest_bytes)
    if manifest.get("format") != "seatseed-bundle/1" or not isinstance(manifest.get("artifacts"), list):
        raise ValueError("invalid manifest format/schema")

    sig_path = root / "manifest.sig.json"
    if sig_path.exists():
        from .signing import verify_manifest_signature
        signature = verify_manifest_signature(manifest_bytes, sig_path, trusted_key_hex)
    else:
        signature = {"status":"MISSING_SIGNATURE"}

    artifact_results, asnb_records, unresolved = [], [], []
    seen_paths = set()
    for item in manifest["artifacts"]:
        if not isinstance(item, dict) or not {"path","sha256","kind"} <= item.keys():
            unresolved.append({"status":"INVALID_MANIFEST_ENTRY","entry":item}); continue
        rel = item["path"]
        if rel in seen_paths:
            unresolved.append({"status":"DUPLICATE_MANIFEST_PATH","path":rel}); continue
        seen_paths.add(rel)
        try:
            p = _safe_path(root, rel)
            if not p.is_file(): raise FileNotFoundError(rel)
            before = p.stat()
            data = p.read_bytes()
            after = p.stat()
            if (before.st_size, before.st_mtime_ns, before.st_ino) != (after.st_size, after.st_mtime_ns, after.st_ino):
                raise RuntimeError("file changed while being read")
            actual = sha256_bytes(data)
            expected = item["sha256"].lower()
            status = "MATCH" if actual == expected else "HASH_MISMATCH"
            artifact_results.append({"path":rel,"kind":item["kind"],"sha256":actual,
                                     "expected_sha256":expected,"status":status})
            if status != "MATCH":
                unresolved.append({"path":rel,"status":"HASH_MISMATCH"})
                continue
            if item["kind"] == "asnb3_jsonl":
                for n, line in enumerate(data.decode("utf-8").splitlines(), 1):
                    if not line.strip(): continue
                    row = json.loads(line)
                    asnb_records.append({"sender":row["sender"],"envelope":row["envelope"],
                                          "artifact_ref":f"{rel}:{n}"})
            elif item["kind"] not in SUPPORTED:
                unresolved.append({"path":rel,"kind":item["kind"],"status":"NO_VERIFIER"})
        except Exception as e:
            unresolved.append({"path":rel,"status":"CANNOT_VERIFY","reason":str(e)})

    chain_results, chain_gaps = verify_sender_chains(asnb_records)
    unresolved.extend(chain_gaps)
    for proto in manifest.get("protocols", []):
        if proto != "ASNB/3":
            unresolved.append({"protocol":proto,"status":"NOT_IMPLEMENTED",
                               "reason":"Canonical schema/test vectors not yet integrated."})

    seed = {
        "format":"seat-seed/0.1",
        "bundle_id":manifest.get("bundle_id","UNNAMED"),
        "manifest_sha256":sha256_bytes(manifest_bytes),
        "manifest_signature":signature,
        "artifacts":sorted(artifact_results,key=lambda x:x["path"]),
        "asnb3":sorted(chain_results,key=lambda x:(x["sender"],x["seq"],x.get("artifact_ref",""))),
        "unresolved":sorted(unresolved,key=lambda x:canonical_bytes(x)),
        "authority_boundary":{
            "verified_evidence_is_not_model_memory":True,
            "model_may_not_mutate_seed":True,
            "seal_authenticates_sender":False,
            "hash_proves_event_truth":False,
            "completeness_established":False
        }
    }
    seed_bytes = canonical_bytes(seed)
    report = {"format":"seatseed-report/0.1","seed_sha256":sha256_bytes(seed_bytes),
              "artifact_count":len(artifact_results),"unresolved_count":len(unresolved),
              "result":"PARTIAL" if unresolved or signature["status"] != "MATCH" else "VERIFIED_WITHIN_IMPLEMENTED_SCOPE"}
    out = Path(out_dir); out.mkdir(parents=True,exist_ok=True)
    _atomic_write(out/"seat-seed.json",seed_bytes)
    _atomic_write(out/"verification-report.json",canonical_bytes(report))
    return report
