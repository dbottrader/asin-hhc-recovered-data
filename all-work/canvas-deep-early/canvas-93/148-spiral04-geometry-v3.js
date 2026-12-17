// spiral04-geometry.js - Spiral 04: Geometry Logic (Open Surface) - ENHANCED VERSION

const canvas = document.getElementById('spiral-04-canvas');
const ctx = canvas.getContext('2d');

let animationFrameId;
let time = 0; 
let fx, fy, phase, amplitude;
let currentAfid = 'AFID-01'; // Tracks the current active AFID
let curveColor = '#00ffaa';  // Default color (Vault Glow)

// --- I. Harmonic Expansion: AFID-to-Parameter Translation ---
function getLissajousParameters(afid) {
    // Example mapping: AFID -> [f_x, f_y, phase_shift, color_hue]
    const mapping = {
        'AFID-01': [3, 4, Math.PI / 2, '#00ffaa'],  // Greenish-Cyan
        'AFID-02': [5, 4, 0,           '#ff33cc'],  // Magenta
        'AFID-03': [1, 2, Math.PI / 4, '#33ccff']   // Light Blue
    };
    // Default to 'AFID-01' parameters if key is missing
    const [dfx, dfy, dphase, dcolor] = mapping['AFID-01'];
    const [pfx, pfy, pphase, pcolor] = mapping[afid] || [dfx, dfy, dphase, dcolor];
    
    return { fx: pfx, fy: pfy, phase: pphase, color: pcolor };
}

// Function to update the Active Frequency ID and parameters
export function setActiveFrequency(newAfid) {
    const params = getLissajousParameters(newAfid);
    fx = params.fx;
    fy = params.fy;
    phase = params.phase;
    curveColor = params.color; // **3. Color Modulation**
    currentAfid = newAfid;
    time = 0; // Reset time to start the new form cleanly
    console.log(`Harmonic Correction: AFID ${newAfid} translated to [${fx}:${fy}] ratio and hue ${curveColor}.`);
}

// --- II. Canvas Rendering Environment: Setup and Management ---
function resizeCanvas() {
    canvas.width = window.innerWidth * 0.8;
    canvas.height = window.innerHeight * 0.8;
    
    const minDimension = Math.min(canvas.width, canvas.height);
    amplitude = minDimension / 2.5; 
    
    // Animation safety: Cancel existing frame before restart
    if (animationFrameId) {
        cancelAnimationFrame(animationFrameId);
        animationFrameId = null;
    }
    drawGeometry();
}
window.addEventListener('resize', resizeCanvas);

// **2. User Interaction: Click to Cycle AFIDs**
window.addEventListener('click', () => {
    const ids = ['AFID-01', 'AFID-02', 'AFID-03'];
    const currentIndex = ids.indexOf(currentAfid);
    const nextIndex = (currentIndex + 1) % ids.length;
    const nextAfid = ids[nextIndex];
    setActiveFrequency(nextAfid);
});

// Initialize parameters and canvas size
setActiveFrequency(currentAfid); // Initial setup
resizeCanvas(); 

// **1. Performance Control: Frame Throttling**
let lastTimestamp = 0;
const targetFPS = 60;
const frameInterval = 1000 / targetFPS; // Target interval in ms (~16.6ms for 60FPS)

// Core Drawing Function: The Real-Time Heartbeat
function drawGeometry(timestamp = 0) {
    
    animationFrameId = requestAnimationFrame(drawGeometry);
    
    // Check if enough time has passed since the last draw to maintain target FPS
    if (timestamp - lastTimestamp < frameInterval) {
        return; 
    }
    lastTimestamp = timestamp; // Update the timestamp for the next frame check

    // Optimization Mandate: Smart Clear/Fade Strategy
    // The alpha value (0.05) controls the length of the motion trail.
    ctx.fillStyle = 'rgba(13, 17, 23, 0.05)'; 
    ctx.fillRect(0, 0, canvas.width, canvas.height);

    // State Integrity: SAVE
    ctx.save(); 

    // Translation and Transformation
    ctx.translate(canvas.width / 2, canvas.height / 2);
    ctx.rotate(time * 0.005); 

    // Apply Color Modulation
    ctx.strokeStyle = curveColor;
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

// Start the real-time heartbeat animation
// Note: The call to drawGeometry is made within resizeCanvas, which is called once at initialization.