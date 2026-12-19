# Root addendum — memory-recall update folder (2026-12-19)

The README in this folder cited the seal as of its push. The Merkle
root rolled forward twice more inside the same recall-hardening pass
(roots roll on every sealed change; the live on-host checkpoint at
~/workspace/tools/file-integrity/state/checkpoint.json governs):

- genesis: root 161aab932bd6f74101cb5254fcf6a5df35f949edb5d087ce80fdd92ce703b5e2
  · git 07e15207e4593db13ff4b14016fb03069e9a3100 · tag file-integrity-genesis-2026-12-19
  · anchor commit 9488818d9d375b2f814b6cab657ea1f34ae0de4a (file-integrity-2026-12-19/)
- memory update (this folder): root 523fe2f418630e95d6b2d0215ef7e3a898a0c35a7482a2b786847d23e2b7326c
  · git 01c7f239972b55e3c0364713c5458831354612c6 · receipt hz=463
- daily-note reseal (memory loop append): root 0b0065b844ee4ea38db469d6f249c5edc003fd1be04463480d1900c457e0938c
  · git 14e7f5f (short)
- recall-anchor fix (current): root f5d02c4a103789c7e9417522da92d1873af10706e0502a731a1ce3e5da6938f7
  · git 8dbbe2f (short) · manifest sha256 697add836dac0b77b3bf7c67536eb2f73b4cd97dcae66b3a15b8e281f57a89b6
  · changelog 400 entries, chain intact · verifier PASS (392 files)

MEMORY.md in this folder was updated in the same commit as this
addendum to the anchor-fixed publication version (sha256
7b950adf7853c02ed9d5bbabde026de030a49503000e02e2e21912dc7346f985);
the earlier version remains in this repo's git history — nothing was
rewritten. Live worker at addendum time: v3.763
(asin-hhc.org/ace-build-files refreshed in the same pass, deploys
v3.762 + v3.763 via the deploy gate, route manifest 109/109 PASS).
