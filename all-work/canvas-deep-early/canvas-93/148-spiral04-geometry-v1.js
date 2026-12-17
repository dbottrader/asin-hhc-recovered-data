// spiral04-geometry.js - Spiral 04: Geometry Logic (Open Surface)

// II.A. Algorithmic Selection: Primary Candidate (Lissajous Curves)
// This function simulates the translation of an Active Frequency ID (AFID)
// from Spiral 03 into the necessary frequency and phase ratios.
function getLissajousParameters(afid) {
    // Example mapping: AFID -> [f_x, f_y, phase_shift]
    const mapping = {
        'AFID-01': [3, 4, Math.PI / 2], // Standard figure-eight / trefoil
        'AFID-02': [5, 4, 0],          // More complex, intricate form
        'AFID-03': [1, 2, Math.PI / 4]  // Simple, oscillating pattern
    };
    // Default to a 3:4 ratio if the AFID is not found
    return mapping[afid] || [3, 4, Math.PI / 2]; 
}

// II.B. Canvas Rendering Environment and Performance Strategy
const canvas = document.getElementById('spiral-04-canvas');
const ctx = canvas.getContext('2d');

let animationFrameId;
let time = 0; // The time variable drives the animation and curve progression

// Set initial canvas dimensions
function resizeCanvas() {
    canvas.width = 600;
    canvas.height = 600;
}
resizeCanvas();

const [fx, fy, phase] = getLissajousParameters('AFID-01'); // Start with 'AFID-01'
const amplitude = canvas.width / 2.5; // Controls the size of the curve

// Core Drawing Function: Translating Harmonic Ratios (fx, fy) into Form
function drawGeometry() {
    // Optimization Mandate: Smart Clear Strategy (clearing the entire canvas for simplicity here,
    // but a bounding-box clear would be used for max efficiency as per the mandate)
    ctx.clearRect(0, 0, canvas.width, canvas.height);

    // Context Management and State Integrity: SAVE
    // Save the default, untransformed coordinate system state.
    ctx.save(); 

    // Move the coordinate origin to the center of the canvas for easier drawing.
    ctx.translate(canvas.width / 2, canvas.height / 2);
    
    // Optional: Add a subtle rotation transformation for dynamism
    ctx.rotate(time * 0.005); 

    // Define the drawing style for the Form
    ctx.strokeStyle = '#00ffaa';
    ctx.lineWidth = 1.5;
    
    // Begin the path for the Lissajous curve
    ctx.beginPath();
    
    // II.A. Implementation Strategy: Iterative coordinate calculation
    // 't' is the parameter that traces the curve over time (0 to 2*PI is one cycle).
    for (let t = 0; t <= 2 * Math.PI; t += 0.01) {
        // Lissajous Equation: 
        // x(t) = A * sin(f_x * t + phase)
        // y(t) = B * sin(f_y * t)
        const x = amplitude * Math.sin(fx * t + phase);
        const y = amplitude * Math.sin(fy * t);
        
        if (t === 0) {
            ctx.moveTo(x, y); // Start the curve
        } else {
            ctx.lineTo(x, y); // Continue the curve
        }
    }

    // Final Rendering: Stroke the path to display the Form
    ctx.stroke();

    // Context Management and State Integrity: RESTORE
    // Restore the canvas context to the state saved by ctx.save(). 
    // This prevents the rotation/translation from affecting subsequent draws (e.g., a fixed frame).
    ctx.restore(); 

    // Increment time for the next frame
    time += 1; 
    
    // Request the next frame for the real-time heartbeat
    animationFrameId = requestAnimationFrame(drawGeometry);
}

// Start the real-time heartbeat animation
drawGeometry();

// Optional: A function to allow external modules (future Spirals) to update the AFID
export function setActiveFrequency(newAfid) {
    const newParams = getLissajousParameters(newAfid);
    fx = newParams[0];
    fy = newParams[1];
    phase = newParams[2];
    // A log is useful to verify the Harmonic Expansion translation
    console.log(`Harmonic Correction: AFID ${newAfid} translated to [${fx}:${fy}] ratio.`);
}