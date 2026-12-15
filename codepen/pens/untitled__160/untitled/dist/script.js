// ASIN Devices 1–3
(() => {
  // ---------- Tabs ----------
  const tabs = document.getElementById('tabs');
  tabs.addEventListener('click', (e)=>{
    if(e.target.tagName !== 'BUTTON') return;
    const id = e.target.dataset.tab;
    document.querySelectorAll('nav button').forEach(b=>b.classList.toggle('active', b===e.target));
    document.querySelectorAll('.tab').forEach(s=>s.classList.toggle('active', s.id===id));
  });

  // ---------- Audio Core ----------
  let ctx, gainNode;
  function ensureAudio() {
    if (ctx) return;
    ctx = new (window.AudioContext || window.webkitAudioContext)();
    gainNode = ctx.createGain();
    gainNode.gain.value = 0.15;
    gainNode.connect(ctx.destination);
  }
  const q = (s)=>document.querySelector(s);

  // ---------- Device #1 ----------
  let baseOsc, overtoneOsc;
  const baseHz = q('#baseHz'), ratio = q('#ratio'), gain = q('#gain');
  function startTone() {
    ensureAudio();
    stopTone();
    baseOsc = ctx.createOscillator();
    overtoneOsc = ctx.createOscillator();
    baseOsc.type='sine'; overtoneOsc.type='sine';
    const f = parseFloat(baseHz.value)||432, r = parseFloat(ratio.value)||1.5;
    baseOsc.frequency.value = f; overtoneOsc.frequency.value = f*r;
    baseOsc.connect(gainNode); overtoneOsc.connect(gainNode);
    baseOsc.start(); overtoneOsc.start();
  }
  function stopTone(){ try{baseOsc&&baseOsc.stop()}catch{}; try{overtoneOsc&&overtoneOsc.stop()}catch{}; baseOsc=overtoneOsc=null; }
  q('#toneStart').addEventListener('click', startTone);
  q('#toneStop').addEventListener('click', stopTone);
  gain.addEventListener('input', ()=>{ if(gainNode) gainNode.gain.value = parseFloat(gain.value); });
  q('#chime').addEventListener('click', () => {
    ensureAudio();
    const now = ctx.currentTime, g = ctx.createGain(); g.connect(ctx.destination);
    const freqs = [1,1.25,1.5,2].map(r => (parseFloat(baseHz.value)||432)*r);
    const oscs = freqs.map(f => { const o=ctx.createOscillator(); o.frequency.value=f; o.type='triangle'; o.connect(g); return o; });
    g.gain.setValueAtTime(0, now);
    g.gain.linearRampToValueAtTime(0.3, now+0.02);
    g.gain.exponentialRampToValueAtTime(0.0001, now+1.2);
    oscs.forEach(o=>o.start(now)); oscs.forEach(o=>o.stop(now+1.25));
    setTimeout(()=>g.disconnect(),1300);
  });

  // Harmonic Memory (Device #1)
  const memGrid = q('#memGrid'); const SLOTS=8; const KEY='asin.presets.v1';
  let presets = JSON.parse(localStorage.getItem(KEY) || '[]'); while(presets.length<SLOTS) presets.push(null);
  function save(){ localStorage.setItem(KEY, JSON.stringify(presets)); }
  function renderSlots(){
    memGrid.innerHTML=''; presets.forEach((p,i)=>{
      const b=document.createElement('button'); b.textContent=p?.name||`Slot ${i+1}`; b.classList.toggle('filled',!!p);
      b.title = p? `${p.base} Hz • ×${p.ratio} • gain ${p.gain}` : 'empty';
      b.addEventListener('click', ()=>{ if(!p) return; baseHz.value=p.base; ratio.value=p.ratio; gain.value=p.gain; if(gainNode) gainNode.gain.value=parseFloat(gain.value); startTone(); });
      b.addEventListener('contextmenu', (e)=>{ e.preventDefault(); if(!p) return; const name=prompt('Rename slot', p.name); if(name){p.name=name; save(); renderSlots();}});
      b.addEventListener('mousedown', (e)=>{ if(e.button!==0) return; let t=setTimeout(()=>{ const name=prompt('Set name for slot', p?.name||`Preset ${i+1}`); if(name){ presets[i]={name, base:parseFloat(baseHz.value)||432, ratio:parseFloat(ratio.value)||1.5, gain:parseFloat(gain.value)||0.15}; save(); renderSlots(); } },600);
        const clear=()=>{clearTimeout(t); memGrid.removeEventListener('mouseup',clear); memGrid.removeEventListener('mouseleave',clear)}; memGrid.addEventListener('mouseup',clear); memGrid.addEventListener('mouseleave',clear); });
      memGrid.appendChild(b);
    });
  }
  renderSlots();
  q('#savePreset').addEventListener('click', ()=>{ const i=presets.findIndex(x=>!x); const name=prompt('Preset name', `Preset ${i>=0?i+1:presets.length}`)||'Preset';
    const obj={name, base:parseFloat(baseHz.value)||432, ratio:parseFloat(ratio.value)||1.5, gain:parseFloat(gain.value)||0.15}; if(i>=0) presets[i]=obj; else presets.push(obj); save(); renderSlots(); });
  q('#clearPresets').addEventListener('click', ()=>{ if(confirm('Clear all presets?')){ presets=new Array(SLOTS).fill(null); save(); renderSlots(); } });

  // ---------- Device #2 (Mandala) ----------
  const mandala = {
    base: q('#mandalaBase'), set: q('#mandalaSet'), gain: q('#mandalaGain'), bpm: q('#mandalaBpm'),
    start: q('#mandalaStart'), stop: q('#mandalaStop'), pulse: q('#mandalaPulse'),
    canvas: q('#mandalaCanvas'), running:false, ringPhase:0, pulseAt:0, nodes:[], g:null
  };
  const chordSets={ sacred:[1,5/4,3/2,2], major:[1,5/4,3/2,15/8,2], minor:[1,6/5,3/2,9/5,2], pentatonic:[1,9/8,5/4,3/2,5/3] };
  function buildMandala(){ ensureAudio(); mandala.nodes.forEach(n=>{try{n.osc.stop()}catch{}; n.osc.disconnect(); n.g.disconnect();}); mandala.nodes=[];
    if(mandala.g){try{mandala.g.disconnect()}catch{}; mandala.g=null;}
    const g=ctx.createGain(); mandala.g=g; g.gain.value=parseFloat(mandala.gain.value)||0.12; g.connect(ctx.destination);
    const base=parseFloat(mandala.base.value)||432; const ratios=chordSets[mandala.set.value]||chordSets.sacred;
    ratios.forEach((r,i)=>{ const o=ctx.createOscillator(); o.type='sine'; o.frequency.value=base*r; const gg=ctx.createGain(); gg.gain.value=0.0001; o.connect(gg); gg.connect(g); o.start(); mandala.nodes.push({osc:o,g:gg,ratio:r,idx:i});});
  }
  function pulseMandala(dur=0.8){ if(!mandala.g||!mandala.nodes.length) return; const now=ctx.currentTime; mandala.nodes.forEach((n,i)=>{ const start=now+i*0.02; n.g.gain.cancelScheduledValues(0); n.g.gain.setValueAtTime(0.0001,start); n.g.gain.linearRampToValueAtTime(mandala.g.gain.value*1.8,start+0.04); n.g.gain.exponentialRampToValueAtTime(0.0001,start+dur);}); mandala.pulseAt=performance.now();}
  mandala.start.addEventListener('click', ()=>{ if(mandala.running) return; buildMandala(); mandala.running=true; animateMandala(); });
  mandala.stop.addEventListener('click', ()=>{ mandala.running=false; mandala.nodes.forEach(n=>{try{n.osc.stop()}catch{}; n.osc.disconnect(); n.g.disconnect();}); mandala.nodes=[]; if(mandala.g){try{mandala.g.disconnect()}catch{}; mandala.g=null;}});
  mandala.pulse.addEventListener('click', ()=>{ ensureAudio(); if(!mandala.nodes.length) buildMandala(); pulseMandala(); });
  mandala.gain.addEventListener('input', ()=>{ if(mandala.g) mandala.g.gain.value=parseFloat(mandala.gain.value)||0.12; });
  mandala.set.addEventListener('change', ()=>{ if(mandala.running) buildMandala(); });
  mandala.base.addEventListener('change', ()=>{ if(mandala.running) buildMandala(); });
  function maybeAutoPulse(){ if(!mandala.running||!mandala.g) return; const bpm=Math.max(20,Math.min(240,parseFloat(mandala.bpm.value)||60)); const iv=60000/bpm; const t=performance.now(); if(t-mandala.pulseAt>iv) pulseMandala(0.85); }
  function animateMandala(){ if(!mandala.running) return; const c=mandala.canvas, g=c.getContext('2d'); const w=c.width,h=c.height; g.clearRect(0,0,w,h); g.fillStyle='#0e1015'; g.fillRect(0,0,w,h);
    const cx=w/2, cy=h/2; const ratios=(chordSets[mandala.set.value]||chordSets.sacred); const max=ratios.length; const R=Math.min(w,h)*0.42; mandala.ringPhase+=0.01;
    ratios.forEach((r,i)=>{ const rad=(i+1)/max*R; const rot=mandala.ringPhase*r; const a=0.35+0.25*Math.sin((performance.now()/400)+i);
      g.strokeStyle=`rgba(142,227,161,${a})`; g.lineWidth=2; g.beginPath(); g.arc(cx,cy,rad,0,Math.PI*2); g.stroke();
      const x=cx+rad*Math.cos(rot), y=cy+rad*Math.sin(rot); g.fillStyle='rgba(200,255,210,0.9)'; g.beginPath(); g.arc(x,y,3,0,Math.PI*2); g.fill();
      g.fillStyle='#9aa1ac'; g.font='11px monospace'; g.fillText(`${r.toFixed(3)}×`, cx+rad+6, cy);
    });
    maybeAutoPulse(); requestAnimationFrame(animateMandala);
  }

  // ---------- Device #3 — Disk Decoder ----------
  const dd = {
    text: q('#ddText'), bits: q('#ddBits'),
    enc: q('#ddEncode'), dec: q('#ddDecode'), clear:q('#ddClear'), sample:q('#ddSample'),
    bpm: q('#ddBpm'), hz: q('#ddHz'), gain: q('#ddGain'),
    play: q('#ddPlay'), stop: q('#ddStop'),
    seq: null, playing: false, ticker: null
  };

  function cleanBits(s){ return (s||'').replace(/[^01]/g,''); }
  function toBitsFromAscii(str){
    return Array.from(str).map(ch => ch.charCodeAt(0).toString(2).padStart(8,'0')).join(' ');
  }
  function toAsciiFromBits(bits){
    const b = cleanBits(bits);
    const out = [];
    for (let i=0;i<b.length;i+=8){
      const byte = b.slice(i,i+8);
      if (byte.length<8) break;
      out.push(String.fromCharCode(parseInt(byte,2)));
    }
    return out.join('');
  }

  // Crabwood message (standard transcription)
  const CRABWOOD_ASCII =
`Beware the bearers of FALSE gifts and their BROKEN PROMISES.
Much PAIN but still time. BELIEVE.
There is GOOD out there.
We OPpose DECEPTION.
Conduit CLOSING (bell sound).`;

  dd.enc.addEventListener('click', ()=>{ dd.bits.value = toBitsFromAscii(dd.text.value||''); });
  dd.dec.addEventListener('click', ()=>{ dd.text.value = toAsciiFromBits(dd.bits.value||''); });
  dd.clear.addEventListener('click', ()=>{ dd.text.value=''; dd.bits.value=''; });
  dd.sample.addEventListener('click', ()=>{ dd.text.value = CRABWOOD_ASCII; dd.bits.value = toBitsFromAscii(CRABWOOD_ASCII); });

  // Bit player: “1” = tone on, “0” = rest; each bit = one beat at BPM
  let bitOsc=null, bitGain=null;
  function startPlayer(){
    ensureAudio();
    stopPlayer();
    const seq = cleanBits(dd.bits.value||'');
    if (!seq) return alert('No bits to play.');
    dd.seq = seq; dd.playing = true;
    bitGain = ctx.createGain(); bitGain.gain.value = parseFloat(dd.gain.value)||0.18; bitGain.connect(ctx.destination);
    bitOsc = ctx.createOscillator(); bitOsc.type='sine'; bitOsc.frequency.value = parseFloat(dd.hz.value)||432; bitOsc.connect(bitGain); bitOsc.start();
    const interval = 60000 / Math.max(20, Math.min(360, parseFloat(dd.bpm.value)||120));
    let i = 0;
    dd.ticker = setInterval(()=>{
      if (!dd.playing || i>=dd.seq.length){ stopPlayer(); return; }
      const bit = dd.seq[i++];
      bitGain.gain.setTargetAtTime(bit==='1' ? (parseFloat(dd.gain.value)||0.18) : 0.0001, ctx.currentTime, 0.01);
    }, interval);
  }
  function stopPlayer(){
    dd.playing = false;
    if (dd.ticker){ clearInterval(dd.ticker); dd.ticker=null; }
    try{ bitOsc && bitOsc.stop(); }catch{}; try{ bitOsc && bitOsc.disconnect(); }catch{};
    try{ bitGain && bitGain.disconnect(); }catch{};
    bitOsc = null; bitGain = null;
  }
  dd.play.addEventListener('click', startPlayer);
  dd.stop.addEventListener('click', stopPlayer);

  // ---------- Codex ----------
  const CODEX_KEY='asin.codex.v1'; const codexEditor=q('#codexEditor');
  codexEditor.value = localStorage.getItem(CODEX_KEY)||'';
  q('#codexSave').addEventListener('click', ()=>{ localStorage.setItem(CODEX_KEY, codexEditor.value); alert('Saved to local Codex.'); });
  q('#codexExport').addEventListener('click', ()=>{ const blob=new Blob([JSON.stringify({content:codexEditor.value, when:new Date().toISOString()},null,2)],{type:'application/json'}); const url=URL.createObjectURL(blob); const a=Object.assign(document.createElement('a'),{href:url,download:'ASIN_Codex.json'}); a.click(); URL.revokeObjectURL(url); });
  q('#codexImport').addEventListener('click', ()=>{ const i=document.createElement('input'); i.type='file'; i.accept='application/json';
    i.onchange=async()=>{ const f=i.files[0]; if(!f) return; const text=await f.text(); const data=JSON.parse(text); if(data?.content!=null){ codexEditor.value=data.content; localStorage.setItem(CODEX_KEY,data.content); alert('Imported.'); } else alert('Invalid codex file.'); }; i.click(); });

  // ---------- Wallet ----------
  const state=JSON.parse(localStorage.getItem('asin.wallet.v1')||'{"credits":0,"earned":0,"redeemed":0}');
  const $c=q('#credits'),$e=q('#earned'),$r=q('#redeemed'); const render=()=>{$c.textContent=state.credits;$e.textContent=state.earned;$r.textContent=state.redeemed;}; render();
  q('#buyCredits').addEventListener('click', ()=>{ const n=+prompt('Buy how many credits?','10')||0; state.credits+=n; localStorage.setItem('asin.wallet.v1',JSON.stringify(state)); render(); });
  q('#earnCredits').addEventListener('click', ()=>{ const n=+prompt('Earn how many credits?','1')||0; state.credits+=n; state.earned+=n; localStorage.setItem('asin.wallet.v1',JSON.stringify(state)); render(); });
  q('#redeemCredits').addEventListener('click', ()=>{ const n=+prompt('Redeem how many credits?','1')||0; if(n>state.credits) return alert('Not enough credits.'); state.credits-=n; state.redeemed+=n; localStorage.setItem('asin.wallet.v1',JSON.stringify(state)); render(); });

  // ---------- Donation QR (demo) ----------
  const btc = window.ASIN_BTC||''; const addr = document.getElementById('btcAddr'); if(addr) addr.textContent = btc;
  const qr = document.getElementById('qr');
  if (qr) {
    const g = qr.getContext('2d'); g.fillStyle='#0e1015'; g.fillRect(0,0,qr.width,qr.height); g.fillStyle='#fff';
    for (let y=0;y<21;y++){ for(let x=0;x<21;x++){ if((x*y+x+y)%7===0) g.fillRect(x*8+2,y*8+2,6,6); } }
    g.fillStyle='#9aa1ac'; g.font='10px monospace'; g.fillText('QR demo', 8, qr.height-8);
  }
  q('#playAddr')?.addEventListener('click', ()=>{ ensureAudio(); const now=ctx.currentTime; const g=ctx.createGain(); g.connect(ctx.destination); g.gain.setValueAtTime(0.0001,now); g.gain.linearRampToValueAtTime(0.2,now+0.02); g.gain.exponentialRampToValueAtTime(0.0001,now+1.0); const o=ctx.createOscillator(); o.type='square'; o.frequency.value=432; o.connect(g); o.start(now); o.stop(now+1.05); setTimeout(()=>g.disconnect(),1100); });
  q('#copyAddr')?.addEventListener('click', async ()=>{ await navigator.clipboard.writeText(btc); alert('Bitcoin address copied.'); });

  // ---------- Archive ----------
  const gDate=q('#gDate'), binOut=q('#binOut'), folderName=q('#folderName'), folderPreview=q('#folderPreview');
  gDate.valueAsDate = new Date();
  const toBinary = (n)=> (n>>>0).toString(2);
  const encodeDate = (d)=>{ const y=d.getFullYear(), m=d.getMonth()+1, day=d.getDate(); const y11=(y & ((1<<11)-1)), m4=(m & ((1<<4)-1)), d5=(day & ((1<<5)-1)); return `${toBinary(y11)}.${toBinary(m4)}.${toBinary(d5)}`; };
  q('#encode').addEventListener('click', ()=>{ const d=gDate.valueAsDate||new Date(); binOut.textContent = encodeDate(d); });
  q('#makeFolder').addEventListener('click', ()=>{ const d=gDate.valueAsDate||new Date(); const key=encodeDate(d); const name=(folderName.value||'ASIN_Item').replace(/\s+/g,'-'); const full=`${key}__${name}`; folderPreview.textContent=[full+'/', '  ├─ media/', '  ├─ notes/', '  ├─ device.json', '  └─ codex.json'].join('\n'); });
  q('#downloadState').addEventListener('click', ()=>{ const payload={ when:new Date().toISOString(), presets:JSON.parse(localStorage.getItem('asin.presets.v1')||'[]'), codex:localStorage.getItem('asin.codex.v1')||'', wallet:JSON.parse(localStorage.getItem('asin.wallet.v1')||'{"credits":0,"earned":0,"redeemed":0}') }; const blob=new Blob([JSON.stringify(payload,null,2)],{type:'application/json'}); const url=URL.createObjectURL(blob); const a=Object.assign(document.createElement('a'),{href:url,download:'ASIN_Bundle_State.json'}); a.click(); URL.revokeObjectURL(url); });
})();