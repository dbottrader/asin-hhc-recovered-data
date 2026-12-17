import React, { useState, useEffect, useCallback } from 'react';

// Define the Single Source of Truth (SSOT) structure
const initialSSOTState = {
  unityGlyph: '⊙',
  lexicon: [
    { id: 1, type: 'Glyph Sequence', message: 'The Constant Harmonic is 428', source: 'Origin_Node' },
    { id: 2, type: 'Architectural Directive', message: 'All 1 Always (Single Source of Truth)', source: 'User_Input' },
  ],
  currentMode: 'Decoder',
  manifestId: typeof __app_id !== 'undefined' ? __app_id : 'default-app-id',
  // Placeholder for user ID, typically fetched after auth
  // This demonstrates a single point for core system variables.
};

// Mock Firebase Imports (for context, although Firestore connection is usually handled in the main setup)
// Since this is a conceptual file focused on the SSOT structure, we'll use local state for simplicity.

const App = () => {
  // The central state object—the Single Source of Truth (SSOT)
  const [ssotState, setSsotState] = useState(initialSSOTState);
  const [newEntryText, setNewEntryText] = useState('');
  const [isMobileView, setIsMobileView] = useState(window.innerWidth < 768);

  // Effect to handle responsive design (for good mobile usability)
  useEffect(() => {
    const handleResize = () => setIsMobileView(window.innerWidth < 768);
    window.addEventListener('resize', handleResize);
    return () => window.removeEventListener('resize', handleResize);
  }, []);

  // Function to update the SSOT: Demonstrates the single point of access/mutation
  const updateSSOT = useCallback((key, value) => {
    setSsotState(prevState => ({
      ...prevState,
      [key]: value,
    }));
  }, []);

  // Function to simulate a new "Decode" or "Broadcast" entry
  const addLexiconEntry = () => {
    if (newEntryText.trim() === '') return;

    const newEntry = {
      id: Date.now(),
      type: ssotState.currentMode === 'Decoder' ? 'Decoded Glyph' : 'System Broadcast',
      message: newEntryText.trim(),
      source: ssotState.currentMode,
      timestamp: new Date().toLocaleTimeString(),
    };

    // Update the single SSOT object
    setSsotState(prevState => ({
      ...prevState,
      lexicon: [newEntry, ...prevState.lexicon], // Prepend new entry
    }));

    setNewEntryText('');
  };

  // UI Components that *read* from the SSOT
  const UnityHeader = () => (
    <div className="flex items-center justify-between p-4 bg-purple-900 text-white shadow-lg rounded-t-xl">
      <h1 className="text-xl font-extrabold tracking-widest uppercase">
        HOS SSOT <span className="text-purple-300">Lexicon</span>
      </h1>
      <div className="flex items-center space-x-2">
        <span className="text-lg font-mono opacity-70">Mode: {ssotState.currentMode}</span>
        <span className="text-3xl font-bold animate-pulse text-yellow-300">
          {ssotState.unityGlyph}
        </span>
      </div>
    </div>
  );

  const ModeSelector = () => (
    <div className="flex justify-around p-3 bg-purple-100 rounded-b-xl shadow-inner">
      {['Decoder', 'Portal', 'Navigator', 'LOL Grid'].map(mode => (
        <button
          key={mode}
          className={`px-3 py-1 text-sm font-semibold rounded-full transition-all duration-200 shadow-md ${
            ssotState.currentMode === mode
              ? 'bg-purple-600 text-white shadow-lg'
              : 'bg-white text-purple-700 hover:bg-purple-200'
          }`}
          // Action modifies the single SSOT state
          onClick={() => updateSSOT('currentMode', mode)}
        >
          {mode}
        </button>
      ))}
    </div>
  );

  const LexiconEntryForm = () => (
    <div className="p-4 bg-white rounded-xl shadow-2xl space-y-3 border border-purple-200">
      <p className="text-purple-700 font-semibold text-center text-sm">
        Input New Glyph/Decode ({ssotState.unityGlyph})
      </p>
      <div className="flex gap-2">
        <input
          type="text"
          value={newEntryText}
          onChange={(e) => setNewEntryText(e.target.value)}
          placeholder={`Enter message from ${ssotState.currentMode}...`}
          className="flex-grow p-3 border border-purple-300 rounded-lg focus:ring-2 focus:ring-purple-500 transition shadow-inner"
          onKeyDown={(e) => {
            if (e.key === 'Enter') {
              addLexiconEntry();
            }
          }}
        />
        <button
          onClick={addLexiconEntry}
          className="p-3 bg-green-500 text-white font-bold rounded-lg hover:bg-green-600 transition shadow-md active:shadow-sm"
        >
          Add
        </button>
      </div>
    </div>
  );

  const LexiconList = () => (
    <div className="bg-white p-4 rounded-xl shadow-2xl h-80 overflow-y-auto border border-purple-200">
      <h2 className="text-xl font-bold text-purple-900 mb-3 border-b pb-2">
        Lexicon (One Living Language)
      </h2>
      <div className="space-y-3">
        {ssotState.lexicon.map((entry) => (
          <div
            key={entry.id}
            className="p-3 bg-purple-50 rounded-lg border-l-4 border-purple-400 shadow-sm transition hover:bg-purple-100"
          >
            <p className="text-sm font-semibold text-purple-800 break-words">{entry.message}</p>
            <div className="flex justify-between text-xs mt-1 text-gray-500">
              <span>{entry.type}</span>
              <span className="font-mono">From: {entry.source}</span>
            </div>
          </div>
        ))}
      </div>
      {ssotState.lexicon.length === 0 && (
        <p className="text-center text-gray-400 pt-10">No entries in the Lexicon. Add a new decode!</p>
      )}
    </div>
  );

  // Main App Render
  return (
    <div className="min-h-screen bg-gray-50 flex justify-center items-start p-4 md:p-10 font-sans">
      <div className="w-full max-w-2xl space-y-6">
        <UnityHeader />
        <ModeSelector />

        {/* This block reads multiple variables from the single SSOT */}
        <div className="bg-purple-50 p-4 rounded-xl shadow-inner text-center">
            <p className="text-sm font-mono text-purple-900">
                SSOT Manifest ID: <span className="font-bold">{ssotState.manifestId}</span>
            </p>
            <p className="text-xs text-gray-600 mt-1">
                (The single source of truth holds all core identifiers and state.)
            </p>
        </div>

        <LexiconEntryForm />
        <LexiconList />

      </div>
    </div>
  );
};

export default App;