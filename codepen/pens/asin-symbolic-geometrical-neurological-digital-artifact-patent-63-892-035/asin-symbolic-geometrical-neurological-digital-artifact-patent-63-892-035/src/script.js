// Codex Glyph — “528 Spiral Flower”

const canvas = document.getElementById('glyph');
const ctx = canvas.getContext('2d');

let W = 0, H = 0, DPR = window.devicePixelRatio || 1;
function resize() {
  W = window.innerWidth;
  H = window.innerHeight;
  canvas.width = W * DPR;
  canvas.height = H * DPR;
  ctx.setTransform(DPR, 0, 0, DPR, 0, 0);
}
resize();
window.addEventListener('resize', resize);

// seeded RNG
function makeRNG(seed) {
  let x = (seed >>> 0) || 1;
  return function() {
    x ^= x << 13; x ^= x >>> 17; x ^= x << 5;
    return (x >>> 0) / 0xFFFFFFFF;
  };
}

const UI = {
  seed: document.getElementById('seed'),
  breath: document.getElementById('breath'),
  spin: document.getElementById('spin'),
  reshuffle: document.getElementById('reshuffle'),
  tone: document.getElementById('tone'),
};

let rng = makeRNG(parseInt(UI.seed.value));
UI.reshuffle.onclick = () => { rng = makeRNG(parseInt(UI.seed.value)); };

function dot(x,y,r,fill,a=1,g=10){
  ctx.save();
  ctx.globalAlpha = a;
  ctx.shadowColor = fill;
  ctx.shadowBlur = g;
  ctx.fillStyle = fill;
  ctx.beginPath();
  ctx.arc(x,y,r,0,Math.PI*2);
  ctx.fill();
  ctx.restore();
}
function circle(x,y,r,col,a=1){
  ctx.save();
  ctx.globalAlpha=a;
  ctx.strokeStyle=col;
  ctx.shadowColor=col;
  ctx.shadowBlur=12;
  ctx.beginPath();
  ctx.arc(x,y,r,0,Math.PI*2);
  ctx.stroke();
  ctx.restore();
}

function flower(cx,cy,ringsize,rings,t){
  const pts=[{x:cx,y:cy}];
  for(let k=1;k<=rings;k++){
    const rad=ringsize*k;
    const steps=6*k;
    for(let i=0;i<steps;i++){
      const a=i*(Math.PI/(3*k));
      pts.push({x:cx+rad*Math.cos(a),y:cy+rad*Math.sin(a)});
    }
  }
  pts.forEach((p,i)=>{
    const c=i/pts.length<0.5?'#a78bfa':'#5eead4';
    const alpha=0.35+0.35*Math.sin(i*0.3+t*2);
    circle(p.x,p.y,ringsize,c,alpha);
  });
}

function spiral(cx,cy,baseR,arms,t){
  const phi=(1+Math.sqrt(5))/2;
  for(let k=0;k<arms;k++){
    let r=baseR*0.18, ang=(k/arms)*2*Math.PI+t*0.7;
    for(let i=0;i<180;i++){
      const x=cx+r*Math.cos(ang);
      const y=cy+r*Math.sin(ang);
      if(i%10===0) dot(x,y,1.4,'#fde68a',0.8,18);
      r*=1.008;
      ang+=(2*Math.PI)/phi;
    }
  }
}

let running=true;
canvas.onclick=()=>running=!running;

let audio,osc,gain,playing=false;
UI.tone.onclick=()=>{
  if(!audio){
    audio=new AudioContext();
    osc=audio.createOscillator();
    gain=audio.createGain();
    osc.frequency.value=528;
    osc.type='sine';
    osc.connect(gain).connect(audio.destination);
    gain.gain.value=0.0;
    osc.start();
  }
  playing=!playing;
  UI.tone.textContent=playing?'Stop 528 Hz':'Play 528 Hz';
  gain.gain.linearRampToValueAtTime(playing?0.08:0.0,audio.currentTime+0.2);
};

let t0=performance.now();
function loop(now){
  if(running) draw((now-t0)/1000);
  requestAnimationFrame(loop);
}
requestAnimationFrame(loop);

function draw(t){
  ctx.clearRect(0,0,W,H);
  const cx=W/2, cy=H/2;
  const breathe=t*parseFloat(UI.breath.value);
  const spin=parseFloat(UI.spin.value);

  ctx.save();
  ctx.translate(cx,cy);
  ctx.rotate(spin*t);
  ctx.translate(-cx,-cy);

  spiral(cx,cy,Math.min(W,H)*0.42,12,t);
  flower(cx,cy,Math.min(W,H)*0.11*(1+0.05*Math.sin(breathe*2)),4,breathe);

  dot(cx,cy,4+1.5*Math.sin(breathe*2),'#5eead4',0.95,20);
  circle(cx,cy,14+6*Math.sin(breathe*2),'#a78bfa',0.6);

  ctx.restore();
}