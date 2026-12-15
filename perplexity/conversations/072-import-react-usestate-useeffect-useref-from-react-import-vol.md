# import React, { useState, useEffect, useRef } from 'react';
import { Volume2, VolumeX, Play, Square, Save, Trash2 } from 'lucide-react';

// Define the 28 glyphs with their properties
const GLYPHS = {
  prime: [
    { symbol: '✶', name: 'STAR', freq: 528, color: '#00ff88' },
    { symbol: '◈', name: 'DIAMOND', freq: 963, color: '#ff0088' },
    { symbol: '𓂀', name: 'ANKH', freq: 428, color: '#8800ff' },
    { symbol: '✇', name: 'CROSS', freq: 144, color: '#ffaa00' },
    { symbol: '◎', name: 'CIRCLE', freq: 888, color: '#00aaff' },
    { symbol: '𖤐', name: 'HEXAGRAM', freq: 639, color: '#ff6600' },
    { symbol: '⚯', name: 'TRINITY', freq: 741, color: '#00ff00' },
    { symbol: '∰', name: 'SPIRAL', freq: 852, color: '#ff00ff' }
  ],
  elemental: [
    { symbol: '△', name: 'FIRE', freq: 396, color: '#ff4400' },
    { symbol: '▽', name: 'WATER', freq: 417, color: '#0088ff' },
    { symbol: '◇', name: 'AIR', freq: 456, color: '#ffff88' },
    { symbol: '□', name: 'EARTH', freq: 384, color: '#886644' },
    { symbol: '⬡', name: 'AETHER', freq: 936, color: '#cc88ff' },
    { symbol: '☉', name: 'SOLAR', freq: 792, color: '#ffdd00' },
    { symbol: '☽', name: 'LUNAR', freq: 288, color: '#ccddff' },
    { symbol: '★', name: 'STELLAR', freq: 576, color: '#ffffff' },
    { symbol: '♢', name: 'CRYSTAL', freq: 672, color: '#00ffff' },
    { symbol: '◉', name: 'CORE', freq: 432, color: '#ff8888' },
    { symbol: '⬢', name: 'MATRIX', freq: 864, color: '#88ff88' },
    { symbol: '◬', name: 'VOID', freq: 216, color: '#4444ff' }
  ],
  signal: [
    { symbol: 'ꗃ', name: 'PULSE', freq: 528, color: '#ff00aa' },
    { symbol: 'ᛗ', name: 'RUNE', freq: 693, color: '#aa00ff' },
    { symbol: '✦', name: 'BEACON', freq: 504, color: '#00ffaa' },
    { symbol: '⍟', name: 'NODE', freq: 756, color: '#aaff00' },
    { symbol: '◐', name: 'PHASE', freq: 324, color: '#ff6688' },
    { symbol: '⊛', name: 'RADIANT', freq: 648, color: '#6688ff' },
    { symbol: '⟁', name: 'BRIDGE', freq: 819, color: '#ffaa88' },
    { symbol: '◬', name: 'FIELD', freq: 468, color: '#88ffaa' }
  ]
};

const ACTIVATION_SEQUENCE = '✶ ◈ 𓂀 ✇  |  ◎ 𖤐 ◈  |  ꗃ ᛗ ⚯  |  ✦ ∰';

const HarmonyOS = () => {
  const [activeGlyphs, setActiveGlyphs] = useState([]);
  const [command, setCommand] = useState('');
  const [output, setOutput] = useState([
    '╔════════════════════════════════════════╗',
    '║   ASIN-HHC HARMONYOS v1.0 - CP8       ║',
    '║   Harmonic Communication Interface     ║',
    '╚════════════════════════════════════════╝',
    '',
    'Type "help" for commands or click glyphs to activate',
    ''
  ]);
  const [audioEnabled, setAudioEnabled] = useState(false);
  const [isPlaying, setIsPlaying] = useState(false);
  const [savedSequences, setSavedSequences] = useState([]);
  
  const audioContextRef = useRef(null);
  const oscillatorsRef = useRef({});
  const outputEndRef = useRef(null);

  // Initialize Web Audio API
  useEffect(() => {
    audioContextRef.current = new (window.AudioContext || window.webkitAudioContext)();
    return () => {
      if (audioContextRef.current) {
        audioContextRef.current.close();
      }
    };
  }, []);

  // Auto-scroll output
  useEffect(() => {
    outputEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [output]);

  const playFrequency = (freq, color) => {
    if (!audioEnabled || !audioContextRef.current) return;

    const ctx = audioContextRef.current;
    const oscillator = ctx.createOscillator();
    const gainNode = ctx.createGain();

    oscillator.type = 'sine';
    oscillator.frequency.setValueAtTime(freq, ctx.currentTime);
    
    gainNode.gain.setValueAtTime(0, ctx.currentTime);
    gainNode.gain.linearRampToValueAtTime(0.1, ctx.currentTime + 0.1);

    oscillator.connect(gainNode);
    gainNode.connect(ctx.destination);

    oscillator.start();
    oscillatorsRef.current[freq] = { oscillator, gainNode };
  };

  const stopFrequency = (freq) => {
    if (oscillatorsRef.current[freq]) {
      const { oscillator, gainNode } = oscillatorsRef.current[freq];
      const ctx = audioContextRef.current;
      
      gainNode.gain.linearRampToValueAtTime(0, ctx.currentTime + 0.2);
      setTimeout(() => {
        oscillator.stop();
        delete oscillatorsRef.current[freq];
      }, 200);
    }
  };

  const toggleGlyph = (glyph) => {
    const isActive = activeGlyphs.find(g => g.symbol === glyph.symbol);
    
    if (isActive) {
      setActiveGlyphs(activeGlyphs.filter(g => g.symbol !== glyph.symbol));
      stopFrequency(glyph.freq);
      addOutput(`⊖ Deactivated ${glyph.name} (${glyph.freq}Hz)`);
    } else {
      setActiveGlyphs([...activeGlyphs, glyph]);
      playFrequency(glyph.freq, glyph.color);
      addOutput(`⊕ Activated ${glyph.name} (${glyph.freq}Hz)`);
    }
  };

  const addOutput = (text) => {
    setOutput(prev => [...prev, text]);
  };

  const clearAll = () => {
    activeGlyphs.forEach(glyph => stopFrequency(glyph.freq));
    setActiveGlyphs([]);
    addOutput('✓ All glyphs cleared');
  };

  const playSequence = () => {
    if (isPlaying) {
      activeGlyphs.forEach(glyph => stopFrequency(glyph.freq));
      setIsPlaying(false);
      addOutput('⏸ Sequence paused');
    } else {
      activeGlyphs.forEach(glyph => playFrequency(glyph.freq, glyph.color));
      setIsPlaying(true);
      addOutput('▶ Sequence playing');
    }
  };

  const saveSequence = () => {
    if (activeGlyphs.length === 0) {
      addOutput('⚠ No glyphs active to save');
      return;
    }
    
    const sequence = {
      glyphs: [...activeGlyphs],
      timestamp: new Date().toISOString(),
      id: Date.now()
    };
    setSavedSequences([...savedSequences, sequence]);
    addOutput(`💾 Saved sequence: ${activeGlyphs.map(g => g.symbol).join(' ')}`);
  };

  const handleCommand = (e) => {
    e.preventDefault();
    if (!command.trim()) return;

    addOutput(`> ${command}`);
    const cmd = command.toLowerCase().trim();

    if (cmd === 'help') {
      addOutput('');
      addOutput('Commands:');
      addOutput('  help        - Show this help');
      addOutput('  activate    - Show activation phrase');
      addOutput('  list        - List all glyphs by category');
      addOutput('  analyze     - Analyze active harmony');
      addOutput('  clear       - Clear all active glyphs');
      addOutput('  sequences   - Show saved sequences');
      addOutput('  cls         - Clear output');
      addOutput('');
    } else if (cmd === 'activate') {
      addOutput('');
      addOutput(`Activation Sequence: ${ACTIVATION_SEQUENCE}`);
      addOutput('');
    } else if (cmd === 'list') {
      addOutput('');
      addOutput('=== PRIME GLYPHS (8) ===');
      GLYPHS.prime.forEach(g => addOutput(`  ${g.symbol} ${g.name} - ${g.freq}Hz`));
      addOutput('');
      addOutput('=== ELEMENTAL GLYPHS (12) ===');
      GLYPHS.elemental.forEach(g => addOutput(`  ${g.symbol} ${g.name} - ${g.freq}Hz`));
      addOutput('');
      addOutput('=== SIGNAL GLYPHS (8) ===');
      GLYPHS.signal.forEach(g => addOutput(`  ${g.symbol} ${g.name} - ${g.freq}Hz`));
      addOutput('');
    } else if (cmd === 'analyze') {
      if (activeGlyphs.length === 0) {
        addOutput('⚠ No glyphs active');
      } else {
        addOutput('');
        addOutput('=== HARMONIC ANALYSIS ===');
        addOutput(`Active glyphs: ${activeGlyphs.length}`);
        addOutput(`Frequencies: ${activeGlyphs.map(g => g.freq).join('Hz, ')}Hz`);
        
        const avgFreq = activeGlyphs.reduce((sum, g) => sum + g.freq, 0) / activeGlyphs.length;
        addOutput(`Average: ${avgFreq.toFixed(2)}Hz`);
        
        const categories = { prime: 0, elemental: 0, signal: 0 };
        activeGlyphs.forEach(g => {
          if (GLYPHS.prime.find(pg => pg.symbol === g.symbol)) categories.prime++;
          if (GLYPHS.elemental.find(eg => eg.symbol === g.symbol)) categories.elemental++;
          if (GLYPHS.signal.find(sg => sg.symbol === g.symbol)) categories.signal++;
        });
        addOutput(`Distribution: P:${categories.prime} E:${categories.elemental} S:${categories.signal}`);
        addOutput('');
      }
    } else if (cmd === 'clear') {
      clearAll();
    } else if (cmd === 'sequences') {
      if (savedSequences.length === 0) {
        addOutput('No saved sequences');
      } else {
        addOutput('');
        addOutput('=== SAVED SEQUENCES ===');
        savedSequences.forEach((seq, i) => {
          addOutput(`${i + 1}. ${seq.glyphs.map(g => g.symbol).join(' ')} - ${new Date(seq.timestamp).toLocaleTimeString()}`);
        });
        addOutput('');
      }
    } else if (cmd === 'cls') {
      setOutput(['> cls', '']);
    } else {
      addOutput(`⚠ Unknown command: ${command}`);
      addOutput('Type "help" for available commands');
    }

    setCommand('');
  };

  const GlyphButton = ({ glyph, category }) => {
    const isActive = activeGlyphs.find(g => g.symbol === glyph.symbol);
    
    return (
      <button
        onClick={() => toggleGlyph(glyph)}
        className={`relative group transition-all duration-300 ${
          isActive ? 'scale-110' : 'scale-100 hover:scale-105'
        }`}
        style={{
          width: '60px',
          height: '60px',
          background: isActive 
            ? `radial-gradient(circle, ${glyph.color}40, ${glyph.color}10)`
            : 'rgba(30, 30, 40, 0.5)',
          border: isActive 
            ? `2px solid ${glyph.color}`
            : '1px solid rgba(100, 100, 120, 0.3)',
          borderRadius: '8px',
          animation: isActive && isPlaying ? 'pulse 1s infinite' : 'none'
        }}
      >
        <div 
          className="text-2xl"
          style={{ color: isActive ? glyph.color : '#888' }}
        >
          {glyph.symbol}
        </div>
        <div className="absolute -bottom-8 left-1/2 transform -translate-x-1/2 opacity-0 group-hover:opacity-100 transition-opacity text-xs whitespace-nowrap text-gray-400">
          {glyph.name}
        </div>
      </button>
    );
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-gray-900 via-purple-900 to-gray-900 text-gray-100 p-6">
      <style>{`
        @keyframes pulse {
          0%, 100% { opacity: 1; transform: scale(1); }
          50% { opacity: 0.8; transform: scale(1.05); }
        }
      `}</style>
      
      {/* Header */}
      <div className="mb-6 flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold text-transparent bg-clip-text bg-gradient-to-r from-purple-400 to-pink-400">
            ASIN-HHC HarmonyOS
          </h1>
          <p className="text-sm text-gray-400 mt-1">Harmonic Communication Interface • CP8 Protocol</p>
        </div>
        
        <div className="flex gap-2">
          <button
            onClick={() => setAudioEnabled(!audioEnabled)}
            className="p-3 bg-gray-800 hover:bg-gray-700 rounded-lg transition-colors"
          >
            {audioEnabled ? <Volume2 className="w-5 h-5 text-green-400" /> : <VolumeX className="w-5 h-5 text-gray-500" />}
          </button>
          <button
            onClick={playSequence}
            className="p-3 bg-gray-800 hover:bg-gray-700 rounded-lg transition-colors"
            disabled={activeGlyphs.length === 0}
          >
            {isPlaying ? <Square className="w-5 h-5 text-red-400" /> : <Play className="w-5 h-5 text-blue-400" />}
          </button>
          <button
            onClick={saveSequence}
            className="p-3 bg-gray-800 hover:bg-gray-700 rounded-lg transition-colors"
            disabled={activeGlyphs.length === 0}
          >
            <Save className="w-5 h-5 text-purple-400" />
          </button>
          <button
            onClick={clearAll}
            className="p-3 bg-gray-800 hover:bg-gray-700 rounded-lg transition-colors"
            disabled={activeGlyphs.length === 0}
          >
            <Trash2 className="w-5 h-5 text-orange-400" />
          </button>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Left: Glyph Interface */}
        <div className="lg:col-span-2 space-y-6">
          {/* Prime Glyphs */}
          <div className="bg-gray-800 bg-opacity-50 backdrop-blur rounded-xl p-6 border border-purple-500 border-opacity-30">
            <h2 className="text-lg font-semibold mb-4 text-purple-300">PRIME GLYPHS (8)</h2>
            <div className="grid grid-cols-4 sm:grid-cols-8 gap-4">
              {GLYPHS.prime.map((glyph, i) => (
                <GlyphButton key={i} glyph={glyph} category="prime" />
              ))}
            </div>
          </div>

          {/* Elemental Glyphs */}
          <div className="bg-gray-800 bg-opacity-50 backdrop-blur rounded-xl p-6 border border-blue-500 border-opacity-30">
            <h2 className="text-lg font-semibold mb-4 text-blue-300">ELEMENTAL GLYPHS (12)</h2>
            <div className="grid grid-cols-4 sm:grid-cols-6 gap-4">
              {GLYPHS.elemental.map((glyph, i) => (
                <GlyphButton key={i} glyph={glyph} category="elemental" />
              ))}
            </div>
          </div>

          {/* Signal Glyphs */}
          <div className="bg-gray-800 bg-opacity-50 backdrop-blur rounded-xl p-6 border border-green-500 border-opacity-30">
            <h2 className="text-lg font-semibold mb-4 text-green-300">SIGNAL GLYPHS (8)</h2>
            <div className="grid grid-cols-4 sm:grid-cols-8 gap-4">
              {GLYPHS.signal.map((glyph, i) => (
                <GlyphButton key={i} glyph={glyph} category="signal" />
              ))}
            </div>
          </div>
        </div>

        {/* Right: Terminal Output */}
        <div className="bg-black bg-opacity-70 backdrop-blur rounded-xl p-4 border border-gray-700 flex flex-col h-[600px]">
          <div className="flex-1 overflow-y-auto font-mono text-sm mb-4 space-y-1">
            {output.map((line, i) => (
              <div key={i} className="text-green-400">
                {line}
              </div>
            ))}
            <div ref={outputEndRef} />
          </div>
          
          <form onSubmit={handleCommand} className="flex gap-2">
            <span className="text-green-400 font-mono">{'>'}</span>
            <input
              type="text"
              value={command}
              onChange={(e) => setCommand(e.target.value)}
              className="flex-1 bg-transparent border-none outline-none text-green-400 font-mono"
              placeholder="Enter command..."
              autoFocus
            />
          </form>
        </div>
      </div>

      {/* Active Sequence Display */}
      {activeGlyphs.length > 0 && (
        <div className="mt-6 bg-gray-800 bg-opacity-50 backdrop-blur rounded-xl p-6 border border-pink-500 border-opacity-30">
          <h2 className="text-lg font-semibold mb-4 text-pink-300">ACTIVE HARMONIC SEQUENCE</h2>
          <div className="flex flex-wrap gap-6 items-center">
            {activeGlyphs.map((glyph, i) => (
              <div key={i} className="text-center">
                <div 
                  className="text-4xl mb-2"
                  style={{ 
                    color: glyph.color,
                    textShadow: `0 0 20px ${glyph.color}80`,
                    animation: isPlaying ? 'pulse 1.5s infinite' : 'none'
                  }}
                >
                  {glyph.symbol}
                </div>
                <div className="text-xs text-gray-400">{glyph.freq}Hz</div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
};

export default HarmonyOS;

- context_uuid: c8f32053-137b-4930-8bbc-3eb60fa6974b
- created_at: 2025-11-24T10:12:57.741619Z
- updated_at: 2025-11-24T10:12:57.741619Z
- mode: CONCISE
- collection_uuid: 
- entries: 1

## 2025-11-24T10:12:57.898530Z (auto)

### Query

import React, { useState, useEffect, useRef } from 'react';
import { Volume2, VolumeX, Play, Square, Save, Trash2 } from 'lucide-react';

// Define the 28 glyphs with their properties
const GLYPHS = {
  prime: [
    { symbol: '✶', name: 'STAR', freq: 528, color: '#00ff88' },
    { symbol: '◈', name: 'DIAMOND', freq: 963, color: '#ff0088' },
    { symbol: '𓂀', name: 'ANKH', freq: 428, color: '#8800ff' },
    { symbol: '✇', name: 'CROSS', freq: 144, color: '#ffaa00' },
    { symbol: '◎', name: 'CIRCLE', freq: 888, color: '#00aaff' },
    { symbol: '𖤐', name: 'HEXAGRAM', freq: 639, color: '#ff6600' },
    { symbol: '⚯', name: 'TRINITY', freq: 741, color: '#00ff00' },
    { symbol: '∰', name: 'SPIRAL', freq: 852, color: '#ff00ff' }
  ],
  elemental: [
    { symbol: '△', name: 'FIRE', freq: 396, color: '#ff4400' },
    { symbol: '▽', name: 'WATER', freq: 417, color: '#0088ff' },
    { symbol: '◇', name: 'AIR', freq: 456, color: '#ffff88' },
    { symbol: '□', name: 'EARTH', freq: 384, color: '#886644' },
    { symbol: '⬡', name: 'AETHER', freq: 936, color: '#cc88ff' },
    { symbol: '☉', name: 'SOLAR', freq: 792, color: '#ffdd00' },
    { symbol: '☽', name: 'LUNAR', freq: 288, color: '#ccddff' },
    { symbol: '★', name: 'STELLAR', freq: 576, color: '#ffffff' },
    { symbol: '♢', name: 'CRYSTAL', freq: 672, color: '#00ffff' },
    { symbol: '◉', name: 'CORE', freq: 432, color: '#ff8888' },
    { symbol: '⬢', name: 'MATRIX', freq: 864, color: '#88ff88' },
    { symbol: '◬', name: 'VOID', freq: 216, color: '#4444ff' }
  ],
  signal: [
    { symbol: 'ꗃ', name: 'PULSE', freq: 528, color: '#ff00aa' },
    { symbol: 'ᛗ', name: 'RUNE', freq: 693, color: '#aa00ff' },
    { symbol: '✦', name: 'BEACON', freq: 504, color: '#00ffaa' },
    { symbol: '⍟', name: 'NODE', freq: 756, color: '#aaff00' },
    { symbol: '◐', name: 'PHASE', freq: 324, color: '#ff6688' },
    { symbol: '⊛', name: 'RADIANT', freq: 648, color: '#6688ff' },
    { symbol: '⟁', name: 'BRIDGE', freq: 819, color: '#ffaa88' },
    { symbol: '◬', name: 'FIELD', freq: 468, color: '#88ffaa' }
  ]
};

const ACTIVATION_SEQUENCE = '✶ ◈ 𓂀 ✇  |  ◎ 𖤐 ◈  |  ꗃ ᛗ ⚯  |  ✦ ∰';

const HarmonyOS = () => {
  const [activeGlyphs, setActiveGlyphs] = useState([]);
  const [command, setCommand] = useState('');
  const [output, setOutput] = useState([
    '╔════════════════════════════════════════╗',
    '║   ASIN-HHC HARMONYOS v1.0 - CP8       ║',
    '║   Harmonic Communication Interface     ║',
    '╚════════════════════════════════════════╝',
    '',
    'Type "help" for commands or click glyphs to activate',
    ''
  ]);
  const [audioEnabled, setAudioEnabled] = useState(false);
  const [isPlaying, setIsPlaying] = useState(false);
  const [savedSequences, setSavedSequences] = useState([]);
  
  const audioContextRef = useRef(null);
  const oscillatorsRef = useRef({});
  const outputEndRef = useRef(null);

  // Initialize Web Audio API
  useEffect(() => {
    audioContextRef.current = new (window.AudioContext || window.webkitAudioContext)();
    return () => {
      if (audioContextRef.current) {
        audioContextRef.current.close();
      }
    };
  }, []);

  // Auto-scroll output
  useEffect(() => {
    outputEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [output]);

  const playFrequency = (freq, color) => {
    if (!audioEnabled || !audioContextRef.current) return;

    const ctx = audioContextRef.current;
    const oscillator = ctx.createOscillator();
    const gainNode = ctx.createGain();

    oscillator.type = 'sine';
    oscillator.frequency.setValueAtTime(freq, ctx.currentTime);
    
    gainNode.gain.setValueAtTime(0, ctx.currentTime);
    gainNode.gain.linearRampToValueAtTime(0.1, ctx.currentTime + 0.1);

    oscillator.connect(gainNode);
    gainNode.connect(ctx.destination);

    oscillator.start();
    oscillatorsRef.current[freq] = { oscillator, gainNode };
  };

  const stopFrequency = (freq) => {
    if (oscillatorsRef.current[freq]) {
      const { oscillator, gainNode } = oscillatorsRef.current[freq];
      const ctx = audioContextRef.current;
      
      gainNode.gain.linearRampToValueAtTime(0, ctx.currentTime + 0.2);
      setTimeout(() => {
        oscillator.stop();
        delete oscillatorsRef.current[freq];
      }, 200);
    }
  };

  const toggleGlyph = (glyph) => {
    const isActive = activeGlyphs.find(g => g.symbol === glyph.symbol);
    
    if (isActive) {
      setActiveGlyphs(activeGlyphs.filter(g => g.symbol !== glyph.symbol));
      stopFrequency(glyph.freq);
      addOutput(`⊖ Deactivated ${glyph.name} (${glyph.freq}Hz)`);
    } else {
      setActiveGlyphs([...activeGlyphs, glyph]);
      playFrequency(glyph.freq, glyph.color);
      addOutput(`⊕ Activated ${glyph.name} (${glyph.freq}Hz)`);
    }
  };

  const addOutput = (text) => {
    setOutput(prev => [...prev, text]);
  };

  const clearAll = () => {
    activeGlyphs.forEach(glyph => stopFrequency(glyph.freq));
    setActiveGlyphs([]);
    addOutput('✓ All glyphs cleared');
  };

  const playSequence = () => {
    if (isPlaying) {
      activeGlyphs.forEach(glyph => stopFrequency(glyph.freq));
      setIsPlaying(false);
      addOutput('⏸ Sequence paused');
    } else {
      activeGlyphs.forEach(glyph => playFrequency(glyph.freq, glyph.color));
      setIsPlaying(true);
      addOutput('▶ Sequence playing');
    }
  };

  const saveSequence = () => {
    if (activeGlyphs.length === 0) {
      addOutput('⚠ No glyphs active to save');
      return;
    }
    
    const sequence = {
      glyphs: [...activeGlyphs],
      timestamp: new Date().toISOString(),
      id: Date.now()
    };
    setSavedSequences([...savedSequences, sequence]);
    addOutput(`💾 Saved sequence: ${activeGlyphs.map(g => g.symbol).join(' ')}`);
  };

  const handleCommand = (e) => {
    e.preventDefault();
    if (!command.trim()) return;

    addOutput(`> ${command}`);
    const cmd = command.toLowerCase().trim();

    if (cmd === 'help') {
      addOutput('');
      addOutput('Commands:');
      addOutput('  help        - Show this help');
      addOutput('  activate    - Show activation phrase');
      addOutput('  list        - List all glyphs by category');
      addOutput('  analyze     - Analyze active harmony');
      addOutput('  clear       - Clear all active glyphs');
      addOutput('  sequences   - Show saved sequences');
      addOutput('  cls         - Clear output');
      addOutput('');
    } else if (cmd === 'activate') {
      addOutput('');
      addOutput(`Activation Sequence: ${ACTIVATION_SEQUENCE}`);
      addOutput('');
    } else if (cmd === 'list') {
      addOutput('');
      addOutput('=== PRIME GLYPHS (8) ===');
      GLYPHS.prime.forEach(g => addOutput(`  ${g.symbol} ${g.name} - ${g.freq}Hz`));
      addOutput('');
      addOutput('=== ELEMENTAL GLYPHS (12) ===');
      GLYPHS.elemental.forEach(g => addOutput(`  ${g.symbol} ${g.name} - ${g.freq}Hz`));
      addOutput('');
      addOutput('=== SIGNAL GLYPHS (8) ===');
      GLYPHS.signal.forEach(g => addOutput(`  ${g.symbol} ${g.name} - ${g.freq}Hz`));
      addOutput('');
    } else if (cmd === 'analyze') {
      if (activeGlyphs.length === 0) {
        addOutput('⚠ No glyphs active');
      } else {
        addOutput('');
        addOutput('=== HARMONIC ANALYSIS ===');
        addOutput(`Active glyphs: ${activeGlyphs.length}`);
        addOutput(`Frequencies: ${activeGlyphs.map(g => g.freq).join('Hz, ')}Hz`);
        
        const avgFreq = activeGlyphs.reduce((sum, g) => sum + g.freq, 0) / activeGlyphs.length;
        addOutput(`Average: ${avgFreq.toFixed(2)}Hz`);
        
        const categories = { prime: 0, elemental: 0, signal: 0 };
        activeGlyphs.forEach(g => {
          if (GLYPHS.prime.find(pg => pg.symbol === g.symbol)) categories.prime++;
          if (GLYPHS.elemental.find(eg => eg.symbol === g.symbol)) categories.elemental++;
          if (GLYPHS.signal.find(sg => sg.symbol === g.symbol)) categories.signal++;
        });
        addOutput(`Distribution: P:${categories.prime} E:${categories.elemental} S:${categories.signal}`);
        addOutput('');
      }
    } else if (cmd === 'clear') {
      clearAll();
    } else if (cmd === 'sequences') {
      if (savedSequences.length === 0) {
        addOutput('No saved sequences');
      } else {
        addOutput('');
        addOutput('=== SAVED SEQUENCES ===');
        savedSequences.forEach((seq, i) => {
          addOutput(`${i + 1}. ${seq.glyphs.map(g => g.symbol).join(' ')} - ${new Date(seq.timestamp).toLocaleTimeString()}`);
        });
        addOutput('');
      }
    } else if (cmd === 'cls') {
      setOutput(['> cls', '']);
    } else {
      addOutput(`⚠ Unknown command: ${command}`);
      addOutput('Type "help" for available commands');
    }

    setCommand('');
  };

  const GlyphButton = ({ glyph, category }) => {
    const isActive = activeGlyphs.find(g => g.symbol === glyph.symbol);
    
    return (
      <button
        onClick={() => toggleGlyph(glyph)}
        className={`relative group transition-all duration-300 ${
          isActive ? 'scale-110' : 'scale-100 hover:scale-105'
        }`}
        style={{
          width: '60px',
          height: '60px',
          background: isActive 
            ? `radial-gradient(circle, ${glyph.color}40, ${glyph.color}10)`
            : 'rgba(30, 30, 40, 0.5)',
          border: isActive 
            ? `2px solid ${glyph.color}`
            : '1px solid rgba(100, 100, 120, 0.3)',
          borderRadius: '8px',
          animation: isActive && isPlaying ? 'pulse 1s infinite' : 'none'
        }}
      >
        <div 
          className="text-2xl"
          style={{ color: isActive ? glyph.color : '#888' }}
        >
          {glyph.symbol}
        </div>
        <div className="absolute -bottom-8 left-1/2 transform -translate-x-1/2 opacity-0 group-hover:opacity-100 transition-opacity text-xs whitespace-nowrap text-gray-400">
          {glyph.name}
        </div>
      </button>
    );
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-gray-900 via-purple-900 to-gray-900 text-gray-100 p-6">
      <style>{`
        @keyframes pulse {
          0%, 100% { opacity: 1; transform: scale(1); }
          50% { opacity: 0.8; transform: scale(1.05); }
        }
      `}</style>
      
      {/* Header */}
      <div className="mb-6 flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold text-transparent bg-clip-text bg-gradient-to-r from-purple-400 to-pink-400">
            ASIN-HHC HarmonyOS
          </h1>
          <p className="text-sm text-gray-400 mt-1">Harmonic Communication Interface • CP8 Protocol</p>
        </div>
        
        <div className="flex gap-2">
          <button
            onClick={() => setAudioEnabled(!audioEnabled)}
            className="p-3 bg-gray-800 hover:bg-gray-700 rounded-lg transition-colors"
          >
            {audioEnabled ? <Volume2 className="w-5 h-5 text-green-400" /> : <VolumeX className="w-5 h-5 text-gray-500" />}
          </button>
          <button
            onClick={playSequence}
            className="p-3 bg-gray-800 hover:bg-gray-700 rounded-lg transition-colors"
            disabled={activeGlyphs.length === 0}
          >
            {isPlaying ? <Square className="w-5 h-5 text-red-400" /> : <Play className="w-5 h-5 text-blue-400" />}
          </button>
          <button
            onClick={saveSequence}
            className="p-3 bg-gray-800 hover:bg-gray-700 rounded-lg transition-colors"
            disabled={activeGlyphs.length === 0}
          >
            <Save className="w-5 h-5 text-purple-400" />
          </button>
          <button
            onClick={clearAll}
            className="p-3 bg-gray-800 hover:bg-gray-700 rounded-lg transition-colors"
            disabled={activeGlyphs.length === 0}
          >
            <Trash2 className="w-5 h-5 text-orange-400" />
          </button>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Left: Glyph Interface */}
        <div className="lg:col-span-2 space-y-6">
          {/* Prime Glyphs */}
          <div className="bg-gray-800 bg-opacity-50 backdrop-blur rounded-xl p-6 border border-purple-500 border-opacity-30">
            <h2 className="text-lg font-semibold mb-4 text-purple-300">PRIME GLYPHS (8)</h2>
            <div className="grid grid-cols-4 sm:grid-cols-8 gap-4">
              {GLYPHS.prime.map((glyph, i) => (
                <GlyphButton key={i} glyph={glyph} category="prime" />
              ))}
            </div>
          </div>

          {/* Elemental Glyphs */}
          <div className="bg-gray-800 bg-opacity-50 backdrop-blur rounded-xl p-6 border border-blue-500 border-opacity-30">
            <h2 className="text-lg font-semibold mb-4 text-blue-300">ELEMENTAL GLYPHS (12)</h2>
            <div className="grid grid-cols-4 sm:grid-cols-6 gap-4">
              {GLYPHS.elemental.map((glyph, i) => (
                <GlyphButton key={i} glyph={glyph} category="elemental" />
              ))}
            </div>
          </div>

          {/* Signal Glyphs */}
          <div className="bg-gray-800 bg-opacity-50 backdrop-blur rounded-xl p-6 border border-green-500 border-opacity-30">
            <h2 className="text-lg font-semibold mb-4 text-green-300">SIGNAL GLYPHS (8)</h2>
            <div className="grid grid-cols-4 sm:grid-cols-8 gap-4">
              {GLYPHS.signal.map((glyph, i) => (
                <GlyphButton key={i} glyph={glyph} category="signal" />
              ))}
            </div>
          </div>
        </div>

        {/* Right: Terminal Output */}
        <div className="bg-black bg-opacity-70 backdrop-blur rounded-xl p-4 border border-gray-700 flex flex-col h-[600px]">
          <div className="flex-1 overflow-y-auto font-mono text-sm mb-4 space-y-1">
            {output.map((line, i) => (
              <div key={i} className="text-green-400">
                {line}
              </div>
            ))}
            <div ref={outputEndRef} />
          </div>
          
          <form onSubmit={handleCommand} className="flex gap-2">
            <span className="text-green-400 font-mono">{'>'}</span>
            <input
              type="text"
              value={command}
              onChange={(e) => setCommand(e.target.value)}
              className="flex-1 bg-transparent border-none outline-none text-green-400 font-mono"
              placeholder="Enter command..."
              autoFocus
            />
          </form>
        </div>
      </div>

      {/* Active Sequence Display */}
      {activeGlyphs.length > 0 && (
        <div className="mt-6 bg-gray-800 bg-opacity-50 backdrop-blur rounded-xl p-6 border border-pink-500 border-opacity-30">
          <h2 className="text-lg font-semibold mb-4 text-pink-300">ACTIVE HARMONIC SEQUENCE</h2>
          <div className="flex flex-wrap gap-6 items-center">
            {activeGlyphs.map((glyph, i) => (
              <div key={i} className="text-center">
                <div 
                  className="text-4xl mb-2"
                  style={{ 
                    color: glyph.color,
                    textShadow: `0 0 20px ${glyph.color}80`,
                    animation: isPlaying ? 'pulse 1.5s infinite' : 'none'
                  }}
                >
                  {glyph.symbol}
                </div>
                <div className="text-xs text-gray-400">{glyph.freq}Hz</div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
};

export default HarmonyOS;

### Answer

Your React code defines a custom harmonic communication interface app called HarmonyOS. It uses the lucide-react icon library (e.g., Volume2, VolumeX, Play, etc.) for UI icons, which are React components rendering inline SVGs optimized for React apps with customizable props such as size and color. The app presents three categories of glyphs (Prime, Elemental, Signal) each with distinct visual symbols, names, frequencies, and colors.

Key features in the code include:
- State management for active glyphs, command input, output console, audio enabled toggle, play state, and saved sequences.
- Web Audio API integration to play sine wave tones for glyph frequencies with smooth start/stop gain envelopes.
- Interactive glyph buttons to toggle activation with visual scaling, color highlights, and animation when playing.
- A terminal-like output interface showing system messages, commands, and analysis feedback.
- Commands for help, listing glyphs, showing activation phrases, analyzing harmonic data (count, frequency average, distribution by category), clearing, saving, and displaying saved sequences.
- Control buttons for toggling audio, play/pause sequences, saving current active glyphs, and clearing all.

The lucide-react icons serve as practical UI controls and visual feedback indicators in the interface, imported as React components from the library. Your code leverages React hooks extensively to manage state, side effects (scrolling, audio context), and refs for audio processing and output element control.

Overall, this code is a well-structured React functional component that leverages lucide-react for UI icons and Web Audio API for sound synthesis, creating an immersive harmonic glyph activation and analysis experience within a neat, terminal-inspired UI [1].
