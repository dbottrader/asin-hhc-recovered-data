import hashlib
import json
import os
import sys

def get_file_hash(filepath):
    sha256 = hashlib.sha256()
    with open(filepath, 'rb') as f:
        while chunk := f.read(8192):
            sha256.update(chunk)
    return sha256.hexdigest()

def verify_integrity(manifest_path):
    with open(manifest_path, 'r') as f:
        manifest = json.load(f)

    drift_detected = False
    
    for rel_path, expected_hash in manifest.items():
        if not os.path.exists(rel_path):
            print(f"MISSING: {rel_path}")
            drift_detected = True
            continue
            
        actual_hash = get_file_hash(rel_path)
        if actual_hash != expected_hash:
            print(f"DRIFT: {rel_path} (Expected {expected_hash}, Got {actual_hash})")
            drift_detected = True

    if drift_detected:
        print("Integrity verification failed.")
        sys.exit(1)
    else:
        print("Integrity verified: State matches manifest.")

verify_integrity('sha256-manifest.json')