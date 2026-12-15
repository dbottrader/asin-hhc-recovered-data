// ASIN Starter – single-file JS for CodePen
(() => {
  // Simple tab router
  const tabs = document.getElementById('tabs');
  tabs.addEventListener('click', (e)=>{
    if(e.target.tagName !== 'BUTTON') return;
    const id = e.target.dataset.tab;
    document.querySelectorAll('nav button').forEach(b=>b.classList.toggle('active', b===e.target));
    document.querySelectorAll('.tab').forEach(s=>s.classList.toggle('active', s.id===id));
  });

  // WebAudio engine
  let ctx, baseOsc, overtoneOsc, gainNode;
  const q = (s)=>document.querySelector(s);
  const baseHz = q('#baseHz');
  const ratio = q('#ratio');
  const gain = q('#gain');
  function ensureAudio() {
    if (ctx) return;
    ctx = new (window.AudioContext || window.webkitAudioContext)();
    gainNode = ctx.createGain();
    gainNode.gain.value = parseFloat(gain.value);
    gainNode.connect(ctx.destination);
  }
  function startTone() {
    ensureAudio();
    stopTone();
    baseOsc = ctx.createOscillator();
    overtoneOsc = ctx.createOscillator();
    baseOsc.type = 'sine';
    overtoneOsc.type = 'sine';
    const f = parseFloat(baseHz.value) || 432;
    const r = parseFloat(ratio.value) || 1.5;
    baseOsc.frequency.value = f;
    overtoneOsc.frequency.value = f * r;
    baseOsc.connect(gainNode);
    overtoneOsc.connect(gainNode);
    baseOsc.start();
    overtoneOsc.start();
  }
  function stopTone() {
    try { baseOsc && baseOsc.stop(); } catch {}
    try { overtoneOsc && overtoneOsc.stop(); } catch {}
    baseOsc = overtoneOsc = null;
  }
  q('#toneStart').addEventListener('click', startTone);
  q('#toneStop').addEventListener('click', stopTone);
  gain.addEventListener('input', ()=>{ if(gainNode) gainNode.gain.value = parseFloat(gain.value); });

  // Light Chime (short envelope chord)
  q('#chime').addEventListener('click', () => {
    ensureAudio();
    const now = ctx.currentTime;
    const g = ctx.createGain();
    g.connect(ctx.destination);
    const freqs = [1, 1.25, 1.5, 2].map(r => (parseFloat(baseHz.value)||432) * r);
    const oscs = freqs.map(f => {
      const o = ctx.createOscillator();
      o.frequency.value = f;
      o.type = 'triangle';
      o.connect(g);
      return o;
    });
    g.gain.setValueAtTime(0, now);
    g.gain.linearRampToValueAtTime(0.3, now + 0.02);
    g.gain.exponentialRampToValueAtTime(0.0001, now + 1.2);
    oscs.forEach(o => o.start(now));
    oscs.forEach(o => o.stop(now + 1.25));
    setTimeout(()=>g.disconnect(), 1300);
  });

  // Harmonic Memory Buttons
  const memGrid = q('#memGrid');
  const SLOTS = 8;
  const KEY = 'asin.presets.v1';
  let presets = JSON.parse(localStorage.getItem(KEY) || '[]');
  while (presets.length < SLOTS) presets.push(null);
  function renderSlots() {
    memGrid.innerHTML = '';
    presets.forEach((p, i) => {
      const b = document.createElement('button');
      b.textContent = p?.name || `Slot ${i+1}`;
      b.classList.toggle('filled', !!p);
      b.title = p ? `${p.base} Hz • ×${p.ratio} • gain ${p.gain}` : 'empty';
      b.addEventListener('click', () => {
        if (!p) return;
        baseHz.value = p.base;
        ratio.value  = p.ratio;
        gain.value   = p.gain;
        if (gainNode) gainNode.gain.value = parseFloat(gain.value);
        startTone();
      });
      b.addEventListener('contextmenu', (e)=>{
        e.preventDefault();
        if (!p) return;
        const name = prompt('Rename slot', p.name);
        if (name) { p.name = name; save(); renderSlots(); }
      });
      b.addEventListener('mousedown',(e)=>{
        if (e.button===0) {
          let timeout = setTimeout(()=>{
            const name = prompt('Set name for slot', p?.name || `Preset ${i+1}`);
            if (name) {
              presets[i] = { name, base: parseFloat(baseHz.value)||432, ratio: parseFloat(ratio.value)||1.5, gain: parseFloat(gain.value)||0.15 };
              save(); renderSlots();
            }
          }, 600);
          const clear = () => { clearTimeout(timeout); memGrid.removeEventListener('mouseup', clear); memGrid.removeEventListener('mouseleave', clear); };
          memGrid.addEventListener('mouseup', clear);
          memGrid.addEventListener('mouseleave', clear);
        }
      });
      memGrid.appendChild(b);
    });
  }
  function save(){ localStorage.setItem(KEY, JSON.stringify(presets)); }
  renderSlots();
  q('#savePreset').addEventListener('click', ()=>{
    const i = presets.findIndex(x => !x);
    const name = prompt('Preset name', `Preset ${i>=0? i+1 : presets.length}`) || 'Preset';
    const obj = { name, base: parseFloat(baseHz.value)||432, ratio: parseFloat(ratio.value)||1.5, gain: parseFloat(gain.value)||0.15 };
    if (i>=0) presets[i] = obj; else presets.push(obj);
    save(); renderSlots();
  });
  q('#clearPresets').addEventListener('click', ()=>{
    if (confirm('Clear all presets?')) { presets = new Array(SLOTS).fill(null); save(); renderSlots(); }
  });

  // Codex (local JSON doc)
  const CODEX_KEY = 'asin.codex.v1';
  const codexEditor = q('#codexEditor');
  codexEditor.value = localStorage.getItem(CODEX_KEY) || '';
  q('#codexSave').addEventListener('click', ()=>{
    localStorage.setItem(CODEX_KEY, codexEditor.value);
    alert('Saved to local Codex.');
  });
  q('#codexExport').addEventListener('click', ()=>{
    const blob = new Blob([JSON.stringify({ content: codexEditor.value, when: new Date().toISOString() }, null, 2)], {type:'application/json'});
    const url = URL.createObjectURL(blob);
    const a = Object.assign(document.createElement('a'), { href:url, download:'ASIN_Codex.json' });
    a.click(); URL.revokeObjectURL(url);
  });
  q('#codexImport').addEventListener('click', ()=>{
    const i = document.createElement('input'); i.type='file'; i.accept='application/json';
    i.onchange = async () => {
      const file = i.files[0]; if(!file) return;
      const text = await file.text(); const data = JSON.parse(text);
      if (data?.content != null) { codexEditor.value = data.content; localStorage.setItem(CODEX_KEY, data.content); alert('Imported.'); }
      else alert('Invalid codex file.');
    };
    i.click();
  });

  // Wallet (mock credits flow)
  const state = JSON.parse(localStorage.getItem('asin.wallet.v1') || '{"credits":0,"earned":0,"redeemed":0}');
  const $credits=q('#credits'), $earned=q('#earned'), $redeemed=q('#redeemed');
  function renderWallet(){ $credits.textContent=state.credits; $earned.textContent=state.earned; $redeemed.textContent=state.redeemed; }
  renderWallet();
  q('#buyCredits').addEventListener('click', ()=>{ const n=+prompt('Buy how many credits?','10')||0; state.credits+=n; localStorage.setItem('asin.wallet.v1', JSON.stringify(state)); renderWallet(); });
  q('#earnCredits').addEventListener('click', ()=>{ const n=+prompt('Earn how many credits?','1')||0; state.credits+=n; state.earned+=n; localStorage.setItem('asin.wallet.v1', JSON.stringify(state)); renderWallet(); });
  q('#redeemCredits').addEventListener('click', ()=>{ const n=+prompt('Redeem how many credits?','1')||0; if(n>state.credits) return alert('Not enough credits.'); state.credits-=n; state.redeemed+=n; localStorage.setItem('asin.wallet.v1', JSON.stringify(state)); renderWallet(); });

  // Donation QR (demo placeholder)
  const btc = window.ASIN_BTC || '';
  document.getElementById('btcAddr').textContent = btc;
  function drawQR(text) {
    const c = document.getElementById('qr'); const ctx2 = c.getContext('2d');
    ctx2.fillStyle = '#0e1015'; ctx2.fillRect(0,0,c.width,c.height);
    ctx2.fillStyle = '#fff';
    for (let y=0;y<21;y++){
      for(let x=0;x<21;x++){
        if ((x*y + x + y) % 7 === 0) ctx2.fillRect(x*8+2,y*8+2,6,6);
      }
    }
    ctx2.fillStyle = '#9aa1ac';
    ctx2.font = '10px monospace';
    ctx2.fillText('QR demo', 8, c.height-8);
  }
  drawQR(btc);

  // Play Address (earcon)
  q('#playAddr').addEventListener('click', ()=>{
    ensureAudio();
    const now=ctx.currentTime;
    const g=ctx.createGain(); g.connect(ctx.destination);
    g.gain.setValueAtTime(0.0001, now);
    g.gain.linearRampToValueAtTime(0.2, now+0.02);
    g.gain.exponentialRampToValueAtTime(0.0001, now+1.0);
    const o=ctx.createOscillator();
    o.type='square'; o.frequency.value = 432;
    o.connect(g); o.start(now); o.stop(now+1.05);
    setTimeout(()=>g.disconnect(),1100);
  });
  q('#copyAddr').addEventListener('click', async ()=>{
    await navigator.clipboard.writeText(btc);
    alert('Bitcoin address copied.');
  });

  // Archive – binary key
  const gDate = q('#gDate'); const binOut = q('#binOut'); const folderName = q('#folderName'); const folderPreview = q('#folderPreview');
  gDate.valueAsDate = new Date();
  function toBinary(n){ return (n>>>0).toString(2); }
  function encodeDate(d){
    const y = d.getFullYear();
    const m = d.getMonth()+1;
    const day = d.getDate();
    const y11 = (y & ((1<<11)-1));
    const m4 = (m & ((1<<4)-1));
    const d5 = (day & ((1<<5)-1));
    return `${toBinary(y11)}.${toBinary(m4)}.${toBinary(d5)}`;
  }
  q('#encode').addEventListener('click', ()=>{
    const d = gDate.valueAsDate || new Date();
    const key = encodeDate(d);
    binOut.textContent = key;
  });
  q('#makeFolder').addEventListener('click', ()=>{
    const d = gDate.valueAsDate || new Date();
    const key = encodeDate(d);
    const name = (folderName.value||'ASIN_Item').replace(/\s+/g,'-');
    const full = `${key}__${name}`;
    folderPreview.textContent = [
      full + '/',
      '  ├─ media/',
      '  ├─ notes/',
      '  ├─ device.json',
      '  └─ codex.json'
    ].join('\n');
  });
  q('#downloadState').addEventListener('click', ()=>{
    const payload = {
      when: new Date().toISOString(),
      presets: JSON.parse(localStorage.getItem('asin.presets.v1')||'[]'),
      codex: localStorage.getItem('asin.codex.v1')||'',
      wallet: JSON.parse(localStorage.getItem('asin.wallet.v1')||'{"credits":0,"earned":0,"redeemed":0}'),
    };
    const blob = new Blob([JSON.stringify(payload,null,2)], {type:'application/json'});
    const url = URL.createObjectURL(blob);
    const a = Object.assign(document.createElement('a'), { href:url, download:'ASIN_Bundle_State.json' });
    a.click(); URL.revokeObjectURL(url);
  });
})();