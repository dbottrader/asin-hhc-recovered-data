/* ===== MILK HILL VISUALIZER v3.2 ===== */

// ===== GLOBAL STATE =====
const state = {
  isAnimating: false,
  animationMode: 'spin',
  baseRotation: 0,
  animationSpeed: 0.005,
  brightness: 0.7,
  frameCount: 0,
  lastFrameTime: 0,
  fps: 60,
  activeOscillators: []
};

// ===== INITIALIZATION =====
document.addEventListener('DOMContentLoaded', () => {
  console.log('🌀 Milk Hill Visualizer v3.2 Initializing...');
  
  // Initialize canvas
  canvasManager.init();
  
  // Set up UI controls
  uiController.init();
  
  // Initialize particle background
  particleSystem.init();
  
  // Start render loop
  requestAnimationFrame(renderLoop);
  
  // Log initialization
  consoleLog.add('Visualizer initialized. Ready for harmonic exploration.', 'system');
  consoleLog.add('6-fold spiral rendered with 409 circles.', 'status');
  
  // Simulate node connection
  simulateNodeBroadcast();
});

// ===== CANVAS MANAGER =====
const canvasManager = {
  canvas: null,
  ctx: null,
  width: 0,
  height: 0,
  
  init() {
    this.canvas = document.getElementById('spiralCanvas');
    this.ctx = this.canvas.getContext('2d');
    this.updateSize();
    
    // Handle window resize
    window.addEventListener('resize', () => {
      this.updateSize();
      this.render(); // Redraw immediately on resize
    });
    
    // Initial render
    this.render();
  },
  
  updateSize() {
    const container = this.canvas.parentElement;
    const size = Math.min(container.clientWidth, container.clientHeight * 0.9);
    this.canvas.width = size;
    this.canvas.height = size;
    this.width = size;
    this.height = size;
  },
  
  render() {
    const ctx = this.ctx;
    const centerX = this.width / 2;
    const centerY = this.height / 2;
    const maxRadius = Math.min(this.width, this.height) * 0.35;
    
    // Clear with fade effect for trails
    ctx.fillStyle = 'rgba(0, 7, 15, 0.1)';
    ctx.fillRect(0, 0, this.width, this.height);
    
    // Save context for transformations
    ctx.save();
    ctx.translate(centerX, centerY);
    
    // Apply rotation based on current mode
    const rotation = animationModes[state.animationMode](state.baseRotation);
    ctx.rotate(rotation);
    
    // Draw the spiral
    this.drawSpiral(maxRadius);
    
    // Draw center point
    this.drawCenter();
    
    ctx.restore();
    
    // Draw overlay effects
    this.drawOverlay();
  },
  
  drawSpiral(maxRadius) {
    const ctx = this.ctx;
    const arms = 6;
    const totalCircles = 409;
    const circlesPerArm = Math.floor(totalCircles / arms);
    const phi = 1.618; // Golden ratio
    
    for (let arm = 0; arm < arms; arm++) {
      const baseAngle = (arm * 2 * Math.PI) / arms;
      
      for (let i = 0; i < circlesPerArm; i++) {
        const t = i / circlesPerArm;
        
        // Spiral parameters with mode variations
        const radius = 10 + maxRadius * Math.pow(t, 1.2);
        const angle = baseAngle + t * 4 * Math.PI;
        
        // Position with potential perturbations
        let x = Math.cos(angle) * radius;
        let y = Math.sin(angle) * radius;
        
        // Apply mode-specific perturbations
        const perturbation = this.getPerturbation(x, y, t);
        x += perturbation.x;
        y += perturbation.y;
        
        // Circle size with golden ratio decay
        const baseSize = 12 * Math.pow(phi, -t * 2);
        const size = baseSize * this.getSizeMultiplier(t);
        
        // Color based on position and time
        const hue = 120 + t * 180 + (state.frameCount * 0.5);
        const alpha = (0.8 - t * 0.4) * state.brightness;
        
        // Draw circle with glow
        ctx.fillStyle = `hsla(${hue}, 100%, 60%, ${alpha})`;
        ctx.shadowBlur = 15 * state.brightness;
        ctx.shadowColor = `hsla(${hue}, 100%, 60%, 0.7)`;
        
        ctx.beginPath();
        ctx.arc(x, y, size, 0, Math.PI * 2);
        ctx.fill();
      }
    }
    
    // Reset shadow
    ctx.shadowBlur = 0;
  },
  
  getPerturbation(x, y, t) {
    const time = state.frameCount * 0.01;
    
    switch(state.animationMode) {
      case 'wave':
        return {
          x: Math.sin(time + x * 0.02) * 10 * t,
          y: Math.cos(time + y * 0.02) * 10 * t
        };
      case 'chaos':
        return {
          x: (Math.random() - 0.5) * 15 * t,
          y: (Math.random() - 0.5) * 15 * t
        };
      case 'orbit':
        return {
          x: Math.sin(time * 2 + t * 10) * 8 * t,
          y: Math.cos(time * 2 + t * 10) * 8 * t
        };
      default:
        return { x: 0, y: 0 };
    }
  },
  
  getSizeMultiplier(t) {
    const time = state.frameCount * 0.02;
    
    switch(state.animationMode) {
      case 'pulse':
        return 1 + Math.sin(time * 2) * 0.3;
      case 'breath':
        return 1 + Math.sin(time + t * 5) * 0.2;
      case 'morph':
        return 1 + Math.sin(time * 0.5 + t * 8) * 0.4;
      default:
        return 1;
    }
  },
  
  drawCenter() {
    const ctx = this.ctx;
    const pulse = Math.sin(state.frameCount * 0.05) * 0.2 + 1;
    
    // Inner glow
    const gradient = ctx.createRadialGradient(0, 0, 0, 0, 0, 25 * pulse);
    gradient.addColorStop(0, 'rgba(255, 215, 0, 0.8)');
    gradient.addColorStop(0.7, 'rgba(157, 0, 255, 0.4)');
    gradient.addColorStop(1, 'transparent');
    
    ctx.fillStyle = gradient;
    ctx.beginPath();
    ctx.arc(0, 0, 25 * pulse, 0, Math.PI * 2);
    ctx.fill();
    
    // Center point
    ctx.fillStyle = '#ffd700';
    ctx.shadowBlur = 30;
    ctx.shadowColor = '#ffd700';
    ctx.beginPath();
    ctx.arc(0, 0, 8, 0, Math.PI * 2);
    ctx.fill();
    ctx.shadowBlur = 0;
  },
  
  drawOverlay() {
    const ctx = this.ctx;
    
    // Add subtle grid overlay
    ctx.strokeStyle = 'rgba(0, 255, 157, 0.05)';
    ctx.lineWidth = 1;
    
    const gridSize = 50;
    for (let x = 0; x < this.width; x += gridSize) {
      ctx.beginPath();
      ctx.moveTo(x, 0);
      ctx.lineTo(x, this.height);
      ctx.stroke();
    }
    for (let y = 0; y < this.height; y += gridSize) {
      ctx.beginPath();
      ctx.moveTo(0, y);
      ctx.lineTo(this.width, y);
      ctx.stroke();
    }
    
    // Add corner accents
    const accentSize = 20;
    ctx.strokeStyle = 'var(--crown)';
    ctx.lineWidth = 2;
    
    // Top-left
    ctx.beginPath();
    ctx.moveTo(10, 10);
    ctx.lineTo(10 + accentSize, 10);
    ctx.moveTo(10, 10);
    ctx.lineTo(10, 10 + accentSize);
    ctx.stroke();
    
    // Top-right
    ctx.beginPath();
    ctx.moveTo(this.width - 10, 10);
    ctx.lineTo(this.width - 10 - accentSize, 10);
    ctx.moveTo(this.width - 10, 10);
    ctx.lineTo(this.width - 10, 10 + accentSize);
    ctx.stroke();
  }
};

// ===== ANIMATION MODES =====
const animationModes = {
  spin: (rotation) => rotation,
  pulse: (rotation) => rotation,
  orbit: (rotation) => rotation * 0.7,
  wave: (rotation) => rotation * 0.5,
  morph: (rotation) => rotation * 1.3,
  chaos: (rotation) => rotation * 0.3,
  breath: (rotation) => rotation * 0.9,
  still: () => 0
};

// ===== RENDER LOOP =====
function renderLoop(timestamp) {
  // Calculate FPS
  if (state.lastFrameTime) {
    const delta = timestamp - state.lastFrameTime;
    state.fps = Math.round(1000 / delta);
    document.getElementById('fpsCounter').textContent = state.fps;
  }
  state.lastFrameTime = timestamp;
  state.frameCount++;
  
  // Update rotation if animating
  if (state.isAnimating) {
    state.baseRotation += state.animationSpeed;
  }
  
  // Render the scene
  canvasManager.render();
  
  // Update node counter animation
  updateNodeCounter();
  
  // Continue the loop
  requestAnimationFrame(renderLoop);
}

// ===== UI CONTROLLER =====
const uiController = {
  init() {
    // Animation mode buttons
    document.querySelectorAll('.mode-btn').forEach(btn => {
      btn.addEventListener('click', () => {
        const mode = btn.dataset.mode;
        this.setAnimationMode(mode);
        consoleLog.add(`Animation mode changed to: ${mode.toUpperCase()}`, 'status');
      });
    });
    
    // Speed slider
    const speedSlider = document.getElementById('speedSlider');
    const speedValue = document.getElementById('speedValue');
    
    speedSlider.addEventListener('input', (e) => {
      const value = parseInt(e.target.value);
      state.animationSpeed = value / 10000; // Convert to rotation speed
      
      // Update label
      if (value < 30) speedValue.textContent = 'SLOW';
      else if (value < 70) speedValue.textContent = 'MEDIUM';
      else speedValue.textContent = 'FAST';
    });
    
    // Brightness slider
    const brightnessSlider = document.getElementById('brightnessSlider');
    brightnessSlider.addEventListener('input', (e) => {
      state.brightness = parseInt(e.target.value) / 100;
    });
    
    // Frequency chips
    document.querySelectorAll('.freq-chip').forEach(chip => {
      chip.addEventListener('click', () => {
        const freq = parseInt(chip.dataset.freq);
        audioEngine.play(freq);
        chip.style.transform = 'scale(0.95)';
        setTimeout(() => chip.style.transform = '', 200);
      });
    });
  },
  
  setAnimationMode(mode) {
    // Update active button
    document.querySelectorAll('.mode-btn').forEach(btn => {
      btn.classList.remove('active');
      if (btn.dataset.mode === mode) btn.classList.add('active');
    });
    
    // Update state
    state.animationMode = mode;
    document.getElementById('activeModeDisplay').textContent = mode.toUpperCase();
    
    // Add visual feedback
    const display = document.getElementById('activeModeDisplay');
    display.style.color = 'var(--gold)';
    setTimeout(() => {
      display.style.color = 'var(--dna)';
    }, 300);
  }
};

// ===== SPIRAL CONTROLLER =====
const spiralController = {
  play() {
    state.isAnimating = true;
    this.updateControlButtons('play');
    consoleLog.add('Animation started', 'success');
  },
  
  pause() {
    state.isAnimating = false;
    this.updateControlButtons('pause');
    consoleLog.add('Animation paused', 'warning');
  },
  
  stop() {
    state.isAnimating = false;
    state.baseRotation = 0;
    this.updateControlButtons('stop');
    consoleLog.add('Animation stopped and reset', 'warning');
  },
  
  reset() {
    state.baseRotation = 0;
    canvasManager.render(); // Immediate redraw
    this.updateControlButtons('reset');
    consoleLog.add('View reset to initial position', 'status');
  },
  
  updateControlButtons(active) {
    const buttons = ['playBtn', 'pauseBtn', 'stopBtn', 'resetBtn'];
    
    buttons.forEach(id => {
      const btn = document.getElementById(id);
      btn.classList.remove('active');
    });
    
    if (active === 'play') document.getElementById('playBtn').classList.add('active');
    if (active === 'pause') document.getElementById('pauseBtn').classList.add('active');
    if (active === 'stop') document.getElementById('stopBtn').classList.add('active');
    if (active === 'reset') document.getElementById('resetBtn').classList.add('active');
  }
};

// ===== AUDIO ENGINE =====
const audioEngine = {
  context: null,
  
  init() {
    this.context = new (window.AudioContext || window.webkitAudioContext)();
  },
  
  play(frequency, duration = 2) {
    if (!this.context) this.init();
    if (this.context.state === 'suspended') this.context.resume();
    
    const oscillator = this.context.createOscillator();
    const gainNode = this.context.createGain();
    
    oscillator.type = 'sine';
    oscillator.frequency.value = frequency;
    
    gainNode.gain.setValueAtTime(0.15, this.context.currentTime);
    gainNode.gain.exponentialRampToValueAtTime(0.001, this.context.currentTime + duration);
    
    oscillator.connect(gainNode);
    gainNode.connect(this.context.destination);
    
    oscillator.start();
    oscillator.stop(this.context.currentTime + duration);
    
    // Track active oscillators for cleanup
    state.activeOscillators.push({ oscillator, stopTime: this.context.currentTime + duration });
    this.cleanupOscillators();
    
    // Log the event
    consoleLog.add(`Playing tone: ${frequency} Hz`, 'audio');
    
    return oscillator;
  },
  
  playSequence() {
    const frequencies = [111, 428, 528, 963];
    frequencies.forEach((freq, index) => {
      setTimeout(() => this.play(freq), index * 500);
    });
    consoleLog.add('Playing harmonic sequence', 'audio');
  },
  
  cleanupOscillators() {
    const now = this.context ? this.context.currentTime : 0;
    state.activeOscillators = state.activeOscillators.filter(osc => osc.stopTime > now);
  },
  
  stopAll() {
    state.activeOscillators.forEach(osc => {
      try { osc.oscillator.stop(); } catch(e) {}
    });
    state.activeOscillators = [];
  }
};

// ===== PARTICLE SYSTEM =====
const particleSystem = {
  init() {
    const container = document.getElementById('particles');
    const particleCount = 50;
    
    for (let i = 0; i < particleCount; i++) {
      const particle = document.createElement('div');
      particle.className = 'particle';
      particle.style.cssText = `
        position: absolute;
        width: ${Math.random() * 3 + 1}px;
        height: ${Math.random() * 3 + 1}px;
        background: rgba(0, 255, 157, ${Math.random() * 0.3 + 0.1});
        border-radius: 50%;
        left: ${Math.random() * 100}%;
        top: ${Math.random() * 100}%;
        pointer-events: none;
      `;
      container.appendChild(particle);
      
      // Animate
      this.animateParticle(particle);
    }
  },
  
  animateParticle(element) {
    const duration = Math.random() * 20 + 10;
    const xMovement = (Math.random() - 0.5) * 100;
    const yMovement = (Math.random() - 0.5) * 100;
    
    element.animate([
      { transform: 'translate(0, 0)', opacity: Math.random() * 0.5 + 0.2 },
      { transform: `translate(${xMovement}px, ${yMovement}px)`, opacity: 0 }
    ], {
      duration: duration * 1000,
      iterations: Infinity,
      direction: 'alternate'
    });
  }
};

// ===== CONSOLE LOG SYSTEM =====
const consoleLog = {
  container: null,
  
  init() {
    this.container = document.getElementById('consoleLog');
  },
  
  add(message, level = 'info') {
    if (!this.container) this.init();
    
    const colors = {
      system: 'var(--dna)',
      status: 'var(--teal)',
      success: 'var(--gold)',
      warning: 'var(--love)',
      audio: 'var(--crown)',
      info: '#888'
    };
    
    const entry = document.createElement('div');
    entry.className = 'log-entry';
    
    const time = new Date().toLocaleTimeString([], {hour12: false});
    const color = colors[level] || colors.info;
    
    entry.innerHTML = `
      <span class="log-time">[${time}]</span>
      <span class="log-level" style="color:${color}">[${level.toUpperCase()}]</span>
      <span>${message}</span>
    `;
    
    this.container.appendChild(entry);
    this.container.scrollTop = this.container.scrollHeight;
    
    // Limit number of entries
    while (this.container.children.length > 20) {
      this.container.removeChild(this.container.firstChild);
    }
  },
  
  clear() {
    if (!this.container) this.init();
    this.container.innerHTML = '';
    consoleLog.add('Console cleared', 'system');
  }
};

// ===== UTILITY FUNCTIONS =====
function updateNodeCounter() {
  const counter = document.getElementById('nodeCount');
  const base = 6848;
  const variation = Math.floor(Math.sin(state.frameCount * 0.01) * 50);
  counter.textContent = (base + variation).toLocaleString();
}

function simulateNodeBroadcast() {
  setInterval(() => {
    if (state.isAnimating) {
      const messages = [
        'Harmonic resonance stable at 528Hz',
        'DNA layer synchronization complete',
        'Crown frequency locked at 963Hz',
        '6-fold symmetry verified across lattice',
        '409 circles transmitting harmonic data'
      ];
      const randomMsg = messages[Math.floor(Math.random() * messages.length)];
      consoleLog.add(randomMsg, 'info');
    }
  }, 5000);
}

// Expose controllers to global scope for HTML onclick handlers
window.spiralController = spiralController;
window.audioEngine = audioEngine;
window.consoleLog = consoleLog;