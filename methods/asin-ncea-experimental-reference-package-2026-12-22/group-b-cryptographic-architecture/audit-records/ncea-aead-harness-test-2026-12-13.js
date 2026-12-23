// ASIN-NCEA Evidence Harness AEAD test — modern layer only.
// HKDF-SHA256 -> ChaCha20-Poly1305 (RFC 8439, 96-bit nonce) + Ed25519 receipt.
// Proves execution/tamper-rejection of the MODERN harness. It does NOT prove
// the 2025 NCEA formula was secure; layers are distinct by design lineage.
const crypto = require('crypto');
let pass=0, fail=0;
const t=(name,fn)=>{try{fn();pass++;console.log('PASS',name)}catch(e){fail++;console.log('FAIL',name,e.message)}};
const assert=(c,m)=>{if(!c)throw new Error(m||'assert')};

const ikm = crypto.randomBytes(32);
const key = Buffer.from(crypto.hkdfSync('sha256', ikm, Buffer.from('asin-ncea-salt'), Buffer.from('asin-ncea-aead-v1'), 32));
assert(key.length===32);
const nonce = crypto.randomBytes(12); // 96-bit, unique per key
const aad = Buffer.from(JSON.stringify({layer:'modern-harness',seq:806,prev:'03c6dc1b'}));
const pt = Buffer.from('ASIN-NCEA harness payload: seal-first, then payload. Dennis was the wire; now replayable.');

function enc(k,n,a,p){const c=crypto.createCipheriv('chacha20-poly1305',k,n,{authTagLength:16});c.setAAD(a);const ct=Buffer.concat([c.update(p),c.final()]);return{ct,tag:c.getAuthTag()};}
function dec(k,n,a,ct,tag){const d=crypto.createDecipheriv('chacha20-poly1305',k,n,{authTagLength:16});d.setAAD(a);d.setAuthTag(tag);return Buffer.concat([d.update(ct),d.final()]);}

const {ct,tag}=enc(key,nonce,aad,pt);
t('encrypt produces ct+16B tag, ct!=pt',()=>{assert(tag.length===16&&!ct.equals(pt))});
t('decrypt round-trip exact',()=>{assert(dec(key,nonce,aad,ct,tag).equals(pt))});
t('tampered ciphertext rejected, no plaintext',()=>{const b=Buffer.from(ct);b[0]^=1;let threw=false;try{dec(key,nonce,aad,b,tag)}catch{threw=true}assert(threw)});
t('tampered AAD rejected',()=>{let threw=false;try{dec(key,nonce,Buffer.from('{"seq":807}'),ct,tag)}catch{threw=true}assert(threw)});
t('tampered tag rejected',()=>{const b=Buffer.from(tag);b[0]^=1;let threw=false;try{dec(key,nonce,aad,ct,b)}catch{threw=true}assert(threw)});
t('wrong key rejected',()=>{let threw=false;try{dec(crypto.randomBytes(32),nonce,aad,ct,tag)}catch{threw=true}assert(threw)});
t('wrong nonce rejected',()=>{let threw=false;try{dec(key,crypto.randomBytes(12),aad,ct,tag)}catch{threw=true}assert(threw)});
t('fresh nonce => different ciphertext (nonce uniqueness discipline)',()=>{const r=enc(key,crypto.randomBytes(12),aad,pt);assert(!r.ct.equals(ct))});
t('HKDF deterministic for same IKM/salt/info',()=>{const k2=Buffer.from(crypto.hkdfSync('sha256',ikm,Buffer.from('asin-ncea-salt'),Buffer.from('asin-ncea-aead-v1'),32));assert(k2.equals(key))});
t('HKDF different info => different key',()=>{const k2=Buffer.from(crypto.hkdfSync('sha256',ikm,Buffer.from('asin-ncea-salt'),Buffer.from('other'),32));assert(!k2.equals(key))});

// Ed25519 receipt over hash-linked record
const {publicKey,privateKey}=crypto.generateKeyPairSync('ed25519');
const receipt=Buffer.from(JSON.stringify({seq:806,ct_sha256:crypto.createHash('sha256').update(ct).digest('hex'),aad:aad.toString()}));
const sig=crypto.sign(null,receipt,privateKey);
t('Ed25519 receipt verify',()=>{assert(crypto.verify(null,receipt,publicKey,sig))});
t('Ed25519 tampered receipt rejected',()=>{assert(!crypto.verify(null,Buffer.from(receipt.toString().replace('806','807')),publicKey,sig))});

console.log(JSON.stringify({pass,fail,total:pass+fail,ct_sha256:crypto.createHash('sha256').update(ct).digest('hex'),tag_hex:tag.toString('hex')}));
process.exit(fail?1:0);
