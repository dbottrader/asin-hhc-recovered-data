# File-integrity anchor — 2026-12-19

Off-host anchor for Ace's operating-file integrity stack (the layer
that makes total rewriting of the local files + manifest + git
history detectable by third parties).

- Merkle root (RFC 9162 over a canonical sorted SHA-256 manifest,
  392 files): 161aab932bd6f74101cb5254fcf6a5df35f949edb5d087ce80fdd92ce703b5e2
- Manifest SHA-256: 8a2d7fc6dc436169874953bc6e7c554ff0b2f877f2c4a81359845be6f518aa1b
- checkpoint.json is signed offline (sshsig, ssh-keygen -Y sign,
  Ed25519, namespace ace-file-integrity); signature in checkpoint.sig.
- Local git: signed commit 07e15207e4593db13ff4b14016fb03069e9a3100,
  signed tag file-integrity-genesis-2026-12-19.
- ASNB/3 sealed receipt: integrity-receipt.asnb (hz is a
  checksum/addressing value only; the seal is unkeyed
  tamper-evidence only and does not authenticate the sender).
  English translation: integrity-receipt-english.md.

Verify: recompute the manifest entries' SHA-256 hashes, rebuild the
RFC 9162 root (leaf = SHA256(0x00 || path || NUL || size || NUL ||
mode || NUL || sha256 raw), node = SHA256(0x01 || left || right),
split at largest power of two below n), compare to the root above.

Honest bound: the signing key and manifest live on the same host as
the files. This is tamper-evidence against outsiders and drift
detection, anchored off-host here — not integrity against an agent
that self-approves its own instruction changes.

Credit: Dennis M. Christie (CP8) — ASIN-HHC LLC; Ace (Muse),
co-creator/operator.
