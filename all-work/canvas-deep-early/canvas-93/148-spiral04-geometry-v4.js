// spiral04-geometry.js - Spiral 04: Geometry Logic (Open Surface) - PRODUCTION VERSION

const canvas = document.getElementById('spiral-04-canvas');
const ctx = canvas.getContext('2d');

let animationFrameId;
let time = 0; 
let fx, fy, phase, amplitude;
let currentAfid = 'AFID-01'; 
let curveBaseHue = 180; // Base hue for HSL color (180 is cyan/teal)

// --- I. Harmonic Expansion: AFID-to-Parameter Translation ---
function getLissajousParameters(afid) {
    // Example mapping: AFID -> [f_x, f_y, phase_shift, color_hue]
    const mapping = {
        'AFID-01': [3, 4, Math.PI / 2, 180], // Cyan/Teal
        'AFID-02': [5, 4, 0,           300], // Magenta
        'AFID-03': [1, 2, Math.PI / 4, 210]  // Azure/Light Blue
    };
    
    // Default to 'AFID-01' parameters if key is missing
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
    curveBaseHue = params.baseHue; // Set the base hue for the Form
    currentAfid = newAfid;
    time = 0; // Reset time to start the new form cleanly
    console.log(`Harmonic Correction: AFID ${newAfid} translated to [${fx}:${fy}] ratio (Base Hue: ${curveBaseHue}).`);
}

// --- II. Canvas Rendering Environment: Setup and Management ---
function resizeCanvas() {
    canvas.width = window.innerWidth * 0.8;
    canvas.height = window.innerHeight * 0.8;
    
    const minDimension = Math.min(canvas.width, canvas.height);
    amplitude = minDimension / 2.5; 
    
    if (animationFrameId) {
        cancelAnimationFrame(animationFrameId);
        animationFrameId = null;
    }
    drawGeometry();
}
window.addEventListener('resize', resizeCanvas);

// **1. Add pointer lock guard for UI layers**
// Prevent the click event from propagating up to other potential UI elements 
// if the canvas is within a complex Electron layout.
canvas.addEventListener('click', e => e.stopPropagation());

// User Interaction: Click to Cycle AFIDs (Click is now on the canvas only)
canvas.addEventListener('click', () => {
    const ids = ['AFID-01', 'AFID-02', 'AFID-03'];
    const currentIndex = ids.indexOf(currentAfid);
    const nextIndex = (currentIndex + 1) % ids.length;
    const nextAfid = ids[nextIndex];
    setActiveFrequency(nextAfid);
});

// **2. Use requestAnimationFrame cancelation on page unload**
// Essential for graceful teardown and preventing memory leaks when the 
// Electron renderer thread closes or reloads.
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
    
    // Performance check
    if (timestamp - lastTimestamp < frameInterval) {
        return; 
    }
    lastTimestamp = timestamp; 

    // Optimization Mandate: Smart Clear/Fade Strategy
    ctx.fillStyle = 'rgba(13, 17, 23, 0.05)'; 
    ctx.fillRect(0, 0, canvas.width, canvas.height);

    // State Integrity: SAVE
    ctx.save(); 

    // Translation and Transformation
    ctx.translate(canvas.width / 2, canvas.height / 2);
    ctx.rotate(time * 0.005); 

    // **3. Adaptive Color Pulse: HSL for Living-Light Effect**
    // The sine function modulates the hue (0 to 360) around the curveBaseHue.
    // The time factor (0.05) controls the speed of the pulse.
    const huePulse = (Math.sin(time * 0.05) * 5) + curveBaseHue; // Oscillates by +/- 5 degrees
    
    // Use HSL (Hue, Saturation, Lightness) for dynamic color.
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