// v3.815 (round 2) — changed-source excerpts, extracted verbatim from
// avn/registry.js (sha256 6fe70a9165f1b187efcb394408dda6f2ab54f6dc3e74275a687294cc8c9ab04b).
// The full registry source is proprietary (see BUILD-RECIPE.md); these are
// the functions the v3.815 build changes, in full, so the seat can review
// the exact shipped logic. Registry context lines (DDL) are quoted below.

// ---- DDL additions (avn811Init / avn814Init) ----
// "CREATE TABLE IF NOT EXISTS avn_watcher_alerts(alert_key TEXT PRIMARY KEY, table_name TEXT NOT NULL, row_key TEXT NOT NULL, op TEXT NOT NULL, at TEXT NOT NULL, last_at TEXT NOT NULL, count INTEGER NOT NULL, error TEXT)",
// await db.prepare("ALTER TABLE " + tbl + " ADD COLUMN rpc_unavailable_at TEXT").run();

// ---- avn811Rpc ----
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

// ---- avn814VerifyFundingTx ----
async function avn814VerifyFundingTx(env, txHash, posterAddress) {
  try { return await avn814VerifyFundingTxInner(env, txHash, posterAddress); }
  catch (e) {
    if (e && e.code === "AVN_RPC_UNAVAILABLE") {
      return { ok: false, status: 503, code: "funding_check_unavailable", detail: "the registry could not reach any Base RPC endpoint to verify the funding transaction; no state was recorded — resubmit the same tx hash shortly" };
    }
    throw e;
  }
}

// ---- v3.815 round 2: watcher outage marker + marker-failure alerts ----
function avn815AlertKey(table, keyVal) { return table + "|" + keyVal; }

async function avn815RecordMarkerAlert(db, table, keyVal, op, cause) {
  const now = avn811NowIso();
  const msg = String((cause && cause.message) || cause);
  try {
    const prev = await avn811First(db, "SELECT at, count FROM avn_watcher_alerts WHERE alert_key = ?", [avn815AlertKey(table, keyVal)]);
    if (prev) {
      await avn811Run(db, "UPDATE avn_watcher_alerts SET op = ?, last_at = ?, count = ?, error = ? WHERE alert_key = ?",
        [op, now, (prev.count || 0) + 1, msg, avn815AlertKey(table, keyVal)]);
    } else {
      await avn811Run(db, "INSERT INTO avn_watcher_alerts(alert_key, table_name, row_key, op, at, last_at, count, error) VALUES (?, ?, ?, ?, ?, ?, 1, ?)",
        [avn815AlertKey(table, keyVal), table, String(keyVal), op, now, now, msg]);
    }
  } catch (e) { /* best-effort: the typed throw from the caller is the primary signal */ }
}

async function avn815MarkerAlert(db, table, keyVal) {
  try {
    return await avn811First(db, "SELECT op, at, last_at, count, error FROM avn_watcher_alerts WHERE alert_key = ?", [avn815AlertKey(table, keyVal)]);
  } catch (e) { return null; }
}

async function avn815ForgetMarkerAlert(db, table, keyVal) {
  try {
    await avn811Run(db, "DELETE FROM avn_watcher_alerts WHERE alert_key = ?", [avn815AlertKey(table, keyVal)]);
  } catch (e) { /* a stale alert is neutralized by the read-side freshness rule in avn815RpcUnavailableField */ }
}

function avn815MarkerWriteError(table, keyVal, op, cause) {
  const err = new Error("rpc_unavailable marker " + op + " write failed for " + table + " " + keyVal + ": " + ((cause && cause.message) || cause));
  err.code = "AVN_MARKER_WRITE_FAILED";
  err.cause = cause;
  return err;
}

async function avn815RpcUnavailableField(db, table, keyVal, at, count) {
  const alert = await avn815MarkerAlert(db, table, keyVal);
  if (at) {
    const out = { at, attempts: count || 0 };
    if (alert && alert.last_at > at) { out.marker_write_failed = true; out.marker_error = alert.error; }
    return out;
  }
  if (alert && alert.op === "mark") {
    return { at: alert.at, attempts: alert.count || 0, persisted: false, marker_write_failed: true, marker_error: alert.error };
  }
  return null;
}

async function avn815MarkRpcUnavailable(db, table, keyCol, keyVal) {
  const now = avn811NowIso();
  try {
    await avn811Run(db,
      "UPDATE " + table + " SET rpc_unavailable_at = COALESCE(rpc_unavailable_at, ?), rpc_unavailable_count = COALESCE(rpc_unavailable_count, 0) + 1, updated_at = ? WHERE " + keyCol + " = ?",
      [now, now, keyVal]);
  } catch (e) {
    await avn815RecordMarkerAlert(db, table, keyVal, "mark", e);
    throw avn815MarkerWriteError(table, keyVal, "mark", e);
  }
  await avn815ForgetMarkerAlert(db, table, keyVal);
}

async function avn815ClearRpcUnavailable(db, table, keyCol, keyVal, row) {
  if (!row || (row.rpc_unavailable_at == null && row.rpc_unavailable_count == null)) {
    // Nothing persisted to clear; a genuine RPC answer ends any
    // earlier failed-mark episode for this row, so forget its alert.
    await avn815ForgetMarkerAlert(db, table, keyVal);
    return;
  }
  try {
    await avn811Run(db,
      "UPDATE " + table + " SET rpc_unavailable_at = NULL, rpc_unavailable_count = NULL, updated_at = ? WHERE " + keyCol + " = ?",
      [avn811NowIso(), keyVal]);
  } catch (e) {
    await avn815RecordMarkerAlert(db, table, keyVal, "clear", e);
    throw avn815MarkerWriteError(table, keyVal, "clear", e);
  }
  await avn815ForgetMarkerAlert(db, table, keyVal);
}

// ---- avn811TryConfirm (confirmation watcher: marker call sites) ----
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
  const token = ((env && env.AVN_HHC_TOKEN) || AVN811_HHC_TOKEN_DEFAULT).toLowerCase();
  // v3.814: prefer the exact wei amount recorded at queue time; the
  // REAL amount_hhc conversion is the fallback for pre-v3.814 rows.
  const wantWei = q.amount_wei ? BigInt(q.amount_wei) : avn811AmountToWei(q.amount_hhc);
  let transferOk = false;
  if (receipt.status === "0x1" && Array.isArray(receipt.logs)) {
    for (const log of receipt.logs) {
      if (!log || (log.address || "").toLowerCase() !== token) continue;
      if (!log.topics || log.topics[0] !== AVN811_TRANSFER_TOPIC) continue;
      const to = "0x" + String(log.topics[2] || "").slice(-40);
      if (to.toLowerCase() !== q.payout_address.toLowerCase()) continue;
      try { if (BigInt(log.data) === wantWei) transferOk = true; } catch (e) {}
    }
  }
  const loaded = await avn811LoadJob(db, jobDoc.job_id);
  if (!loaded) return false;
  const job = loaded.doc;
  if (!transferOk) {
    job.settlement = { status: "FAILED", chain: "base", chain_id: 8453, tx_hash: q.tx_hash, block: null, anchored_seq: null };
    job.extensions = job.extensions || {};
    job.extensions.settlement_failure = "tx receipt did not confirm a Transfer of the queued amount to the registered payout address";
    await avn811Run(db, "UPDATE avn_payout_queue SET status = 'FAILED', updated_at = ? WHERE job_id = ?", [avn811NowIso(), job.job_id]);
    await avn811Run(db, "UPDATE avn_jobs SET doc = ?, updated_at = ? WHERE job_id = ?", [JSON.stringify(job), avn811NowIso(), job.job_id]);
    return false;
  }
  const block = receipt.blockNumber ? parseInt(receipt.blockNumber, 16) : null;
  job.status = "SETTLED";
  job.settlement = { status: "CONFIRMED", chain: "base", chain_id: 8453, tx_hash: q.tx_hash, block, anchored_seq: null };
  // v3.814: escrow jobs anchor the full accounting (gross / worker 90%
  // / fee 10% with checker + layer lines / funding reference /
  // related-party flag) and move the escrow counters: liability drops
  // by worker + layer-retained, the fee balance gains the layer's
  // retained share. The checker's share stays in liability until the
  // CHECKER_FEE entry itself confirms.
  const acct = job.extensions && job.extensions.settlement_accounting;
  const built = await avn811AnchoredTransition(db, helpers, job.job_id, async () => {
    const stmts = [
      avn811JobUpdateStmt(db, job),
      db.prepare("UPDATE avn_payout_queue SET status = 'CONFIRMED', updated_at = ? WHERE job_id = ?").bind(avn811NowIso(), job.job_id),
    ];
    if (acct) {
      const liability = await avn814GetCounter(db, "escrow_liability_wei");
      const feeBal = await avn814GetCounter(db, "fee_balance_wei");
      const out = BigInt(acct.worker_paid_wei) + BigInt(acct.layer_retained_wei);
      stmts.push(avn814CounterStmt(db, "escrow_liability_wei", liability - out));
      stmts.push(avn814CounterStmt(db, "fee_balance_wei", feeBal + BigInt(acct.layer_retained_wei)));
    }
    return {
      stmts,
      anchorKind: "avn_settlement",
      anchorPayload: {
        job_id: job.job_id, program: acct ? "AVN-ESCROW" : "AVN-TEST-BOUNTY", claimant: q.node_id,
        to: q.payout_address, amount_hhc: q.amount_hhc, tx: q.tx_hash, block,
        token_contract: token, policy_record_seq: q.policy_record_seq,
        ...(acct ? {
          gross_escrow_hhc: acct.gross_escrow_hhc, worker_paid_hhc: acct.worker_paid_hhc,
          fee_retained_hhc: acct.fee_retained_hhc, FEE_RETAINED: acct.FEE_RETAINED,
          checker_paid_hhc: acct.checker_paid_hhc, layer_retained_hhc: acct.layer_retained_hhc,
          checker_node_id: acct.checker_node_id, funding_tx_hash: acct.funding_tx_hash,
          funding_address: acct.funding_address, related_party: acct.related_party,
        } : {}),
      },
    };
  });
  if (built.anchorEntry) {
    job.settlement.anchored_seq = built.anchorEntry.seq;
    await avn811Run(db, "UPDATE avn_jobs SET doc = ? WHERE job_id = ?", [JSON.stringify(job), job.job_id]);
  }
  if (job.type === "PLANTED_TRAP" && job.extensions && job.extensions.trap_catch) {
    // Demo pairing published at resolution (S3): plant + catching
    // check + the checker's payment, on the public ledger.
    await avn811AnchorTrapDemo(db, helpers, job, "caught_and_paid", {
      catching_check_id: job.extensions.trap_catch.check_id,
      checker_node_id: job.extensions.trap_catch.checker_node_id,
      amount_hhc: q.amount_hhc, tx: q.tx_hash,
    }).catch(() => {});
  }
  return true;
}

// ---- avn814TryConfirmEntry (confirmation watcher: marker call sites) ----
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
  const token = ((env && env.AVN_HHC_TOKEN) || AVN811_HHC_TOKEN_DEFAULT).toLowerCase();
  let ok = false;
  if (receipt.status === "0x1" && Array.isArray(receipt.logs)) {
    for (const log of receipt.logs) {
      if (!log || String(log.address || "").toLowerCase() !== token) continue;
      if (!log.topics || String(log.topics[0]).toLowerCase() !== AVN811_TRANSFER_TOPIC) continue;
      const to = "0x" + String(log.topics[2] || "").slice(-40);
      if (to.toLowerCase() !== String(e.payout_address).toLowerCase()) continue;
      try { if (BigInt(log.data) === BigInt(e.amount_wei)) ok = true; } catch (x) {}
    }
  }
  const loaded = await avn811LoadJob(db, e.job_id);
  const job = loaded ? loaded.doc : null;
  if (!ok) {
    await avn811Run(db, "UPDATE avn_payout_entries SET status = 'FAILED', updated_at = ? WHERE entry_id = ?", [avn811NowIso(), entryId]);
    if (job && job.extensions && job.extensions.escrow) {
      const esc = job.extensions.escrow;
      if (e.kind === "REFUND" && esc.refund && esc.refund.entry_id === entryId) {
        esc.refund.status = "FAILED";
        esc.refund.failure = "the refund transaction did not confirm a Transfer of the refund amount to the funding address; the escrow liability stands and the operator can requeue the refund";
      }
      if (e.kind === "REFUND" && esc.excess_refund && esc.excess_refund.entry_id === entryId) esc.excess_refund.status = "FAILED";
      if (e.kind === "CHECKER_FEE" && job.extensions.settlement_accounting) job.extensions.settlement_accounting.checker_payment = "FAILED";
      await avn811Run(db, "UPDATE avn_jobs SET doc = ?, updated_at = ? WHERE job_id = ?", [JSON.stringify(job), avn811NowIso(), e.job_id]);
    }
    return false;
  }
  const block = receipt.blockNumber ? parseInt(receipt.blockNumber, 16) : null;
  await avn811Run(db, "UPDATE avn_payout_entries SET status = 'CONFIRMED', updated_at = ? WHERE entry_id = ?", [avn811NowIso(), entryId]);
  const liability = await avn814GetCounter(db, "escrow_liability_wei");
  await avn814CounterStmt(db, "escrow_liability_wei", liability - BigInt(e.amount_wei)).run();
  if (!job) return true;
  if (e.kind === "CHECKER_FEE") {
    if (job.extensions && job.extensions.settlement_accounting) {
      job.extensions.settlement_accounting.checker_payment = "CONFIRMED";
      job.extensions.settlement_accounting.checker_tx_hash = e.tx_hash;
      await avn811Run(db, "UPDATE avn_jobs SET doc = ?, updated_at = ? WHERE job_id = ?", [JSON.stringify(job), avn811NowIso(), e.job_id]);
    }
    await avn811AnchoredTransition(db, helpers, e.job_id, async () => ({
      stmts: [], anchorKind: "avn_checker_paid",
      anchorPayload: { job_id: e.job_id, checker_node_id: e.node_id, amount_hhc: e.amount_hhc, to: e.payout_address, tx: e.tx_hash, block },
    })).catch(() => {});
    return true;
  }
  if (e.kind === "REFUND") {
    const esc = job.extensions && job.extensions.escrow;
    if (esc && esc.excess_refund && esc.excess_refund.entry_id === entryId) {
      esc.excess_refund.status = "CONFIRMED";
      esc.excess_refund.tx_hash = e.tx_hash;
      await avn811Run(db, "UPDATE avn_jobs SET doc = ?, updated_at = ? WHERE job_id = ?", [JSON.stringify(job), avn811NowIso(), e.job_id]);
      await avn811AnchoredTransition(db, helpers, e.job_id, async () => ({
        stmts: [], anchorKind: "avn_refund",
        anchorPayload: { job_id: e.job_id, refund_id: e.refund_id, partial: true, reason: "funding_excess", amount_hhc: e.amount_hhc, to_address: e.payout_address, refund_tx_hash: e.tx_hash, FEE_RETAINED: 0, block },
      })).catch(() => {});
      return true;
    }
    if (esc && esc.refund && esc.refund.entry_id === entryId) {
      esc.refund.status = "CONFIRMED";
      esc.refund.tx_hash = e.tx_hash;
      job.status = "REFUNDED";
      esc.state = "REFUNDED";
      await avn811AnchoredTransition(db, helpers, e.job_id, async () => ({
        stmts: [avn811JobUpdateStmt(db, job)],
        anchorKind: "avn_refund",
        anchorPayload: { job_id: e.job_id, refund_id: e.refund_id, partial: false, reason: esc.refund.reason, amount_hhc: e.amount_hhc, to_address: e.payout_address, refund_tx_hash: e.tx_hash, FEE_RETAINED: 0, block },
      })).catch(() => {});
      return true;
    }
  }
  return true;
}

// ---- ops payout-queue read (avn811HandleQueue): rpc_unavailable lines ----
rpc_unavailable: await avn815RpcUnavailableField(db, "avn_payout_queue", r.job_id, r.rpc_unavailable_at, r.rpc_unavailable_count),
rpc_unavailable: await avn815RpcUnavailableField(db, "avn_payout_entries", e.entry_id, e.rpc_unavailable_at, e.rpc_unavailable_count),
