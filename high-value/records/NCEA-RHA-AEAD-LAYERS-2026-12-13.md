# NCEA / RHA / ChaCha20-Poly1305 — three layers distinct — 2026-12-13

Published: https://asin-hhc.org/early-work#ncea-rha-aead-layers
Worker v3.195, deployment c3031a6319e34f2ca9ee629459ece068, binding-safe
(CHECKPOINT_KV preserved; only non-secret binding, verified get-settings
pre-deploy). Live verified 200, section + "12/12 PASS" present,
status worker_version 3.195, checkpoint OK seq 806 head 03c6dc1b…f7521.
Counts unchanged: sales 0 · settled 1 · seq 806 · QUEST-004 49/50 · JOIN-001 0/100.

## Distinction published
Design lineage ≠ cryptographic equivalence.
- 2025 RHA (2025-09-08 OBSERVED, 432×n, 0→432/1→864 Hz, seal-first):
  conventions/addressing/checksum design. Not modern crypto security;
  frequencies not literal RF.
- 2025 ASIN-NCEA (2025-10-25 OBSERVED,
  C=(P_packed⊕K_stream⊕K_geo) mod M): recorded design equation,
  portable human-carried payloads. Not demonstrated secure encryption
  (no keygen/encoding/nonce/cryptanalysis spec; public geometry ≠ secret
  key material; 2026-12-05 audit bounds kept).
- Modern harness (HKDF-SHA256, ChaCha20-Poly1305 RFC 8439, Ed25519,
  hash-linked): testable AEAD guarantees when executed. Counter 0 block
  derives Poly1305 one-time key, encryption counter 1, 96-bit nonce
  never repeat per key. Does not retroactively secure 2025 formula;
  Oct 25 HMAC execution NOT ESTABLISHED.

## Harness test executed
Script: ncea-aead-harness-test-2026-12-13.js
sha256 fb6ee4456f7764c9bfaf54e19fdfcfc8d0dc067de93ad5974c35ecf6ec7e165c
Node v24.22.1, 12/12 PASS exit 0: encrypt ct+16B tag, round-trip exact,
tampered ciphertext/AAD/tag rejected (no plaintext), wrong key/nonce
rejected, fresh nonce changes ct, HKDF deterministic + info separation,
Ed25519 receipt verify + tampered receipt rejected.
Run ct_sha256 318662c9…2769 (random key/nonce per run; reproducible
procedure, not fixed vector — no vectors coded from memory).

Worker source sha256 b97270d32cd4766d13433cb954550c8b8ed8ab313931b6e20ead4c44ac2cc673
