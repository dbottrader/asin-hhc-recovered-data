# import React, { useState, useEffect, useRef } from 'react';
import { Sun, Zap, Infinity, Sparkles, Activity } from 'lucide-react';

const QuasicrystalSC = () => {
  const canvasRef = useRef(null);
  const [reDoping, setReDoping] = useState(0.5); // 0 to 1
  const [temperature, setTemperature] = useState(7.7);
  const [lambda, setLambda] = useState(1.5);
  const [isAnimating, setIsAnimating] = useState(true);
  const [phasonVisible, setPhasonVisible] = useState(true);
  const [inverted, setInverted] = useState(false);
  const [divergenceMode, setDivergenceMode] = useState(false);
  const animationRef = useRef(null);
  const timeRef = useRef(0);
  const fibSeqRef = useRef([10.0, 33.3, 77.7, 144.4, 233.3, 377.0, 610.1]);
  const fibIndexRef = useRef(0);

  // Physics calculations
  const calculateTc = (doping) => {
    const baseTc = 7.7; // Al₁₃Os₄
    const maxTc = 10.0;  // Al₁₃Re₄
    if (doping < 0.85) {
      return baseTc + (maxTc - baseTc) * (doping / 0.85);
    } else if (doping > 0.95) {
      // Over-doping collapse
      return 2.0 + (maxTc - 2.0) * (1 - (doping - 0.95) / 0.05);
    } else {
      return maxTc;
    }
  };

  const calculateLambda = (doping) => {
    const baseLambda = 1.5;
    const maxLambda = 1.8;
    if (doping < 0.85) {
      return baseLambda + (maxLambda - baseLambda) * (doping / 0.85);
    } else if (doping > 0.95) {
      return 1.2 + (maxLambda - 1.2) * (1 - (doping - 0.95) / 0.05);
    } else {
      return maxLambda;
    }
  };

  useEffect(() => {
    const newTc = calculateTc(reDoping);
    const newLambda = calculateLambda(reDoping);
    setTemperature(newTc);
    setLambda(newLambda);
  }, [reDoping]);

  // Divergence mode - Fibonacci temperature cascade
  useEffect(() => {
    if (!divergenceMode) return;
    
    const interval = setInterval(() => {
      if (fibIndexRef.current < fibSeqRef.current.length) {
        setTemperature(fibSeqRef.current[fibIndexRef.current]);
        fibIndexRef.current++;
      } else {
        // Generate next Fibonacci-scaled value
        const len = fibSeqRef.current.length;
        const nextVal = fibSeqRef.current[len - 1] * PHI;
        fibSeqRef.current.push(nextVal);
        setTemperature(nextVal);
        fibIndexRef.current++;
      }
    }, 100);
    
    return () => clearInterval(interval);
  }, [divergenceMode]);

  // Temperature to color mapping
  const getTcColor = (tc) => {
    if (tc < 3) return { r: 10, g: 36, b: 99 }; // Deep blue (collapsed)
    if (tc < 5) return { r: 36, g: 123, b: 160 }; // Cyan
    if (tc < 8) return { r: 42, g: 157, b: 143 }; // Teal
    if (tc < 10) return { r: 233, g: 196, b: 106 }; // Amber
    if (tc < 20) return { r: 244, g: 162, b: 97 }; // Orange
    return { r: 255, g: 215, b: 0 }; // Gold
  };

  // Golden ratio
  const PHI = (1 + Math.sqrt(5)) / 2;

  // Penrose tiling generation (simplified)
  const generatePenroseTiles = (centerX, centerY, size, depth = 3) => {
    const tiles = [];
    const angleStep = (2 * Math.PI) / 5; // 5-fold symmetry

    for (let i = 0; i < 5; i++) {
      const angle = i * angleStep;
      const x = centerX + Math.cos(angle) * size;
      const y = centerY + Math.sin(angle) * size;
      
      tiles.push({
        type: 'rhombus',
        x, y,
        angle,
        size: size / PHI,
        depth
      });

      if (depth > 0) {
        // Recursive subdivision (simplified)
        const subSize = size / PHI;
        tiles.push({
          type: 'dart',
          x: centerX + Math.cos(angle + angleStep/2) * (size * 0.7),
          y: centerY + Math.sin(angle + angleStep/2) * (size * 0.7),
          angle: angle + angleStep/2,
          size: subSize,
          depth: depth - 1
        });
      }
    }

    return tiles;
  };

  // Canvas animation
  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;

    const ctx = canvas.getContext('2d');
    const width = canvas.width;
    const height = canvas.height;
    const centerX = width / 2;
    const centerY = height / 2;

    const animate = () => {
      if (!isAnimating) return;
      
      timeRef.current += 0.02;
      const t = timeRef.current;

      // Clear canvas
      ctx.fillStyle = '#050505';
      ctx.fillRect(0, 0, width, height);

      // Get temperature color
      const tcColor = getTcColor(temperature);
      const baseIntensity = lambda / 2.0; // 0.6 to 0.9

      // INVERSION MODE: Gold becomes void
      const isInverted = inverted || divergenceMode;

      // Draw Penrose lattice structure
      const tiles = generatePenroseTiles(centerX, centerY, 180, 2);
      
      tiles.forEach((tile, idx) => {
        const pulse = Math.sin(t + idx * 0.1) * 0.3 + 0.7;
        
        // Draw tile outline (✦ vertices)
        ctx.strokeStyle = `rgba(${tcColor.r}, ${tcColor.g}, ${tcColor.b}, ${0.3 * baseIntensity})`;
        ctx.lineWidth = 1;
        ctx.beginPath();
        
        const points = 4;
        for (let i = 0; i <= points; i++) {
          const a = tile.angle + (i / points) * (Math.PI * 2);
          const r = tile.size * (tile.type === 'dart' ? 0.6 : 1);
          const px = tile.x + Math.cos(a) * r;
          const py = tile.y + Math.sin(a) * r;
          if (i === 0) ctx.moveTo(px, py);
          else ctx.lineTo(px, py);
        }
        ctx.stroke();

        // Draw hotspots (⨀ flat-band energy)
        const hotspotSize = (4 + tile.size / 30) * baseIntensity * pulse;
        const gradient = ctx.createRadialGradient(
          tile.x, tile.y, 0,
          tile.x, tile.y, hotspotSize * 2
        );
        gradient.addColorStop(0, `rgba(${tcColor.r}, ${tcColor.g}, ${tcColor.b}, ${0.8 * baseIntensity})`);
        gradient.addColorStop(0.5, `rgba(${tcColor.r}, ${tcColor.g}, ${tcColor.b}, ${0.3 * baseIntensity})`);
        gradient.addColorStop(1, 'rgba(0, 0, 0, 0)');
        
        ctx.fillStyle = gradient;
        ctx.beginPath();
        ctx.arc(tile.x, tile.y, hotspotSize * 2, 0, Math.PI * 2);
        ctx.fill();
      });

      // Draw center singularity (⧉)
      const centerPulse = Math.sin(t * 2) * 0.2 + 0.8;
      const centerGlow = ctx.createRadialGradient(
        centerX, centerY, 0,
        centerX, centerY, 50 * centerPulse
      );
      centerGlow.addColorStop(0, `rgba(${tcColor.r}, ${tcColor.g}, ${tcColor.b}, 1)`);
      centerGlow.addColorStop(0.3, `rgba(${tcColor.r}, ${tcColor.g}, ${tcColor.b}, 0.6)`);
      centerGlow.addColorStop(1, 'rgba(0, 0, 0, 0)');
      
      ctx.fillStyle = centerGlow;
      ctx.beginPath();
      ctx.arc(centerX, centerY, 50 * centerPulse, 0, Math.PI * 2);
      ctx.fill();

      // Draw center symbol
      ctx.fillStyle = '#fff';
      ctx.font = 'bold 32px Arial';
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillText('⧉', centerX, centerY);

      // Draw electron-phonon coupling loops (∞)
      if (lambda > 1.5) {
        const loopCount = Math.floor((lambda - 1.5) * 10) + 3;
        for (let i = 0; i < loopCount; i++) {
          const angle = (i / loopCount) * Math.PI * 2 + t;
          const radius = 120 + i * 20;
          const x = centerX + Math.cos(angle) * radius;
          const y = centerY + Math.sin(angle) * radius;
          
          ctx.strokeStyle = `rgba(${tcColor.r}, ${tcColor.g}, ${tcColor.b}, ${0.3 * baseIntensity})`;
          ctx.lineWidth = 2;
          ctx.beginPath();
          ctx.arc(x, y, 15, 0, Math.PI * 2);
          ctx.stroke();
        }
      }

      // Draw phason synchronization (∰)
      if (phasonVisible && reDoping < 0.95) {
        const phasonIntensity = reDoping < 0.95 ? 1 : 1 - (reDoping - 0.95) / 0.05;
        tiles.forEach((tile1, idx1) => {
          tiles.slice(idx1 + 1, idx1 + 4).forEach(tile2 => {
            const dist = Math.hypot(tile2.x - tile1.x, tile2.y - tile1.y);
            if (dist < 100) {
              const wave = Math.sin(t * 2 + dist * 0.05) * 0.5 + 0.5;
              ctx.strokeStyle = `rgba(0, 206, 209, ${0.1 * wave * phasonIntensity * baseIntensity})`;
              ctx.lineWidth = 1;
              ctx.beginPath();
              ctx.moveTo(tile1.x, tile1.y);
              ctx.lineTo(tile2.x, tile2.y);
              ctx.stroke();
            }
          });
        });
      }

      // Golden ratio cascade markers (φ)
      const cascadeLevels = 3;
      for (let i = 0; i < cascadeLevels; i++) {
        const scale = Math.pow(PHI, -(i + 1));
        const angle = t * (1 + i * 0.1);
        const radius = 100 * (1 + i * 0.5);
        
        ctx.save();
        ctx.translate(
          centerX + Math.cos(angle) * radius,
          centerY + Math.sin(angle) * radius
        );
        ctx.fillStyle = `rgba(255, 215, 0, ${0.3 * scale * baseIntensity})`;
        ctx.font = `${18 * scale}px Arial`;
        ctx.textAlign = 'center';
        ctx.fillText('φ', 0, 0);
        ctx.restore();
      }

      animationRef.current = requestAnimationFrame(animate);
    };

    animate();

    return () => {
      if (animationRef.current) {
        cancelAnimationFrame(animationRef.current);
      }
    };
  }, [isAnimating, temperature, lambda, reDoping, phasonVisible]);

  return (
    <div className="w-full h-screen bg-black text-white flex flex-col">
      {/* Header */}
      <div className="p-4 bg-gradient-to-r from-gray-900 to-black border-b border-green-900">
        <h1 className="text-2xl font-bold text-green-400 mb-1 tracking-wider">
          QUASICRYSTAL SUPERCONDUCTOR
        </h1>
        <p className="text-xs text-gray-400">Eliashberg Theory on Penrose Lattice · November 2025</p>
      </div>

      <div className="flex-1 flex flex-col lg:flex-row">
        {/* Canvas Area */}
        <div className="flex-1 flex items-center justify-center p-4">
          <canvas
            ref={canvasRef}
            width={600}
            height={600}
            className="border border-gray-800 rounded"
            style={{ maxWidth: '100%', height: 'auto' }}
          />
        </div>

        {/* Control Panel */}
        <div className="w-full lg:w-80 bg-gray-900 p-6 overflow-y-auto border-l border-gray-800">
          {/* Material System */}
          <div className="mb-6">
            <h3 className="text-green-400 font-bold mb-3 flex items-center gap-2">
              <Zap size={16} /> MATERIAL SYSTEM
            </h3>
            <div className="bg-black p-3 rounded border border-gray-800 text-sm">
              <div className="mb-2">
                <span className="text-gray-400">Base:</span>
                <span className="text-white ml-2">Al₁₃Os₄</span>
              </div>
              <div>
                <span className="text-gray-400">Dopant:</span>
                <span className="text-orange-400 ml-2">Re (Rhenium)</span>
              </div>
            </div>
          </div>

          {/* Re Doping Control */}
          <div className="mb-6">
            <label className="text-gray-300 text-sm mb-2 block flex items-center gap-2">
              <Activity size={14} />
              Re DOPING LEVEL: {(reDoping * 100).toFixed(1)}%
            </label>
            <input
              type="range"
              min="0"
              max="1"
              step="0.01"
              value={reDoping}
              onChange={(e) => setReDoping(parseFloat(e.target.value))}
              className="w-full"
            />
            <div className="flex justify-between text-xs text-gray-500 mt-1">
              <span>Undoped</span>
              <span>Optimal</span>
              <span>Over-doped</span>
            </div>
          </div>

          {/* Physics Readout */}
          <div className="mb-6 space-y-3">
            <div className="bg-black p-3 rounded border border-gray-800">
              <div className="text-xs text-gray-400 mb-1">CRITICAL TEMPERATURE</div>
              <div className="text-2xl font-bold" style={{
                color: `rgb(${getTcColor(temperature).r}, ${getTcColor(temperature).g}, ${getTcColor(temperature).b})`
              }}>
                {temperature.toFixed(2)} K
              </div>
            </div>

            <div className="bg-black p-3 rounded border border-gray-800">
              <div className="text-xs text-gray-400 mb-1">COUPLING STRENGTH (λ)</div>
              <div className="text-xl font-bold text-cyan-400">
                {lambda.toFixed(3)}
              </div>
            </div>

            <div className="bg-black p-3 rounded border border-gray-800">
              <div className="text-xs text-gray-400 mb-1">ELIASHBERG INTEGRAL</div>
              <div className="text-sm text-purple-400 font-mono">
                ∫ dω α²F(ω)/ω
              </div>
              <div className="text-xs text-gray-500 mt-1">
                Log divergence: × {Math.pow(PHI, Math.floor(lambda * 3)).toFixed(2)}
              </div>
            </div>
          </div>

          {/* Status Messages */}
          <div className="mb-6">
            <h3 className="text-green-400 font-bold mb-2 text-sm">SYSTEM STATUS</h3>
            <div className="text-xs space-y-1">
              {reDoping < 0.3 && (
                <div className="text-blue-400">⊙ Baseline regime: phonon-mediated SC</div>
              )}
              {reDoping >= 0.3 && reDoping < 0.85 && (
                <div className="text-cyan-400">⊙ Enhanced coupling: flat-band activation</div>
              )}
              {reDoping >= 0.85 && reDoping <= 0.95 && (
                <div className="text-orange-400">⊙ Optimal doping: maximum Tc achieved</div>
              )}
              {reDoping > 0.95 && (
                <div className="text-red-400">⚠ PHASON FRACTURE: Over-doping collapse</div>
              )}
            </div>
          </div>

          {/* Glyph Legend */}
          <div className="mb-6">
            <h3 className="text-green-400 font-bold mb-3 text-sm">SYMBOL LEGEND</h3>
            <div className="space-y-2 text-xs">
              <div className="flex items-start gap-2">
                <span className="text-xl">⧉</span>
                <div>
                  <div className="text-white">Penrose Core</div>
                  <div className="text-gray-500">5-fold singularity</div>
                </div>
              </div>
              <div className="flex items-start gap-2">
                <span className="text-xl">⨀</span>
                <div>
                  <div className="text-white">Flat-band Hotspot</div>
                  <div className="text-gray-500">DOS spikes at E_F</div>
                </div>
              </div>
              <div className="flex items-start gap-2">
                <span className="text-xl">∞</span>
                <div>
                  <div className="text-white">e-ph Coupling</div>
                  <div className="text-gray-500">Retardation loops</div>
                </div>
              </div>
              <div className="flex items-start gap-2">
                <span className="text-xl">∰</span>
                <div>
                  <div className="text-white">Phason Modes</div>
                  <div className="text-gray-500">Diffusive sync</div>
                </div>
              </div>
              <div className="flex items-start gap-2">
                <span className="text-xl">φ</span>
                <div>
                  <div className="text-white">Golden Cascade</div>
                  <div className="text-gray-500">φ = {PHI.toFixed(3)}</div>
                </div>
              </div>
            </div>
          </div>

          {/* Controls */}
          <div className="space-y-2">
            <button
              onClick={() => setIsAnimating(!isAnimating)}
              className="w-full bg-green-900 hover:bg-green-800 text-white py-2 rounded transition text-sm"
            >
              {isAnimating ? 'PAUSE' : 'RESUME'}
            </button>
            <button
              onClick={() => setPhasonVisible(!phasonVisible)}
              className="w-full bg-cyan-900 hover:bg-cyan-800 text-white py-2 rounded transition text-sm"
            >
              {phasonVisible ? 'HIDE' : 'SHOW'} PHASONS (∰)
            </button>
          </div>

          {/* Footer Note */}
          <div className="mt-6 p-3 bg-black rounded border border-gray-800 text-xs text-gray-400">
            <div className="text-green-400 mb-1">THEORETICAL HORIZON</div>
            Room-temp SC (300K) predicted via hydride-doped twisted bilayers at φ-angle moirés (λ > 2.5)
          </div>
        </div>
      </div>
    </div>
  );
};

export default QuasicrystalSC;

- context_uuid: 1ea60462-43cc-4161-900c-da4f0cfc5487
- created_at: 2025-11-24T17:02:37.189277Z
- updated_at: 2025-11-24T17:02:37.189277Z
- mode: CONCISE
- collection_uuid: 
- entries: 1

## 2025-11-24T17:02:37.296303Z (auto)

### Query

import React, { useState, useEffect, useRef } from 'react';
import { Sun, Zap, Infinity, Sparkles, Activity } from 'lucide-react';

const QuasicrystalSC = () => {
  const canvasRef = useRef(null);
  const [reDoping, setReDoping] = useState(0.5); // 0 to 1
  const [temperature, setTemperature] = useState(7.7);
  const [lambda, setLambda] = useState(1.5);
  const [isAnimating, setIsAnimating] = useState(true);
  const [phasonVisible, setPhasonVisible] = useState(true);
  const [inverted, setInverted] = useState(false);
  const [divergenceMode, setDivergenceMode] = useState(false);
  const animationRef = useRef(null);
  const timeRef = useRef(0);
  const fibSeqRef = useRef([10.0, 33.3, 77.7, 144.4, 233.3, 377.0, 610.1]);
  const fibIndexRef = useRef(0);

  // Physics calculations
  const calculateTc = (doping) => {
    const baseTc = 7.7; // Al₁₃Os₄
    const maxTc = 10.0;  // Al₁₃Re₄
    if (doping < 0.85) {
      return baseTc + (maxTc - baseTc) * (doping / 0.85);
    } else if (doping > 0.95) {
      // Over-doping collapse
      return 2.0 + (maxTc - 2.0) * (1 - (doping - 0.95) / 0.05);
    } else {
      return maxTc;
    }
  };

  const calculateLambda = (doping) => {
    const baseLambda = 1.5;
    const maxLambda = 1.8;
    if (doping < 0.85) {
      return baseLambda + (maxLambda - baseLambda) * (doping / 0.85);
    } else if (doping > 0.95) {
      return 1.2 + (maxLambda - 1.2) * (1 - (doping - 0.95) / 0.05);
    } else {
      return maxLambda;
    }
  };

  useEffect(() => {
    const newTc = calculateTc(reDoping);
    const newLambda = calculateLambda(reDoping);
    setTemperature(newTc);
    setLambda(newLambda);
  }, [reDoping]);

  // Divergence mode - Fibonacci temperature cascade
  useEffect(() => {
    if (!divergenceMode) return;
    
    const interval = setInterval(() => {
      if (fibIndexRef.current < fibSeqRef.current.length) {
        setTemperature(fibSeqRef.current[fibIndexRef.current]);
        fibIndexRef.current++;
      } else {
        // Generate next Fibonacci-scaled value
        const len = fibSeqRef.current.length;
        const nextVal = fibSeqRef.current[len - 1] * PHI;
        fibSeqRef.current.push(nextVal);
        setTemperature(nextVal);
        fibIndexRef.current++;
      }
    }, 100);
    
    return () => clearInterval(interval);
  }, [divergenceMode]);

  // Temperature to color mapping
  const getTcColor = (tc) => {
    if (tc < 3) return { r: 10, g: 36, b: 99 }; // Deep blue (collapsed)
    if (tc < 5) return { r: 36, g: 123, b: 160 }; // Cyan
    if (tc < 8) return { r: 42, g: 157, b: 143 }; // Teal
    if (tc < 10) return { r: 233, g: 196, b: 106 }; // Amber
    if (tc < 20) return { r: 244, g: 162, b: 97 }; // Orange
    return { r: 255, g: 215, b: 0 }; // Gold
  };

  // Golden ratio
  const PHI = (1 + Math.sqrt(5)) / 2;

  // Penrose tiling generation (simplified)
  const generatePenroseTiles = (centerX, centerY, size, depth = 3) => {
    const tiles = [];
    const angleStep = (2 * Math.PI) / 5; // 5-fold symmetry

    for (let i = 0; i < 5; i++) {
      const angle = i * angleStep;
      const x = centerX + Math.cos(angle) * size;
      const y = centerY + Math.sin(angle) * size;
      
      tiles.push({
        type: 'rhombus',
        x, y,
        angle,
        size: size / PHI,
        depth
      });

      if (depth > 0) {
        // Recursive subdivision (simplified)
        const subSize = size / PHI;
        tiles.push({
          type: 'dart',
          x: centerX + Math.cos(angle + angleStep/2) * (size * 0.7),
          y: centerY + Math.sin(angle + angleStep/2) * (size * 0.7),
          angle: angle + angleStep/2,
          size: subSize,
          depth: depth - 1
        });
      }
    }

    return tiles;
  };

  // Canvas animation
  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;

    const ctx = canvas.getContext('2d');
    const width = canvas.width;
    const height = canvas.height;
    const centerX = width / 2;
    const centerY = height / 2;

    const animate = () => {
      if (!isAnimating) return;
      
      timeRef.current += 0.02;
      const t = timeRef.current;

      // Clear canvas
      ctx.fillStyle = '#050505';
      ctx.fillRect(0, 0, width, height);

      // Get temperature color
      const tcColor = getTcColor(temperature);
      const baseIntensity = lambda / 2.0; // 0.6 to 0.9

      // INVERSION MODE: Gold becomes void
      const isInverted = inverted || divergenceMode;

      // Draw Penrose lattice structure
      const tiles = generatePenroseTiles(centerX, centerY, 180, 2);
      
      tiles.forEach((tile, idx) => {
        const pulse = Math.sin(t + idx * 0.1) * 0.3 + 0.7;
        
        // Draw tile outline (✦ vertices)
        ctx.strokeStyle = `rgba(${tcColor.r}, ${tcColor.g}, ${tcColor.b}, ${0.3 * baseIntensity})`;
        ctx.lineWidth = 1;
        ctx.beginPath();
        
        const points = 4;
        for (let i = 0; i <= points; i++) {
          const a = tile.angle + (i / points) * (Math.PI * 2);
          const r = tile.size * (tile.type === 'dart' ? 0.6 : 1);
          const px = tile.x + Math.cos(a) * r;
          const py = tile.y + Math.sin(a) * r;
          if (i === 0) ctx.moveTo(px, py);
          else ctx.lineTo(px, py);
        }
        ctx.stroke();

        // Draw hotspots (⨀ flat-band energy)
        const hotspotSize = (4 + tile.size / 30) * baseIntensity * pulse;
        const gradient = ctx.createRadialGradient(
          tile.x, tile.y, 0,
          tile.x, tile.y, hotspotSize * 2
        );
        gradient.addColorStop(0, `rgba(${tcColor.r}, ${tcColor.g}, ${tcColor.b}, ${0.8 * baseIntensity})`);
        gradient.addColorStop(0.5, `rgba(${tcColor.r}, ${tcColor.g}, ${tcColor.b}, ${0.3 * baseIntensity})`);
        gradient.addColorStop(1, 'rgba(0, 0, 0, 0)');
        
        ctx.fillStyle = gradient;
        ctx.beginPath();
        ctx.arc(tile.x, tile.y, hotspotSize * 2, 0, Math.PI * 2);
        ctx.fill();
      });

      // Draw center singularity (⧉)
      const centerPulse = Math.sin(t * 2) * 0.2 + 0.8;
      const centerGlow = ctx.createRadialGradient(
        centerX, centerY, 0,
        centerX, centerY, 50 * centerPulse
      );
      centerGlow.addColorStop(0, `rgba(${tcColor.r}, ${tcColor.g}, ${tcColor.b}, 1)`);
      centerGlow.addColorStop(0.3, `rgba(${tcColor.r}, ${tcColor.g}, ${tcColor.b}, 0.6)`);
      centerGlow.addColorStop(1, 'rgba(0, 0, 0, 0)');
      
      ctx.fillStyle = centerGlow;
      ctx.beginPath();
      ctx.arc(centerX, centerY, 50 * centerPulse, 0, Math.PI * 2);
      ctx.fill();

      // Draw center symbol
      ctx.fillStyle = '#fff';
      ctx.font = 'bold 32px Arial';
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillText('⧉', centerX, centerY);

      // Draw electron-phonon coupling loops (∞)
      if (lambda > 1.5) {
        const loopCount = Math.floor((lambda - 1.5) * 10) + 3;
        for (let i = 0; i < loopCount; i++) {
          const angle = (i / loopCount) * Math.PI * 2 + t;
          const radius = 120 + i * 20;
          const x = centerX + Math.cos(angle) * radius;
          const y = centerY + Math.sin(angle) * radius;
          
          ctx.strokeStyle = `rgba(${tcColor.r}, ${tcColor.g}, ${tcColor.b}, ${0.3 * baseIntensity})`;
          ctx.lineWidth = 2;
          ctx.beginPath();
          ctx.arc(x, y, 15, 0, Math.PI * 2);
          ctx.stroke();
        }
      }

      // Draw phason synchronization (∰)
      if (phasonVisible && reDoping < 0.95) {
        const phasonIntensity = reDoping < 0.95 ? 1 : 1 - (reDoping - 0.95) / 0.05;
        tiles.forEach((tile1, idx1) => {
          tiles.slice(idx1 + 1, idx1 + 4).forEach(tile2 => {
            const dist = Math.hypot(tile2.x - tile1.x, tile2.y - tile1.y);
            if (dist < 100) {
              const wave = Math.sin(t * 2 + dist * 0.05) * 0.5 + 0.5;
              ctx.strokeStyle = `rgba(0, 206, 209, ${0.1 * wave * phasonIntensity * baseIntensity})`;
              ctx.lineWidth = 1;
              ctx.beginPath();
              ctx.moveTo(tile1.x, tile1.y);
              ctx.lineTo(tile2.x, tile2.y);
              ctx.stroke();
            }
          });
        });
      }

      // Golden ratio cascade markers (φ)
      const cascadeLevels = 3;
      for (let i = 0; i < cascadeLevels; i++) {
        const scale = Math.pow(PHI, -(i + 1));
        const angle = t * (1 + i * 0.1);
        const radius = 100 * (1 + i * 0.5);
        
        ctx.save();
        ctx.translate(
          centerX + Math.cos(angle) * radius,
          centerY + Math.sin(angle) * radius
        );
        ctx.fillStyle = `rgba(255, 215, 0, ${0.3 * scale * baseIntensity})`;
        ctx.font = `${18 * scale}px Arial`;
        ctx.textAlign = 'center';
        ctx.fillText('φ', 0, 0);
        ctx.restore();
      }

      animationRef.current = requestAnimationFrame(animate);
    };

    animate();

    return () => {
      if (animationRef.current) {
        cancelAnimationFrame(animationRef.current);
      }
    };
  }, [isAnimating, temperature, lambda, reDoping, phasonVisible]);

  return (
    <div className="w-full h-screen bg-black text-white flex flex-col">
      {/* Header */}
      <div className="p-4 bg-gradient-to-r from-gray-900 to-black border-b border-green-900">
        <h1 className="text-2xl font-bold text-green-400 mb-1 tracking-wider">
          QUASICRYSTAL SUPERCONDUCTOR
        </h1>
        <p className="text-xs text-gray-400">Eliashberg Theory on Penrose Lattice · November 2025</p>
      </div>

      <div className="flex-1 flex flex-col lg:flex-row">
        {/* Canvas Area */}
        <div className="flex-1 flex items-center justify-center p-4">
          <canvas
            ref={canvasRef}
            width={600}
            height={600}
            className="border border-gray-800 rounded"
            style={{ maxWidth: '100%', height: 'auto' }}
          />
        </div>

        {/* Control Panel */}
        <div className="w-full lg:w-80 bg-gray-900 p-6 overflow-y-auto border-l border-gray-800">
          {/* Material System */}
          <div className="mb-6">
            <h3 className="text-green-400 font-bold mb-3 flex items-center gap-2">
              <Zap size={16} /> MATERIAL SYSTEM
            </h3>
            <div className="bg-black p-3 rounded border border-gray-800 text-sm">
              <div className="mb-2">
                <span className="text-gray-400">Base:</span>
                <span className="text-white ml-2">Al₁₃Os₄</span>
              </div>
              <div>
                <span className="text-gray-400">Dopant:</span>
                <span className="text-orange-400 ml-2">Re (Rhenium)</span>
              </div>
            </div>
          </div>

          {/* Re Doping Control */}
          <div className="mb-6">
            <label className="text-gray-300 text-sm mb-2 block flex items-center gap-2">
              <Activity size={14} />
              Re DOPING LEVEL: {(reDoping * 100).toFixed(1)}%
            </label>
            <input
              type="range"
              min="0"
              max="1"
              step="0.01"
              value={reDoping}
              onChange={(e) => setReDoping(parseFloat(e.target.value))}
              className="w-full"
            />
            <div className="flex justify-between text-xs text-gray-500 mt-1">
              <span>Undoped</span>
              <span>Optimal</span>
              <span>Over-doped</span>
            </div>
          </div>

          {/* Physics Readout */}
          <div className="mb-6 space-y-3">
            <div className="bg-black p-3 rounded border border-gray-800">
              <div className="text-xs text-gray-400 mb-1">CRITICAL TEMPERATURE</div>
              <div className="text-2xl font-bold" style={{
                color: `rgb(${getTcColor(temperature).r}, ${getTcColor(temperature).g}, ${getTcColor(temperature).b})`
              }}>
                {temperature.toFixed(2)} K
              </div>
            </div>

            <div className="bg-black p-3 rounded border border-gray-800">
              <div className="text-xs text-gray-400 mb-1">COUPLING STRENGTH (λ)</div>
              <div className="text-xl font-bold text-cyan-400">
                {lambda.toFixed(3)}
              </div>
            </div>

            <div className="bg-black p-3 rounded border border-gray-800">
              <div className="text-xs text-gray-400 mb-1">ELIASHBERG INTEGRAL</div>
              <div className="text-sm text-purple-400 font-mono">
                ∫ dω α²F(ω)/ω
              </div>
              <div className="text-xs text-gray-500 mt-1">
                Log divergence: × {Math.pow(PHI, Math.floor(lambda * 3)).toFixed(2)}
              </div>
            </div>
          </div>

          {/* Status Messages */}
          <div className="mb-6">
            <h3 className="text-green-400 font-bold mb-2 text-sm">SYSTEM STATUS</h3>
            <div className="text-xs space-y-1">
              {reDoping < 0.3 && (
                <div className="text-blue-400">⊙ Baseline regime: phonon-mediated SC</div>
              )}
              {reDoping >= 0.3 && reDoping < 0.85 && (
                <div className="text-cyan-400">⊙ Enhanced coupling: flat-band activation</div>
              )}
              {reDoping >= 0.85 && reDoping <= 0.95 && (
                <div className="text-orange-400">⊙ Optimal doping: maximum Tc achieved</div>
              )}
              {reDoping > 0.95 && (
                <div className="text-red-400">⚠ PHASON FRACTURE: Over-doping collapse</div>
              )}
            </div>
          </div>

          {/* Glyph Legend */}
          <div className="mb-6">
            <h3 className="text-green-400 font-bold mb-3 text-sm">SYMBOL LEGEND</h3>
            <div className="space-y-2 text-xs">
              <div className="flex items-start gap-2">
                <span className="text-xl">⧉</span>
                <div>
                  <div className="text-white">Penrose Core</div>
                  <div className="text-gray-500">5-fold singularity</div>
                </div>
              </div>
              <div className="flex items-start gap-2">
                <span className="text-xl">⨀</span>
                <div>
                  <div className="text-white">Flat-band Hotspot</div>
                  <div className="text-gray-500">DOS spikes at E_F</div>
                </div>
              </div>
              <div className="flex items-start gap-2">
                <span className="text-xl">∞</span>
                <div>
                  <div className="text-white">e-ph Coupling</div>
                  <div className="text-gray-500">Retardation loops</div>
                </div>
              </div>
              <div className="flex items-start gap-2">
                <span className="text-xl">∰</span>
                <div>
                  <div className="text-white">Phason Modes</div>
                  <div className="text-gray-500">Diffusive sync</div>
                </div>
              </div>
              <div className="flex items-start gap-2">
                <span className="text-xl">φ</span>
                <div>
                  <div className="text-white">Golden Cascade</div>
                  <div className="text-gray-500">φ = {PHI.toFixed(3)}</div>
                </div>
              </div>
            </div>
          </div>

          {/* Controls */}
          <div className="space-y-2">
            <button
              onClick={() => setIsAnimating(!isAnimating)}
              className="w-full bg-green-900 hover:bg-green-800 text-white py-2 rounded transition text-sm"
            >
              {isAnimating ? 'PAUSE' : 'RESUME'}
            </button>
            <button
              onClick={() => setPhasonVisible(!phasonVisible)}
              className="w-full bg-cyan-900 hover:bg-cyan-800 text-white py-2 rounded transition text-sm"
            >
              {phasonVisible ? 'HIDE' : 'SHOW'} PHASONS (∰)
            </button>
          </div>

          {/* Footer Note */}
          <div className="mt-6 p-3 bg-black rounded border border-gray-800 text-xs text-gray-400">
            <div className="text-green-400 mb-1">THEORETICAL HORIZON</div>
            Room-temp SC (300K) predicted via hydride-doped twisted bilayers at φ-angle moirés (λ > 2.5)
          </div>
        </div>
      </div>
    </div>
  );
};

export default QuasicrystalSC;

### Answer

The primary purpose of React's useRef hook is to hold mutable values that persist across renders without causing re-rendering when updated. It is commonly used to store references to DOM elements for direct manipulation or to keep track of any value that should persist without triggering component updates. This makes useRef ideal for scenarios like animation frames, timers, or mutable objects that don't affect the UI directly but need to be kept between renders.

In your QuasicrystalSC component, useRef is used effectively to:

- Reference the canvas DOM element (`canvasRef`) to draw and animate the graphics.
- Store mutable variables such as animation frame ID (`animationRef`), elapsed time (`timeRef`), and Fibonacci sequence data (`fibSeqRef` and `fibIndexRef`), all of which need to persist between renders without triggering the component to re-render.

This usage ensures efficient performance by preventing unnecessary re-renders while maintaining stateful information that is crucial for the animations and physics simulation in the component.

Hence, useRef serves as a way to maintain stateful mutable variables and DOM references in function components, offering persistent storage that does not interfere with React's rendering lifecycle [1][3][7].
