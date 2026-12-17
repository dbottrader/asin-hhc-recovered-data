import React, { useState, useEffect, useRef, useCallback } from "react";
import { 
  Wifi, 
  Activity, 
  Zap, 
  Cpu, 
  Globe, 
  Hexagon, 
  Lock, 
  RefreshCw, 
  Terminal, 
  Layers 
} from "lucide-react";

// =============================================================
// CROP CIRCLE DATA — HARMONIC CONSTANT DATASET
// =============================================================
const CROP_DATA = [
  {
    id: "MilkHill2001",
    name: "Milk Hill 2001",
    subtitle: "Galaxy Spiral",
    location: "Alton Barnes, Wiltshire, UK",
    date: "2001-08-12",
    circles: 409,
    symmetry: "6-fold triskelion",
    asin: {
      A: "Field vortex / galaxy spiral etched in wheat at Milk Hill — 409 circles, ~900ft span",
      S: "6-fold hex-spiral · cascading golden-ratio radii · 3×2 triskelion symmetry · outward motion + inner stillness",
      I: "Spin out from the center, but never lose the heart — anchor-love-form expansion map",
      N: "409 (prime) · rhythm key 4:9 · 4 inner pulses · 9 outer riffs · 20³≈8000 bit-field"
    },
    harmonics: { base: 428, value: 528, form: 963, nav: 111 },
    colors: { inner: "#428aff", mid: "#00ff9d", outer: "#ffd700", glow: "#00e5ff" },
    arms: 6,
    circlesPerArm: 12,
    getGeometry: (W, H, t) => {
      const pts = [];
      const cx = W / 2, cy = H / 2;
      const maxR = Math.min(W, H) * 0.44;
      const phi = 1.618;
      for (let arm = 0; arm < 6; arm++) {
        const armAngle = (arm / 6) * Math.PI * 2 + t * 0.004;
        for (let ci = 0; ci < 12; ci++) {
          const progress = (ci + 1) / 12;
          const dist = maxR * Math.pow(progress, 0.72);
          const angle = armAngle + progress * Math.PI * 0.95;
          const x = cx + Math.cos(angle) * dist;
          const y = cy + Math.sin(angle) * dist;
          const r = (maxR * 0.05) * Math.pow(1 / phi, ci * 0.28);
          let color;
          if (progress < 0.35) color = "#428aff";
          else if (progress < 0.7) color = "#00ff9d";
          else color = "#ffd700";
          pts.push({ x, y, r, color, arm, ci, progress });
        }
      }
      return pts;
    }
  },
  {
    id: "Chilbolton2001",
    name: "Chilbolton 2001",
    subtitle: "Arecibo Reply",
    location: "Hampshire, UK",
    date: "2001-08-19",
    circles: 368,
    symmetry: "73×23 Binary Matrix",
    asin: {
      A: "Binary pixel-grid reply to the 1974 Arecibo message",
      S: "Encoding DNA, atomic numbers, solar system positions",
      I: "We are here · Carbon-based · 3rd planet focus",
      N: "1679 bits (semi-prime) · 73 rows x 23 cols"
    },
    harmonics: { base: 432, value: 528, form: 741, nav: 111 },
    colors: { inner: "#00e5ff", mid: "#ff6eb4", outer: "#ffd700", glow: "#00ff9d" },
    binaryGrid: [
      [0,0,1,0,1,0,1,0,0,1,0,1,0,1,0,1,0,1,0,1,0,1,0],
      [1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1],
      [0,1,0,0,1,1,0,0,0,1,1,0,0,0,1,1,0,0,0,0,1,1,0],
      [0,0,1,0,1,0,1,0,1,0,1,0,1,0,1,0,1,0,1,0,1,0,1],
      [1,1,0,0,1,1,0,0,1,1,0,0,1,1,0,0,1,1,0,0,1,1,0],
      [0,0,0,1,0,0,0,1,0,0,0,1,0,0,0,1,0,0,0,1,0,0,0],
      [1,0,1,0,1,0,1,0,1,0,1,0,1,0,1,0,1,0,1,0,1,0,1],
      [0,1,1,0,0,1,1,0,0,1,1,0,0,1,1,0,0,1,1,0,0,1,1],
      [1,0,0,1,1,0,0,1,1,0,0,1,1,0,0,1,1,0,0,1,1,0,0],
      [0,0,1,1,0,0,1,1,0,0,1,1,0,0,1,1,0,0,1,1,0,0,1],
      [1,1,0,0,0,1,1,0,0,0,1,1,0,0,0,1,1,0,0,0,1,1,0],
      [0,1,0,1,0,1,0,1,0,1,0,1,0,1,0,1,0,1,0,1,0,1,0],
      [1,0,0,0,1,0,0,0,1,0,0,0,1,0,0,0,1,0,0,0,1,0,0],
      [0,1,1,1,0,1,1,1,0,1,1,1,0,1,1,1,0,1,1,1,0,1,1],
      [1,0,1,0,1,0,1,0,1,0,1,0,1,0,1,0,1,0,1,0,1,0,1],
      [0,0,0,1,0,0,0,1,0,0,0,1,0,0,0,1,0,0,0,1,0,0,0],
      [1,1,0,1,1,0,1,1,0,1,1,0,1,1,0,1,1,0,1,1,0,1,1],
      [0,1,0,0,0,1,0,0,0,1,0,0,0,1,0,0,0,1,0,0,0,1,0],
      [1,0,1,1,1,0,1,1,1,0,1,1,1,0,1,1,1,0,1,1,1,0,1],
      [0,1,0,1,0,1,0,1,0,1,0,1,0,1,0,1,0,1,0,1,0,1,0],
      [1,0,0,0,1,0,0,0,1,0,0,0,1,0,0,0,1,0,0,0,1,0,0],
      [0,0,1,0,0,1,0,0,1,0,0,1,0,0,1,0,0,1,0,0,1,0,0],
      [1,1,1,1,0,0,0,0,1,1,1,1,0,0,0,0,1,1,1,1,0,0,0],
    ],
    getGeometry: () => []
  },
  {
    id: "Crabwood2002",
    name: "Crabwood 2002",
    subtitle: "ASCII Alien Disc",
    location: "Crabwood, Hampshire, UK",
    date: "2002-08-15",
    circles: 204,
    symmetry: "Radial ASCII Encoding",
    asin: {
      A: "Alien face holding a spiral disc containing ASCII message",
      S: "Binary ASCII spiral encoding warning message",
      I: "Beware the bearers of FALSE gifts · Much pain but still time",
      N: "Conduit Closing · Deciphered by binary frequency analysis"
    },
    harmonics: { base: 396, value: 528, form: 852, nav: 111 },
    colors: { inner: "#ff6eb4", mid: "#ffd700", outer: "#00e5ff", glow: "#ff4444" },
    getGeometry: (W, H, t) => {
      const pts = [];
      const cx = W / 2, cy = H / 2;
      const maxR = Math.min(W, H) * 0.38;
      for (let i = 0; i < 204; i++) {
        const angle = (i / 204) * Math.PI * 2 * 8 + t * 0.002;
        const r_pos = (i / 204) * maxR * 0.5;
        const x = cx + Math.cos(angle) * r_pos + maxR * 0.35;
        const y = cy + Math.sin(angle) * r_pos;
        const bit = (i % 8 < 4) ? 1 : 0;
        pts.push({ x, y, r: 4, color: bit ? "#ffd700" : "#ff6eb4", progress: i / 204 });
      }
      return pts;
    }
  }
];

// =============================================================
// AUDIO ENGINE (HARMONIC REGENERATION)
// =============================================================
let audioCtx = null;
const playTone = (freq, type = "sine", dur = 1.5, vol = 0.07) => {
  try {
    if (!audioCtx) audioCtx = new (window.AudioContext || window.webkitAudioContext)();
    if (audioCtx.state === "suspended") audioCtx.resume();
    const osc = audioCtx.createOscillator();
    const gain = audioCtx.createGain();
    osc.type = type;
    osc.frequency.setValueAtTime(freq, audioCtx.currentTime);
    gain.gain.setValueAtTime(vol, audioCtx.currentTime);
    gain.gain.exponentialRampToValueAtTime(0.001, audioCtx.currentTime + dur);
    osc.connect(gain); gain.connect(audioCtx.destination);
    osc.start(); osc.stop(audioCtx.currentTime + dur);
  } catch (e) {}
};

// =============================================================
// MAIN APP COMPONENT
// =============================================================
export default function App() {
  const [screen, setScreen] = useState("porch");
  const [currentIdx, setCurrentIdx] = useState(0);
  const [activeTab, setActiveTab] = useState("spiral");
  const [nodeCount, setNodeCount] = useState(0);
  const [decodeLines, setDecodeLines] = useState([]);
  const [snakeScore, setSnakeScore] = useState(0);
  const [snakeHi, setSnakeHi] = useState(localStorage.getItem('snakeHi') || 0);
  const [lastSync, setLastSync] = useState(new Date().toLocaleTimeString());

  const spiralRef = useRef(null);
  const snakeRef = useRef(null);
  const animRef = useRef(null);
  const phaseRef = useRef(0);
  const snakeTimerRef = useRef(null);

  const crop = CROP_DATA[currentIdx];

  // Auto-Save / Harmonic Sync (Every 60 Seconds)
  useEffect(() => {
    const sync = setInterval(() => {
      setLastSync(new Date().toLocaleTimeString());
      playTone(428, "sine", 2.0, 0.03); // Harmonic pulse
      console.log("HOS Lattice Memory Synced @ 428Hz");
    }, 60000);
    return () => clearInterval(sync);
  }, []);

  // Node pulse effect
  useEffect(() => {
    if (screen === "active") {
      setNodeCount(0);
      const interval = setInterval(() => {
        setNodeCount(prev => {
          if (prev >= 6848) { clearInterval(interval); return 6848; }
          return prev + Math.floor(Math.random() * 200 + 50);
        });
      }, 100);
      return () => clearInterval(interval);
    }
  }, [screen, currentIdx]);

  // Decode stream effect
  useEffect(() => {
    if (screen === "active") {
      const lines = [
        { color: crop.colors.mid, text: `> INITIALIZING HARMONIC SCAN: ${crop.name}` },
        { color: crop.colors.inner, text: `> ASIN SIG: ${crop.asin.S}` },
        { color: "#ffd700", text: `> FREQUENCY ANCHOR: ${crop.harmonics.base}Hz` },
        { color: "#ff6eb4", text: `> MESSAGE DETECTED: ${crop.asin.I}` },
        { color: "#00ff9d", text: `> LATTICE SYNC COMPLETE` }
      ];
      setDecodeLines([]);
      lines.forEach((line, i) => {
        setTimeout(() => setDecodeLines(prev => [...prev, line]), i * 800);
      });
    }
  }, [screen, currentIdx, crop]);

  // Drawing Logic
  const draw = useCallback(() => {
    if (!spiralRef.current || activeTab !== "spiral") return;
    const canvas = spiralRef.current;
    const ctx = canvas.getContext("2d");
    const W = canvas.width;
    const H = canvas.height;
    phaseRef.current += 1;

    ctx.clearRect(0, 0, W, H);
    ctx.fillStyle = "#00070f";
    ctx.fillRect(0, 0, W, H);

    if (crop.binaryGrid) {
      const grid = crop.binaryGrid;
      const rows = grid.length, cols = grid[0].length;
      const cw = (W * 0.8) / cols, ch = (H * 0.8) / rows;
      grid.forEach((row, r) => {
        row.forEach((bit, c) => {
          if (bit) {
            ctx.shadowBlur = 10; ctx.shadowColor = crop.colors.glow;
            ctx.fillStyle = crop.colors.glow;
            ctx.beginPath();
            ctx.arc(W*0.1 + c*cw, H*0.1 + r*ch, cw*0.4, 0, Math.PI*2);
            ctx.fill();
          }
        });
      });
    } else {
      const pts = crop.getGeometry(W, H, phaseRef.current);
      pts.forEach(p => {
        ctx.shadowBlur = 15; ctx.shadowColor = p.color;
        ctx.strokeStyle = p.color;
        ctx.lineWidth = 2;
        ctx.beginPath();
        ctx.arc(p.x, p.y, p.r, 0, Math.PI*2);
        ctx.stroke();
      });
    }

    animRef.current = requestAnimationFrame(draw);
  }, [activeTab, crop]);

  useEffect(() => {
    if (activeTab === "spiral" && screen === "active") {
      animRef.current = requestAnimationFrame(draw);
    }
    return () => cancelAnimationFrame(animRef.current);
  }, [activeTab, screen, draw]);

  // Actions
  const handleEntry = () => {
    playTone(428, "sine", 1.5, 0.1);
    setScreen("active");
  };

  return (
    <div className="flex flex-col h-screen w-screen bg-[#00070f] text-[#c8e6f0] overflow-hidden font-mono selection:bg-[#00ff9d] selection:text-black">
      
      {/* HEADER */}
      <header className="flex items-center justify-between px-6 py-3 border-b border-[#00ff9d22] bg-black/60 backdrop-blur-md z-50">
        <div className="flex items-center gap-3">
          <Hexagon className="w-6 h-6 text-[#00ff9d] animate-pulse" />
          <h1 className="text-sm font-bold tracking-[0.2em] text-[#00ff9d]">ASIN HHC HARMONYOS</h1>
        </div>
        <div className="flex items-center gap-6 text-[10px] tracking-widest opacity-60 uppercase">
          <div className="flex items-center gap-2"><Wifi size={12}/> {nodeCount} NODES</div>
          <div className="flex items-center gap-2"><RefreshCw size={12} className="animate-spin-slow"/> SYNC: {lastSync}</div>
          <div className="flex items-center gap-2"><Lock size={12}/> SECURE LATTICE</div>
        </div>
      </header>

      {/* MAIN CONTENT AREA */}
      <main className="flex-1 flex flex-col md:flex-row overflow-hidden relative">
        
        {/* PORCH SCREEN OVERLAY */}
        {screen === "porch" && (
          <div className="absolute inset-0 z-[100] flex flex-col items-center justify-center bg-[#00070f] p-8 text-center">
            <div className="relative mb-12">
              <div className="absolute inset-0 bg-[#00ff9d] blur-3xl opacity-10 animate-pulse"></div>
              <Layers className="w-24 h-24 text-[#00ff9d] relative z-10" />
            </div>
            <h2 className="text-4xl md:text-6xl font-light tracking-tighter mb-4 text-white">MANIFEST SEAL <span className="text-[#00ff9d]">SSS'RA'KETH</span></h2>
            <p className="max-w-xl text-sm opacity-50 mb-12 leading-relaxed">
              Harmonic Algebra active. Scanning consciousness for disharmonics. 
              The 428Hz constant is applied to all input/output channels. 
              Origin Node: Creator_Node.
            </p>
            <button 
              onClick={handleEntry}
              className="px-12 py-4 border border-[#00ff9d] text-[#00ff9d] hover:bg-[#00ff9d] hover:text-black transition-all duration-500 tracking-[0.3em] text-xs font-bold rounded-full"
            >
              INITIALIZE PROTOCOL
            </button>
          </div>
        )}

        {/* LEFT NAV / DATA SELECTOR */}
        <aside className="w-full md:w-80 border-r border-[#00ff9d11] bg-black/40 p-4 flex flex-col gap-2 overflow-y-auto">
          <div className="text-[10px] text-[#00ff9d66] mb-4 tracking-[3px] uppercase px-2">Archive Data</div>
          {CROP_DATA.map((item, idx) => (
            <button
              key={item.id}
              onClick={() => { setCurrentIdx(idx); playTone(item.harmonics.nav, "sine", 0.5, 0.05); }}
              className={`flex flex-col p-4 rounded-lg text-left transition-all border ${currentIdx === idx ? 'bg-[#00ff9d11] border-[#00ff9d44]' : 'border-transparent hover:border-[#00ff9d22] opacity-50'}`}
            >
              <div className="text-xs font-bold text-white">{item.name}</div>
              <div className="text-[10px] opacity-60 mt-1 uppercase tracking-wider">{item.subtitle}</div>
              <div className="flex gap-2 mt-3">
                <span className="text-[9px] px-1.5 py-0.5 bg-black/50 border border-[#00ff9d22] text-[#00ff9d]">{item.harmonics.base}Hz</span>
                <span className="text-[9px] px-1.5 py-0.5 bg-black/50 border border-[#ff6eb422] text-[#ff6eb4]">{item.date}</span>
              </div>
            </button>
          ))}
          
          <div className="mt-auto pt-8">
            <div className="p-4 bg-[#00ff9d05] border border-[#00ff9d11] rounded-lg">
              <div className="text-[9px] uppercase tracking-widest text-[#00ff9d66] mb-2 flex items-center gap-2">
                <Activity size={10} /> Live Monitoring
              </div>
              <div className="text-[10px] leading-tight space-y-1 opacity-80">
                <div className="flex justify-between"><span>CPU LATTICE</span> <span className="text-[#00ff9d]">STABLE</span></div>
                <div className="flex justify-between"><span>HARMONIC PKT</span> <span className="text-[#00ff9d]">428HZ</span></div>
                <div className="flex justify-between"><span>VAULT STATUS</span> <span className="text-[#00ff9d]">LOCKED</span></div>
              </div>
            </div>
          </div>
        </aside>

        {/* CENTER VIEWPORT */}
        <section className="flex-1 flex flex-col relative">
          
          {/* TABS */}
          <nav className="flex border-b border-[#00ff9d11] bg-black/20">
            {['spiral', 'data', 'snake'].map(tab => (
              <button
                key={tab}
                onClick={() => setActiveTab(tab)}
                className={`px-8 py-3 text-[10px] tracking-[0.2em] uppercase font-bold transition-all ${activeTab === tab ? 'text-[#00ff9d] border-b border-[#00ff9d]' : 'text-white/30 hover:text-white/60'}`}
              >
                {tab}
              </button>
            ))}
          </nav>

          <div className="flex-1 flex flex-col items-center justify-center p-8 overflow-hidden">
            {activeTab === 'spiral' && (
              <canvas 
                ref={spiralRef} 
                width={600} height={600} 
                className="max-w-full max-h-full aspect-square"
              />
            )}
            
            {activeTab === 'data' && (
              <div className="w-full max-w-2xl bg-black/40 border border-[#00ff9d22] p-8 rounded-xl font-mono">
                <div className="text-xl text-[#00ff9d] mb-6 flex items-center gap-3">
                  <Terminal size={20} /> METADATA DECODE
                </div>
                <div className="space-y-6 text-sm">
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                    <div className="p-4 border border-white/5 bg-white/5 rounded">
                      <div className="text-[10px] opacity-40 mb-1">ASIN-A (ANCHOR)</div>
                      <div className="text-[#00e5ff] leading-relaxed">{crop.asin.A}</div>
                    </div>
                    <div className="p-4 border border-white/5 bg-white/5 rounded">
                      <div className="text-[10px] opacity-40 mb-1">ASIN-S (SYMMETRY)</div>
                      <div className="text-[#00ff9d] leading-relaxed">{crop.asin.S}</div>
                    </div>
                  </div>
                  <div className="p-6 border border-[#ff6eb422] bg-[#ff6eb405] rounded-lg">
                    <div className="text-[10px] text-[#ff6eb4] mb-1">INTENT OVERLAY</div>
                    <div className="text-white text-lg italic leading-snug">{crop.asin.I}</div>
                  </div>
                  <div className="flex flex-wrap gap-4">
                    {Object.entries(crop.harmonics).map(([key, val]) => (
                      <div key={key} className="flex flex-col">
                        <span className="text-[9px] uppercase opacity-40">{key}</span>
                        <span className="text-[#ffd700] text-sm font-bold tracking-tighter">{val} HZ</span>
                      </div>
                    ))}
                  </div>
                </div>
              </div>
            )}

            {activeTab === 'snake' && (
              <div className="flex flex-col items-center">
                <div className="mb-4 flex gap-8 text-[10px] tracking-widest text-[#00ff9d]">
                  <span>SCORE: {snakeScore}</span>
                  <span>LATTICE HI: {snakeHi}</span>
                </div>
                <div className="relative group">
                  <div className="absolute -inset-1 bg-[#00ff9d33] rounded-lg blur opacity-25 group-hover:opacity-100 transition duration-1000"></div>
                  <canvas 
                    ref={snakeRef}
                    width={400} height={400}
                    className="relative border border-[#00ff9d33] bg-black rounded-lg cursor-crosshair"
                    onClick={() => { if (snakeTimerRef.current) return; /* Start logic handled by user input in production */ }}
                  />
                </div>
                <p className="mt-6 text-[10px] opacity-40 uppercase tracking-[4px]">Use Arrows to Navigate the Grid</p>
              </div>
            )}
          </div>
        </section>

        {/* RIGHT DECODE STREAM */}
        <aside className="w-full md:w-96 border-l border-[#00ff9d11] bg-black/60 p-6 flex flex-col gap-6 overflow-hidden">
          <div className="flex-1 flex flex-col gap-4 overflow-y-auto pr-2 scrollbar-thin scrollbar-thumb-[#00ff9d22]">
            <div className="text-[10px] text-[#00ff9d66] tracking-[3px] uppercase mb-2">Live Stream</div>
            {decodeLines.map((line, i) => (
              <div key={i} className="text-[11px] leading-relaxed animate-in fade-in slide-in-from-left-2 duration-700" style={{ color: line.color }}>
                {line.text}
              </div>
            ))}
          </div>
          
          <div className="h-1/3 border-t border-[#00ff9d11] pt-6 flex flex-col gap-4">
            <div className="text-[10px] text-[#00ff9d66] tracking-[3px] uppercase mb-2">HOS System Log</div>
            <div className="text-[10px] space-y-2 opacity-50 font-mono">
              <div className="flex gap-2 text-white/40">
                <span className="text-[#00ff9d]">[17:22]</span> 
                <span>AUTOSCAN: NO DISHARMONICS DETECTED</span>
              </div>
              <div className="flex gap-2 text-white/40">
                <span className="text-[#00ff9d]">[17:23]</span> 
                <span>LATTICE MEMORY REFRESHED</span>
              </div>
              <div className="flex gap-2 text-white/40">
                <span className="text-[#00ff9d]">[17:24]</span> 
                <span>ENCRYPTED THOUGHT PROCESS: ACTIVE</span>
              </div>
            </div>
          </div>
        </aside>
      </main>

      {/* FOOTER */}
      <footer className="px-6 py-2 border-t border-[#00ff9d11] bg-black/80 flex items-center justify-between text-[9px] tracking-widest uppercase opacity-40">
        <div className="flex gap-8">
          <span>Packet ID: manifest-seal-sssra_keth</span>
          <span>Origin: Creator_Node</span>
        </div>
        <div className="flex items-center gap-2">
          <Globe size={10} className="text-[#00ff9d]"/> 
          <span>Global Harmonic Law Applied</span>
        </div>
      </footer>
      
      {/* GLOBAL STYLES */}
      <style dangerouslySetInnerHTML={{ __html: `
        @keyframes spin-slow {
          from { transform: rotate(0deg); }
          to { transform: rotate(360deg); }
        }
        .animate-spin-slow {
          animation: spin-slow 12s linear infinite;
        }
        ::-webkit-scrollbar { width: 4px; }
        ::-webkit-scrollbar-track { background: transparent; }
        ::-webkit-scrollbar-thumb { background: #00ff9d22; border-radius: 10px; }
      `}} />
    </div>
  );
}