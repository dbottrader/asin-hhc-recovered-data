# Provenance Rules

1. Every source path is relative to `app/`.
2. Paths use POSIX separators.
3. No symlinks are permitted.
4. No path may contain `..`.
5. Leaf order is alphabetical by canonical path.
6. File hashes use SHA-256.
7. Odd Merkle nodes are promoted unchanged.
8. The manifest is the trust anchor.
