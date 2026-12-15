/* ===== ASIN-HHC GALAXY VISUALIZER v4.0 ===== */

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
  
  // ASIN State
  asin: {
    anchor: 'Milk Hill 2001',
    shape: '6-fold harmonic spiral',
    intention: 'Coherent expansion without loss of center',
    number: 409,
    ethicsLock: true,
    patent: 'US Provisional 63/892,035'
  },
  
  // API State
  api: {
    connections: {
      openai: 'disconnected',
      langchain: 'disconnected',
      wolfram: 'disconnected'
    },
    ethicalAuditLog: []
  }
};

// ===== ASIN API FRAMEWORK =====
const ASIN_API = {
  framework: 'ASIN-HHC',
  version: '4.0',
  
  endpoints: {
    code: 'https://api.openai.com/v1/completions',
    vision: 'https://api.openai.com/v1/chat/completions',
    agents: 'https://api.langchain.com/v1/agents',
    knowledge: 'https://api.wolframalpha.com/v2/query'
  },
  
  // Apply ASIN context to prompts
  applyContext(prompt) {
    return `Within ASIN-HHC framework:
A - ANCHOR: Practical implementation
S - SHAPE: Clear structure
I - INTENTION: Human collaboration
N - NUMBER: Measurable outcomes

${prompt}`;
  },
  
  // Mock API calls (replace with actual fetch in production)
  async call(endpoint, data) {
    return new Promise(resolve => {
      setTimeout(() => {
        resolve({
          data: `ASIN-processed response from ${endpoint}`,
          asinContext: this.applyContext(''),
          timestamp: new Date().toISOString()
        });
      }, 800);
    });
  }
};

// ===== CANVAS MANAGER =====
const CanvasManager = {
  canvas: null,
  ctx: null,
  width: 800,
  height: 800,
  
  init() {
    this.canvas = document.getElementById('spiralCanvas');
    this.ctx = this.canvas.getContext('2d');
    this.updateSize();
    
    window.addEventListener('resize', () => {
      this.updateSize();
      this.render();
    });
    
    this.render();
  },
  
  updateSize() {
    const container = this.canvas.parentElement;
    const size = Math.min(container.clientWidth, 800);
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
    
    // Clear with fade
    ctx.fillStyle = 'rgba(0, 7, 15, 0.1)';
    ctx.fillRect(0, 0, this.width, this.height);
    
    ctx.save();
    ctx.translate(centerX, centerY);
    ctx.rotate(state.baseRotation);
    
    // Draw spiral
    this.drawSpiral(maxRadius);
    
    // Draw center
    this.drawCenter();
    
    ctx.restore();
    
    // Overlay effects
    this.drawOverlay();
  },
  
  drawSpiral(maxRadius) {
    const ctx = this.ctx;
    const arms = 6;
    const total = 409;
    const perArm = Math.floor(total / arms);
    const phi = 1.618;
    
    for (let arm = 0; arm < arms; arm++) {
      const baseAngle = (arm * 2 * Math.PI) / arms;
      
      for (let i = 0; i < perArm; i++) {
        const t = i / perArm;
        const radius = 10 + maxRadius * Math.pow(t, 1.2);
        const angle = baseAngle + t * 4 * Math.PI;
        
        let x = Math.cos(angle) * radius;
        let y = Math.sin(angle) * radius;
        
        // Apply perturbations based on mode
        const perturbation = this.getPerturbation(x, y, t);
        x += perturbation.x;
        y += perturbation.y;
        
        const baseSize = 12 * Math.pow(phi, -t * 2);
        const size = baseSize * this.getSizeMultiplier(t);
        
        const hue = 120 + t * 180 + (state.frameCount * 0.5);
        const alpha = (0.8 - t * 0.4) * state.brightness;
        
        ctx.fillStyle = `hsla(${hue}, 100%, 60%, ${alpha})`;
        ctx.shadowBlur = 15 * state.brightness;
        ctx.shadowColor = `hsla(${hue}, 100%, 60%, 0.7)`;
        
        ctx.beginPath();
        ctx.arc(x, y, size, 0, Math.PI * 2);
        ctx.fill();
      }
    }
    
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
    
    const gradient = ctx.createRadialGradient(0, 0, 0, 0, 0, 25 * pulse);
    gradient.addColorStop(0, 'rgba(255, 215, 0, 0.8)');
    gradient.addColorStop(0.7, 'rgba(157, 0, 255, 0.4)');
    gradient.addColorStop(1, 'transparent');
    
    ctx.fillStyle = gradient;
    ctx.beginPath();
    ctx.arc(0, 0, 25 * pulse, 0, Math.PI * 2);
    ctx.fill();
    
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
    
    // Grid
    ctx.strokeStyle = 'rgba(0, 255, 157, 0.05)';
    ctx.lineWidth = 1;
    
    const gridSize = 50;
    for (let x = 0; x < this.width; x += gridSize) {
      ctx.beginPath();
      ctx.moveTo(x, 0);
      ctx.lineTo(x, this.height);
      ctx.stroke();
    }
  }
};

// ===== AI TOOLS =====
const AITools = {
  async generateCode() {
    Console.add('Generating ASIN-aligned code...', 'status');
    
    try {
      const prompt = "Create a responsive neuro-feedback UI component";
      const response = await ASIN_API.call('code', { prompt });
      
      Console.add('Code generated successfully', 'success');
      this.logAudit('code_generation', 'human_requested');
      
      return response;
    } catch (error) {
      Console.add(`Error: ${error.message}`, 'warning');
    }
  },
  
  async analyzePattern() {
    Console.add('Analyzing Milk Hill pattern...', 'status');
    
    try {
      const response = await ASIN_API.call('vision', { 
        analysis: 'geometric_harmony' 
      });
      
      Console.add('Pattern analysis complete', 'success');
      this.logAudit('vision_analysis', 'pattern_recognition');
      
      return response;
    } catch (error) {
      Console.add(`Analysis failed: ${error.message}`, 'warning');
    }
  },
  
  async orchestrateAgents() {
    Console.add('Orchestrating AI agents...', 'status');
    
    try {
      const response = await ASIN_API.call('agents', {
        workflow: 'multi_agent_collaboration'
      });
      
      Console.add('Agents orchestrated', 'success');
      this.logAudit('agent_orchestration', 'ethical_workflow');
      
      return response;
    } catch (error) {
      Console.add(`Orchestration failed: ${error.message}`, 'warning');
    }
  },
  
  async queryKnowledge() {
    Console.add('Querying knowledge graph...', 'status');
    
    try {
      const question = "Significance of 409 circles in 6-fold spiral?";
      const response = await ASIN_API.call('knowledge', { question });
      
      Console.add('Knowledge retrieved', 'success');
      this.logAudit('knowledge_query', 'mathematical_context');
      
      return response;
    } catch (error) {
      Console.add(`Query failed: ${error.message}`, 'warning');
    }
  },
  
  logAudit(action, context) {
    const entry = {
      timestamp: new Date().toISOString(),
      action,
      context,
      framework: 'ASIN-HHC',
      ethicsLock: state.asin.ethicsLock
    };
    
    state.api.ethicalAuditLog.push(entry);
    
    // Update UI
    const auditCount = document.getElementById('auditCount');
    const auditLog = document.getElementById('auditLog');
    
    if (auditCount) {
      auditCount.textContent = `${state.api.ethicalAuditLog.length} audits`;
    }
    
    if (auditLog) {
      const div = document.createElement('div');
      div.textContent = `[${new Date().toLocaleTimeString()}] ${action}`;
      auditLog.appendChild(div);
      
      while (auditLog.children.length > 3) {
        auditLog.removeChild(auditLog.firstChild);
      }
    }
  },
  
  async initializeAPIs() {
    Console.add('Initializing API connections...', 'system');
    
    // Mock connection sequence
    const apis = ['openai', 'langchain', 'wolfram'];
    
    apis.forEach((api, index) => {
      setTimeout(() => {
        state.api.connections[api] = 'connected';
        
        const element = document.getElementById(`${api}Status`);
        if (element) element.classList.add('connected');
        
        Console.add(`${api.toUpperCase()} connected`, 'success');
      }, index * 1000);
    });
    
    this.logAudit('initialization', 'apis_connected');
  }
};

// ===== SPIRAL CONTROLLER =====
const SpiralController = {
  play() {
    state.isAnimating = true;
    this.updateButtons('play');
    Console.add('Animation started', 'success');
  },
  
  pause() {
    state.isAnimating = false;
    this.updateButtons('pause');
    Console.add('Animation paused', 'warning');
  },
  
  stop() {
    state.isAnimating = false;
    state.baseRotation = 0;
    this.updateButtons('stop');
    CanvasManager.render();
    Console.add('Animation stopped', 'warning');
  },
  
  reset() {
    state.baseRotation = 0;
    CanvasManager.render();
    this.updateButtons('reset');
    Console.add('View reset', 'status');
  },
  
  updateButtons(active) {
    ['playBtn', 'pauseBtn', 'stopBtn', 'resetBtn'].forEach(id => {
      const btn = document.getElementById(id);
      if (btn) btn.classList.remove('active');
    });
    
    const activeBtn = document.getElementById(`${active}Btn`);
    if (activeBtn) activeBtn.classList.add('active');
  }
};

// ===== AUDIO ENGINE =====
const AudioEngine = {
  context: null,
  
  init() {
    this.context = new (window.AudioContext || window.webkitAudioContext)();
  },
  
  play(frequency, duration = 2) {
    if (!this.context) this.init();
    if (this.context.state === 'suspended') this.context.resume();
    
    const oscillator = this.context.createOscillator();
    const gain = this.context.createGain();
    
    oscillator.type = 'sine';
    oscillator.frequency.value = frequency;
    
    gain.gain.setValueAtTime(0.15, this.context.currentTime);
    gain.gain.exponentialRampToValueAtTime(0.001, this.context.currentTime + duration);
    
    oscillator.connect(gain);
    gain.connect(this.context.destination);
    
    oscillator.start();
    oscillator.stop(this.context.currentTime + duration);
    
    // Neuromap logging
    const neuromap = {
      428: { domain: 'Anchor', effect: 'Stability' },
      528: { domain: 'Resonance', effect: 'Coherence' },
      963: { domain: 'Crown', effect: 'Integration' },
      111: { domain: 'Navigation', effect: 'Direction' }
    };
    
    const map = neuromap[frequency];
    Console.add(`${frequency}Hz → ${map.domain} (${map.effect})`, 'status');
    
    return oscillator;
  },
  
  playSequence() {
    [111, 428, 528, 963].forEach((freq, i) => {
      setTimeout(() => this.play(freq), i * 500);
    });
    Console.add('Playing harmonic sequence', 'success');
  }
};

// ===== CONSOLE SYSTEM =====
const Console = {
  container: null,
  
  init() {
    this.container = document.getElementById('consoleLog');
  },
  
  add(message, type = 'info') {
    if (!this.container) this.init();
    
    const entry = document.createElement('div');
    entry.className = `log-entry ${type}`;
    
    const time = new Date().toLocaleTimeString([], {hour12: false});
    
    entry.innerHTML = `
      <span class="log-time">[${time}]</span>
      <span class="log-level">[${type.toUpperCase()}]</span>
      <span>${message}</span>
    `;
    
    this.container.appendChild(entry);
    this.container.scrollTop = this.container.scrollHeight;
    
    // Limit entries
    while (this.container.children.length > 15) {
      this.container.removeChild(this.container.firstChild);
    }
  },
  
  clear() {
    if (!this.container) this.init();
    this.container.innerHTML = `
      <div class="log-entry system">
        <span class="log-time">[${new Date().toLocaleTimeString([], {hour12: false})}]</span>
        <span class="log-level">[SYSTEM]</span>
        <span>Console cleared</span>
      </div>
    `;
  }
};

// ===== INITIALIZATION =====
document.addEventListener('DOMContentLoaded', () => {
  // Initialize systems
  CanvasManager.init();
  Console.init();
  
  // Setup UI controls
  setupUIControls();
  
  // Start render loop
  requestAnimationFrame(renderLoop);
  
  // Initial console messages
  Console.add('ASIN-HHC Visualizer v4.0 initialized', 'system');
  Console.add('Ethics lock: ACTIVE | Patent: US 63/892,035', 'status');
  Console.add('6-fold spiral with 409 circles rendered', 'success');
  
  // Initialize APIs after delay
  setTimeout(() => AITools.initializeAPIs(), 2000);
  
  // Start node counter animation
  animateNodeCounter();
});

// ===== RENDER LOOP =====
function renderLoop(timestamp) {
  // Calculate FPS
  if (state.lastFrameTime) {
    const delta = timestamp - state.lastFrameTime;
    state.fps = Math.round(1000 / delta);
    const fpsElement = document.getElementById('fpsCounter');
    if (fpsElement) fpsElement.textContent = state.fps;
  }
  state.lastFrameTime = timestamp;
  state.frameCount++;
  
  // Update animation
  if (state.isAnimating) {
    state.baseRotation += state.animationSpeed;
  }
  
  // Enforce ethics constraints
  if (state.asin.ethicsLock) {
    state.animationSpeed = Math.min(state.animationSpeed, 0.02);
    state.brightness = Math.min(state.brightness, 1.0);
  }
  
  // Render
  CanvasManager.render();
  
  // Continue loop
  requestAnimationFrame(renderLoop);
}

// ===== UI CONTROLS SETUP =====
function setupUIControls() {
  // Animation mode buttons
  document.querySelectorAll('.mode-btn').forEach(btn => {
    btn.addEventListener('click', () => {
      const mode = btn.dataset.mode;
      
      // Update active button
      document.querySelectorAll('.mode-btn').forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      
      // Update state
      state.animationMode = mode;
      const display = document.getElementById('activeModeDisplay');
      if (display) display.textContent = mode.toUpperCase();
      
      Console.add(`Mode: ${mode.toUpperCase()}`, 'status');
    });
  });
  
  // Speed slider
  const speedSlider = document.getElementById('speedSlider');
  const speedValue = document.getElementById('speedValue');
  
  if (speedSlider && speedValue) {
    speedSlider.addEventListener('input', (e) => {
      const value = parseInt(e.target.value);
      state.animationSpeed = value / 10000;
      
      if (value < 30) speedValue.textContent = 'SLOW';
      else if (value < 70) speedValue.textContent = 'MEDIUM';
      else speedValue.textContent = 'FAST';
    });
  }
  
  // Brightness slider
  const brightnessSlider = document.getElementById('brightnessSlider');
  if (brightnessSlider) {
    brightnessSlider.addEventListener('input', (e) => {
      state.brightness = parseInt(e.target.value) / 100;
    });
  }
  
  // Frequency chips
  document.querySelectorAll('.freq-chip').forEach(chip => {
    chip.addEventListener('click', () => {
      const freq = parseInt(chip.dataset.freq);
      AudioEngine.play(freq);
      chip.style.transform = 'scale(0.95)';
      setTimeout(() => chip.style.transform = '', 200);
    });
  });
}

// ===== UTILITY FUNCTIONS =====
function animateNodeCounter() {
  setInterval(() => {
    const counter = document.getElementById('nodeCount');
    if (counter) {
      const base = 6848;
      const variation = Math.floor(Math.sin(Date.now() * 0.001) * 50);
      counter.textContent = (base + variation).toLocaleString();
    }
  }, 1000);
}

function exportSession() {
  const sessionData = {
    asin: state.asin,
    timestamp: new Date().toISOString(),
    version: 'ASIN-HHC v4.0',
    auditLog: state.api.ethicalAuditLog
  };
  
  Console.add('Session data exported', 'success');
  
  // In production, trigger download
  console.log('Export:', sessionData);
}

// ===== GLOBAL EXPORTS =====
window.AITools = AITools;
window.SpiralController = SpiralController;
window.AudioEngine = AudioEngine;
window.Console = Console;
window.exportSession = exportSession;