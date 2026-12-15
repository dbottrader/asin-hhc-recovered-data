// spiral04-geometry.js - Spiral 04: Geometry Logic (Open Surface) - ULTIMATE & EXPOSED PRODUCTION VERSION

const canvas = document.getElementById('spiral-04-canvas');
const ctx = canvas.getContext('2d');

// --- Configuration Constants (Easy Layout Control) ---
const VIEWPORT_SCALE = 0.8; // Defines the virtual viewable area (80%)
const AMP_SCALAR = 2.5;     // Factor to calculate amplitude based on the viewable area

let animationFrameId;
let time = 0; 
let fx, fy, phase, amplitude;
let currentAfid = 'AFID-01'; 
let curveBaseHue = 180; 

const dpr = window.devicePixelRatio || 1; 

// --- I. Harmonic Expansion: AFID-to-Parameter Translation ---
function getLissajousParameters(afid) {
    const mapping = {
        'AFID-01': [3, 4, Math.PI / 2, 180], 
        'AFID-02': [5, 4, 0,           300], 
        'AFID-03': [1, 2, Math.PI / 4, 210]  
    };
    
    const [dfx, dfy, dphase, dhue] = mapping['AFID-01'];
    const [pfx, pfy, pphase, phue] = mapping[afid] || [dfx, dfy, dphase, dhue];
    
    return { fx: pfx, fy: pfy, phase: pphase, baseHue: phue };
}

// Function to update the Active Frequency ID and parameters (EXPORTED)
export function setActiveFrequency(newAfid) {
    const params = getLissajousParameters(newAfid);
    fx = params.fx;
    fy = params.fy;
    phase = params.phase;
    curveBaseHue = params.baseHue; 
    currentAfid = newAfid;
    time = 0; 

    if (process.env.NODE_ENV === 'development') {
        console.log(`Harmonic Correction: AFID ${newAfid} translated to [${fx}:${fy}] ratio (Base Hue: ${curveBaseHue}).`);
    }
}

// --- II. Canvas Rendering Environment: Setup and Management ---
function resizeCanvas() {
    const virtualWidth = window.innerWidth * VIEWPORT_SCALE;
    const virtualHeight = window.innerHeight * VIEWPORT_SCALE;
    
    canvas.width = virtualWidth * dpr;
    canvas.height = virtualHeight * dpr;
    
    canvas.style.width = `${virtualWidth}px`;
    canvas.style.height = `${virtualHeight}px`;

    ctx.scale(dpr, dpr);
    
    const minDimension = Math.min(virtualWidth, virtualHeight);
    amplitude = minDimension / AMP_SCALAR; 
    
    if (animationFrameId) {
        cancelAnimationFrame(animationFrameId);
        animationFrameId = null;
    }
    drawGeometry();
}
window.addEventListener('resize', resizeCanvas);

// UI Layer Guarding and Interaction
canvas.addEventListener('click', e => {
    e.stopPropagation(); 
    
    const ids = ['AFID-01', 'AFID-02', 'AFID-03'];
    const currentIndex = ids.indexOf(currentAfid);
    const nextIndex = (currentIndex + 1) % ids.length;
    const nextAfid = ids[nextIndex];
    setActiveFrequency(nextAfid);
});

// **Optional Micro-refinement: Add keyboard navigation for AFID cycling**
// Uses a simple check for the spacebar (' ') to trigger the same cycling logic as the click.
window.addEventListener('keydown', e => {
    if (e.key === ' ') {
        e.preventDefault(); // Prevent default spacebar action (like scrolling)
        canvas.click(); // Trigger the existing, safe click-based cycling logic
    }
});

// Lifecycle Cleanup
window.addEventListener('beforeunload', () => {
    if (animationFrameId) {
        cancelAnimationFrame(animationFrameId);
    }
});

// **Optional Micro-refinement: Provide external API hook for frequency modulation**
// Safely expose the control function to the global window object for cross-module access.
window.HOS_Spiral04 = { 
    setActiveFrequency: setActiveFrequency 
};

// Initialize parameters and canvas size
setActiveFrequency(currentAfid); 
resizeCanvas(); 

// Performance Control: Frame Throttling
let lastTimestamp = 0;
const targetFPS = 60;
const frameInterval = 1000 / targetFPS; 

// Core Drawing Function: The Real-Time Heartbeat
function drawGeometry(timestamp = 0) {
    
    animationFrameId = requestAnimationFrame(drawGeometry);
    
    if (timestamp - lastTimestamp < frameInterval) {
        return; 
    }
    lastTimestamp = timestamp; 

    const viewWidth = window.innerWidth * VIEWPORT_SCALE;
    const viewHeight = window.innerHeight * VIEWPORT_SCALE;
    
    // Smart Clear/Fade Strategy
    ctx.fillStyle = 'rgba(13, 17, 23, 0.05)'; 
    ctx.fillRect(0, 0, viewWidth, viewHeight);

    // State Integrity: SAVE
    ctx.save(); 

    // Translation and Transformation
    ctx.translate(viewWidth / 2, viewHeight / 2);
    ctx.rotate(time * 0.005); 

    // Adaptive Amplitude Pulse (The HOS Heartbeat)
    const ampMod = 1 + 0.02 * Math.sin(time * 0.02);
    
    // Adaptive Color Pulse
    const huePulse = (Math.sin(time * 0.05) * 5) + curveBaseHue; 
    ctx.strokeStyle = `hsl(${huePulse}, 100%, 60%)`;
    ctx.lineWidth = 1.5;
    
    ctx.beginPath();
    
    // Lissajous Coordinate Calculation with Amplitude Modulation
    for (let t = 0; t <= 2 * Math.PI; t += 0.01) {
        const x = amplitude * ampMod * Math.sin(fx * t + phase); 
        const y = amplitude * ampMod * Math.sin(fy * t); 
        
        if (t === 0) {
            ctx.moveTo(x, y); 
        } else {
            ctx.lineTo(x, y); 
        }
    }

    // Final Rendering
    ctx.stroke();

    // State Integrity: RESTORE
    ctx.restore(); 

    time += 1; 
}