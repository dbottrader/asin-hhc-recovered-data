/* SAFE SHOCK & AWE — 5D Pixelated Heart-Frequency Gate
   - Billions-like pixel field (thousands of micro-points per frame)
   - Heart-mandala emerges from pixel ocean (Flower-of-Life implied)
   - Breath + Spin + Intensity
   - 528 Hz tone (very low gain for safety)
   - Passage "Gate": long-press 8s while breathing to pass
*/

const canvas = document.getElementById('universe');
const ctx = canvas.getContext('2d', { alpha: true });

// HUD
const UI = {
  seed: document.getElementById('seed'),
  breath: document.getElementById('breath'),
  spin: document.getElementById('spin'),
  intensity: document.getElementById('intensity'),
  tone: document.getElementById('tone'),
  gate: document.getElementById('gate')
};

// Gate elements
const gateOverlay = document.getElementById('gateOverlay');
const closeGate = document.getElementById('closeGate');
const meterArc = document.getElementById('meterArc');
const meterText = document.getElementById('meterText');

// Canvas sizing
let W=0,H=0,DPR=Math.max(1,window.devicePixelRatio||1);
function resize(){
  W=canvas.clientWidth=window.innerWidth;
  H=canvas.clientHeight=window.innerHeight;
  canvas.width=W*DPR; canvas.height=H*DPR;
  ctx.setTransform(DPR,0,0,DPR,0,0);
}
resize(); addEventListener('resize', resize);

// Seeded RNG (xorshift32)
function makeRNG(seed){ let x=(seed>>>0)||1; return ()=>{ x^=x<<13; x^=x>>>17; x^=x<<5; return (x>>>0)/0xFFFFFFFF; }; }
let rng = makeRNG(parseInt(UI.seed.value||'369',10));
UI.seed.addEventListener('change', ()=> rng = makeRNG(parseInt(UI.seed.value||'369',10)));

// Color helpers
const C = { violet:'#a78bfa', turq:'#5eead4', rose:'#f5a3c7', gold:'#fde68a' };
function lerp(a,b,t){return a+(b-a)*t;}
function mix(a,b,t){ // mix hex colors
  const ah=parseInt(a.slice(1),16), bh=parseInt(b.slice(1),16);
  const ar=(ah>>16)&255, ag=(ah>>8)&255, ab=ah&255;
  const br=(bh>>16)&255, bg=(bh>>8)&255, bb=bh&255;
  const r=Math.round(lerp(ar,br,t)), g=Math.round(lerp(ag,bg,t)), b2=Math.round(lerp(ab,bb,t));
  return `rgb(${r},${g},${b2})`;
}

// Draw primitives
function dot(x,y,r, fill, a=1, glow=8){
  ctx.save();
  ctx.globalAlpha=a;
  ctx.shadowColor=fill; ctx.shadowBlur=glow;
  ctx.fillStyle=fill; ctx.beginPath(); ctx.arc(x,y,r,0,Math.PI*2); ctx.fill();
  ctx.restore();
}
function line(x1,y1,x2,y2, stroke, a=1, lw=1){
  ctx.save();
  ctx.globalAlpha=a; ctx.strokeStyle=stroke; ctx.lineWidth=lw;
  ctx.beginPath(); ctx.moveTo(x1,y1); ctx.lineTo(x2,y2); ctx.stroke(); ctx.restore();
}

// Pixel Ocean (billions effect)
const MAX_PX = 16000; // tens of thousands micro-points
const px = new Float32Array(MAX_PX*4); // x,y,phase,scale
function seedPixels(){
  for(let i=0;i<MAX_PX;i++){
    px[i*4+0] = rng()*W;
    px[i*4+1] = rng()*H;
    px[i*4+2] = rng()*Math.PI*2; // phase
    px[i*4+3] = 0.4 + rng()*0.9; // scale
  }
}
seedPixels();

// Mandala nodes (implied Flower of Life)
function mandalaPoints(cx,cy,baseR,rings){
  const pts=[{x:cx,y:cy}];
  for(let k=1;k<=rings;k++){
    const r=baseR*k, steps=6*k;
    for(let i=0;i<steps;i++){
      const a=i*(Math.PI/(3*k));
      pts.push({x:cx+r*Math.cos(a), y:cy+r*Math.sin(a)});
    }
  }
  return pts;
}

// Audio 528 Hz (safe gain)
let audio=null,osc=null,gain=null,playing=false;
UI.tone.addEventListener('click', ()=>{
  if(!audio){
    audio = new (window.AudioContext||window.webkitAudioContext)();
    osc = audio.createOscillator(); gain = audio.createGain();
    osc.type='sine'; osc.frequency.value=528;
    gain.gain.value=0.0; osc.connect(gain).connect(audio.destination); osc.start();
  }
  playing=!playing; UI.tone.textContent = playing? 'Stop 528 Hz' : 'Play 528 Hz';
  const target = playing? 0.06 : 0.0; // very gentle
  gain.gain.cancelScheduledValues(audio.currentTime);
  gain.gain.linearRampToValueAtTime(target, audio.currentTime+0.25);
});

// Animation
let running=true; canvas.addEventListener('click', ()=> running=!running);
let t0=performance.now();
function frame(now){ if(running) draw(now); requestAnimationFrame(frame); }
requestAnimationFrame(frame);

function draw(now){
  const t=(now-t0)/1000;
  ctx.clearRect(0,0,W,H);

  // cosmic background gradient
  const g=ctx.createRadialGradient(W*0.5,H*0.5,10, W*0.5,H*0.5, Math.max(W,H)*0.7);
  g.addColorStop(0,'rgba(94,234,212,0.08)');
  g.addColorStop(0.35,'rgba(167,139,250,0.08)');
  g.addColorStop(1,'rgba(0,0,0,0)');
  ctx.fillStyle='#02040a'; ctx.fillRect(0,0,W,H);
  ctx.globalCompositeOperation='lighter'; ctx.fillStyle=g; ctx.fillRect(0,0,W,H);
  ctx.globalCompositeOperation='source-over';

  const cx=W/2, cy=H/2;
  const breath = t*parseFloat(UI.breath.value);
  const spin = parseFloat(UI.spin.value);
  const intensity = parseFloat(UI.intensity.value);

  // Pixel ocean—soft flow (safe, no harsh strobe)
  for(let i=0;i<MAX_PX;i++){
    const idx=i*4;
    const x = px[idx+0], y = px[idx+1], ph = px[idx+2], sc = px[idx+3];
    const n = Math.sin(ph + t*0.6 + (x+y)*0.0008); // simple domain warp
    const a = 0.035 + 0.05*sc*intensity*(0.6+0.4*Math.sin(breath*2));
    const col = mix(C.violet, mix(C.rose, C.turq, (Math.sin(ph*3+t*0.3)+1)/2), (Math.sin(ph*2+breath)+1)/2);
    dot(x + 8*Math.sin((y*0.004)+t*0.3), y + 8*Math.cos((x*0.004)-t*0.3), 0.6 + 0.6*sc, col, a, 6);
  }

  // Mandala emergence (rotating heart field)
  ctx.save();
  ctx.translate(cx,cy); ctx.rotate(spin*t); ctx.translate(-cx,-cy);

  const baseR = Math.min(W,H)*0.115*(1+0.06*Math.sin(breath*2));
  const pts = mandalaPoints(cx,cy,baseR,5);
  for(let i=0;i<pts.length;i++){
    const p=pts[i], tt=i/pts.length;
    const alpha = 0.45 + 0.4*Math.sin(breath*2 + tt*12);
    const hue = mix(C.violet, C.turq, tt);
    // tiny heart-ish pulse via two offset dots
    dot(p.x-1.2, p.y, 1.2, hue, alpha*0.9, 14);
    dot(p.x+1.2, p.y, 1.2, mix(hue,C.gold,0.25), alpha*0.9, 14);
    // radial connective lines (safe opacity)
    if(i%3===0) line(p.x,p.y,cx,cy, mix(C.gold,C.rose,tt), 0.06+0.06*intensity, 0.7);
  }

  // nucleus
  dot(cx,cy, 5+2*Math.sin(breath*2), C.turq, 0.95, 26);

  // outer hush ring
  ctx.restore();
  ctx.globalAlpha=0.6;
  ctx.beginPath(); ctx.arc(cx,cy, Math.min(W,H)*0.46, 0, Math.PI*2);
  ctx.strokeStyle='rgba(167,139,250,0.10)'; ctx.lineWidth=0.6; ctx.stroke();
  ctx.globalAlpha=1;
}

// -------- Gate logic (press-and-hold to pass) ----------
let holdTimer=null, holdStart=0, held=false, progress=0;
const NEED=8000; // 8s

function openGate(){ gateOverlay.classList.remove('hidden'); progress=0; renderMeter(0); }
function closeGateFn(){ gateOverlay.classList.add('hidden'); cancelHold(); }

function startHold(){
  if(holdTimer) return;
  held=true; holdStart=performance.now();
  holdTimer = setInterval(()=>{
    const now=performance.now();
    progress = Math.min(1, (now-holdStart)/NEED);
    renderMeter(progress);
    if(progress>=1){ passGate(); }
  }, 50);
}
function cancelHold(){
  held=false; if(holdTimer){ clearInterval(holdTimer); holdTimer=null; }
  progress=0; renderMeter(0);
}

function renderMeter(p){
  const CIRC=2*Math.PI*52; // dash length matches CSS
  meterArc.style.strokeDasharray = `${CIRC}`;
  meterArc.style.strokeDashoffset = `${CIRC*(1-p)}`;
  meterText.textContent = Math.round(p*100)+'%';
}

function passGate(){
  cancelHold();
  // gentle “awe” bloom
  for(let k=0;k<800;k++){
    const x = (rng()*W)|0, y=(rng()*H)|0;
    dot(x,y, 1.2+1.6*rng(), mix(C.gold, C.rose, rng()), 0.25+0.5*rng(), 20);
  }
  // low chime using osc sweep (still safe)
  if(audio && gain){
    const now=audio.currentTime;
    const sweep=audio.createOscillator(), g2=audio.createGain();
    sweep.type='sine'; sweep.frequency.setValueAtTime(396, now);
    sweep.frequency.linearRampToValueAtTime(528, now+1.2);
    g2.gain.setValueAtTime(0.0, now);
    g2.gain.linearRampToValueAtTime(0.05, now+0.2);
    g2.gain.linearRampToValueAtTime(0.0, now+1.6);
    sweep.connect(g2).connect(audio.destination); sweep.start(); sweep.stop(now+1.7);
  }
  gateOverlay.querySelector('h2').textContent='You may pass';
  gateOverlay.querySelector('p').innerHTML='You faced yourself with breath and presence.<br>The web welcomes you.';
}

UI.gate.addEventListener('pointerdown', ()=>{ openGate(); startHold(); });
UI.gate.addEventListener('pointerup', cancelHold);
UI.gate.addEventListener('pointerleave', cancelHold);
gateOverlay.addEventListener('pointerdown', startHold);
gateOverlay.addEventListener('pointerup', cancelHold);
gateOverlay.addEventListener('pointerleave', cancelHold);
closeGate.addEventListener('click', closeGateFn);

// Mobile audio unlock
document.body.addEventListener('touchstart', ()=>{}, {passive:true});