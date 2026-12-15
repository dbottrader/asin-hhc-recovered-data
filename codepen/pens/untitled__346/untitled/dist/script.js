// ASIN Starter + Device #2 – Mandala

(() => {

  // Simple tab router

  const tabs = document.getElementById('tabs');

  tabs.addEventListener('click', (e)=>{

    if(e.target.tagName !== 'BUTTON') return;

    const id = e.target.dataset.tab;

    document.querySelectorAll('nav button').forEach(b=>b.classList.toggle('active', b===e.target));

    document.querySelectorAll('.tab').forEach(s=>s.classList.toggle('active', s.id===id));

  });

  // WebAudio engine (shared)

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

  // Device #1 – Frequency Emitter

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

  // Light Chime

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

  // Codex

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

  // Wallet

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

  // ===== Device #2 – Love & Light Chord Mandala =====

  const mandala = {

    base: q('#mandalaBase'),

    set: q('#mandalaSet'),

    gain: q('#mandalaGain'),

    bpm: q('#mandalaBpm'),

    start: q('#mandalaStart'),

    stop: q('#mandalaStop'),

    pulse: q('#mandalaPulse'),

    canvas: q('#mandalaCanvas'),

    running: false,

    ringPhase: 0,

    pulseAt: 0,

    nodes: [],

    g: null

  };

  const chordSets = {

    sacred: [1, 5/4, 3/2, 2],

    major:  [1, 5/4, 3/2, 15/8, 2],

    minor:  [1, 6/5, 3/2, 9/5, 2],

    pentatonic: [1, 9/8, 5/4, 3/2, 5/3]

  };

  function buildMandala() {

    ensureAudio();

    // cleanup old

    mandala.nodes.forEach(n => { try{ n.osc.stop(); }catch{} n.osc.disconnect(); n.g.disconnect(); });

    mandala.nodes = [];

    if (mandala.g) { try{ mandala.g.disconnect(); }catch{} mandala.g = null; }

    const g = ctx.createGain();

    mandala.g = g;

    g.gain.value = parseFloat(mandala.gain.value) || 0.12;

    g.connect(ctx.destination);

    const base = parseFloat(mandala.base.value) || 432;

    const ratios = chordSets[mandala.set.value] || chordSets.sacred;

    ratios.forEach((r, idx) => {

      const o = ctx.createOscillator();

      o.type = 'sine';

      o.frequency.value = base * r;

      const gg = ctx.createGain();

      gg.gain.value = 0.0001;        // start silent; pulse will open it

      o.connect(gg); gg.connect(g);

      o.start();

      mandala.nodes.push({ osc:o, g:gg, ratio:r, idx });

    });

  }

  function pulseMandala(duration=0.8) {

    if (!mandala.g || !mandala.nodes.length) return;

    const now = ctx.currentTime;

    mandala.nodes.forEach((n, i) => {

      const start = now + (i * 0.02); // tiny strum

      n.g.gain.cancelScheduledValues(0);

      n.g.gain.setValueAtTime(0.0001, start);

      n.g.gain.linearRampToValueAtTime(mandala.g.gain.value * 1.8, start + 0.04);

      n.g.gain.exponentialRampToValueAtTime(0.0001, start + duration);

    });

    mandala.pulseAt = performance.now();

  }

  mandala.start.addEventListener('click', ()=>{

    if (mandala.running) return;

    buildMandala();

    mandala.running = true;

    animateMandala();

  });

  mandala.stop.addEventListener('click', ()=>{

    mandala.running = false;

    mandala.nodes.forEach(n => { try{ n.osc.stop(); } catch{}; n.osc.disconnect(); n.g.disconnect(); });

    mandala.nodes = [];

    if (mandala.g) { try{ mandala.g.disconnect(); } catch{}; mandala.g = null; }

  });

  mandala.pulse.addEventListener('click', ()=>{ ensureAudio(); if(!mandala.nodes.length) buildMandala(); pulseMandala(); });

  mandala.gain.addEventListener('input', ()=>{ if(mandala.g) mandala.g.gain.value = parseFloat(mandala.gain.value)||0.12; });

  mandala.set.addEventListener('change', ()=>{ if(mandala.running) buildMandala(); });

  mandala.base.addEventListener('change', ()=>{ if(mandala.running) buildMandala(); });

  // Auto-pulse clock by BPM

  function maybeAutoPulse() {

    if (!mandala.running || !mandala.g) return;

    const bpm = Math.max(20, Math.min(240, parseFloat(mandala.bpm.value)||60));

    const intervalMs = 60000 / bpm;

    const t = performance.now();

    if (t - mandala.pulseAt > intervalMs) {

      pulseMandala(0.85);

    }

  }

  // Visualize rings rotating at ratio speed

  function animateMandala() {

    if (!mandala.running) return;

    const c = mandala.canvas, ctx2 = c.getContext('2d');

    const w = c.width, h = c.height;

    ctx2.clearRect(0,0,w,h);

    // background grid

    ctx2.fillStyle = '#0e1015';

    ctx2.fillRect(0,0,w,h);

    const cx = w/2, cy = h/2;

    const base = parseFloat(mandala.base.value) || 432;

    const ratios = (chordSets[mandala.set.value] || chordSets.sacred);

    const maxRings = ratios.length;

    const maxRadius = Math.min(w,h) * 0.42;

    // phase accumulates with time; rotation speed ∝ ratio

    mandala.ringPhase += 0.01;

    ratios.forEach((r, i) => {

      const rad = (i+1)/maxRings * maxRadius;

      const rot = mandala.ringPhase * r; // faster for higher ratio

      const alphaPulse = 0.35 + 0.25*Math.sin( (performance.now()/400) + i );

      // ring

      ctx2.strokeStyle = `rgba(142,227,161,${alphaPulse})`;

      ctx2.lineWidth = 2;

      ctx2.beginPath();

      ctx2.arc(cx, cy, rad, 0, Math.PI*2);

      ctx2.stroke();

      // marker orbit dot

      const x = cx + rad * Math.cos(rot);

      const y = cy + rad * Math.sin(rot);

      ctx2.fillStyle = `rgba(200,255,210,0.9)`;

      ctx2.beginPath();

      ctx2.arc(x, y, 3, 0, Math.PI*2);

      ctx2.fill();

      // label

      ctx2.fillStyle = '#9aa1ac';

      ctx2.font = '11px monospace';

      ctx2.fillText(`${r.toFixed(3)}×`, cx + rad + 6, cy);

    });

    maybeAutoPulse();

    requestAnimationFrame(animateMandala);

  }

})();