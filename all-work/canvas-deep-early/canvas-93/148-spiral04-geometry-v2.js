// spiral04-geometry.js - Spiral 04: Geometry Logic (Open Surface)

const canvas = document.getElementById('spiral-04-canvas');
const ctx = canvas.getContext('2d');

let animationFrameId;
let time = 0; 
let fx, fy, phase, amplitude;

// I. Harmonic Expansion: AFID-to-Parameter Translation
function getLissajousParameters(afid) {
    // Example mapping: AFID -> [f_x, f_y, phase_shift]
    const mapping = {
        'AFID-01': [3, 4, Math.PI / 2], 
        'AFID-02': [5, 4, 0],          
        'AFID-03': [1, 2, Math.PI / 4]  
    };
    return mapping[afid] || [3, 4, Math.PI / 2]; 
}

// II.B. Canvas Rendering Environment: Dynamic Sizing and Initialization
function resizeCanvas() {
    // Dynamic sizing based on the viewport (80% of inner window)
    canvas.width = window.innerWidth * 0.8;
    canvas.height = window.innerHeight * 0.8;
    
    // Recalculate amplitude based on the new, potentially smaller dimension
    const minDimension = Math.min(canvas.width, canvas.height);
    amplitude = minDimension / 2.5; 
    
    // Restart the animation to immediately apply the new size/amplitude
    if (animationFrameId) {
        cancelAnimationFrame(animationFrameId);
        drawGeometry();
    }
}

// Event Listener for Dynamic Sizing
// This ensures the Form scales correctly if the dashboard viewport changes.
window.addEventListener('resize', resizeCanvas);

// Initialize parameters and canvas size
[fx, fy, phase] = getLissajousParameters('AFID-01'); // Start with 'AFID-01'
resizeCanvas(); // Initial call to set size and amplitude

// Core Drawing Function: The Real-Time Heartbeat
function drawGeometry() {
    
    // **Optimization Mandate: Smart Clear/Fade Strategy**
    // By drawing a semi-transparent rectangle over the canvas, we achieve a 'trailing' or 'fade'
    // effect, which is often more efficient than clearing the entire canvas, and visually
    // superior to a full clear for continuous motion.
    ctx.fillStyle = 'rgba(13, 17, 23, 0.05)'; // Dark background with low opacity (0.05 is a light fade)
    ctx.fillRect(0, 0, canvas.width, canvas.height);

    // Context Management and State Integrity: SAVE
    ctx.save(); 

    // Move the coordinate origin to the center of the canvas
    ctx.translate(canvas.width / 2, canvas.height / 2);
    
    // Apply a subtle rotation transformation
    ctx.rotate(time * 0.005); 

    // Define the drawing style for the Form
    ctx.strokeStyle = '#00ffaa';
    ctx.lineWidth = 1.5;
    
    ctx.beginPath();
    
    // II.A. Implementation Strategy: Lissajous Coordinate Calculation
    for (let t = 0; t <= 2 * Math.PI; t += 0.01) {
        // x(t) = A * sin(f_x * t + phase) ; y(t) = B * sin(f_y * t)
        const x = amplitude * Math.sin(fx * t + phase);
        const y = amplitude * Math.sin(fy * t);
        
        if (t === 0) {
            ctx.moveTo(x, y); 
        } else {
            ctx.lineTo(x, y); 
        }
    }

    // Final Rendering: Stroke the path
    ctx.stroke();

    // Context Management and State Integrity: RESTORE
    ctx.restore(); 

    // Increment time for the next frame
    time += 1; 
    
    // Request the next frame
    animationFrameId = requestAnimationFrame(drawGeometry);
}

// Start the real-time heartbeat animation
drawGeometry();

// Optional: Function to allow external modules (future Spirals) to update the AFID
export function setActiveFrequency(newAfid) {
    [fx, fy, phase] = getLissajousParameters(newAfid);
    time = 0; // Reset time to start the new form cleanly
    console.log(`Harmonic Correction: AFID ${newAfid} translated to [${fx}:${fy}] ratio.`);
}