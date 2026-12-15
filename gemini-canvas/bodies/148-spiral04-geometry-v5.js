// spiral04-geometry.js - Spiral 04: Geometry Logic (Open Surface) - ULTIMATE PRODUCTION VERSION

const canvas = document.getElementById('spiral-04-canvas');
const ctx = canvas.getContext('2d');

let animationFrameId;
let time = 0; 
let fx, fy, phase, amplitude;
let currentAfid = 'AFID-01'; 
let curveBaseHue = 180; 

// 1. High-DPI Scaling Factor
const dpr = window.devicePixelRatio || 1; 

// --- I. Harmonic Expansion: AFID-to-Parameter Translation ---
function getLissajousParameters(afid) {
    // AFID -> [f_x, f_y, phase_shift, color_hue]
    const mapping = {
        'AFID-01': [3, 4, Math.PI / 2, 180], 
        'AFID-02': [5, 4, 0,           300], 
        'AFID-03': [1, 2, Math.PI / 4, 210]  
    };
    
    const [dfx, dfy, dphase, dhue] = mapping['AFID-01'];
    const [pfx, pfy, pphase, phue] = mapping[afid] || [dfx, dfy, dphase, dhue];
    
    return { fx: pfx, fy: pfy, phase: pphase, baseHue: phue };
}

// Function to update the Active Frequency ID and parameters
export function setActiveFrequency(newAfid) {
    const params = getLissajousParameters(newAfid);
    fx = params.fx;
    fy = params.fy;
    phase = params.phase;
    curveBaseHue = params.baseHue; 
    currentAfid = newAfid;
    time = 0; 

    // **2. Wrap console logging in development check**
    // This ensures production logs are silenced, maintaining a clean environment.
    if (process.env.NODE_ENV === 'development') {
        console.log(`Harmonic Correction: AFID ${newAfid} translated to [${fx}:${fy}] ratio (Base Hue: ${curveBaseHue}).`);
    }
}

// --- II. Canvas Rendering Environment: Setup and Management ---
function resizeCanvas() {
    // **1. Use devicePixelRatio to scale resolution**
    // Set the drawing buffer size (internal resolution)
    canvas.width = window.innerWidth * 0.8 * dpr;
    canvas.height = window.innerHeight * 0.8 * dpr;
    
    // Set the CSS size (display size) to the intended virtual size (without dpr)
    canvas.style.width = `${window.innerWidth * 0.8}px`;
    canvas.style.height = `${window.innerHeight * 0.8}px`;

    // Scale the context based on DPR so all drawing operations are correctly magnified
    ctx.scale(dpr, dpr);
    
    const minDimension = Math.min(window.innerWidth * 0.8, window.innerHeight * 0.8);
    amplitude = minDimension / 2.5; 
    
    if (animationFrameId) {
        cancelAnimationFrame(animationFrameId);
        animationFrameId = null;
    }
    drawGeometry();
}
window.addEventListener('resize', resizeCanvas);

// UI Layer Guarding and Interaction
canvas.addEventListener('click', e => {
    // Stop propagation to shield underlying Electron UI layers
    e.stopPropagation(); 
    
    const ids = ['AFID-01', 'AFID-02', 'AFID-03'];
    const currentIndex = ids.indexOf(currentAfid);
    const nextIndex = (currentIndex + 1) % ids.length;
    const nextAfid = ids[nextIndex];
    setActiveFrequency(nextAfid);
});

// Lifecycle Cleanup
window.addEventListener('beforeunload', () => {
    if (animationFrameId) {
        cancelAnimationFrame(animationFrameId);
    }
});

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
    
    // Frame-rate governor
    if (timestamp - lastTimestamp < frameInterval) {
        return; 
    }
    lastTimestamp = timestamp; 

    // Smart Clear/Fade Strategy (Note: Rect dimensions here use the DYNAMICALLY SCALED size, 
    // which is the size without the DPR scaling applied, due to ctx.scale(dpr, dpr) earlier)
    const viewWidth = window.innerWidth * 0.8;
    const viewHeight = window.innerHeight * 0.8;
    
    ctx.fillStyle = 'rgba(13, 17, 23, 0.05)'; 
    ctx.fillRect(0, 0, viewWidth, viewHeight);

    // State Integrity: SAVE
    ctx.save(); 

    // Translation and Transformation (using the viewport dimensions)
    ctx.translate(viewWidth / 2, viewHeight / 2);
    ctx.rotate(time * 0.005); 

    // Adaptive Color Pulse: HSL for Living-Light Effect
    const huePulse = (Math.sin(time * 0.05) * 5) + curveBaseHue; 
    ctx.strokeStyle = `hsl(${huePulse}, 100%, 60%)`;
    ctx.lineWidth = 1.5;
    
    ctx.beginPath();
    
    // Lissajous Coordinate Calculation
    for (let t = 0; t <= 2 * Math.PI; t += 0.01) {
        const x = amplitude * Math.sin(fx * t + phase);
        const y = amplitude * Math.sin(fy * t);
        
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

    // Increment time for the next frame
    time += 1; 
}