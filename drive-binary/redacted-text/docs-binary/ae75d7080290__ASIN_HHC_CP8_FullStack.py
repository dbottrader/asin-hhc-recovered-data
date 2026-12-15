"""
═══════════════════════════════════════════════════════════════════════════════
  ASIN-HHC ∿ CP8 Unified Bridge v2.2 — Full-Stack Payload
  Single-file deployment: backend API + interactive Codex Seal frontend
═══════════════════════════════════════════════════════════════════════════════
"""

from fastapi import FastAPI, HTTPException, BackgroundTasks, Request
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field
from typing import Dict, List, Optional, Any
from datetime import datetime
import hashlib
import json
import time
import math

app = FastAPI(title="ASIN-HHC ∿ CP8 Unified Bridge", version="2.2")

# ═══════════════════════════════════════════════════════════════════════════════
#  IN-MEMORY RUNTIME STATE
# ═══════════════════════════════════════════════════════════════════════════════
telemetry_buffer: List[dict] = []
ledger_state: Dict[str, Any] = {
    "epoch": 0,
    "merkle_root": "0" * 64,
    "last_pulse": datetime.utcnow().isoformat(),
    "harmonic_balance": 1.0
}
contract_registry: Dict[str, dict] = {}

# ═══════════════════════════════════════════════════════════════════════════════
#  PYDANTIC MODELS
# ═══════════════════════════════════════════════════════════════════════════════
class TelemetryPulse(BaseModel):
    node_id: str = Field(..., min_length=4)
    frequency: float = Field(..., ge=0.0)
    amplitude: float = Field(..., ge=0.0)
    phase: float = Field(default=0.0)
    payload: Optional[Dict] = None

class HarmonicContract(BaseModel):
    signer: str
    terms: Dict
    entropy: str = Field(..., min_length=16)
    ttl: int = Field(default=3600, ge=60)

class DecodeRequest(BaseModel):
    signal: List[float]
    modes: int = Field(default=3, ge=1, le=9)
    sample_rate: float = Field(default=44100.0)

# ═══════════════════════════════════════════════════════════════════════════════
#  BACKEND API ROUTES
# ═══════════════════════════════════════════════════════════════════════════════

@app.get("/heartbeat")
def read_heartbeat():
    """Core liveness probe."""
    return {
        "status": "alive",
        "source": "ASIN-HHC ∿ CP8",
        "epoch": ledger_state["epoch"],
        "timestamp": datetime.utcnow().isoformat()
    }

@app.get("/health")
def health_check():
    """Deep health + subsystem status."""
    return {
        "status": "healthy",
        "subsystems": {
            "telemetry": len(telemetry_buffer) < 10000,
            "ledger": ledger_state["harmonic_balance"] > 0,
            "contracts": len(contract_registry) < 100000
        },
        "ledger": {
            "epoch": ledger_state["epoch"],
            "merkle_root": ledger_state["merkle_root"][:16] + "...",
            "last_pulse": ledger_state["last_pulse"]
        },
        "timestamp": datetime.utcnow().isoformat()
    }

@app.post("/telemetry/pulse")
def post_telemetry(pulse: TelemetryPulse, background: BackgroundTasks):
    """Ingest a telemetry pulse from any node in the mesh."""
    entry = {
        "node_id": pulse.node_id,
        "frequency": pulse.frequency,
        "amplitude": pulse.amplitude,
        "phase": pulse.phase,
        "payload": pulse.payload,
        "received_at": datetime.utcnow().isoformat(),
        "hash": hashlib.sha256(
            f"{pulse.node_id}:{pulse.frequency}:{time.time()}".encode()
        ).hexdigest()[:16]
    }
    telemetry_buffer.append(entry)
    if len(telemetry_buffer) > 5000:
        background.add_task(lambda: telemetry_buffer.pop(0) if telemetry_buffer else None)
    return {"ack": True, "pulse_hash": entry["hash"], "buffer_depth": len(telemetry_buffer)}

@app.get("/telemetry/stream")
def get_telemetry(limit: int = 100):
    """Retrieve recent telemetry pulses."""
    return {
        "pulses": telemetry_buffer[-limit:],
        "total_recorded": len(telemetry_buffer)
    }

@app.post("/contract/forge")
def forge_contract(contract: HarmonicContract):
    """Forge a new Harmonic Contract Layer entry."""
    contract_id = hashlib.sha256(
        f"{contract.signer}:{contract.entropy}:{time.time()}".encode()
    ).hexdigest()
    record = {
        "id": contract_id,
        "signer": contract.signer,
        "terms": contract.terms,
        "entropy": contract.entropy,
        "ttl": contract.ttl,
        "forged_at": datetime.utcnow().isoformat(),
        "status": "active"
    }
    contract_registry[contract_id] = record
    return {"contract_id": contract_id, "status": "forged"}

@app.get("/contract/{contract_id}")
def get_contract(contract_id: str):
    """Retrieve contract by ID."""
    if contract_id not in contract_registry:
        raise HTTPException(status_code=404, detail="Contract not found")
    return contract_registry[contract_id]

@app.post("/ledger/pulse")
def ledger_pulse(background: BackgroundTasks):
    """Advance the ledger epoch and recalculate Merkle root."""
    global ledger_state
    ledger_state["epoch"] += 1
    ledger_state["last_pulse"] = datetime.utcnow().isoformat()
    hasher = hashlib.sha256()
    hasher.update(str(ledger_state["epoch"]).encode())
    hasher.update(json.dumps(telemetry_buffer[-10:], sort_keys=True).encode())
    hasher.update(str(len(contract_registry)).encode())
    ledger_state["merkle_root"] = hasher.hexdigest()
    return {
        "epoch": ledger_state["epoch"],
        "merkle_root": ledger_state["merkle_root"],
        "harmonic_balance": ledger_state["harmonic_balance"]
    }

@app.get("/ledger/state")
def get_ledger():
    """Current canonical ledger state."""
    return ledger_state

@app.post("/decode/harmonic")
def decode_harmonic(req: DecodeRequest):
    """Run a basic harmonic decomposition on a signal vector."""
    if len(req.signal) < 2:
        raise HTTPException(status_code=400, detail="Signal too short")
    n = len(req.signal)
    spectrum = []
    for k in range(1, min(req.modes + 1, n // 2)):
        real = sum(req.signal[i] * math.cos(2 * math.pi * k * i / n) for i in range(n))
        imag = sum(req.signal[i] * math.sin(2 * math.pi * k * i / n) for i in range(n))
        mag = math.sqrt(real**2 + imag**2) / n
        spectrum.append({"mode": k, "magnitude": round(mag, 6)})
    spectrum.sort(key=lambda x: x["magnitude"], reverse=True)
    return {
        "modes_analyzed": req.modes,
        "dominant": spectrum[0] if spectrum else None,
        "spectrum": spectrum,
        "sample_rate": req.sample_rate
    }

# ═══════════════════════════════════════════════════════════════════════════════
#  FRONTEND — Interactive Codex Seal / Flower of Life
# ═══════════════════════════════════════════════════════════════════════════════

HTML_PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>ASIN-HHC ∿ CP8 Codex Seal</title>
<style>
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:'Segoe UI',system-ui,sans-serif;background:linear-gradient(135deg,#0a0a1a 0%,#1a1a2e 50%,#0f0f23 100%);min-height:100vh;color:#e0e0ff;padding:24px}
.container{max-width:1200px;margin:0 auto}
header{text-align:center;margin-bottom:28px}
h1{font-size:2.2rem;margin:0;background:linear-gradient(90deg,#a78bfa,#60a5fa,#34d399);-webkit-background-clip:text;-webkit-text-fill-color:transparent;font-weight:700;letter-spacing:2px}
.sub{color:#8892b0;margin-top:8px;font-size:0.95rem}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:20px}
@media(max-width:900px){.grid{grid-template-columns:1fr}}
.card{background:rgba(255,255,255,0.03);border:1px solid rgba(255,255,255,0.08);border-radius:16px;padding:20px;backdrop-filter:blur(10px)}
.card h3{margin:0 0 16px 0;font-size:1.1rem;display:flex;align-items:center;gap:8px}
.purple{color:#a78bfa;border-color:rgba(167,139,250,0.15)}
.green{color:#34d399;border-color:rgba(52,211,153,0.15)}
.blue{color:#60a5fa;border-color:rgba(96,165,250,0.15)}
.pink{color:#f472b6;border-color:rgba(244,114,182,0.15)}
.gold{color:#fbbf24;border-color:rgba(251,191,36,0.15)}

#fol-svg{width:100%;max-width:400px;display:block;margin:0 auto}
.fol-circle{transition:all 0.3s ease;cursor:pointer}
#mode-info{margin-top:16px;padding:12px;background:rgba(0,0,0,0.3);border-radius:10px;border-left:3px solid #a78bfa;min-height:60px;font-size:0.85rem}
.codex{font-size:0.82rem;line-height:1.7;color:#ccd6f6;font-style:italic;border-left:2px solid rgba(52,211,153,0.3);padding-left:14px}
.codex strong{color:#34d399}
.codex .asin{color:#a78bfa}
.hash-box{display:block;background:rgba(0,0,0,0.4);padding:8px 10px;border-radius:6px;font-size:0.7rem;word-break:break-all;font-family:'SF Mono',monospace;margin-top:4px}
.badge{background:rgba(167,139,250,0.2);color:#a78bfa;padding:2px 8px;border-radius:4px;font-size:0.7rem;font-weight:600}
.mode-grid{display:grid;grid-template-columns:repeat(9,1fr);gap:10px;margin-top:12px}
@media(max-width:700px){.mode-grid{grid-template-columns:repeat(5,1fr)}}
.mode-card{background:rgba(0,0,0,0.3);border:1px solid rgba(255,255,255,0.08);border-radius:10px;padding:10px;text-align:center;cursor:pointer;transition:all 0.2s ease}
.mode-card:hover{transform:translateY(-2px)}
.mode-dot{width:28px;height:28px;border-radius:50%;display:flex;align-items:center;justify-content:center;margin:0 auto 6px;font-weight:bold;font-size:0.8rem}
.mode-name{font-size:0.7rem;color:#e0e0ff;font-weight:600}
.mode-tag{font-size:0.6rem;color:#8892b0;margin-top:2px}
.source-link{color:#60a5fa;text-decoration:none;font-size:0.8rem;word-break:break-all}
.source-link:hover{text-decoration:underline}
.api-list{font-size:0.8rem;color:#8892b0;margin-top:8px}
.api-list code{color:#a78bfa;background:rgba(0,0,0,0.3);padding:2px 6px;border-radius:4px;font-size:0.75rem}
</style>
</head>
<body>
<div class="container">
  <header>
    <h1>⚛ ASIN-HHC ∿ CP8 CODEX SEAL</h1>
    <p class="sub">Flower of Life · Harmonic Lattice · Verified Hashes · Unified Bridge v2.2</p>
  </header>

  <div class="grid">
    <!-- LEFT: Interactive Flower of Life -->
    <div class="card purple">
      <h3><span>🌸</span> Interactive Flower of Life — 19 Circles</h3>
      <svg id="fol-svg" viewBox="-220 -220 440 440">
        <defs>
          <radialGradient id="glow" cx="50%" cy="50%" r="50%">
            <stop offset="0%" stop-color="rgba(167,139,250,0.3)"/>
            <stop offset="100%" stop-color="rgba(167,139,250,0)"/>
          </radialGradient>
        </defs>
        <g id="fol-circles"></g>
        <g id="fol-nodes"></g>
      </svg>
      <div id="mode-info">
        <p style="color:#8892b0">Click any circle to activate its harmonic mode. Center = Source · Ring 1 = Modes 1–6 · Ring 2 = Modes 7–12 · Ring 3 = Modes 13–19</p>
      </div>
    </div>

    <!-- RIGHT COLUMN -->
    <div style="display:flex;flex-direction:column;gap:16px">
      <!-- Codex Seal -->
      <div class="card green">
        <h3><span>📜</span> Codex Seal</h3>
        <div class="codex">
          <p style="margin-bottom:8px"><strong>Purpose in Harmony</strong></p>
          <p style="margin-bottom:8px">Form From the Seed to the Stars, this Work is formed. We create as One, delivering light in many vessels. We harmonize services, technologies, and goods as chords in a greater song.</p>
          <p style="margin-bottom:8px">Each act uplifts the individual, the circle, and the whole. So flows the lattice of <span class="asin">ASIN</span>: balance, equality, love, light.</p>
          <p>Thus the trunk is planted, and all branches may grow eternal, in every lawful path of harmony permitted under Heaven and Earth.</p>
        </div>
      </div>

      <!-- Cryptographic Anchors -->
      <div class="card blue">
        <h3><span>🔐</span> Cryptographic Anchors</h3>
        <div style="margin-bottom:12px">
          <div style="display:flex;align-items:center;gap:8px;margin-bottom:4px">
            <span class="badge">SHA-256</span>
            <span style="color:#8892b0;font-size:0.7rem">(labeled "sha56" in image — 64 hex chars)</span>
          </div>
          <code class="hash-box" style="color:#a78bfa">5093ecc1ff68c9a811f0084cce24243c3952629016853501ba213d255a9b7497</code>
        </div>
        <div>
          <div style="display:flex;align-items:center;gap:8px;margin-bottom:4px">
            <span class="badge" style="background:rgba(96,165,250,0.2);color:#60a5fa">SHA-512</span>
            <span style="color:#8892b0;font-size:0.7rem">(labeled "sha12" in image — 128 hex chars)</span>
          </div>
          <code class="hash-box" style="color:#60a5fa">a49d5b6f8e9066e7d492dbf76ea0095ffc975f72e0282e81fcf064a058feeb22aaf5ef1adac30e761a0fc365c0f19c60cb35a6bf51180183c5ea83f27290352d</code>
        </div>
      </div>

      <!-- Source -->
      <div class="card pink">
        <h3><span>🔗</span> Source Reference</h3>
        <a class="source-link" href="https://flower-of-life.net/wp-content/uploads/2016/11/Flower-of-Life-PDF.jpg" target="_blank">flower-of-life.net/wp-content/uploads/2016/11/Flower-of-Life-PDF.jpg</a>
        <p style="margin-top:8px;color:#8892b0;font-size:0.75rem">The Flower of Life is an ancient geometric pattern of 19 overlapping circles, representing the fundamental forms of space and time.</p>
      </div>
    </div>
  </div>

  <!-- API Endpoints -->
  <div class="card" style="margin-top:20px">
    <h3 class="gold"><span>⚡</span> ASIN-HHC ∿ CP8 Bridge API Endpoints</h3>
    <div class="api-list">
      <code>GET  /heartbeat</code> — Liveness probe &nbsp;|&nbsp;
      <code>GET  /health</code> — Deep health check &nbsp;|&nbsp;
      <code>POST /telemetry/pulse</code> — Ingest node pulse &nbsp;|&nbsp;
      <code>GET  /telemetry/stream</code> — Retrieve pulses &nbsp;|&nbsp;
      <code>POST /contract/forge</code> — Forge contract &nbsp;|&nbsp;
      <code>GET  /contract/{id}</code> — Get contract &nbsp;|&nbsp;
      <code>POST /ledger/pulse</code> — Advance epoch &nbsp;|&nbsp;
      <code>GET  /ledger/state</code> — Ledger snapshot &nbsp;|&nbsp;
      <code>POST /decode/harmonic</code> — Signal decomposition
    </div>
  </div>

  <!-- Harmonic Mode Legend -->
  <div class="card" style="margin-top:20px">
    <h3 class="gold"><span>⚡</span> ASIN-HHC Harmonic Mode Map</h3>
    <div class="mode-grid" id="mode-grid"></div>
  </div>
</div>

<script>
(function(){
  const R=60;
  const centers=[{x:0,y:0,ring:0,mode:0}];
  for(let i=0;i<6;i++){const a=(i*60-90)*Math.PI/180;centers.push({x:Math.cos(a)*R,y:Math.sin(a)*R,ring:1,mode:i+1})}
  for(let i=0;i<6;i++){const a=(i*60-60)*Math.PI/180;centers.push({x:Math.cos(a)*R*Math.sqrt(3),y:Math.sin(a)*R*Math.sqrt(3),ring:2,mode:i+7})}
  for(let i=0;i<6;i++){const a=(i*60-90)*Math.PI/180;centers.push({x:Math.cos(a)*R*2,y:Math.sin(a)*R*2,ring:3,mode:i+13})}

  const names=["Source","Unity","Duality","Trinity","Foundation","Human","Cosmic","Octave","Resonance","Completion","Gate","Void","Return","Expansion","Contraction","Balance","Flow","Light","Eternal"];
  const colors=["#fbbf24","#f87171","#fb923c","#fbbf24","#a3e635","#34d399","#22d3ee","#60a5fa","#818cf8","#a78bfa","#c084fc","#e879f9","#f472b6","#fb7185","#fca5a5","#fdba74","#fcd34d","#bef264","#6ee7b7"];
  const descs=[
    "The seed point. All harmonic series originate here. Frequency = 0 Hz (DC offset). The stillness before vibration.",
    "First harmonic. Fundamental unity. The single vessel containing all potential. f₁ = base frequency.",
    "Duality and opposition. The first overtone creates interference pattern. Beat frequency emerges.",
    "Trinity — stable chord. Three-phase harmony. First non-degenerate polygon (triangle).",
    "Foundation — square/earth. Four-fold symmetry. Cardinal directions. Base of the lattice.",
    "Human — pentatonic. The five tones. Microcosm. Resonates with biological rhythms.",
    "Cosmic — hexagon. Six-fold symmetry of the Flower. First complete ring. Cellular structure.",
    "Octave — doubling. Return to root at higher order. The musical cycle completes.",
    "Resonance — ASIN-HHC CP8 primary decode mode. Nine is the celestial gate. 3². Completion of the trinity squared.",
    "Completion — decimal base. Manifestation in physical realm. Ten sefirot.",
    "Gate — transition point. Eleven is the portal between cycles. Master number.",
    "Void — the space between. Twelve tones of the chromatic scale. Zodiacal completion.",
    "Return — Fibonacci convergence. Golden ratio proximity. Spiral back to source.",
    "Expansion — outward breath. The lattice grows. New branches form.",
    "Contraction — inward breath. Gathering energy. Preparation for next pulse.",
    "Balance — equilibrium point. All forces cancel. Perfect stillness in motion.",
    "Flow — the Tao. No resistance. Water finds its level. ASIN current.",
    "Light — electromagnetic carrier. Photon ring. Information without mass.",
    "Eternal — outside time. The 19th circle closes the pattern. Omega point."
  ];

  const cg=document.getElementById('fol-circles');
  const ng=document.getElementById('fol-nodes');
  const mi=document.getElementById('mode-info');
  const mg=document.getElementById('mode-grid');

  centers.forEach((c,idx)=>{
    const circ=document.createElementNS("http://www.w3.org/2000/svg","circle");
    circ.setAttribute("cx",c.x);circ.setAttribute("cy",c.y);circ.setAttribute("r",R);
    circ.setAttribute("fill","none");circ.setAttribute("stroke",colors[idx]);circ.setAttribute("stroke-width","1.5");circ.setAttribute("stroke-opacity","0.4");
    circ.setAttribute("class","fol-circle");circ.setAttribute("data-idx",idx);
    circ.style.cursor="pointer";
    circ.addEventListener('mouseenter',()=>{if(!circ.classList.contains('active')){circ.setAttribute("stroke-width","3");circ.setAttribute("stroke-opacity","1");circ.setAttribute("fill",colors[idx]+"15");}});
    circ.addEventListener('mouseleave',()=>{if(!circ.classList.contains('active')){circ.setAttribute("stroke-width","1.5");circ.setAttribute("stroke-opacity","0.4");circ.setAttribute("fill","none");}});
    circ.addEventListener('click',()=>activate(idx));
    cg.appendChild(circ);

    const dot=document.createElementNS("http://www.w3.org/2000/svg","circle");
    dot.setAttribute("cx",c.x);dot.setAttribute("cy",c.y);dot.setAttribute("r",c.ring===0?6:4);
    dot.setAttribute("fill",colors[idx]);dot.setAttribute("fill-opacity","0.8");
    ng.appendChild(dot);

    if(c.mode<=9){
      const t=document.createElementNS("http://www.w3.org/2000/svg","text");
      t.setAttribute("x",c.x);t.setAttribute("y",c.y+4);t.setAttribute("text-anchor","middle");
      t.setAttribute("fill","#fff");t.setAttribute("font-size","10");t.setAttribute("font-weight","bold");t.setAttribute("pointer-events","none");
      t.textContent=c.mode;ng.appendChild(t);
    }
  });

  function activate(idx){
    document.querySelectorAll('.fol-circle').forEach(c=>{c.classList.remove('active');c.setAttribute("stroke-width","1.5");c.setAttribute("stroke-opacity","0.4");c.setAttribute("fill","none");});
    const c=centers[idx];
    const circ=document.querySelector('.fol-circle[data-idx="'+idx+'"]');
    circ.classList.add('active');
    circ.setAttribute("stroke-width","3");circ.setAttribute("stroke-opacity","1");circ.setAttribute("fill",colors[idx]+"25");
    const ring=c.ring===0?"Source (Center)":c.ring===1?"Inner Ring":c.ring===2?"Middle Ring":"Outer Ring";
    const asin=c.mode<=9?'<span style="color:#fbbf24">ASIN-HHC Mode '+c.mode+'</span>':'<span style="color:#8892b0">Extended Mode '+c.mode+'</span>';
    mi.innerHTML='<div style="display:flex;align-items:center;gap:12px;margin-bottom:8px"><div style="width:32px;height:32px;border-radius:50%;background:'+colors[idx]+'30;border:2px solid '+colors[idx]+';display:flex;align-items:center;justify-content:center;color:'+colors[idx]+';font-weight:bold;font-size:0.9rem">'+c.mode+'</div><div><div style="font-weight:600;color:#e0e0ff;font-size:0.95rem">'+names[idx]+'</div><div style="font-size:0.75rem;color:#8892b0">'+ring+' · '+asin+'</div></div></div><div style="font-size:0.8rem;color:#ccd6f6;line-height:1.5">'+descs[idx]+'</div>';
    document.querySelectorAll('.mode-card').forEach(card=>card.style.borderColor='rgba(255,255,255,0.08)');
    const card=document.getElementById('mc-'+idx);if(card)card.style.borderColor=colors[idx];
  }

  for(let i=0;i<19;i++){
    const card=document.createElement('div');card.id='mc-'+i;card.className='mode-card';
    card.innerHTML='<div class="mode-dot" style="background:'+colors[i]+'20;border:1.5px solid '+colors[i]+';color:'+colors[i]+'">'+i+'</div><div class="mode-name">'+names[i]+'</div><div class="mode-tag">'+(i<=9?'ASIN Mode':'Extended')+'</div>';
    card.addEventListener('click',()=>activate(i));
    card.addEventListener('mouseenter',()=>card.style.background=colors[i]+'15');
    card.addEventListener('mouseleave',()=>card.style.background='rgba(0,0,0,0.3)');
    mg.appendChild(card);
  }

  setTimeout(()=>activate(0),400);
})();
</script>
</body>
</html>"""

@app.get("/", response_class=HTMLResponse)
def serve_frontend():
    """Serve the interactive Codex Seal frontend."""
    return HTMLResponse(content=HTML_PAGE)

# ═══════════════════════════════════════════════════════════════════════════════
#  RUN
# ═══════════════════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
