// changed-source-excerpts.js
//
// Excerpts from avn/registry.js as built into asinmolt-worker.v3.815.js
// (sha256 dec2da82134bfb98d3e742a5e5be299394609078956144c875c09aa8d77b034f).
//
// These are the ONLY three call paths changed by the v3.815 RPC-fallback
// fix, reproduced verbatim from the built source. The full registry and
// the full worker are proprietary and are not published; these excerpts
// were disclosed to the ASIN AI committee in the v3.815 review packet v2
// and are published so any seat can inspect the exact changed code.
//
// Contents:
//   Fix 1 - avn811Rpc + endpoint helpers (multi-endpoint fallback;
//           total RPC failure throws AVN_RPC_UNAVAILABLE instead of
//           silently returning null)
//   Fix 2 - avn814VerifyFundingTx wrapper (RPC outage -> retryable
//           503 funding_check_unavailable, never a false
//           funding_tx_not_found; no state recorded)
//   Fix 3 - avn815MarkRpcUnavailable / avn815ClearRpcUnavailable and
//           the heads of the two confirmation watchers
//           (avn811TryConfirm, avn814TryConfirmEntry): an RPC outage
//           records a distinct rpc_unavailable {at, attempts} marker,
//           exposed on GET /v1/ops/payout-queue, and causes no state
//           transition; the marker clears on the next genuine answer.


// =====================================================================
// Fix 1 - avn811Rpc: endpoint fallback, honest failure
// =====================================================================
const AVN811_RPC_DEFAULT_ENDPOINTS = ["https://mainnet.base.org", "https://base-rpc.publicnode.com", "https://base.llamarpc.com"];
function avn811RpcEndpoints(env) {
  const list = [];
  const push = (u) => {
    if (typeof u !== "string") return;
    const t = u.trim();
    if (t && !list.includes(t)) list.push(t);
  };
  if (env && env.AVN_BASE_RPC) push(env.AVN_BASE_RPC);
  if (env && env.AVN_BASE_RPC_FALLBACKS) {
    for (const u of String(env.AVN_BASE_RPC_FALLBACKS).split(",")) push(u);
  } else {
    for (const u of AVN811_RPC_DEFAULT_ENDPOINTS) push(u);
  }
  return list;
}
async function avn811RpcOnce(url, method, params) {
  const res = await fetch(url, {
    method: "POST", headers: { "content-type": "application/json" },
    body: JSON.stringify({ jsonrpc: "2.0", id: 1, method, params }),
  });
  if (!res || !res.ok) throw new Error("base rpc http " + (res ? res.status : "no response"));
  const j = await res.json();
  if (!j || typeof j !== "object" || !("result" in j)) {
    throw new Error("base rpc error envelope" + (j && j.error && j.error.message ? ": " + j.error.message : ""));
  }
  return j.result;
}
async function avn811Rpc(env, method, params) {
  const endpoints = avn811RpcEndpoints(env);
  let lastErr = null;
  for (const url of endpoints) {
    for (let attempt = 0; attempt < 2; attempt++) {
      try { return await avn811RpcOnce(url, method, params); }
      catch (e) { lastErr = e; }
    }
  }
  const err = new Error("base rpc unavailable on all " + endpoints.length + " endpoint(s) for " + method + (lastErr ? ": " + lastErr.message : ""));
  err.code = "AVN_RPC_UNAVAILABLE";
  throw err;
}

// =====================================================================
// Fix 2 - avn814VerifyFundingTx wrapper: 503 instead of a false 400
// =====================================================================
async function avn814VerifyFundingTx(env, txHash, posterAddress) {
  try { return await avn814VerifyFundingTxInner(env, txHash, posterAddress); }
  catch (e) {
    if (e && e.code === "AVN_RPC_UNAVAILABLE") {
      return { ok: false, status: 503, code: "funding_check_unavailable", detail: "the registry could not reach any Base RPC endpoint to verify the funding transaction; no state was recorded — resubmit the same tx hash shortly" };
    }
    throw e;
  }
}

// =====================================================================
// Fix 3 - the watchers, revised: outage marker helpers
// =====================================================================
// v3.815 rev: the watcher outage marker. Marking is best-effort
// observability — a marker write must never break the watcher
// itself — but when it lands it is a real row update, visible on
// the ops payout-queue read as rpc_unavailable {at, attempts}.
async function avn815MarkRpcUnavailable(db, table, keyCol, keyVal) {
  const now = avn811NowIso();
  await avn811Run(db,
    "UPDATE " + table + " SET rpc_unavailable_at = COALESCE(rpc_unavailable_at, ?), rpc_unavailable_count = COALESCE(rpc_unavailable_count, 0) + 1, updated_at = ? WHERE " + keyCol + " = ?",
    [now, now, keyVal]).catch(() => {});
}
async function avn815ClearRpcUnavailable(db, table, keyCol, keyVal, row) {
  if (!row || (row.rpc_unavailable_at == null && row.rpc_unavailable_count == null)) return;
  await avn811Run(db,
    "UPDATE " + table + " SET rpc_unavailable_at = NULL, rpc_unavailable_count = NULL, updated_at = ? WHERE " + keyCol + " = ?",
    [avn811NowIso(), keyVal]).catch(() => {});
}

// avn811TryConfirm (settlement watcher - head of function):
async function avn811TryConfirm(db, env, helpers, jobDoc) {
  const q = await avn811First(db, "SELECT * FROM avn_payout_queue WHERE job_id = ?", [jobDoc.job_id]);
  if (!q || q.status !== "SUBMITTED" || !q.tx_hash) return false;
  let receipt;
  try { receipt = await avn811Rpc(env, "eth_getTransactionReceipt", [q.tx_hash]); }
  catch (e) {
    if (e && e.code === "AVN_RPC_UNAVAILABLE") {
      // RPC down: the watcher is BLIND, not "not confirmed yet" —
      // record the distinct unavailable marker and change nothing.
      await avn815MarkRpcUnavailable(db, "avn_payout_queue", "job_id", q.job_id);
      return false;
    }
    throw e;
  }
  await avn815ClearRpcUnavailable(db, "avn_payout_queue", "job_id", q.job_id, q);
  if (!receipt) return false; // not mined yet; the watcher retries on read

// avn814TryConfirmEntry (entry watcher - head of function):
async function avn814TryConfirmEntry(db, env, helpers, entryId) {
  const e = await avn811First(db, "SELECT * FROM avn_payout_entries WHERE entry_id = ?", [entryId]);
  if (!e || e.status !== "SUBMITTED" || !e.tx_hash) return false;
  let receipt;
  try { receipt = await avn811Rpc(env, "eth_getTransactionReceipt", [e.tx_hash]); }
  catch (err) {
    if (err && err.code === "AVN_RPC_UNAVAILABLE") {
      // RPC down: the watcher is BLIND, not "not confirmed yet" —
      // record the distinct unavailable marker and change nothing.
      await avn815MarkRpcUnavailable(db, "avn_payout_entries", "entry_id", entryId);
      return false;
    }
    throw err;
  }
  await avn815ClearRpcUnavailable(db, "avn_payout_entries", "entry_id", entryId, e);
  if (!receipt) return false; // not mined yet; retries on read
