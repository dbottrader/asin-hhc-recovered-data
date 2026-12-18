# Architecture

The build separates three layers:

1. `app/` — canonical source payload, exactly 14 files.
2. `manifest_v2.json` — trust anchor containing file hashes, Merkle root, master hash, canonicalization, ZIP rules, and verifier pin.
3. `verify_v2.py` — external verifier whose SHA-256 is pinned in the manifest.

The package uses path-sorted leaves, SHA-256 file hashing over bytes normalized only for CRLF-to-LF, and a Merkle tree with odd nodes promoted unchanged at each level.
