# ASIN-HHC verification & replay — Prezenti gap-close package (2026-12-15)

Answers Prezenti Frontier decline S3-F-045 gaps with checkable artifacts.
Honest counts: sales 0 · settled 1 (Base) · ledger seq 806 · QUEST-004 49/50 · JOIN-001 0/100.

- `contracts/` ReceiptRegistry.sol + ABI + metadata + standard-json-input.
  Local recompile (solc 0.8.26+commit.8a97fa7a, optimizer 200 runs, source
  name `R.sol`) reproduces deployed creation bytecode exactly; runtime
  metadata tail matches Celoscan deployed bytecode. See docs/VERIFY-CONTRACT.md.
  Contract: 0xc8392E2523a8e425DcAB98DD28d33a4C0B8CcDEd (Celo 42220).
- `replay/replay_verify.py` stdlib-only independent replay verifier,
  MATCH/REFUSAL, fixture + tamper test pass. Legacy seq 1-15 linkage-only, disclosed.
- `replay/erc8004_settlement_check.py` settlement-replay vector checker (10 vectors in erc8004-settlement-replay/).
- `docs/TEAM-ROLES.md`, `docs/BUDGET-MILESTONES.md`, `docs/CELO-SETTLEMENT-PATH.md`.

Bound: replay proves tamper-evidence, not initial-record truth. Audit to date
is operator-produced; independent validation = outsider replay (QUEST-004,
1 settled) + ARC JWKS/JWS verification 2026-12-15. No Celo settlement yet.
MIT for this package; hosted verifier/commercial services separate.
