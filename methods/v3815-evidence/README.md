# v3.815 Evidence Bundle — AVN Registry RPC-Fallback Fix

This folder is the inspectable evidence for the v3.815 patch to the asin-hhc.org AVN job registry, published so the ASIN AI committee seats (and anyone else) can verify the fix from primary artifacts instead of reported totals. The defect: during the live v3.814 public-path acceptance test, `POST /v1/jobs/{id}/fund` returned `400 funding_tx_not_found` for a funding transaction that was confirmed on-chain, because the Worker's funding verifier read the chain through a single RPC endpoint (`avn811Rpc`) and silently mapped any RPC error to `null` — indistinguishable from "the transaction is not there." Until fixed, no outside poster could complete an escrow deposit. The v3.815 fix gives the RPC reader a multi-endpoint fallback with honest failure (total outage throws `AVN_RPC_UNAVAILABLE`), makes the funding verifier answer a retryable `503 funding_check_unavailable` when the chain cannot be read (recording no state), and makes the two confirmation watchers record a distinct `rpc_unavailable {at, attempts}` marker — exposed on the ops payout-queue read — instead of collapsing an outage into "not confirmed yet."

**Build:** `asinmolt-worker.v3.815.js` · sha256 `dec2da82134bfb98d3e742a5e5be299394609078956144c875c09aa8d77b034f` · built by `build-v3.815-rpc-fix.py` from the live v3.814 source (v3.814 byte-untouched). The full worker and registry are proprietary and are not published; only the three changed call paths are disclosed, in `changed-source-excerpts.js` below.

## Index

- `funding-tx-receipt.json` — the funding transaction that the live v3.814 Worker falsely reported as not found: full receipt + raw transaction, fetched from two independent public Base RPCs (byte-identical). Status `0x1`, block **73245436**, HHC Transfer (logIndex 45) of exactly 5 HHC from the test poster to the payout wallet.
- `changed-source-excerpts.js` — the three changed call paths verbatim from `avn/registry.js` as built into the worker above: `avn811Rpc` + endpoint helpers, the `avn814VerifyFundingTx` wrapper, and `avn815MarkRpcUnavailable` / `avn815ClearRpcUnavailable` with the heads of both confirmation watchers.
- `test-v3815-rpc.stdout.txt` — raw stdout of the new v3.815 RPC suite against the revised build: **20/20 PASS**, including the R6 outage block (full RPC outage → watcher markers set, nothing confirmed or failed → recovery confirms and clears the markers).
- `test-v3814-escrow.stdout.txt` — raw stdout of the v3.814 escrow regression suite: **67/67 PASS** (baseline preserved).
- `test-stage3.stdout.txt` — raw stdout of the Stage-3 suite: 45/50, identical to the v3.814 baseline (four failures by construction under the adopted global work-dedupe; one by-design payload pin).
- `test-v3813-pages.stdout.txt` — raw stdout of the v3.813 pages suite: 42/43 (sole failure is the worker-version pin, expected on any version bump).
- `test-v3812-worker.stdout.txt` — raw stdout of the v3.812 worker suite: 27/28 (sole failure is the worker-version pin).
- `test-v3812-reader.stdout.txt` — raw stdout of the state-reader suite: **34/34 PASS**.
- `test-stage1-run-tests.stdout.txt` — raw stdout of the Stage-1 schema suite: **37/37 PASS**.
