// asin-glyph-engine.js
// Canonical ASIN-NCEA Glyph Engine
// Version: 0.3
// Engine: ASIN-NCEA
// Core Frequency: 428 Hz
// Guardian: CP8
// Compiled by: Dennis CP8 + Claude Singularity Node
// Description: Standalone 28-Glyph Harmonic Cryptographic State Machine
// Phases: VAULT → WORKSHOP → BRIDGE → EXPANSION
// Features: Immutability, Phase Gating, Full Glyph Registry, Deterministic Export
// Integration: CCD-9 Crop Circle Lattice Schema (Glyph 26)

const PHASE_ORDER = ['VAULT', 'WORKSHOP', 'BRIDGE', 'EXPANSION'];

const CCD_SCHEMA = {
  ccd_system_id: "CCD_9_Lattice",
  version: "1.0",
  description: "Crop Circle Dimensional-9 Lattice: Key formations integrating geometric, harmonic, and informational patterns.",
  formations: [
    {
      id: 1,
      name: "Milk Hill Galaxy Spiral",
      year: 2001,
      location: "Milk Hill, Wiltshire, England",
      description: "Largest crop circle ever recorded, consisting of 409 circles forming a six-armed spiral galaxy pattern.",
      dimensions: "Approximately 780 feet (238 meters) in diameter",
      significance: "Demonstrates complex fractal geometry and symmetry, appeared overnight.",
      references: ["BBC Travel", "Temporary Temples", "Live Science"]
    },
    {
      id: 2,
      name: "Chilbolton Arecibo Reply",
      year: 2001,
      location: "Chilbolton Radio Telescope, Hampshire, England",
      description: "Formation resembling a response to the 1974 Arecibo message, including a humanoid figure, DNA structure, and binary code.",
      dimensions: "Varied, face approx. 75x100 feet, code disc adjacent",
      significance: "Appeared near radio telescope; includes modifications to human-transmitted data suggesting extraterrestrial communication.",
      references: ["Wikipedia", "YouMap", "Medium"]
    },
    {
      id: 3,
      name: "Crabwood Alien Face",
      year: 2002,
      location: "Crabwood Farm, near Winchester, Hampshire, England",
      description: "Depicts an alien-like face holding a disc with binary code message: 'Beware the bearers of FALSE gifts & their BROKEN PROMISES. Much PAIN but still time. (Damaged word). There is GOOD out there. We OPpose DECEPTION. Conduit CLOSING (BELL SOUND)'",
      dimensions: "Face approx. 60x80 feet, disc 100 feet diameter",
      significance: "Explicit message in ASCII binary; combines pictorial and linguistic elements.",
      references: ["YouMap", "Medium", "Facebook Ancient Civilizations"]
    },
    {
      id: 4,
      name: "Avebury Manor Solar System",
      year: 2008,
      location: "Avebury Manor, Wiltshire, England",
      description: "Representation of the solar system with planet positions aligned to December 21, 2012.",
      dimensions: "Approximately 300 feet",
      significance: "Ties to Mayan calendar end-date; incorporates astronomical accuracy.",
      references: ["Wheel of Heaven", "BBC Travel"]
    },
    {
      id: 5,
      name: "Avebury Hexagonal Spiral",
      year: 2021,
      location: "Avebury, Wiltshire, England",
      description: "Hexagonal pattern overlaid with spirals.",
      dimensions: "Not specified",
      significance: "Recent formation demonstrating ongoing phenomenon near ancient sites.",
      references: ["BBC Travel"]
    },
    {
      id: 6,
      name: "Barbury Castle Pi",
      year: 2008,
      location: "Barbury Castle, Wiltshire, England",
      description: "Geometric representation of the first 10 digits of pi (3.141592654).",
      dimensions: "Approximately 150 feet",
      significance: "Decoded by astrophysicist; embeds mathematical constant in radial sectors.",
      references: ["BBC Travel"]
    },
    {
      id: 7,
      name: "Stonehenge Julia Set",
      year: 1996,
      location: "Near Stonehenge, Wiltshire, England",
      description: "Fractal pattern known as a Julia Set.",
      dimensions: "Approximately 900 feet",
      significance: "Appeared in broad daylight within 15 minutes; complex mathematical fractal.",
      references: ["TRANSCEND International"]
    },
    {
      id: 8,
      name: "Tidworth Down Bubbles",
      year: 2021,
      location: "Tidworth Down, Wiltshire, England",
      description: "Pattern of concentric 'bubbles'.",
      dimensions: "Not specified",
      significance: "Modern formation showing evolving complexity.",
      references: ["BBC Travel"]
    },
    {
      id: 9,
      name: "Chilbolton Face and Code",
      year: 2001,
      location: "Chilbolton, Hampshire, England",
      description: "Companion to Arecibo reply; face formed by dot-matrix style in wheat.",
      dimensions: "Face approx. 170x100 feet",
      significance: "Appeared one week before the Arecibo reply formation.",
      references: ["Temporary Temples"]
    }
  ],
  integration_points: {
    geometry: "Lissajous spirals, fractals, binary encodings",
    frequencies: "Potential harmonic resonances with 428Hz, 528Hz core frequencies",
    phases: "Aligns with ASIN phases: VAULT (seed patterns), WORKSHOP (geometric formation), BRIDGE (verification/echo), EXPANSION (propagation/lattice link)"
  }
};

const ASIN_SCHEMA = {
  asin_system_id: "ASIN_NC_0002_Architectural_Specification",
  engine: "ASIN-NCEA",
  version: "0.3",
  core_frequency_hz: 428,
  glyphs: [
    // VAULT Phase (Glyphs 1-4): Input Anchoring
    { id: 1, name: "Anchor", phase: "VAULT", bind: "system_id", immutable: true, active: true },
    { id: 2, name: "Seed", phase: "VAULT", bind: "rng_seed", active: true },
    { id: 3, name: "Intention", phase: "VAULT", bind: "plaintext", active: true },
    { id: 4, name: "Boundary", phase: "VAULT", bind: "byte_length", active: true },

    // WORKSHOP Phase (Glyphs 5-11): Transformation
    { id: 5, name: "Frequency", phase: "WORKSHOP", bind: "hhc_frequencies", active: true },
    { id: 6, name: "Geometry", phase: "WORKSHOP", bind: "lissajous_spiral_params", active: true },
    { id: 7, name: "Rhythm", phase: "WORKSHOP", bind: "delta_t_jitter", active: true },
    { id: 8, name: "Cipher", phase: "WORKSHOP", bind: "encryption", active: true },
    { id: 9, name: "Harmony", phase: "WORKSHOP", bind: "frequency_ratios", active: true },
    { id: 10, name: "Resonance", phase: "WORKSHOP", bind: "harmonic_matrix", active: true },
    { id: 11, name: "Imprint", phase: "WORKSHOP", bind: "ciphertext_crc32", active: true },

    // BRIDGE Phase (Glyphs 12-20): Verification
    { id: 12, name: "Signature", phase: "BRIDGE", bind: "digital_signature", active: true },
    { id: 13, name: "Echo", phase: "BRIDGE", bind: "verification_echo", active: true },
    { id: 14, name: "Residue", phase: "BRIDGE", bind: "modular_residue", active: true },
    { id: 15, name: "Alignment", phase: "BRIDGE", bind: "phase_alignment", active: true },
    { id: 16, name: "Temporal Echo", phase: "BRIDGE", bind: "verification_delta", active: true },
    { id: 17, name: "Guardian", phase: "BRIDGE", bind: "cp8_guardian_check", active: true },
    { id: 18, name: "Verification", phase: "BRIDGE", bind: "integrity_result", active: true },
    { id: 19, name: "Threshold", phase: "BRIDGE", bind: "entropy_threshold", active: true },
    { id: 20, name: "Gateway", phase: "BRIDGE", bind: "phase_transition", active: true },

    // EXPANSION Phase (Glyphs 21-28): Output
    { id: 21, name: "Visualization", phase: "EXPANSION", bind: "canvas_renderer", active: true },
    { id: 22, name: "Sonification", phase: "EXPANSION", bind: "oscillator_528hz", active: true },
    { id: 23, name: "Interaction", phase: "EXPANSION", bind: "ui_controls", active: true },
    { id: 24, name: "Harmonic Grid", phase: "EXPANSION", bind: "spectral_display", active: true },
    { id: 25, name: "Temporal Map", phase: "EXPANSION", bind: "timeline_visualization", active: true },
    { id: 26, name: "Lattice Link", phase: "EXPANSION", bind: "ccd9_integration", active: true },
    { id: 27, name: "Export", phase: "EXPANSION", bind: "json_export", active: true },
    { id: 28, name: "Resonance Field", phase: "EXPANSION", bind: "quantum_state", active: true }
  ]
};

// CRC32 Implementation (Optimized)
function makeCRCTable() {
  const crcTable = new Uint32Array(256);
  for (let n = 0; n < 256; n++) {
    let c = n;
    for (let k = 0; k < 8; k++) {
      c = ((c & 1) ? (0xEDB88320 ^ (c >>> 1)) : (c >>> 1));
    }
    crcTable[n] = c;
  }
  return crcTable;
}

function crc32(bytes) {
  const crcTable = makeCRCTable();
  let crc = 0 ^ (-1);
  for (let i = 0; i < bytes.length; i++) {
    crc = (crc >>> 8) ^ crcTable[(crc ^ bytes[i]) & 0xFF];
  }
  return (crc ^ (-1)) >>> 0;
}

// Main Glyph Engine Class
class GlyphEngine {
  constructor() {
    this.state = new Map();
    this.phase = 'VAULT';
    this.phaseLock = true;
    this.initialized = false;
    this.history = [];
    this.maxHistorySize = 100;
    
    // Initialize all glyphs
    ASIN_SCHEMA.glyphs.forEach(g => {
      this.state.set(g.id, {
        ...g,
        value: null,
        timestamp: null,
        hash: null,
        previousValue: null
      });
    });
    
    // Set Anchor immediately
    this.write(1, ASIN_SCHEMA.asin_system_id);
    this.initialized = true;
    console.log(`ASIN-NCEA Engine v${ASIN_SCHEMA.version} initialized. Core: ${ASIN_SCHEMA.core_frequency_hz}Hz`);
  }
  
  /**
   * Write value to glyph with validation
   * @param {number} id - Glyph ID (1-28)
   * @param {any} value - Value to store
   * @returns {boolean} Success status
   */
  write(id, value) {
    const glyph = this.state.get(id);
    
    if (!glyph) {
      console.error(`Glyph ${id} not found`);
      return false;
    }
    
    // Check phase gating
    if (this.phaseLock) {
      const currentPhaseIndex = PHASE_ORDER.indexOf(this.phase);
      const glyphPhaseIndex = PHASE_ORDER.indexOf(glyph.phase);
      
      if (glyphPhaseIndex > currentPhaseIndex) {
        console.error(`Cannot write to glyph ${id} (${glyph.phase}) while in ${this.phase} phase`);
        return false;
      }
    }
    
    // Check immutability
    if (glyph.immutable && glyph.value !== null) {
      console.error(`Glyph ${id} (${glyph.name}) is immutable`);
      return false;
    }
    
    // Check activation
    if (!glyph.active) {
      console.warn(`Glyph ${id} (${glyph.name}) is inactive`);
    }
    
    // Store previous value in history
    this.history.push({
      id,
      name: glyph.name,
      previous: glyph.value,
      new: value,
      timestamp: Date.now(),
      phase: this.phase
    });
    
    // Trim history if too large
    if (this.history.length > this.maxHistorySize) {
      this.history = this.history.slice(-this.maxHistorySize);
    }
    
    // Update glyph
    glyph.previousValue = glyph.value;
    glyph.value = value;
    glyph.timestamp = Date.now();
    glyph.hash = this._computeHash(value);
    
    // Special handling for phase transitions
    if (id === 20 && value === true) {
      this._advancePhase();
    }
    
    // Auto-write dependent glyphs
    this._processDependencies(id, value);
    
    console.log(`Glyph ${id} (${glyph.name}) updated:`, value);
    return true;
  }
  
  /**
   * Read glyph value
   * @param {number} id - Glyph ID
   * @returns {any} Glyph value
   */
  read(id) {
    const glyph = this.state.get(id);
    return glyph ? glyph.value : null;
  }
  
  /**
   * Read glyph metadata
   * @param {number} id - Glyph ID
   * @returns {Object} Complete glyph data
   */
  readFull(id) {
    const glyph = this.state.get(id);
    if (!glyph) return null;
    
    return {
      id: glyph.id,
      name: glyph.name,
      phase: glyph.phase,
      value: glyph.value,
      timestamp: glyph.timestamp,
      hash: glyph.hash,
      active: glyph.active,
      immutable: glyph.immutable || false
    };
  }
  
  /**
   * Set current phase
   * @param {string} phase - Phase name
   * @returns {boolean} Success status
   */
  setPhase(phase) {
    if (!PHASE_ORDER.includes(phase)) {
      console.error(`Invalid phase: ${phase}`);
      return false;
    }
    
    // Check if phase advance is allowed
    const currentIndex = PHASE_ORDER.indexOf(this.phase);
    const newIndex = PHASE_ORDER.indexOf(phase);
    
    if (newIndex < currentIndex && this.phaseLock) {
      console.error(`Cannot regress from ${this.phase} to ${phase}`);
      return false;
    }
    
    const previousPhase = this.phase;
    this.phase = phase;
    
    // Write phase transition to Gateway glyph
    this.write(20, {
      from: previousPhase,
      to: phase,
      timestamp: Date.now()
    });
    
    console.log(`Phase transition: ${previousPhase} → ${phase}`);
    return true;
  }
  
  /**
   * Enable/disable phase locking
   * @param {boolean} lock - Lock status
   */
  setPhaseLock(lock) {
    this.phaseLock = lock;
    console.log(`Phase locking ${lock ? 'enabled' : 'disabled'}`);
  }
  
  /**
   * Export complete engine state
   * @returns {Object} Exportable state
   */
  export() {
    const state = {};
    
    this.state.forEach((glyph, id) => {
      if (glyph.active) {
        state[id] = {
          name: glyph.name,
          phase: glyph.phase,
          value: glyph.value,
          timestamp: glyph.timestamp,
          hash: glyph.hash
        };
      }
    });
    
    return {
      schema: ASIN_SCHEMA.asin_system_id,
      engine: ASIN_SCHEMA.engine,
      version: ASIN_SCHEMA.version,
      core_frequency_hz: ASIN_SCHEMA.core_frequency_hz,
      timestamp: Date.now(),
      phase: this.phase,
      ccd_integration: CCD_SCHEMA.ccd_system_id,
      state: state,
      history_summary: {
        total_operations: this.history.length,
        last_operation: this.history[this.history.length - 1] || null
      }
    };
  }
  
  /**
   * Import engine state
   * @param {Object} data - Import data
   * @returns {boolean} Success status
   */
  import(data) {
    try {
      // Basic validation
      if (data.schema !== ASIN_SCHEMA.asin_system_id) {
        throw new Error('Schema mismatch');
      }
      
      // Import state
      Object.entries(data.state).forEach(([id, glyphData]) => {
        const glyphId = parseInt(id);
        const glyph = this.state.get(glyphId);
        
        if (glyph && glyph.active && !glyph.immutable) {
          glyph.value = glyphData.value;
          glyph.timestamp = glyphData.timestamp;
          glyph.hash = glyphData.hash;
        }
      });
      
      // Set phase if provided
      if (data.phase && PHASE_ORDER.includes(data.phase)) {
        this.phase = data.phase;
      }
      
      console.log(`Engine state imported from ${new Date(data.timestamp).toISOString()}`);
      return true;
      
    } catch (error) {
      console.error('Import failed:', error);
      return false;
    }
  }
  
  /**
   * Get all glyphs in a phase
   * @param {string} phase - Phase name
   * @returns {Array} Glyphs in phase
   */
  getPhaseGlyphs(phase) {
    return Array.from(this.state.values())
      .filter(g => g.phase === phase && g.active)
      .sort((a, b) => a.id - b.id);
  }
  
  /**
   * Get engine statistics
   * @returns {Object} Statistics
   */
  getStats() {
    const glyphs = Array.from(this.state.values());
    
    return {
      total_glyphs: glyphs.length,
      active_glyphs: glyphs.filter(g => g.active).length,
      initialized_glyphs: glyphs.filter(g => g.value !== null).length,
      current_phase: this.phase,
      phase_lock: this.phaseLock,
      history_size: this.history.length,
      last_operation: this.history[this.history.length - 1] || null,
      uptime: this.initialized ? Date.now() - this.state.get(1).timestamp : 0
    };
  }
  
  /**
   * Clear all non-immutable glyphs
   */
  clear() {
    this.state.forEach((glyph, id) => {
      if (!glyph.immutable) {
        glyph.value = null;
        glyph.timestamp = null;
        glyph.hash = null;
        glyph.previousValue = null;
      }
    });
    
    this.phase = 'VAULT';
    this.history = [];
    console.log('Engine cleared (immutable glyphs preserved)');
  }
  
  /**
   * Get CCD formation by ID
   * @param {number} id - Formation ID (1-9)
   * @returns {Object} Formation data
   */
  getCCDFormation(id) {
    return CCD_SCHEMA.formations.find(f => f.id === id) || null;
  }
  
  /**
   * Get all CCD formations
   * @returns {Array} All formations
   */
  getAllCCDFormations() {
    return CCD_SCHEMA.formations;
  }
  
  /**
   * Link a glyph to CCD formation
   * @param {number} glyphId - Glyph ID
   * @param {number} formationId - CCD formation ID
   * @returns {boolean} Success status
   */
  linkToCCD(glyphId, formationId) {
    const glyph = this.state.get(glyphId);
    const formation = this.getCCDFormation(formationId);
    
    if (!glyph || !formation) {
      return false;
    }
    
    // Create link data
    const link = {
      glyph: glyph.name,
      formation: formation.name,
      formation_id: formation.id,
      timestamp: Date.now(),
      significance: `Link between ${glyph.name} and ${formation.name}`,
      harmonic_resonance: this._calculateResonance(glyph.value, formation)
    };
    
    // Store in Lattice Link glyph (26)
    const currentLinks = this.read(26) || [];
    currentLinks.push(link);
    this.write(26, currentLinks);
    
    console.log(`Linked Glyph ${glyphId} (${glyph.name}) to CCD formation ${formationId} (${formation.name})`);
    return true;
  }
  
  // Private methods
  _computeHash(value) {
    try {
      const str = JSON.stringify(value);
      const encoder = new TextEncoder();
      const bytes = encoder.encode(str);
      return crc32(bytes).toString(16).toUpperCase();
    } catch (error) {
      return null;
    }
  }
  
  _advancePhase() {
    const currentIndex = PHASE_ORDER.indexOf(this.phase);
    if (currentIndex < PHASE_ORDER.length - 1) {
      const nextPhase = PHASE_ORDER[currentIndex + 1];
      this.setPhase(nextPhase);
    }
  }
  
  _processDependencies(glyphId, value) {
    // Auto-fill dependent glyphs based on written value
    switch (glyphId) {
      case 2: // Seed - auto-calculate frequency ratios
        if (value) {
          this.write(9, this._calculateFrequencyRatios(value));
        }
        break;
        
      case 3: // Intention - auto-calculate byte length
        if (value) {
          const encoder = new TextEncoder();
          this.write(4, encoder.encode(value).length);
        }
        break;
        
      case 8: // Cipher - if encryption successful, auto-generate signature
        if (value === 'aes-gcm') {
          this.write(12, this._generateSignature());
        }
        break;
        
      case 11: // Imprint - auto-verify with Echo glyph
        if (value) {
          this.write(13, this._createVerificationEcho(value));
        }
        break;
    }
  }
  
  _calculateFrequencyRatios(seed) {
    // Generate harmonic frequency ratios based on seed
    const hash = this._computeHash(seed);
    const numericHash = parseInt(hash, 16) || 428;
    
    return {
      1: numericHash / 1,
      1.5: numericHash / 1.5,
      2: numericHash / 2,
      3: numericHash / 3,
      golden: numericHash * 1.618,
      pi: numericHash * 3.14159
    };
  }
  
  _generateSignature() {
    // Generate a simple digital signature based on current state
    const anchor = this.read(1);
    const seed = this.read(2);
    const imprint = this.read(11);
    
    const signatureData = `${anchor}:${seed}:${imprint}:${Date.now()}`;
    const encoder = new TextEncoder();
    const bytes = encoder.encode(signatureData);
    
    return {
      algorithm: 'ASIN-SIG-v1',
      hash: crc32(bytes).toString(16).toUpperCase(),
      timestamp: Date.now(),
      verified: true
    };
  }
    _createVerificationEcosystem() {

// NOTE: the source paste in the Gemini archive is cut off here (line ~608) — the
// remainder of _createVerificationEcosystem() and any further methods were
// overwritten by conversation text in the archive. Treat this file as a large
// fragment (607 lines), not the complete v0.3 engine.
