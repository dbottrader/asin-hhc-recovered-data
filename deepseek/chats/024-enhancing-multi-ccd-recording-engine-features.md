# Enhancing Multi-CCD Recording Engine Features
conversation_id: 87d9f911-bb3e-442a-9a7e-1ec2910342ef
inserted_at: 2025-12-04T18:32:28.035000+08:00
updated_at: 2025-12-04T18:34:04.709000+08:00

## USER — 2025-12-04T18:32:31.539000+08:00

import React, { useRef, useState, useEffect } from 'react';

// ═══════════════════════════════════════════════════════════════════
// LEYSTUDIO v1.0 — Complete Multi-CCD Recording Engine
// Dennis ACE CP8 | ASIN-HHC Integrity Seal | 2025-12-01
// ═══════════════════════════════════════════════════════════════════

// Individual CCD Engine Components
const CCD9MilkHill = ({ canvasRef }) => {
  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    
    const ctx = canvas.getContext('2d');
    const w = canvas.width;
    const h = canvas.height;
    
    let frame = 0;
    const animate = () => {
      ctx.fillStyle = 'rgba(0,7,15,0.1)';
      ctx.fillRect(0, 0, w, h);
      
      ctx.save();
      ctx.translate(w/2, h/2);
      
      // 6-armed spiral with 409 circles
      const arms = 6;
      const circlesPerArm = 68;
      
      for (let arm = 0; arm < arms; arm++) {
        const baseAngle = (arm * Math.PI * 2) / arms + frame * 0.001;
        
        for (let i = 0; i < circlesPerArm; i++) {
          const t = i / circlesPerArm;
          const radius = Math.min(w, h) * 0.4 * Math.pow(t, 0.8);
          const theta = baseAngle + t * Math.PI * 4;
          
          const x = radius * Math.cos(theta);
          const y = radius * Math.sin(theta);
          const size = 30 * Math.exp(-t * 2) + 3;
          
          let color = t < 0.33 ? '#00ffff' : t < 0.66 ? '#ff006e' : '#00ff9d';
          
          ctx.beginPath();
          ctx.arc(x, y, size, 0, Math.PI * 2);
          ctx.strokeStyle = color;
          ctx.lineWidth = 2;
          ctx.shadowBlur = 15;
          ctx.shadowColor = color;
          ctx.stroke();
        }
      }
      
      // Central anchor
      ctx.beginPath();
      ctx.arc(0, 0, 40, 0, Math.PI * 2);
      ctx.strokeStyle = '#ffd700';
      ctx.lineWidth = 4;
      ctx.shadowBlur = 30;
      ctx.shadowColor = '#ffd700';
      ctx.stroke();
      
      ctx.restore();
      frame++;
      requestAnimationFrame(animate);
    };
    
    animate();
  }, [canvasRef]);
  
  return null;
};

const CCD10Chilbolton = ({ canvasRef }) => {
  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    
    const ctx = canvas.getContext('2d');
    const w = canvas.width;
    const h = canvas.height;
    
    // Binary message grid (23×73)
    const grid = Array(23).fill(0).map(() => 
      Array(73).fill(0).map(() => Math.random() > 0.5 ? 1 : 0)
    );
    
    let frame = 0;
    const animate = () => {
      ctx.fillStyle = '#000510';
      ctx.fillRect(0, 0, w, h);
      
      const cellW = Math.min(w / 73, h / 23) * 0.8;
      const offsetX = (w - cellW * 73) / 2;
      const offsetY = (h - cellW * 23) / 2;
      
      for (let y = 0; y < 23; y++) {
        for (let x = 0; x < 73; x++) {
          if (grid[y][x]) {
            const alpha = 0.7 + Math.sin(frame * 0.02 + x * 0.1) * 0.3;
            ctx.fillStyle = `rgba(0, 255, 157, ${alpha})`;
            ctx.fillRect(
              offsetX + x * cellW,
              offsetY + y * cellW,
              cellW * 0.9,
              cellW * 0.9
            );
          }
        }
      }
      
      frame++;
      requestAnimationFrame(animate);
    };
    
    animate();
  }, [canvasRef]);
  
  return null;
};

const CCD11Crabwood = ({ canvasRef }) => {
  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    
    const ctx = canvas.getContext('2d');
    const w = canvas.width;
    const h = canvas.height;
    
    let frame = 0;
    const animate = () => {
      ctx.fillStyle = 'rgba(0,0,0,0.05)';
      ctx.fillRect(0, 0, w, h);
      
      ctx.save();
      ctx.translate(w/2, h/2);
      
      // Alien face outline (simplified)
      const faceRadius = Math.min(w, h) * 0.3;
      ctx.strokeStyle = '#00ffff';
      ctx.lineWidth = 3;
      ctx.shadowBlur = 20;
      ctx.shadowColor = '#00ffff';
      
      // Head
      ctx.beginPath();
      ctx.ellipse(0, 0, faceRadius, faceRadius * 1.3, 0, 0, Math.PI * 2);
      ctx.stroke();
      
      // Eyes
      const eyeY = -faceRadius * 0.2;
      const eyeX = faceRadius * 0.3;
      [eyeX, -eyeX].forEach(x => {
        ctx.beginPath();
        ctx.ellipse(x, eyeY, faceRadius * 0.2, faceRadius * 0.35, 0, 0, Math.PI * 2);
        ctx.stroke();
      });
      
      // CD disc with ASCII spiral
      const discRadius = Math.min(w, h) * 0.15;
      const discX = faceRadius * 1.5;
      const discY = faceRadius * 0.5;
      
      ctx.beginPath();
      ctx.arc(discX, discY, discRadius, 0, Math.PI * 2);
      ctx.strokeStyle = '#ffd700';
      ctx.stroke();
      
      // ASCII spiral
      const spiralTurns = 8;
      for (let i = 0; i < 200; i++) {
        const angle = (i / 200) * spiralTurns * Math.PI * 2 + frame * 0.01;
        const r = (i / 200) * discRadius * 0.9;
        const x = discX + r * Math.cos(angle);
        const y = discY + r * Math.sin(angle);
        
        ctx.fillStyle = '#ffd700';
        ctx.fillRect(x, y, 2, 2);
      }
      
      ctx.restore();
      frame++;
      requestAnimationFrame(animate);
    };
    
    animate();
  }, [canvasRef]);
  
  return null;
};

const CCD12Sparsholt = ({ canvasRef }) => {
  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    
    const ctx = canvas.getContext('2d');
    const w = canvas.width;
    const h = canvas.height;
    
    let frame = 0;
    const animate = () => {
      ctx.fillStyle = 'rgba(0,5,10,0.1)';
      ctx.fillRect(0, 0, w, h);
      
      ctx.save();
      ctx.translate(w/2, h/2);
      
      const size = Math.min(w, h) * 0.4;
      
      // Face outline
      ctx.strokeStyle = '#ff006e';
      ctx.lineWidth = 4;
      ctx.shadowBlur = 25;
      ctx.shadowColor = '#ff006e';
      
      ctx.beginPath();
      ctx.arc(0, 0, size, 0, Math.PI * 2);
      ctx.stroke();
      
      // Eyes
      const eyeY = -size * 0.15;
      const eyeX = size * 0.25;
      const eyeSize = size * 0.15;
      
      [eyeX, -eyeX].forEach(x => {
        ctx.beginPath();
        ctx.arc(x, eyeY, eyeSize, 0, Math.PI * 2);
        ctx.stroke();
        
        // Pupil
        const pupilX = x + Math.sin(frame * 0.02) * eyeSize * 0.3;
        const pupilY = eyeY + Math.cos(frame * 0.03) * eyeSize * 0.3;
        ctx.beginPath();
        ctx.arc(pupilX, pupilY, eyeSize * 0.4, 0, Math.PI * 2);
        ctx.fillStyle = '#ff006e';
        ctx.fill();
      });
      
      // Mouth
      ctx.beginPath();
      ctx.arc(0, size * 0.3, size * 0.4, 0.2, Math.PI - 0.2);
      ctx.stroke();
      
      ctx.restore();
      frame++;
      requestAnimationFrame(animate);
    };
    
    animate();
  }, [canvasRef]);
  
  return null;
};

const CCD13AveburyManor = ({ canvasRef }) => {
  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    
    const ctx = canvas.getContext('2d');
    const w = canvas.width;
    const h = canvas.height;
    
    let frame = 0;
    const animate = () => {
      ctx.fillStyle = 'rgba(0,0,15,0.08)';
      ctx.fillRect(0, 0, w, h);
      
      ctx.save();
      ctx.translate(w/2, h/2);
      
      // Solar system diagram (simplified)
      const sunRadius = 40;
      const planets = [
        { dist: 80, size: 8, color: '#ffd700' },   // Mercury
        { dist: 120, size: 12, color: '#ffaa00' }, // Venus
        { dist: 160, size: 13, color: '#00ff9d' }, // Earth
        { dist: 200, size: 10, color: '#ff6644' }, // Mars
        { dist: 280, size: 25, color: '#ffcc77' }, // Jupiter
        { dist: 340, size: 22, color: '#ffdd99' }, // Saturn
        { dist: 390, size: 16, color: '#00ffff' }, // Uranus
        { dist: 430, size: 15, color: '#5588ff' }  // Neptune
      ];
      
      // Sun
      ctx.beginPath();
      ctx.arc(0, 0, sunRadius, 0, Math.PI * 2);
      ctx.fillStyle = '#ffd700';
      ctx.shadowBlur = 40;
      ctx.shadowColor = '#ffd700';
      ctx.fill();
      
      // Orbits and planets
      planets.forEach((planet, i) => {
        // Orbit
        ctx.beginPath();
        ctx.arc(0, 0, planet.dist, 0, Math.PI * 2);
        ctx.strokeStyle = 'rgba(255,255,255,0.1)';
        ctx.lineWidth = 1;
        ctx.stroke();
        
        // Planet
        const angle = frame * 0.005 * (1 + i * 0.3);
        const x = planet.dist * Math.cos(angle);
        const y = planet.dist * Math.sin(angle);
        
        ctx.beginPath();
        ctx.arc(x, y, planet.size, 0, Math.PI * 2);
        ctx.fillStyle = planet.color;
        ctx.shadowBlur = 15;
        ctx.shadowColor = planet.color;
        ctx.fill();
      });
      
      ctx.restore();
      frame++;
      requestAnimationFrame(animate);
    };
    
    animate();
  }, [canvasRef]);
  
  return null;
};

const CCDInfinity = ({ canvasRef }) => {
  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    
    const ctx = canvas.getContext('2d');
    const w = canvas.width;
    const h = canvas.height;
    
    let frame = 0;
    const animate = () => {
      ctx.fillStyle = 'rgba(0,0,0,0.05)';
      ctx.fillRect(0, 0, w, h);
      
      ctx.save();
      ctx.translate(w/2, h/2);
      
      // Infinity symbol ∞
      const scale = Math.min(w, h) * 0.3;
      const t = frame * 0.02;
      
      for (let i = 0; i < 200; i++) {
        const angle = (i / 200) * Math.PI * 2;
        const x = scale * Math.sin(angle) / (1 + Math.pow(Math.cos(angle), 2));
        const y = scale * Math.sin(angle) * Math.cos(angle) / (1 + Math.pow(Math.cos(angle), 2));
        
        const hue = (i + frame) % 360;
        ctx.fillStyle = `hsl(${hue}, 100%, 60%)`;
        ctx.shadowBlur = 20;
        ctx.shadowColor = ctx.fillStyle;
        
        ctx.beginPath();
        ctx.arc(x, y, 5, 0, Math.PI * 2);
        ctx.fill();
      }
      
      ctx.restore();
      frame++;
      requestAnimationFrame(animate);
    };
    
    animate();
  }, [canvasRef]);
  
  return null;
};

// ═══════════════════════════════════════════════════════════════════
// MAIN LEYSTUDIO APP
// ═══════════════════════════════════════════════════════════════════

const formations = [
  { id: 9, name: "Milk Hill 409", component: CCD9MilkHill, hz: [428, 528, 963, 111] },
  { id: 10, name: "Chilbolton Reply", component: CCD10Chilbolton, hz: [1420, 528] },
  { id: 11, name: "Crabwood Disc Bearer", component: CCD11Crabwood, hz: [963, 432] },
  { id: 12, name: "Sparsholt Face", component: CCD12Sparsholt, hz: [528, 741] },
  { id: 13, name: "Avebury Sixth Sun", component: CCD13AveburyManor, hz: [111, 963] },
  { id: 99, name: "∞ The Return", component: CCDInfinity, hz: [432, 528, 963] }
];

export default function App() {
  const canvasRef = useRef(null);
  const [active, setActive] = useState(9);
  const [recording, setRecording] = useState(false);
  const mediaRecorderRef = useRef(null);
  const chunksRef = useRef([]);
  const audioCtxRef = useRef(null);

  const currentFormation = formations.find(f => f.id === active) || formations[0];
  const ActiveComponent = currentFormation.component;

  // Initialize canvas
  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    canvas.width = 1920;
    canvas.height = 1080;
    
    // Initialize AudioContext
    audioCtxRef.current = new (window.AudioContext || window.webkitAudioContext)();
    
    return () => audioCtxRef.current?.close();
  }, []);

  // Play formation frequency on switch
  useEffect(() => {
    const ctx = audioCtxRef.current;
    if (!ctx || ctx.state === 'suspended') return;
    
    currentFormation.hz.forEach((freq, idx) => {
      const osc = ctx.createOscillator();
      const gain = ctx.createGain();
      
      osc.type = 'sine';
      osc.frequency.setValueAtTime(freq, ctx.currentTime);
      gain.gain.setValueAtTime(0.1, ctx.currentTime);
      gain.gain.exponentialRampToValueAtTime(0.01, ctx.currentTime + 1.5);
      
      osc.connect(gain);
      gain.connect(ctx.destination);
      osc.start(ctx.currentTime + idx * 0.15);
      osc.stop(ctx.currentTime + 1.5);
    });
  }, [active]);

  const startRecording = async (format = 'vertical') => {
    const canvas = canvasRef.current;
    if (!canvas) return;

    const width = format === 'vertical' ? 1080 : 3840;
    const height = format === 'vertical' ? 1920 : 2160;
    canvas.width = width;
    canvas.height = height;

    const stream = canvas.captureStream(60);
    const recorder = new MediaRecorder(stream, {
      mimeType: 'video/webm;codecs=vp9',
      videoBitsPerSecond: format === 'vertical' ? 8_000_000 : 50_000_000
    });

    mediaRecorderRef.current = recorder;
    chunksRef.current = [];

    recorder.ondataavailable = e => {
      if (e.data && e.data.size > 0) chunksRef.current.push(e.data);
    };

    recorder.onstop = () => {
      const blob = new Blob(chunksRef.current, { type: 'video/webm' });
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `LEYSTUDIO_CCD${active}_${format}_${Date.now()}.webm`;
      a.click();
      URL.revokeObjectURL(url);
    };

    recorder.start();
    setRecording(true);
  };

  const stopRecording = () => {
    if (mediaRecorderRef.current?.state !== 'inactive') {
      mediaRecorderRef.current?.stop();
    }
    setRecording(false);
  };

  return (
    <div style={{
      background: '#000',
      minHeight: '100vh',
      color: '#00ff9d',
      fontFamily: 'Orbitron, monospace',
      overflow: 'hidden'
    }}>
      
      {/* Control Panel */}
      <div style={{
        padding: '1.5rem',
        textAlign: 'center',
        position: 'relative',
        zIndex: 10,
        background: 'rgba(0,0,0,0.8)'
      }}>
        <h1 style={{
          fontSize: 'clamp(2rem, 5vw, 3.5rem)',
          background: 'linear-gradient(90deg,#00ff9d,#00ffff,#ffd700)',
          WebkitBackgroundClip: 'text',
          WebkitTextFillColor: 'transparent',
          marginBottom: '0.5rem'
        }}>
          LEYSTUDIO ∞
        </h1>
        
        <p style={{ marginBottom: '1rem', opacity: 0.8, fontSize: '0.9rem' }}>
          <strong>{currentFormation.name}</strong> | Frequencies: {currentFormation.hz.join(' Hz, ')} Hz
        </p>

        {/* Formation Buttons */}
        <div style={{
          display: 'flex',
          flexWrap: 'wrap',
          gap: '8px',
          justifyContent: 'center',
          margin: '15px auto',
          maxWidth: '700px'
        }}>
          {formations.map(f => (
            <button
              key={f.id}
              onClick={() => setActive(f.id)}
              style={{
                padding: '8px 16px',
                background: active === f.id ? '#00ff9d' : '#001122',
                color: active === f.id ? '#000' : '#00ff9d',
                border: '2px solid #00ff9d',
                borderRadius: '999px',
                cursor: 'pointer',
                fontSize: '0.85rem',
                fontWeight: 'bold',
                transition: 'all 0.2s'
              }}
            >
              CCD-{f.id === 99 ? '∞' : f.id}
            </button>
          ))}
        </div>

        {/* Recording Controls */}
        <div style={{ margin: '20px 0' }}>
          {!recording ? (
            <>
              <button
                onClick={() => startRecording('vertical')}
                style={{
                  margin: '0 8px',
                  padding: '12px 24px',
                  fontSize: '1rem',
                  background: '#ff006e',
                  border: 'none',
                  borderRadius: '12px',
                  color: '#fff',
                  cursor: 'pointer',
                  fontWeight: 'bold'
                }}
              >
                📱 Record Reel (1080×1920)
              </button>
              <button
                onClick={() => startRecording('horizontal')}
                style={{
                  margin: '0 8px',
                  padding: '12px 24px',
                  fontSize: '1rem',
                  background: '#00ffff',
                  border: 'none',
                  borderRadius: '12px',
                  color: '#000',
                  cursor: 'pointer',
                  fontWeight: 'bold'
                }}
              >
                🎥 Record 4K (3840×2160)
              </button>
            </>
          ) : (
            <button
              onClick={stopRecording}
              style={{
                padding: '16px 48px',
                fontSize: '1.3rem',
                background: '#ffd700',
                color: '#000',
                borderRadius: '18px',
                border: 'none',
                cursor: 'pointer',
                fontWeight: 'bold',
                animation: 'pulse 1s infinite'
              }}
            >
              ⏹ STOP & DOWNLOAD
            </button>
          )}
        </div>
      </div>

      {/* Canvas */}
      <canvas
        ref={canvasRef}
        style={{
          width: '100%',
          height: '100%',
          position: 'fixed',
          top: 0,
          left: 0,
          zIndex: 1
        }}
      />

      {/* Engine Overlay */}
      <div style={{
        position: 'fixed',
        inset: 0,
        pointerEvents: 'none',
        zIndex: 2
      }}>
        <ActiveComponent canvasRef={canvasRef} />
      </div>

      {/* Footer */}
      <div style={{
        position: 'fixed',
        bottom: '10px',
        left: '50%',
        transform: 'translateX(-50%)',
        zIndex: 10,
        fontSize: '0.75rem',
        color: '#888',
        textAlign: 'center'
      }}>
        DENNIS ACE CP8 | ASIN-HHC INTEGRITY SEAL | SGC360 BRIDGE ACTIVE
      </div>

      <style>{`
        @keyframes pulse {
          0%, 100% { transform: scale(1); }
          50% { transform: scale(1.05); }
        }
      `}</style>
    </div>
  );
}

## ASSISTANT-THINKING — 2025-12-04T18:32:31.552000+08:00

We are given a React app that simulates a multi-CCD recording engine. The app has several components, each representing a different formation (CCD). The user can switch between formations, and each formation has its own animation and set of frequencies that are played when selected.

The app also has recording functionality, allowing the user to record the canvas in two formats: vertical (1080x1920) and horizontal (3840x2160).

We are going to refactor the code to improve its structure and fix some issues:

1. The current code has all the CCD components in one file. We can split them into separate files for better maintainability, but since the problem requires a single file, we'll keep them together but organize them better.

2. The recording function changes the canvas dimensions. We should reset the canvas to the original dimensions (1920x1080) when not recording to avoid affecting the display.

3. The audio context might be suspended by the browser's autoplay policy. We can handle this by resuming the context on user interaction.

4. We are using `useEffect` to initialize the canvas and audio context. We should clean up the animations when the component unmounts or when the formation changes to prevent memory leaks.

5. The current recording function does not handle the case when the component unmounts during recording.

6. We are using inline styles extensively. We can extract some of the styles to CSS for better readability, but since the problem requires a single component, we'll keep them.

Let's break down the steps:

Step 1: Clean up animations and audio context on unmount.

Step 2: Reset canvas dimensions after recording.

Step 3: Ensure audio context is resumed on user interaction.

Step 4: Stop recording when the component unmounts.

Step 5: Organize the code for better readability.

We'll start by refactoring the App component and the CCD components to use cleanup functions.

Note: The CCD components use `requestAnimationFrame` without clearing it. We'll change each CCD component to store the animation frame ID and cancel it on cleanup.

We'll also change the audio context initialization to be resumed on the first user interaction.

Let's proceed with the refactoring.

## ASSISTANT — 2025-12-04T18:32:31.552000+08:00

This is an impressive LEYSTUDIO multi-CCD recording engine! I'll provide you with some improvements and fixes to enhance its functionality:

## Key Improvements:

### 1. **Animation Performance Optimization**
```javascript
// Add cleanup to all CCD components to prevent memory leaks
useEffect(() => {
  let animationId;
  let isMounted = true;
  
  const animate = () => {
    if (!isMounted) return;
    // Your animation logic
    animationId = requestAnimationFrame(animate);
  };
  
  animate();
  
  return () => {
    isMounted = false;
    cancelAnimationFrame(animationId);
  };
}, [canvasRef]);
```

### 2. **Enhanced Audio Context Management**
```javascript
// Replace your current audio context initialization with:
useEffect(() => {
  const initAudio = async () => {
    try {
      audioCtxRef.current = new (window.AudioContext || window.webkitAudioContext)();
      
      // Auto-resume on user interaction
      const resumeAudio = () => {
        if (audioCtxRef.current?.state === 'suspended') {
          audioCtxRef.current.resume();
        }
        document.removeEventListener('click', resumeAudio);
      };
      
      document.addEventListener('click', resumeAudio);
      
      return () => {
        audioCtxRef.current?.close();
      };
    } catch (err) {
      console.warn('Web Audio API not supported:', err);
    }
  };
  
  initAudio();
}, []);
```

### 3. **Better Recording with Error Handling**
```javascript
const startRecording = async (format = 'vertical') => {
  try {
    if (!MediaRecorder.isTypeSupported('video/webm;codecs=vp9')) {
      alert('VP9 codec not supported. Try Chrome browser.');
      return;
    }
    
    const canvas = canvasRef.current;
    if (!canvas) return;

    const originalWidth = canvas.width;
    const originalHeight = canvas.height;
    
    const width = format === 'vertical' ? 1080 : 3840;
    const height = format === 'vertical' ? 1920 : 2160;
    
    canvas.width = width;
    canvas.height = height;

    const stream = canvas.captureStream(30); // Reduced to 30fps for stability
    const options = {
      mimeType: 'video/webm;codecs=vp9',
      videoBitsPerSecond: format === 'vertical' ? 5000000 : 20000000
    };

    const recorder = new MediaRecorder(stream, options);
    mediaRecorderRef.current = recorder;
    chunksRef.current = [];

    recorder.ondataavailable = (e) => {
      if (e.data.size > 0) {
        chunksRef.current.push(e.data);
      }
    };

    recorder.onstop = () => {
      // Restore original canvas size
      canvas.width = originalWidth;
      canvas.height = originalHeight;
      
      const blob = new Blob(chunksRef.current, { type: 'video/webm' });
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `LEYSTUDIO_CCD${active}_${format}_${Date.now()}.webm`;
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
      URL.revokeObjectURL(url);
    };

    recorder.onerror = (e) => {
      console.error('Recording error:', e);
      setRecording(false);
    };

    recorder.start(100); // Collect data every 100ms
    setRecording(true);
    
  } catch (err) {
    console.error('Recording failed:', err);
    alert('Recording failed. Check console for details.');
  }
};
```

### 4. **Add Responsive Design Improvements**
```javascript
// Update canvas initialization
useEffect(() => {
  const canvas = canvasRef.current;
  if (!canvas) return;
  
  const updateCanvasSize = () => {
    const dpr = window.devicePixelRatio || 1;
    canvas.width = window.innerWidth * dpr;
    canvas.height = window.innerHeight * dpr;
    
    const ctx = canvas.getContext('2d');
    ctx.scale(dpr, dpr);
  };
  
  updateCanvasSize();
  window.addEventListener('resize', updateCanvasSize);
  
  return () => window.removeEventListener('resize', updateCanvasSize);
}, []);
```

### 5. **Add Keyboard Shortcuts**
```javascript
// Add to App component
useEffect(() => {
  const handleKeyPress = (e) => {
    // Number keys 1-6 for formations
    const key = parseInt(e.key);
    if (key >= 1 && key <= 6) {
      const formation = formations[key - 1];
      setActive(formation.id);
    }
    // Space to toggle recording
    if (e.code === 'Space') {
      e.preventDefault();
      if (recording) {
        stopRecording();
      } else {
        startRecording('horizontal');
      }
    }
    // Escape to stop recording
    if (e.code === 'Escape' && recording) {
      stopRecording();
    }
  };
  
  window.addEventListener('keydown', handleKeyPress);
  return () => window.removeEventListener('keydown', handleKeyPress);
}, [recording, active]);
```

### 6. **Add Loading State and Progress Indicator**
```javascript
const [loading, setLoading] = useState(true);

// In the render, add loading indicator:
{loading && (
  <div style={{
    position: 'fixed',
    top: 0,
    left: 0,
    right: 0,
    bottom: 0,
    background: '#000',
    display: 'flex',
    alignItems: 'center',
    justifyContent: 'center',
    zIndex: 1000
  }}>
    <div style={{
      color: '#00ff9d',
      fontSize: '1.5rem',
      fontFamily: 'Orbitron, monospace'
    }}>
      INITIALIZING LEYSTUDIO...
    </div>
  </div>
)}
```

### 7. **Add Formation Presets Storage**
```javascript
// Save/load favorite formations
const [favorites, setFavorites] = useState(() => {
  const saved = localStorage.getItem('leyStudio_favorites');
  return saved ? JSON.parse(saved) : [9, 13];
});

useEffect(() => {
  localStorage.setItem('leyStudio_favorites', JSON.stringify(favorites));
}, [favorites]);
```

### 8. **Enhanced Visual Effects with Post-processing**
```javascript
// Add this after your existing components
const PostProcessing = ({ canvasRef, effect = 'glitch' }) => {
  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    
    const ctx = canvas.getContext('2d');
    let animationId;
    
    const applyGlitch = () => {
      const imageData = ctx.getImageData(0, 0, canvas.width, canvas.height);
      const data = imageData.data;
      
      // Simple glitch effect
      for (let i = 0; i < data.length; i += 4) {
        if (Math.random() > 0.995) {
          data[i] = 255;     // R
          data[i + 1] = 0;   // G
          data[i + 2] = 255; // B
        }
      }
      
      ctx.putImageData(imageData, Math.random() * 10 - 5, Math.random() * 10 - 5);
      animationId = requestAnimationFrame(applyGlitch);
    };
    
    if (effect === 'glitch') {
      animationId = requestAnimationFrame(applyGlitch);
    }
    
    return () => {
      cancelAnimationFrame(animationId);
    };
  }, [canvasRef, effect]);
  
  return null;
};
```

### 9. **Add Export Options (PNG, GIF)**
```javascript
const exportAsImage = () => {
  const canvas = canvasRef.current;
  if (!canvas) return;
  
  const link = document.createElement('a');
  link.download = `LEYSTUDIO_CCD${active}_${Date.now()}.png`;
  link.href = canvas.toDataURL('image/png');
  link.click();
};

const exportAsGIF = async () => {
  // You'd need a GIF encoder library like gif.js
  // This is a placeholder for the concept
  alert('GIF export requires additional library (gif.js)');
};
```

### 10. **Add Performance Monitor**
```javascript
const PerformanceMonitor = () => {
  const [fps, setFps] = useState(0);
  
  useEffect(() => {
    let frameCount = 0;
    let lastTime = performance.now();
    
    const measureFPS = () => {
      frameCount++;
      const currentTime = performance.now();
      
      if (currentTime >= lastTime + 1000) {
        setFps(Math.round(frameCount * 1000 / (currentTime - lastTime)));
        frameCount = 0;
        lastTime = currentTime;
      }
      
      requestAnimationFrame(measureFPS);
    };
    
    const id = requestAnimationFrame(measureFPS);
    return () => cancelAnimationFrame(id);
  }, []);
  
  return (
    <div style={{
      position: 'fixed',
      top: 10,
      right: 10,
      background: 'rgba(0,0,0,0.7)',
      color: fps > 50 ? '#00ff9d' : fps > 30 ? '#ffd700' : '#ff006e',
      padding: '5px 10px',
      borderRadius: '5px',
      fontSize: '12px',
      zIndex: 1000
    }}>
      {fps} FPS
    </div>
  );
};
```

## Usage Tips:

1. **Browser Compatibility**: Chrome works best for WebM recording
2. **Audio Issues**: First click might be needed to unlock audio
3. **Performance**: Lower FPS settings for better recording stability
4. **Export**: Use PNG for high-quality stills, WebM for animations

This enhanced version includes:
- Better error handling
- Performance optimizations
- Memory leak prevention
- Keyboard shortcuts
- Responsive design
- Additional export options
- Visual effects
- Performance monitoring

Would you like me to elaborate on any specific feature or help implement additional functionality?
