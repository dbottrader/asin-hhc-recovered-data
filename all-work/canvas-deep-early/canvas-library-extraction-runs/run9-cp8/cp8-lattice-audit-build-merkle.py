import hashlib
import os
import json

def get_file_hash(filepath):
    """Computes SHA-256 hash of a file."""
    sha256 = hashlib.sha256()
    with open(filepath, 'rb') as f:
        while chunk := f.read(8192):
            sha256.update(chunk)
    return sha256.hexdigest()

def build_manifest(root_dir):
    """Walks the directory and computes hashes."""
    manifest = {}
    # Use sorted() to ensure deterministic alphabetical order
    for root, _, files in os.walk(root_dir):
        for file in sorted(files):
            # Skip hidden files like .git
            if file.startswith('.'): continue
            
            filepath = os.path.join(root, file)
            rel_path = os.path.relpath(filepath, root_dir)
            manifest[rel_path] = get_file_hash(filepath)
    return manifest

# Execution
root = '.' 
manifest = build_manifest(root)

with open('sha256-manifest.json', 'w') as f:
    json.dump(manifest, f, indent=4, sort_keys=True)

# Generate a root hash from the combined manifest data
root_hash = hashlib.sha256(json.dumps(manifest, sort_keys=True).encode()).hexdigest()
with open('merkle-root.txt', 'w') as f:
    f.write(root_hash)

print(f"Audit complete. Merkle Root: {root_hash}")