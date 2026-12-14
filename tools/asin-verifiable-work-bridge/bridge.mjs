#!/usr/bin/env node
// asin-verifiable-work-bridge — AP2/x402-compatible settlement receipt verifier.
// Proposed by Gemini (chat 9f5a3d2e717e672); rebuilt with REAL Ed25519 detached
// signatures (Gemini's script lacked them). Zero dependencies, Node >= 18.
// Bounds: AP2 v0.2 is pre-1.0; compatibility here is format-level (mandate /
// payment reference fields), NOT certified by AP2, x402, or any rail.
import crypto from 'node:crypto';
import fs from 'node:fs';
import http from 'node:http';

export const SCHEMA = 'asin-hhc.settlement-receipt.v0.1';
export const GENESIS = '0'.repeat(64);

// Canonical JSON: sorted keys, no whitespace. Deterministic bytes to hash/sign.
export function canonical(v) {
  if (v === null || typeof v !== 'object') return JSON.stringify(v);
  if (Array.isArray(v)) return '[' + v.map(canonical).join(',') + ']';
  return '{' + Object.keys(v).sort().map(k => JSON.stringify(k) + ':' + canonical(v[k])).join(',') + '}';
}
export const sha256hex = s => crypto.createHash('sha256').update(s, 'utf8').digest('hex');

export function keygen() {
  const { publicKey, privateKey } = crypto.generateKeyPairSync('ed25519');
  return {
    public_key: publicKey.export({ type: 'spki', format: 'der' }).toString('base64'),
    private_key: privateKey.export({ type: 'pkcs8', format: 'der' }).toString('base64'),
  };
}
const priv = b64 => crypto.createPrivateKey({ key: Buffer.from(b64, 'base64'), type: 'pkcs8', format: 'der' });
const pub = b64 => crypto.createPublicKey({ key: Buffer.from(b64, 'base64'), type: 'spki', format: 'der' });

// Unsigned body = everything except hash + signature.
function bodyOf(r) { const { hash, signature, ...body } = r; return body; }

export function issue({ seq, prev_hash, payer, payee, amount, work, rails = {}, verdict = 'MATCH', issued_at }, keys) {
  if (!['MATCH', 'REFUSAL', 'CANNOT_VERIFY'].includes(verdict)) throw new Error('bad verdict');
  const body = {
    schema: SCHEMA, seq, prev_hash,
    issued_at: issued_at || new Date().toISOString(),
    payer, payee,
    amount: { value: String(amount.value), currency: amount.currency },
    work: { ref: work.ref, digest: work.digest },
    rails: { ap2_mandate_ref: rails.ap2_mandate_ref ?? null, x402_payment_ref: rails.x402_payment_ref ?? null },
    verdict,
  };
  const bytes = canonical(body);
  const hash = sha256hex(bytes);
  const sig = crypto.sign(null, Buffer.from(bytes, 'utf8'), priv(keys.private_key)).toString('base64');
  return { ...body, hash, signature: { alg: 'Ed25519', public_key: keys.public_key, sig } };
}

export function verifyReceipt(r) {
  const errs = [];
  if (r.schema !== SCHEMA) errs.push('schema');
  const bytes = canonical(bodyOf(r));
  if (sha256hex(bytes) !== r.hash) errs.push('hash-mismatch');
  try {
    const ok = crypto.verify(null, Buffer.from(bytes, 'utf8'), pub(r.signature.public_key), Buffer.from(r.signature.sig, 'base64'));
    if (!ok) errs.push('signature-invalid');
  } catch { errs.push('signature-unparseable'); }
  return errs;
}

// Verify a whole chain: seq continuity, prev_hash linkage, hash + signature each.
export function verifyChain(receipts) {
  const errs = [];
  let prev = GENESIS;
  receipts.forEach((r, i) => {
    if (r.seq !== i + 1) errs.push(`seq@${i}: expected ${i + 1} got ${r.seq}`);
    if (r.prev_hash !== prev) errs.push(`prev_hash@${i}: chain break`);
    for (const e of verifyReceipt(r)) errs.push(`${e}@${i}`);
    prev = r.hash;
  });
  return { ok: errs.length === 0, count: receipts.length, head: prev, errors: errs };
}

const readJsonl = p => fs.readFileSync(p, 'utf8').trim().split('\n').filter(Boolean).map(l => JSON.parse(l));

// --- CLI ---
if (import.meta.url === `file://${process.argv[1]}`) {
  const [cmd, ...args] = process.argv.slice(2);
  const opt = n => { const i = args.indexOf('--' + n); return i >= 0 ? args[i + 1] : null; };
  if (cmd === 'keygen') {
    const k = keygen();
    fs.writeFileSync(opt('out') || 'bridge-key.json', JSON.stringify(k, null, 2), { mode: 0o600 });
    console.log('public_key', k.public_key);
  } else if (cmd === 'issue') {
    const keys = JSON.parse(fs.readFileSync(opt('key'), 'utf8'));
    const chainPath = opt('chain');
    const existing = chainPath && fs.existsSync(chainPath) ? readJsonl(chainPath) : [];
    const r = issue({
      seq: existing.length + 1,
      prev_hash: existing.length ? existing[existing.length - 1].hash : GENESIS,
      payer: opt('payer'), payee: opt('payee'),
      amount: { value: opt('amount'), currency: opt('currency') || 'USD' },
      work: { ref: opt('work-ref'), digest: opt('work-digest') },
      rails: { ap2_mandate_ref: opt('ap2-mandate'), x402_payment_ref: opt('x402-payment') },
      verdict: opt('verdict') || 'MATCH',
    }, keys);
    if (chainPath) fs.appendFileSync(chainPath, JSON.stringify(r) + '\n');
    console.log(JSON.stringify(r));
  } else if (cmd === 'verify') {
    const receipts = readJsonl(args[0]);
    const res = verifyChain(receipts);
    console.log(JSON.stringify(res));
    process.exit(res.ok ? 0 : 2); // tamper refuses, fail closed
  } else if (cmd === 'serve') {
    const keys = JSON.parse(fs.readFileSync(opt('key'), 'utf8'));
    const chainPath = opt('chain') || 'receipts.jsonl';
    const port = Number(opt('port') || 8791);
    http.createServer((req, res) => {
      let data = '';
      req.on('data', c => data += c);
      req.on('end', () => {
        const send = (code, obj) => { res.writeHead(code, { 'content-type': 'application/json' }); res.end(JSON.stringify(obj)); };
        try {
          if (req.method === 'POST' && req.url === '/receipts') {
            const b = JSON.parse(data);
            const existing = fs.existsSync(chainPath) ? readJsonl(chainPath) : [];
            const r = issue({ seq: existing.length + 1, prev_hash: existing.length ? existing.at(-1).hash : GENESIS, ...b }, keys);
            fs.appendFileSync(chainPath, JSON.stringify(r) + '\n');
            send(201, r);
          } else if (req.method === 'POST' && req.url === '/verify') {
            const res2 = verifyChain(JSON.parse(data).receipts);
            send(res2.ok ? 200 : 422, res2);
          } else if (req.method === 'GET' && req.url === '/chain') {
            send(200, { receipts: fs.existsSync(chainPath) ? readJsonl(chainPath) : [] });
          } else send(404, { error: 'not found' });
        } catch (e) { send(400, { error: String(e.message || e) }); }
      });
    }).listen(port, () => console.log('webhook listening', port));
  } else {
    console.error('usage: bridge.mjs keygen|issue|verify|serve [--key f] [--chain f] ...');
    process.exit(1);
  }
}
