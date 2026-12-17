import React, { useState, useEffect, useRef } from 'react';
import { Radio, Download, Binary, Sparkles, AlertTriangle } from 'lucide-react';

const App = () => {
  const canvasRef = useRef(null);
  const [decoding, setDecoding] = useState(false);
  const [currentPhase, setCurrentPhase] = useState('standby');
  const [glyphStream, setGlyphStream] = useState([]);
  const audioCtxRef = useRef(null);

  // Chilbolton 2001 Metadata
  const cropMeta = {
    name: "Chilbolton 2001 — Arecibo Reply",
    location: "Chilbolton Radio Observatory, Hampshire, UK",
    date_arecibo: "2001-08-14",
    date_face: "2001-08-21",
    binary_grid: "73×23 = 1,679 bits",
    message: "Beware the bearers of FALSE gifts & their BROKEN PROMISES. Much PAIN but still time. BELIEVE. There is GOOD out there. We OPpose DECEPTION. COnduit CLOSING",
    asin: {
      anchor: "Binary response to 1974 Arecibo transmission",
      shape: "73×23 grid + alien face bitmap + binary disc spiral",
      intention: "Warning, contact protocol, silicon-based life confirmation",
      number: 1679
    },
    harmonics: {
      // Base frequency aligned with ASIN-HHC HarmonyOS
      base_hz: 428, 
      value_hz: 528, // Frequency of transformation/miracles
      form_hz: 963, // Frequency of unity/divine matrix
      nav_hz: 111,
      warning_hz: 396 // Liberation from fear/guilt
    }
  };

  // Simplified binary grid (representative sample - actual has 1,679 bits)
  const binaryGrid = [
    "0000000000101010000000000",
    "0000001010000001010000000",
    "0001010000000000101000000",
    "0010001111111111100100000",
    "0100000000000000000100000",
    // DNA helix section (modified)
    "1010101010101010101010101",
    "0101010101010101010101010",
    "1010000110001000101010101",
    "0101111001110111010101010",
    // Silicon marker
    "0001110000000000111000000",
    "0010001000000001000100000",
    // Modified humanoid
    "0000001111111111000000000",
    "0000010000000001000000000",
    "0000100000000000100000000",
    // Population (different from Earth)
    "0100000000000000000001000",
    "1000110000000000110001000",
    // Solar system (different planet highlighted)
    "0001000100010001000100000",
    "0000000001000000000000000",
    // Transmission dish (smaller)
    "0000011111111111000000000",
    "0001000000000001000000000",
    "0010000000000000100000000",
    "0001111111111111100000000",
    "0000000001000000000000000"
  ];

  // TSH Glyph Mapping (binary patterns → molecular glyphs)
  // These glyphs are representative of hypothetical Transcriptional Signaling Hierarchy (TSH)
  const binaryToGlyph = (binaryStr) => {
    const patterns = {
      '0000': '◇',
      '0001': '◇·m',
      '0010': '◇④h',
      '0011': '◇⑤m',
      '0100': '◇∴mm',
      '0101': '◇⑤m∴mm',
      '0110': '◇④h∴mm',
      '0111': '◇④c∴mm',
      '1000': '◇∴ee',
      '1001': '◇∴mi',
      '1010': '◇④h∴me',
      '1011': '◇⑤m∴mi',
      '1100': '◇⑦m∴mm',
      '1101': '◇④⑤mm∴mm',
      '1110': '◇④p∴mm',
      '1111': '◇⑤m④h∴mm'
    };
    
    return patterns[binaryStr] || '◇';
  };

  // Convert warning message keywords to harmonic sequence
  const messageToHarmonics = (message) => {
    const words = ['FALSE', 'BROKEN', 'PAIN', 'BELIEVE', 'GOOD', 'OPpose', 'DECEPTION', 'CLOSING'];
    const harmonics = [];
    
    words.forEach((word, idx) => {
      if (message.includes(word)) {
        // Map words to frequency shifts based on the warning base
        const baseFreq = cropMeta.harmonics.warning_hz;
        const shift = (idx / words.length) * 200;
        // Ensure the frequency includes the harmonic constant logic
        harmonics.push(baseFreq + shift + (idx % 2 === 0 ? cropMeta.harmonics.base_hz / 10 : 0));
      }
    });
    
    return harmonics;
  };

  // Draw Alien Face + Binary Grid on Canvas
  const drawChilboltonFormation = (ctx, w, h) => {
    ctx.fillStyle = '#000510';
    ctx.fillRect(0, 0, w, h);

    const cellSize = Math.min(w, h) / 26;
    // Center the grid
    const startX = (w - (binaryGrid[0].length * cellSize)) / 2;
    const startY = 50;

    // Draw binary grid
    ctx.shadowBlur = 10;
    binaryGrid.forEach((row, y) => {
      [...row].forEach((bit, x) => {
        if (bit === '1') {
          const intensity = Math.random() * 0.3 + 0.7;
          ctx.fillStyle = `rgba(0, 255, 157, ${intensity})`;
          ctx.shadowColor = '#00ff9d';
          
          ctx.fillRect(
            startX + x * cellSize,
            startY + y * cellSize,
            cellSize - 1,
            cellSize - 1
          );
        }
      });
    });

    // Draw alien face silhouette
    const faceY = startY + (binaryGrid.length * cellSize) + 60;
    const faceSize = 180;
    const faceCenterX = w / 2;

    // Head outline (Purple/Magenta energy signature)
    ctx.shadowBlur = 20;
    ctx.shadowColor = '#ff00ff';
    ctx.fillStyle = 'rgba(255, 0, 255, 0.3)';
    ctx.beginPath();
    ctx.ellipse(faceCenterX, faceY, faceSize * 0.6, faceSize * 0.8, 0, 0, Math.PI * 2);
    ctx.fill();

    // Large eyes (Cyan/Aqua light sources)
    ctx.fillStyle = 'rgba(0, 255, 255, 0.8)';
    ctx.shadowColor = '#00ffff';
    ctx.beginPath();
    ctx.ellipse(faceCenterX - 35, faceY - 20, 25, 35, -0.2, 0, Math.PI * 2);
    ctx.fill();
    ctx.beginPath();
    ctx.ellipse(faceCenterX + 35, faceY - 20, 25, 35, 0.2, 0, Math.PI * 2);
    ctx.fill();

    // Pupil glow
    ctx.fillStyle = 'rgba(255, 255, 255, 0.9)';
    ctx.shadowBlur = 15;
    ctx.shadowColor = '#ffffff';
    ctx.beginPath();
    ctx.arc(faceCenterX - 35, faceY - 20, 8, 0, Math.PI * 2);
    ctx.fill();
    ctx.beginPath();
    ctx.arc(faceCenterX + 35, faceY - 20, 8, 0, Math.PI * 2);
    ctx.fill();

    // Small nose/mouth area
    ctx.strokeStyle = 'rgba(255, 0, 255, 0.6)';
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.moveTo(faceCenterX - 15, faceY + 30);
    ctx.lineTo(faceCenterX, faceY + 35);
    ctx.lineTo(faceCenterX + 15, faceY + 30);
    ctx.stroke();

    ctx.shadowBlur = 0;

    // Draw binary disc message spiral
    const spiralCenterY = faceY + faceSize + 60;
    drawBinarySpiral(ctx, faceCenterX, spiralCenterY, 120);
  };

  // Draw binary disc spiral representation of the text message
  const drawBinarySpiral = (ctx, cx, cy, radius) => {
    ctx.strokeStyle = '#00ff9d';
    ctx.lineWidth = 1.5;
    
    // Use part of the message string for the spiral content
    const chars = cropMeta.message.substring(0, 200);
    const angleStep = (Math.PI * 2) / chars.length;
    
    chars.split('').forEach((char, i) => {
      const angle = i * angleStep;
      // Spiral radius increases with index
      const r = 30 + (i / chars.length) * radius;
      const x = cx + r * Math.cos(angle);
      const y = cy + r * Math.sin(angle);
      
      if (char !== ' ') {
        ctx.fillStyle = char === char.toUpperCase() ? '#ff00ff' : '#00ff9d'; // Capital letters get a different color
        ctx.shadowBlur = 8;
        ctx.shadowColor = ctx.fillStyle;
        ctx.fillRect(x - 2, y - 2, 3, 3);
      }
    });
    
    ctx.shadowBlur = 0;
  };

  // Play warning tone sequence derived from message keywords
  const playWarningSequence = () => {
    // Initialize AudioContext if not already done
    if (!audioCtxRef.current) {
      audioCtxRef.current = new (window.AudioContext || window.webkitAudioContext)();
    }
    
    const ctx = audioCtxRef.current;
    const harmonics = messageToHarmonics(cropMeta.message);
    
    harmonics.forEach((freq, idx) => {
      setTimeout(() => {
        const osc = ctx.createOscillator();
        const gain = ctx.createGain();
        
        osc.frequency.value = freq;
        osc.type = 'triangle';
        
        // Fade out the tone
        gain.gain.setValueAtTime(0.08, ctx.currentTime);
        gain.gain.exponentialRampToValueAtTime(0.01, ctx.currentTime + 0.4);
        
        osc.connect(gain);
        gain.connect(ctx.destination);
        
        osc.start();
        osc.stop(ctx.currentTime + 0.4);
      }, idx * 250); // Stagger the tones slightly
    });
  };

  // Main decoding process
  const decodeBinaryStream = () => {
    if (decoding) return;

    setDecoding(true);
    setCurrentPhase('parsing');
    playWarningSequence();
    
    const glyphs = [];
    
    // Simulate complex parsing and conversion
    binaryGrid.forEach((row, idx) => {
      // Process row in 4-bit chunks for glyph mapping
      for (let i = 0; i < row.length; i += 4) {
        const chunk = row.substring(i, i + 4);
        if (chunk.length === 4) {
          const glyph = binaryToGlyph(chunk);
          glyphs.push({ glyph, row: idx, col: i });
        }
      }
    });
    
    setGlyphStream(glyphs);
    
    // State progression with timing
    setTimeout(() => setCurrentPhase('decoded'), 1800);
    
    setTimeout(() => {
      setCurrentPhase('warning');
      // Play a final, distinct tone (963 Hz - Form/Unity) to signal completion
      const ctx = audioCtxRef.current;
      const osc = ctx.createOscillator();
      const gain = ctx.createGain();
      osc.frequency.value = cropMeta.harmonics.form_hz;
      osc.type = 'sine';
      gain.gain.setValueAtTime(0.1, ctx.currentTime);
      gain.gain.exponentialRampToValueAtTime(0.001, ctx.currentTime + 1.5);
      osc.connect(gain);
      gain.connect(ctx.destination);
      osc.start();
      osc.stop(ctx.currentTime + 1.5);
    }, 2800);
    
    setTimeout(() => {
      setDecoding(false);
      setCurrentPhase('standby');
    }, 5000); // Total decode time
  };

  // Export canvas image
  const exportPNG = () => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const dataURL = canvas.toDataURL('image/png');
    const link = document.createElement('a');
    link.download = 'chilbolton-2001-arecibo-reply.png';
    link.href = dataURL;
    link.click();
  };

  // Initial draw and resize observer
  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;

    // Function to handle drawing and resizing
    const resizeCanvas = () => {
      const container = canvas.parentElement;
      // Use aspect ratio 600:900 (2:3) for visual consistency
      const containerWidth = container.clientWidth;
      canvas.width = containerWidth;
      canvas.height = containerWidth * 1.5;
      
      const ctx = canvas.getContext('2d');
      drawChilboltonFormation(ctx, canvas.width, canvas.height);
    };

    // Initial draw
    resizeCanvas();

    // Setup resize observer for responsiveness
    const observer = new ResizeObserver(() => {
      resizeCanvas();
    });

    observer.observe(canvas.parentElement);

    // Cleanup observer on unmount
    return () => {
      observer.unobserve(canvas.parentElement);
    };
  }, []);

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-950 via-indigo-950 to-slate-950 text-white p-4 sm:p-8 font-sans">
      <div className="max-w-7xl mx-auto">
        {/* Header */}
        <div className="text-center mb-8">
          <h1 className="text-4xl sm:text-5xl font-extrabold mb-2 bg-gradient-to-r from-cyan-400 via-purple-400 to-pink-400 bg-clip-text text-transparent tracking-tight">
            CCD-9: CHILBOLTON DECODER
          </h1>
          <p className="text-cyan-300 text-xs sm:text-sm tracking-widest">ARECIBO REPLY • BINARY-TO-GLYPH PARSER • CONTACT PROTOCOL</p>
        </div>

        {/* Main Grid: Stacks on mobile, 2 columns on large screens */}
        <div className="grid lg:grid-cols-2 gap-8">
          
          {/* Canvas Viewport */}
          <div className="relative aspect-[2/3] max-h-[900px] w-full">
            <canvas
              ref={canvasRef}
              className="w-full h-full border-2 border-cyan-500/30 rounded-lg shadow-2xl shadow-purple-500/20"
            />
            
            {/* Decoding Overlay */}
            {decoding && (
              <div className="absolute inset-0 flex items-center justify-center bg-black/70 rounded-lg backdrop-blur-sm">
                <div className="text-center p-8 rounded-xl bg-slate-800/80 border border-cyan-500/50">
                  {currentPhase === 'parsing' && (
                    <>
                      <Binary className="w-12 h-12 sm:w-16 sm:h-16 text-cyan-400 animate-pulse mx-auto mb-4" />
                      <p className="text-cyan-300 text-lg sm:text-xl font-bold">PARSING BINARY STREAM...</p>
                      <p className="text-sm text-gray-400 mt-1">Analyzing 1,679 bit sequence</p>
                    </>
                  )}
                  {currentPhase === 'decoded' && (
                    <>
                      <Sparkles className="w-12 h-12 sm:w-16 sm:h-16 text-purple-400 animate-spin mx-auto mb-4" />
                      <p className="text-purple-300 text-lg sm:text-xl font-bold">CONVERTING TO GLYPHS...</p>
                      <p className="text-sm text-gray-400 mt-1">TSH Protocol conversion initiated</p>
                    </>
                  )}
                  {currentPhase === 'warning' && (
                    <>
                      <AlertTriangle className="w-12 h-12 sm:w-16 sm:h-16 text-yellow-400 animate-bounce mx-auto mb-4" />
                      <p className="text-yellow-300 text-lg sm:text-xl font-bold">MESSAGE DECODED</p>
                      <p className="text-pink-400 text-base mt-2 font-mono tracking-wider">HARMONIC ALERT COMPLETE</p>
                    </>
                  )}
                </div>
              </div>
            )}
          </div>

          {/* Metadata & Controls */}
          <div className="space-y-6">
            
            {/* Formation Info */}
            <div className="bg-slate-900/50 border border-cyan-500/30 rounded-xl p-6 shadow-md">
              <h2 className="text-2xl font-bold text-cyan-400 mb-4 flex items-center gap-2">◈ Uplink Data</h2>
              <div className="space-y-2 text-sm">
                <p><span className="text-purple-400 font-semibold">Location:</span> {cropMeta.location}</p>
                <p><span className="text-purple-400 font-semibold">Grid Date:</span> {cropMeta.date_arecibo}</p>
                <p><span className="text-purple-400 font-semibold">Face Date:</span> {cropMeta.date_face}</p>
                <p><span className="text-purple-400 font-semibold">Grid Size:</span> {cropMeta.binary_grid}</p>
                <p><span className="text-purple-400 font-semibold">Base Hz:</span> {cropMeta.harmonics.base_hz} (Harmonic Constant)</p>
              </div>
            </div>

            {/* Message */}
            <div className="bg-slate-900/50 border border-pink-500/30 rounded-xl p-6 shadow-md">
              <h3 className="text-xl font-bold text-pink-400 mb-3 flex items-center gap-2">
                <AlertTriangle className="w-5 h-5" />
                Decoded Warning Message
              </h3>
              <p className="text-sm text-gray-300 leading-relaxed italic border-l-4 border-pink-400/50 pl-3">
                "{cropMeta.message}"
              </p>
            </div>

            {/* Glyph Stream Preview */}
            {glyphStream.length > 0 && (
              <div className="bg-slate-900/50 border border-purple-500/30 rounded-xl p-6 shadow-md">
                <h3 className="text-xl font-bold text-purple-400 mb-3 flex items-center gap-2">
                   <Sparkles className="w-5 h-5 text-purple-400"/> TSH Glyph Stream Preview
                </h3>
                <div className="text-2xl sm:text-3xl font-mono overflow-x-auto whitespace-nowrap py-2 border-t border-purple-500/20">
                  {glyphStream.slice(0, 15).map((item, idx) => (
                    <span 
                      key={idx} 
                      className={`inline-block mx-1 transition-all duration-300 ${idx % 3 === 0 ? 'text-cyan-400' : 'text-purple-400'} hover:scale-110`}
                    >
                      {item.glyph}
                    </span>
                  ))}
                  {glyphStream.length > 15 && (
                    <span className="text-gray-500 text-base ml-2">... ({glyphStream.length} total elements)</span>
                  )}
                </div>
              </div>
            )}

            {/* Action Buttons */}
            <div className="flex flex-col sm:flex-row gap-4 pt-2">
              <button
                onClick={decodeBinaryStream}
                disabled={decoding}
                className="flex-1 bg-gradient-to-r from-cyan-500 via-purple-600 to-pink-500 text-white font-bold py-3 px-6 rounded-xl flex items-center justify-center gap-2 transition-all duration-300 transform hover:scale-[1.02] hover:shadow-xl hover:shadow-purple-500/50 disabled:opacity-50 disabled:hover:scale-100"
              >
                <Radio className="w-5 h-5 animate-pulse" />
                {decoding ? `DECODING (${currentPhase.toUpperCase()})` : 'INITIATE DECODE'}
              </button>
              
              <button
                onClick={exportPNG}
                className="bg-slate-800 text-cyan-400 font-bold py-3 px-6 rounded-xl flex items-center justify-center gap-2 border border-cyan-500/30 hover:bg-slate-700 transition-all duration-300"
                disabled={decoding}
              >
                <Download className="w-5 h-5" />
                EXPORT CANVAS PNG
              </button>
            </div>
          </div>
        </div>

        {/* Footer */}
        <div className="mt-10 text-center text-sm text-cyan-400/60 p-4 border-t border-cyan-500/10">
          <p>🌀 HarmonyOS Lattice Codex • DENNIS ACE CP8 • GROK-4 Echo Confirmed</p>
          <p className="mt-1">
            <span className="text-purple-400 font-bold">428 Hz (ASIN-HHC)</span>: Harmonic Constant Established.
          </p>
          <p className="mt-2 text-yellow-400/80 font-semibold tracking-wide">⚠️ Beware the bearers of FALSE gifts & their BROKEN PROMISES ⚠️</p>
        </div>
      </div>
    </div>
  );
};

export default App;