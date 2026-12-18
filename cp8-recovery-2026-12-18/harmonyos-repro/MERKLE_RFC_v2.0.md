# MERKLE RFC v2.0 — CP8/HarmonyOS Reproducible Build

## 1. Abstract

This document specifies the deterministic file hashing, canonical path ordering, Merkle tree construction, master hash calculation, reproducible ZIP parameters, and verifier pinning used by this package.

## 2. Scope

The authoritative payload is the `app/` directory containing exactly 14 source files.

## 3. Canonicalization

- Paths are UTF-8 NFC-compatible POSIX relative paths.
- Paths are case-sensitive.
- Symlinks, absolute paths, and `..` traversal are forbidden.
- Leaves are sorted alphabetically by canonical path.
- File hashes are SHA-256 over bytes after CRLF-to-LF normalization.

## 4. Merkle Algorithm

Let `H_i` be ordered leaf hashes. For each level, pair adjacent nodes. If a right sibling exists, compute `SHA256(left || right)` where `left` and `right` are lowercase hexadecimal strings encoded as ASCII. If a node has no sibling, promote it unchanged to the next level.

## 5. Master Hash

`master_hash = SHA256(merkle_root || concat(path || file_sha256 for each manifest file entry))` encoded as UTF-8.

## 6. Reproducible ZIP

ZIP entries are sorted alphabetically, use timestamp `1980-01-01 00:00:00`, DEFLATE level 6, file mode `0644` unless executable, and `external_attr = mode << 16`.

## 7. External Verifier Pin

The manifest pins `verify_v2.py` with SHA-256:

`5f620ddc09f45791c9d755eabc802f0863c82189bc653fa181fa1d37b1b5eaad`

Trust chain: user obtains manifest → manifest pins verifier → verifier checks file hashes → verifier computes Merkle root → verifier checks master hash.

## 8. Reference Values for This Generated Build

- Merkle root: `1fe56e5e1d74a8c81d432c7af175b73c49d3c2b9146fb83f3c21af25f5fa5026`
- Master hash: `3c023663ca1453edbc2a8db2e58526e2529cbe83f5320d16ce523a120bca44ca`
- File count: `14`

## 9. Security Considerations

This package proves integrity of these generated files only. It does not prove that these files are the original unseen source tree referenced by the uploaded brief.
