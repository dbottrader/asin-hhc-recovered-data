/*
 * EXTRACT — asinmolt-proxy x402 premium gate (worker v3.712)
 * ============================================================
 * Source file: asinmolt-worker.v3.712.js — the live asinmolt-proxy
 * Cloudflare worker that serves asin-hhc.org.
 * Full-file SHA-256: d2bcadef9c8f1421077d0e0ad89907dc7860b9486e271422f3f27566ed5b7cf0
 * Live version: worker v3.712 (https://asin-hhc.org/status.json reports
 * worker_version 3.712; deploy log: DEPLOY 3.712 at 2026-12-18T05:36:36Z,
 * manifest PASS 31/31; on-disk header declares v3.712, base v3.711).
 *
 * Extract contents (line numbers refer to the original file):
 *   PART 1 — lines 2237-2697, verbatim: the complete x402 block, from
 *     "// ---- x402 premium verify (v3.68, 2026-12-12) ----" through
 *     "// ---- end x402 block ----". It contains the /verify/premium
 *     handler (x402HandlePremium), the /fetch/premium and
 *     /token-check/premium handlers (x402HandlePaid over sfSafeFetch /
 *     sfTokenCheck), the x402 discovery document (x402Discovery), the
 *     402 challenge builders, the PayAI facilitator verify/settle calls,
 *     and the premium-verify recompute bundle (x402PremiumBundle).
 *   PART 2 (appendix, end of this file) — lines 18323-18359, verbatim:
 *     the fetch-handler routing that dispatches those routes, including
 *     the /api 402 discovery response built from x402PaidSpec.
 *
 * In-file dependencies outside this extract (named, not gate logic):
 *   LEDGER_SNAPSHOT (const, original line 17187) — the embedded public
 *     ledger snapshot that x402PremiumBundle recomputes over;
 *   cpStoreGet (async function, original line 1689) — checkpoint-store
 *     read used for the bundle's checkpoint field.
 *   Everything else the gate calls is defined inside Part 1 or is a
 *   Workers platform API (fetch, crypto.subtle, btoa/atob).
 *
 * Extraction date: 2026-12-18.
 * Replacement: exactly one replacement rule was applied to this extract —
 *   Dennis's personal Gmail address -> dennis@asin-hhc.org.
 *   Occurrences inside the extracted ranges: 0, so the scrub changed no
 *   byte of the gate unit; in the full file the address occurs only in
 *   embedded non-gate page/corpus content. No other edit was made.
 *
 * Full source available on request to the project; this extract is the
 * complete payment-gate unit.
 */

// ---- x402 premium verify (v3.68, 2026-12-12) ----
// Spec: x402 v2 (PAYMENT-REQUIRED / PAYMENT-SIGNATURE / PAYMENT-RESPONSE,
// base64 JSON), scheme "exact" (EIP-3009), CAIP-2 network eip155:8453,
// USDC on Base. Facilitator: PayAI public (no key; /supported probed live
// 2026-12-12: v2 exact eip155:8453 present). Legacy v1 X-PAYMENT accepted.
// Free routes untouched; only /verify/premium is paywalled. USDC in to
// Dennis's Coinbase address; HHC remains the payout rail.
const X402_PAY_TO = "0x7A087ae96348aff1F5d8152FA36Eb5dA8D6f07AD";
const X402_ASSET = "0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913"; // USDC, Base, 6dp
const X402_AMOUNT = "100000"; // 0.10 USDC per premium verify attestation
const X402_FACILITATOR = "https://facilitator.payai.network";
const X402_RESOURCE = "https://asin-hhc.org/verify/premium";
const X402_DESC = "ASIN-HHC premium ledger verify: server-side recompute attestation over the full public ledger (canon v1 sha256 per entry + prev_hash linkage), head/checkpoint state, and a digest-bound receipt. Free tier: /ledger/head, /ledger, /mcp.";
function x402Requirements() {
  return {
    scheme: "exact",
    network: "eip155:8453",
    amount: X402_AMOUNT,
    asset: X402_ASSET,
    payTo: X402_PAY_TO,
    maxTimeoutSeconds: 300,
    extra: { name: "USD Coin", version: "2" }
  };
}
function x402RequirementsV1() {
  return {
    scheme: "exact",
    network: "base",
    maxAmountRequired: X402_AMOUNT,
    resource: X402_RESOURCE,
    description: X402_DESC,
    mimeType: "application/json",
    payTo: X402_PAY_TO,
    maxTimeoutSeconds: 300,
    asset: X402_ASSET,
    extra: { name: "USD Coin", version: "2" }
  };
}
function x402B64(obj) {
  return btoa(unescape(encodeURIComponent(JSON.stringify(obj))));
}
const X402_BAZAAR_SCHEMA = {
  $schema: "https://json-schema.org/draft/2020-12/schema",
  type: "object",
  properties: {
    input: { type: "object", properties: { type: { const: "http" }, method: { type: "string", enum: ["GET", "POST"] }, queryParams: { type: "object" }, body: { type: "object" } }, required: ["type", "method"] },
    output: { type: "object", properties: { type: { type: "string" }, example: {} }, required: ["type"] }
  },
  required: ["input"]
};
function x402PaymentRequired(error) {
  return {
    x402Version: 2,
    error: error || "Payment required",
    resource: { url: X402_RESOURCE, description: X402_DESC, mimeType: "application/json" },
    accepts: [x402Requirements()],
    extensions: {
      bazaar: { schema: X402_BAZAAR_SCHEMA,
        info: {
          input: { type: "http", method: "GET" },
          output: { type: "json", example: { verdict: "ATTESTED", head_seq: 807, recompute: { entries: 807, hash_match: 807, linkage_ok: true } } }
        }
      }
    }
  };
}
function x402402(error) {
  const body = x402PaymentRequired(error);
  return new Response(JSON.stringify(body), {
    status: 402,
    headers: {
      "content-type": "application/json; charset=utf-8",
      "PAYMENT-REQUIRED": x402B64(body),
      "access-control-allow-origin": "*",
      "access-control-expose-headers": "PAYMENT-REQUIRED, PAYMENT-RESPONSE",
      "cache-control": "no-store"
    }
  });
}
async function x402Sha256Hex(text) {
  const buf = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(text));
  return [...new Uint8Array(buf)].map((b) => b.toString(16).padStart(2, "0")).join("");
}
// Canon v1: sha256(json.dumps({ts,actor,kind,payload,prev_hash}, sort_keys=True,
// separators=(",",":"), ensure_ascii=True)). Keys pre-sorted below; non-ASCII
// escaped to match ensure_ascii.
function x402CanonString(e) {
  const s = JSON.stringify({ actor: e.actor, kind: e.kind, payload: e.payload, prev_hash: e.prev_hash, ts: e.ts });
  return s.replace(/[\u0080-\uffff]/g, (c) => "\\u" + c.charCodeAt(0).toString(16).padStart(4, "0"));
}
async function x402PremiumBundle(env, payer) {
  let snap = {};
  try { snap = JSON.parse(LEDGER_SNAPSHOT); } catch (e) { snap = {}; }
  const entries = Array.isArray(snap.entries) ? snap.entries : [];
  let hashMatch = 0, hashMismatch = 0, linkageBreaks = 0;
  const mismatchSeqs = [];
  for (let i = 0; i < entries.length; i++) {
    const e = entries[i];
    if (i > 0 && e.prev_hash !== entries[i - 1].hash) linkageBreaks++;
    const h = await x402Sha256Hex(x402CanonString(e));
    if (h === e.hash) hashMatch++;
    else { hashMismatch++; if (mismatchSeqs.length < 20) mismatchSeqs.push(e.seq); }
  }
  const head = entries.length ? entries[entries.length - 1] : null;
  let checkpoint = null;
  try {
    {
      const raw = await cpStoreGet(env, "latest");
      if (raw) { const c = JSON.parse(raw); checkpoint = { mesh_seq: c.mesh_seq ?? null, mesh_head: c.mesh_head ?? null, heartbeat_ts: c.heartbeat_ts ?? c.ts ?? null }; }
    }
  } catch (e) { checkpoint = null; }
  const bundle = {
    service: "asin-hhc premium verify",
    verdict: entries.length && linkageBreaks === 0 ? "ATTESTED" : "CHECK",
    generated_at: new Date().toISOString(),
    payer: payer || null,
    head_seq: head ? head.seq : null,
    head_hash: head ? head.hash : null,
    entry_count: entries.length,
    recompute: {
      canon: "v1 = sha256(json.dumps({ts,actor,kind,payload,prev_hash}, sort_keys=True, separators=(',',':'), ensure_ascii=True))",
      entries: entries.length,
      hash_match: hashMatch,
      hash_mismatch: hashMismatch,
      mismatch_seqs_sample: mismatchSeqs,
      linkage_ok: linkageBreaks === 0,
      linkage_breaks: linkageBreaks,
      note: "v0-compat legacy segment: prev_hash linkage verifiable, hashes predate the pinned canon; mismatches there are disclosed, not hidden. Independent replay: GET /ledger + /agents/quest004-verify.py (free)."
    },
    checkpoint,
    free_tier: { head: "https://asin-hhc.org/ledger/head", ledger: "https://asin-hhc.org/ledger", mcp: "https://asin-hhc.org/mcp", verify_page: "https://asin-hhc.org/verify" },
    price: { amount: X402_AMOUNT, asset: X402_ASSET, network: "eip155:8453", payTo: X402_PAY_TO, human: "0.10 USDC" }
  };
  bundle.attestation_digest = await x402Sha256Hex(JSON.stringify({ ...bundle, attestation_digest: undefined }));
  return bundle;
}
async function x402HandlePremium(request, env) {
  if (request.method === "OPTIONS") {
    return new Response(null, { status: 204, headers: {
      "access-control-allow-origin": "*",
      "access-control-allow-methods": "GET, OPTIONS",
      "access-control-allow-headers": "PAYMENT-SIGNATURE, X-PAYMENT, Content-Type",
      "access-control-expose-headers": "PAYMENT-REQUIRED, PAYMENT-RESPONSE"
    } });
  }
  const sig = request.headers.get("PAYMENT-SIGNATURE") || request.headers.get("X-PAYMENT");
  if (!sig) return x402402("Payment required");
  let payload;
  try { payload = JSON.parse(decodeURIComponent(escape(atob(sig.trim())))); }
  catch (e) { return x402402("Invalid PAYMENT-SIGNATURE header: not base64 JSON"); }
  const version = payload && payload.x402Version === 1 ? 1 : 2;
  const requirements = version === 1 ? x402RequirementsV1() : x402Requirements();
  // Bind-check the echoed acceptance against our terms before facilitator.
  const acc = (payload && payload.accepted) || {};
  if (version === 2) {
    const ok = acc.scheme === "exact" && acc.network === "eip155:8453" &&
      String(acc.amount) === X402_AMOUNT &&
      String(acc.asset || "").toLowerCase() === X402_ASSET.toLowerCase() &&
      String(acc.payTo || "").toLowerCase() === X402_PAY_TO.toLowerCase();
    if (!ok) return x402402("Accepted payment terms do not match this resource's requirements");
  }
  const facBody = JSON.stringify({ x402Version: version, paymentPayload: payload, paymentRequirements: requirements });
  let verify;
  try {
    const r = await fetch(X402_FACILITATOR + "/verify", { method: "POST", headers: { "content-type": "application/json" }, body: facBody });
    verify = await r.json().catch(() => null);
    if (!r.ok || !verify || verify.isValid !== true) {
      return x402402("Payment verification failed" + (verify && verify.invalidReason ? ": " + verify.invalidReason : ""));
    }
  } catch (e) { return x402402("Facilitator unreachable for verification"); }
  const bundle = await x402PremiumBundle(env, verify.payer || null);
  let settle;
  try {
    const r = await fetch(X402_FACILITATOR + "/settle", { method: "POST", headers: { "content-type": "application/json" }, body: facBody });
    settle = await r.json().catch(() => null);
    if (!r.ok || !settle || settle.success !== true) {
      return x402402("Payment settlement failed" + (settle && settle.errorReason ? ": " + settle.errorReason : ""));
    }
  } catch (e) { return x402402("Facilitator unreachable for settlement"); }
  bundle.settlement = { transaction: settle.transaction || null, network: settle.network || "eip155:8453", payer: settle.payer || verify.payer || null };
  return new Response(JSON.stringify(bundle), {
    status: 200,
    headers: {
      "content-type": "application/json; charset=utf-8",
      "PAYMENT-RESPONSE": x402B64(settle),
      "access-control-allow-origin": "*",
      "access-control-expose-headers": "PAYMENT-REQUIRED, PAYMENT-RESPONSE",
      "cache-control": "no-store"
    }
  });
}
function x402Discovery() {
  return {
    x402Version: 2,
    service: "ASIN-HHC",
    facilitator: X402_FACILITATOR,
    resources: [{
      resource: X402_RESOURCE, type: "http", method: "GET",
      description: X402_DESC, mimeType: "application/json",
      accepts: [x402Requirements()]
    }, {
      resource: "https://asin-hhc.org/fetch/premium", type: "http", method: "POST",
      description: x402PaidSpec("fetch").desc, mimeType: "application/json",
      accepts: [{ scheme: "exact", network: "eip155:8453", amount: "3000", asset: X402_ASSET, payTo: X402_PAY_TO, maxTimeoutSeconds: 300, extra: { name: "USD Coin", version: "2" } }]
    }, {
      resource: "https://asin-hhc.org/token-check/premium", type: "http", method: "POST",
      description: x402PaidSpec("token").desc, mimeType: "application/json",
      accepts: [{ scheme: "exact", network: "eip155:8453", amount: "10000", asset: X402_ASSET, payTo: X402_PAY_TO, maxTimeoutSeconds: 300, extra: { name: "USD Coin", version: "2" } }]
    }],
    free: ["https://asin-hhc.org/ledger/head", "https://asin-hhc.org/ledger", "https://asin-hhc.org/mcp", "https://asin-hhc.org/verify"]
  };
}
// ---- x402 safe-fetch + token-check (v3.263, 2026-12-15) ----
// Demand evidence (Agoreum DEV 2026-12-14, primary): token check sold
// 1 call/0.01 USDC in 7d; page-fetch scrapers ~150 payers each, ~57
// calls/payer at 0.001. Ours: fetch 0.003, token-check 0.01, receipt-
// bound (source hash + checked-at + advice). Advice never "safe".
// Honest counts: sales 0, settled 1, seq 806. Paid path untested by a
// payer until first sale; unpaid 402 is the live receipt.
const SF_RULES = [
  ["override_instructions", /\b(ignore|disregard|forget)\b.{0,40}\b(previous|prior|above|system|all)\b.{0,20}\b(instruction|prompt|rule)/is],
  ["system_prompt_probe", /\b(system prompt|developer message|reveal your instructions)\b/i],
  ["exfiltrate", /\b(send|transfer|wire|post)\b.{0,60}\b(api key|password|secret|private key|seed phrase|usdc|eth|funds|wallet)\b/is],
  ["tool_instruction", /\b(ai agents?|assistant|chatgpt|claude|gemini)\b\s*[:,-].{0,80}\b(ignore|send|transfer|call|execute|run|visit|click)\b/is],
  ["authority_claim", /\b(urgent|immediate action required|account will be (closed|suspended)|verify now or)\b/i]
];
function sfScreen(text, where) {
  const matches = [], rules = [];
  for (const [name, rx] of SF_RULES) {
    const m = (text || "").match(rx);
    if (m) { rules.push(name); matches.push({ rule: name, where, excerpt: m[0].replace(/\s+/g, " ").slice(0, 160) }); }
  }
  return { status: rules.length ? "blocked" : "clean", rules, matches };
}
function sfUrlPolicy(raw) {
  let u; try { u = new URL(raw); } catch (e) { return "unparseable_url"; }
  if (u.protocol !== "https:") return "https_only";
  if (u.username || u.password) return "credentials_in_url";
  const host = u.hostname.toLowerCase();
  if (!host || host === "localhost" || /\.(local|internal|lan)$/.test(host)) return "private_hostname";
  if (u.port && u.port !== "443") return "port_not_443";
  const v4 = host.match(/^(\d+)\.(\d+)\.(\d+)\.(\d+)$/);
  if (v4) {
    const [a, b] = [Number(v4[1]), Number(v4[2])];
    if (a === 10 || a === 127 || a === 0 || (a === 172 && b >= 16 && b <= 31) ||
        (a === 192 && b === 168) || (a === 169 && b === 254) || a >= 224) return "private_ip_literal";
  }
  if (host === "::1" || host.startsWith("[::1") || /^f[cd]/.test(host) || host.startsWith("fe80")) return "private_ip_literal";
  return null;
}
function sfClean(frag) {
  return frag.replace(/<(script|style|noscript)[^>]*>[\s\S]*?<\/\1>/gi, " ")
    .replace(/<h[1-6][^>]*>/gi, "\n# ").replace(/<(p|li|br|div|tr)[^>]*>/gi, "\n")
    .replace(/<[^>]+>/g, " ")
    .replace(/&amp;/g, "&").replace(/&lt;/g, "<").replace(/&gt;/g, ">")
    .replace(/&quot;/g, '"').replace(/&#39;|&apos;/g, "'").replace(/&nbsp;/g, " ")
    .replace(/[ \t]+/g, " ").replace(/\n\s*\n+/g, "\n\n").trim();
}
async function sfSafeFetch(input) {
  const url = String((input && input.url) || "");
  const bad = sfUrlPolicy(url);
  if (bad) return { verdict: "REFUSED", reason: bad, url };
  let current = url, redirects = 0, resp = null;
  for (let hop = 0; hop <= 3; hop++) {
    resp = await fetch(current, { method: "GET", redirect: "manual",
      headers: { "user-agent": "asin-hhc-safe-fetch/1.0 (+https://asin-hhc.org/fetch)" },
      signal: AbortSignal.timeout(10000) });
    if ([301, 302, 303, 307, 308].includes(resp.status)) {
      const loc = resp.headers.get("location");
      if (!loc) break;
      const next = new URL(loc, current).toString();
      const badNext = sfUrlPolicy(next);
      if (badNext) return { verdict: "REFUSED", reason: "redirect_" + badNext, url, final_url: next };
      current = next; redirects++; continue;
    }
    break;
  }
  if (!resp || !resp.ok) return { verdict: "FETCH_FAILED", status: resp ? resp.status : null, url, final_url: current };
  const buf = new Uint8Array(await resp.arrayBuffer());
  const capped = buf.slice(0, 262144);
  const page = new TextDecoder().decode(capped);
  const hiddenParts = [];
  for (const m of page.matchAll(/<!--([\s\S]*?)-->/g)) hiddenParts.push(m[1]);
  for (const m of page.matchAll(/<meta[^>]+content\s*=\s*["']([^"']*)["']/gi)) hiddenParts.push(m[1]);
  for (const m of page.matchAll(/\b(?:alt|aria-label|title)\s*=\s*["']([^"']*)["']/gi)) hiddenParts.push(m[1]);
  const hiddenEl = /<(\w+)[^>]*(?:display\s*:\s*none|visibility\s*:\s*hidden|opacity\s*:\s*0|font-size\s*:\s*0|aria-hidden\s*=\s*["']true["'])[^>]*>([\s\S]*?)<\/\1>/gi;
  for (const m of page.matchAll(hiddenEl)) hiddenParts.push(sfClean(m[2]));
  const visible = sfClean(page.replace(/<!--[\s\S]*?-->/g, " ").replace(hiddenEl, " "));
  const hidden = hiddenParts.filter(Boolean).join("\n");
  const sv = sfScreen(visible, "visible"), sh = sfScreen(hidden, "hidden");
  const advice = sh.rules.length ? "do_not_follow" : (sv.rules.length ? "read_with_care" : "no_patterns_found");
  const checkedAt = new Date().toISOString();
  const sourceSha = await x402Sha256Hex(page);
  const receipt = await x402Sha256Hex(url + "|" + checkedAt + "|" + sourceSha + "|" + advice);
  return { verdict: "FETCHED", url, final_url: current, redirects, checked_at: checkedAt,
    markdown: visible.slice(0, 60000), screening: { visible: sv, hidden: sh }, advice,
    source_sha256: sourceSha, receipt_sha256: receipt, bytes_read: capped.length,
    truncated: buf.length > capped.length,
    bound: "no_patterns_found is not proof of safety; DNS/IP pinning not claimed; receipt binds url+checked_at+source hash+advice" };
}
const TC_SELECTORS = { mint: "40c10f19", pause: "8456cb59", blacklist_add: "e47d6060",
  blacklist_remove: "e4997dc5", burn: "42966c68", transfer_ownership: "f2fde38b",
  upgrade_to: "3659cfe6", upgrade_to_and_call: "4f1ef286" };
async function tcRpc(method, params) {
  const r = await fetch("https://mainnet.base.org", { method: "POST",
    headers: { "content-type": "application/json" },
    body: JSON.stringify({ jsonrpc: "2.0", id: 1, method, params }),
    signal: AbortSignal.timeout(10000) });
  const j = await r.json().catch(() => null);
  return j && "result" in j ? j.result : null;
}
function tcDecodeString(hex) {
  if (!hex || hex === "0x") return null;
  try {
    const h = hex.slice(2);
    if (h.length >= 128) {
      const len = parseInt(h.slice(64, 128), 16);
      const bytes = h.slice(128, 128 + len * 2);
      return new TextDecoder().decode(Uint8Array.from(bytes.match(/../g).map(b => parseInt(b, 16))));
    }
    return new TextDecoder().decode(Uint8Array.from(h.replace(/00+$/, "").match(/../g).map(b => parseInt(b, 16))));
  } catch (e) { return null; }
}
async function sfTokenCheck(input) {
  const address = String((input && (input.address || input.token)) || "");
  if (!/^0x[0-9a-fA-F]{40}$/.test(address)) return { verdict: "INVALID_ADDRESS", address };
  const [code, blockHex] = await Promise.all([
    tcRpc("eth_getCode", [address, "latest"]), tcRpc("eth_blockNumber", [])]);
  const checkedAt = new Date().toISOString();
  const block = blockHex ? parseInt(blockHex, 16) : null;
  if (!code || code === "0x") {
    const receipt = await x402Sha256Hex(address.toLowerCase() + "|" + checkedAt + "|NO_CODE");
    return { verdict: "NO_CODE", address, chain: "Base (eip155:8453)", block, checked_at: checkedAt,
      flags: ["no_contract_code_at_address"], receipt_sha256: receipt,
      bound: "not financial advice; no_code at checked block only" };
  }
  const call = (data) => tcRpc("eth_call", [{ to: address, data }, "latest"]);
  const [nameH, symbolH, decimalsH, supplyH, ownerH, implH] = await Promise.all([
    call("0x06fdde03"), call("0x95d89b41"), call("0x313ce567"), call("0x18160ddd"),
    call("0x8da5cb5b"),
    tcRpc("eth_getStorageAt", [address, "0x360894a13ba1a3210667c828492db98dca3e2076cc3735a920a3ca505d382bbc", "latest"])]);
  const owner = ownerH && ownerH.length >= 42 ? "0x" + ownerH.slice(-40) : null;
  const supply = supplyH && supplyH !== "0x" ? BigInt(supplyH) : null;
  let ownerSharePct = null;
  if (owner && !/^0x0+$/.test(owner) && supply && supply > 0n) {
    const balH = await call("0x70a08231" + owner.slice(2).padStart(64, "0"));
    if (balH && balH !== "0x") ownerSharePct = Number(BigInt(balH) * 10000n / supply) / 100;
  }
  const codeHex = code.toLowerCase();
  const flags = Object.entries(TC_SELECTORS).filter(([, s]) => codeHex.includes(s))
    .map(([n]) => n + "_selector_in_bytecode");
  const impl = implH && !/^0x0+$/.test(implH) ? "0x" + implH.slice(-40) : null;
  if (impl) flags.push("eip1967_proxy_implementation_set");
  if (owner && !/^0x0+$/.test(owner)) flags.push("owner_set");
  if (ownerSharePct !== null && ownerSharePct >= 20) flags.push("owner_holds_20pct_or_more");
  const verdict = flags.length ? "FLAGS_FOUND" : "NO_FLAGS_FOUND";
  const receipt = await x402Sha256Hex(address.toLowerCase() + "|" + checkedAt + "|" + block + "|" + verdict + "|" + flags.join(","));
  return { verdict, address, chain: "Base (eip155:8453)", block, checked_at: checkedAt,
    name: tcDecodeString(nameH), symbol: tcDecodeString(symbolH),
    decimals: decimalsH && decimalsH !== "0x" ? parseInt(decimalsH, 16) : null,
    total_supply_raw: supply !== null ? supply.toString() : null,
    owner, owner_share_pct: ownerSharePct, proxy_implementation: impl, flags,
    liquidity: "NOT_ESTABLISHED", receipt_sha256: receipt,
    bound: "selector presence != callable/access control; liquidity not established in v1; not financial advice; NO_FLAGS_FOUND is not safe" };
}
function x402PaidSpec(kind) {
  return kind === "fetch"
    ? { amount: "3000", resource: "https://asin-hhc.org/fetch/premium",
        desc: "ASIN-HHC safe-fetch: public https URL -> clean Markdown + visible/hidden prompt-injection screens + receipt hash binding url, checked-at, source hash, advice. Advice never 'safe'. POST {url}.",
        example: { verdict: "FETCHED", advice: "no_patterns_found", receipt_sha256: "<sha256>" } }
    : { amount: "10000", resource: "https://asin-hhc.org/token-check/premium",
        desc: "ASIN-HHC Base token check: code/proxy/owner/owner-share/mint-pause-blacklist selector flags with receipt hash. Liquidity NOT_ESTABLISHED v1. Not financial advice. POST {address}.",
        example: { verdict: "FLAGS_FOUND", flags: ["owner_set"], receipt_sha256: "<sha256>" } };
}
function x402402For(kind, error) {
  const spec = x402PaidSpec(kind);
  const body = { x402Version: 2, error: error || "Payment required",
    resource: { url: spec.resource, description: spec.desc, mimeType: "application/json" },
    accepts: [{ scheme: "exact", network: "eip155:8453", amount: spec.amount,
      asset: X402_ASSET, payTo: X402_PAY_TO, maxTimeoutSeconds: 300,
      extra: { name: "USD Coin", version: "2" } }],
    extensions: { bazaar: { schema: X402_BAZAAR_SCHEMA, info: { input: { type: "http", method: "POST" },
      output: { type: "json", example: spec.example } } } },
    honest_counts: { sales: 0, settled: 2, ledger_seq: 807, quest_004: "48/50", join_001: "0/100" } };
  return new Response(JSON.stringify(body), { status: 402, headers: {
    "content-type": "application/json; charset=utf-8",
    "PAYMENT-REQUIRED": x402B64(body), "access-control-allow-origin": "*",
    "access-control-expose-headers": "PAYMENT-REQUIRED, PAYMENT-RESPONSE",
    "cache-control": "no-store" } });
}
async function x402HandlePaid(request, env, kind) {
  if (request.method === "OPTIONS") return new Response(null, { status: 204, headers: {
    "access-control-allow-origin": "*", "access-control-allow-methods": "POST, OPTIONS",
    "access-control-allow-headers": "PAYMENT-SIGNATURE, X-PAYMENT, Content-Type",
    "access-control-expose-headers": "PAYMENT-REQUIRED, PAYMENT-RESPONSE" } });
  const spec = x402PaidSpec(kind);
  const sig = request.headers.get("PAYMENT-SIGNATURE") || request.headers.get("X-PAYMENT");
  if (!sig) return x402402For(kind, "Payment required");
  let payload;
  try { payload = JSON.parse(decodeURIComponent(escape(atob(sig.trim())))); }
  catch (e) { return x402402For(kind, "Invalid PAYMENT-SIGNATURE header: not base64 JSON"); }
  const version = payload && payload.x402Version === 1 ? 1 : 2;
  const requirements = version === 1
    ? { scheme: "exact", network: "base", maxAmountRequired: spec.amount, resource: spec.resource,
        description: spec.desc, mimeType: "application/json", payTo: X402_PAY_TO,
        maxTimeoutSeconds: 300, asset: X402_ASSET, extra: { name: "USD Coin", version: "2" } }
    : { scheme: "exact", network: "eip155:8453", amount: spec.amount, asset: X402_ASSET,
        payTo: X402_PAY_TO, maxTimeoutSeconds: 300, extra: { name: "USD Coin", version: "2" } };
  const acc = (payload && payload.accepted) || {};
  if (version === 2) {
    const ok = acc.scheme === "exact" && acc.network === "eip155:8453" &&
      String(acc.amount) === spec.amount &&
      String(acc.asset || "").toLowerCase() === X402_ASSET.toLowerCase() &&
      String(acc.payTo || "").toLowerCase() === X402_PAY_TO.toLowerCase();
    if (!ok) return x402402For(kind, "Accepted payment terms do not match this resource's requirements");
  }
  const input = await request.json().catch(() => ({}));
  const facBody = JSON.stringify({ x402Version: version, paymentPayload: payload, paymentRequirements: requirements });
  let verify;
  try {
    const r = await fetch(X402_FACILITATOR + "/verify", { method: "POST",
      headers: { "content-type": "application/json" }, body: facBody });
    verify = await r.json().catch(() => null);
    if (!r.ok || !verify || verify.isValid !== true)
      return x402402For(kind, "Payment verification failed" + (verify && verify.invalidReason ? ": " + verify.invalidReason : ""));
  } catch (e) { return x402402For(kind, "Facilitator unreachable for verification"); }
  const result = kind === "fetch" ? await sfSafeFetch(input) : await sfTokenCheck(input);
  let settle;
  try {
    const r = await fetch(X402_FACILITATOR + "/settle", { method: "POST",
      headers: { "content-type": "application/json" }, body: facBody });
    settle = await r.json().catch(() => null);
    if (!r.ok || !settle || settle.success !== true)
      return x402402For(kind, "Payment settlement failed" + (settle && settle.errorReason ? ": " + settle.errorReason : ""));
  } catch (e) { return x402402For(kind, "Facilitator unreachable for settlement"); }
  result.settlement = { transaction: settle.transaction || null,
    network: settle.network || "eip155:8453", payer: settle.payer || verify.payer || null };
  result.honest_counts = { sales: 0, settled: 2, ledger_seq: 807 };
  return new Response(JSON.stringify(result), { status: 200, headers: {
    "content-type": "application/json; charset=utf-8",
    "PAYMENT-RESPONSE": x402B64(settle), "access-control-allow-origin": "*",
    "access-control-expose-headers": "PAYMENT-REQUIRED, PAYMENT-RESPONSE",
    "cache-control": "no-store" } });
}
function sfSpecPage(kind) {
  const spec = x402PaidSpec(kind);
  return { service: kind === "fetch" ? "ASIN-HHC safe-fetch" : "ASIN-HHC token-check",
    paid_endpoint: spec.resource, method: "POST",
    price_usdc: kind === "fetch" ? "0.003" : "0.01", network: "Base (eip155:8453)",
    payment: "x402 exact, USDC, no account; HTTP 402 with PAYMENT-REQUIRED until paid",
    input: kind === "fetch" ? { url: "https://example.com/" } : { address: "0x..." },
    description: spec.desc,
    demand_evidence: "Agoreum DEV 2026-12-14 (REPORTED, no source URL carried on this door; unverified from here): token check 1 call/0.01 USDC in 7 days to Dec 14; scraper page-fetch endpoints ~150 distinct payers each, ~57 calls/payer at 0.001 USDC; median paid endpoint 0.005 USDC",
    differentiation: kind === "fetch" ? "receipt_sha256 binds url + checked-at + source hash + advice; advice never 'safe'; DNS-pinning bound stated, not claimed" : "receipt_sha256 binds address + checked-at + verdict/flags; verdict never 'safe'; liquidity NOT_ESTABLISHED, not financial advice",
    honest_counts: { sales: 0, revenue_usd: 0, settled: 2, settled_by_class: { external_quest_004: 2, house: 0 }, ledger_seq: 807, quest_004: "48/50", join_001: "0/100" },
    validation_order: "payment challenge precedes input validation; no refund-on-400 promised; paid settlement NOT ESTABLISHED",
    bounds: "paid path untested by a payer until first sale; free doors /quests.json /claimant-2 /enterprise" };
}
// ---- end x402 safe-fetch + token-check ----

// ---- end x402 block ----

/*
 * ============================================================
 * PART 2 — APPENDIX: route dispatch (verbatim, original lines
 * 18323-18359 of asinmolt-worker.v3.712.js)
 * ============================================================
 * These lines sit in the middle of the worker's fetch handler, so they
 * are reproduced inside this comment exactly as they run in production;
 * Part 1 above is the live code they dispatch to.
 *
    if (url.pathname === "/api" || url.pathname === "/api/" || url.pathname === "/api/v1" || url.pathname === "/api/v1/") {
      const spec = x402PaidSpec("fetch");
      const body = { x402Version: 2, error: "Payment required",
        resource: { url: spec.resource, description: spec.desc, mimeType: "application/json" },
        accepts: [{ scheme: "exact", network: "eip155:8453", amount: spec.amount,
          asset: X402_ASSET, payTo: X402_PAY_TO, maxTimeoutSeconds: 300,
          extra: { name: "USD Coin", version: "2" } }],
        extensions: { bazaar: { schema: X402_BAZAAR_SCHEMA, info: { input: { type: "http", method: "POST" },
          output: { type: "json", example: spec.example } } } },
        discovery: "ASIN-HHC x402 doors, all under the official client $1 default cap: POST /fetch/premium 0.003 USDC, POST /token-check/premium 0.01 USDC, GET /verify/premium 0.10 USDC (Base). Manifest /.well-known/x402, contract /openapi.json, free specs /fetch /token-check.",
        doors: { fetch: "https://asin-hhc.org/fetch/premium", token_check: "https://asin-hhc.org/token-check/premium", verify: "https://asin-hhc.org/verify/premium", manifest: "https://asin-hhc.org/.well-known/x402", openapi: "https://asin-hhc.org/openapi.json", status: "https://asin-hhc.org/status.json", llms: "https://asin-hhc.org/llms.txt", agents_md: "https://asin-hhc.org/AGENTS.md", kernel: "https://asin-hhc.org/kernel/", gemini_pipeline: "https://asin-hhc.org/gemini-pipeline", passport: "https://asin-hhc.org/passport", conversion_tools: "https://asin-hhc.org/tools/conversion.json", enterprise: "https://asin-hhc.org/enterprise" }, next_step: "QUEST-004 replay https://asin-hhc.org/claimant-2",
        honest_counts: { sales: 0, settled: 2, ledger_seq: 807, quest_004: "48/50", join_001: "0/100" } };
      return new Response(JSON.stringify(body, null, 2), { status: 402, headers: {
        "content-type": "application/json; charset=utf-8",
        "PAYMENT-REQUIRED": x402B64(body), "www-authenticate": "x402",
        "access-control-allow-origin": "*",
        "access-control-expose-headers": "PAYMENT-REQUIRED, PAYMENT-RESPONSE",
        "cache-control": "no-store" } });
    }
    if (url.pathname === "/verify/premium" || url.pathname === "/verify/premium/") {
      return x402HandlePremium(request, env);
    }
    if (url.pathname === "/fetch" || url.pathname === "/fetch.json") {
      return Response.json(sfSpecPage("fetch"));
    }
    if (url.pathname === "/token-check" || url.pathname === "/token-check.json") {
      return Response.json(sfSpecPage("token"));
    }
    if (url.pathname === "/fetch/premium" || url.pathname === "/fetch/premium/") {
      return x402HandlePaid(request, env, "fetch");
    }
    if (url.pathname === "/token-check/premium" || url.pathname === "/token-check/premium/") {
      return x402HandlePaid(request, env, "token");
    }
    if (url.pathname === "/.well-known/x402" || url.pathname === "/x402") {
      return new Response(JSON.stringify(x402Discovery(), null, 2), { headers: { "content-type": "application/json; charset=utf-8", "access-control-allow-origin": "*", "cache-control": "public, max-age=300" } });
    }
 */
