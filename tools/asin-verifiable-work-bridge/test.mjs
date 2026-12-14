#!/usr/bin/env node
import assert from 'node:assert';
import { spawn, execFileSync } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { keygen, issue, verifyChain, verifyReceipt, GENESIS, SCHEMA } from './bridge.mjs';

let n = 0; const ok = name => console.log(`ok ${++n} - ${name}`);
const keys = keygen();
const mk = (seq, prev, verdict = 'MATCH') => issue({
  seq, prev_hash: prev, payer: 'platform.example', payee: 'builder.example',
  amount: { value: '29.00', currency: 'USD' },
  work: { ref: 'quest-004-replay', digest: 'a'.repeat(64) },
  rails: { ap2_mandate_ref: 'mandate-1', x402_payment_ref: 'pay-1' }, verdict,
}, keys);

const r1 = mk(1, GENESIS), r2 = mk(2, r1.hash), r3 = mk(3, r2.hash, 'REFUSAL');
assert.equal(r1.schema, SCHEMA); ok('schema asin-hhc.settlement-receipt.v0.1');
assert.deepEqual(verifyReceipt(r1), []); ok('real Ed25519 detached signature verifies');
let res = verifyChain([r1, r2, r3]);
assert(res.ok && res.head === r3.hash); ok('hash chain 3 receipts verifies, head matches');

const tampered = structuredClone(r2); tampered.amount.value = '2900.00';
res = verifyChain([r1, tampered, r3]);
assert(!res.ok && res.errors.some(e => e.startsWith('hash-mismatch'))); ok('tampered amount refused (hash)');

const forged = structuredClone(r2); forged.signature.sig = Buffer.alloc(64, 7).toString('base64');
assert(verifyReceipt(forged).includes('signature-invalid')); ok('forged signature refused');

const other = keygen();
const wrongKey = issue({ seq: 2, prev_hash: r1.hash, payer: 'p', payee: 'q', amount: { value: '1', currency: 'USD' }, work: { ref: 'w', digest: 'b'.repeat(64) } }, other);
wrongKey.signature.public_key = keys.public_key; // claim house key, signed by other
assert(verifyReceipt(wrongKey).includes('signature-invalid')); ok('wrong-key signature refused');

res = verifyChain([r1, r3]); assert(!res.ok); ok('dropped receipt breaks chain (seq/prev)');

// CLI end-to-end + tamper exit code
const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'bridge-'));
const here = path.dirname(new URL(import.meta.url).pathname);
execFileSync('node', [`${here}/bridge.mjs`, 'keygen', '--out', `${dir}/k.json`]);
for (const amt of ['29.00', '5.00']) execFileSync('node', [`${here}/bridge.mjs`, 'issue', '--key', `${dir}/k.json`, '--chain', `${dir}/c.jsonl`, '--payer', 'platform.example', '--payee', 'builder.example', '--amount', amt, '--work-ref', 'w', '--work-digest', 'c'.repeat(64)]);
let out = execFileSync('node', [`${here}/bridge.mjs`, 'verify', `${dir}/c.jsonl`]).toString();
assert(JSON.parse(out).ok); ok('CLI keygen/issue/verify PASS');
fs.writeFileSync(`${dir}/bad.jsonl`, fs.readFileSync(`${dir}/c.jsonl`, 'utf8').replace('29.00', '99.00'));
let code = 0; try { execFileSync('node', [`${here}/bridge.mjs`, 'verify', `${dir}/bad.jsonl`]); } catch (e) { code = e.status; }
assert.equal(code, 2); ok('CLI verify tamper exits 2 (fail closed)');

// Webhook
const srv = spawn('node', [`${here}/bridge.mjs`, 'serve', '--key', `${dir}/k.json`, '--chain', `${dir}/w.jsonl`, '--port', '8799']);
await new Promise(r => setTimeout(r, 600));
try {
  const post = await fetch('http://127.0.0.1:8799/receipts', { method: 'POST', body: JSON.stringify({ payer: 'p', payee: 'q', amount: { value: '29.00', currency: 'USD' }, work: { ref: 'w', digest: 'd'.repeat(64) }, rails: { x402_payment_ref: 'pay-9' } }) });
  assert.equal(post.status, 201); const receipt = await post.json(); ok('webhook POST /receipts issues signed receipt');
  const v = await fetch('http://127.0.0.1:8799/verify', { method: 'POST', body: JSON.stringify({ receipts: [receipt] }) });
  assert.equal(v.status, 200); ok('webhook POST /verify accepts valid chain');
  receipt.amount.value = '9999';
  const v2 = await fetch('http://127.0.0.1:8799/verify', { method: 'POST', body: JSON.stringify({ receipts: [receipt] }) });
  assert.equal(v2.status, 422); ok('webhook POST /verify refuses tamper 422');
} finally { srv.kill(); }

console.log(`PASS ${n}/${n}`);
