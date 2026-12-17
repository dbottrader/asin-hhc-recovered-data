import { useState, useEffect, useCallback } from 'react';
import { initializeApp } from 'firebase/app';
import { getAuth, signInAnonymously, signInWithCustomToken, onAuthStateChanged } from 'firebase/auth';
import { 
  getFirestore, 
  doc, 
  setDoc, 
  getDoc, 
  collection, 
  query, 
  orderBy, 
  onSnapshot, 
  updateDoc, 
  Timestamp 
} from 'firebase/firestore';
import { 
  Key, 
  RefreshCcw, 
  Zap, 
  Loader2, 
  BarChart3, 
  Clock, 
  Database, 
  AlertTriangle 
} from 'lucide-react';

// --- Environment Variable Configuration ---
// These are provided by the hosting environment
const appId = typeof __app_id !== 'undefined' ? __app_id : 'default-app-id';

const firebaseConfig = typeof __firebase_config !== 'undefined'
  ? JSON.parse(__firebase_config)
  : {
      apiKey: "[REDACTED-CREDENTIAL]",
      authDomain: "YOUR_FALLBACK_AUTH_DOMAIN",
      projectId: "YOUR_FALLBACK_PROJECT_ID",
      storageBucket: "YOUR_FALLBACK_STORAGE_BUCKET",
      messagingSenderId: "YOUR_FALLBACK_SENDER_ID",
      appId: "YOUR_FALLBACK_APP_ID"
    };

const initialAuthToken = typeof __initial_auth_token !== 'undefined' ? __initial_auth_token : null;


// --- Firebase Service Initialization ---
let db, auth;
try {
  const app = initializeApp(firebaseConfig);
  db = getFirestore(app);
  auth = getAuth(app);
} catch (e) {
  console.error("Firebase initialization error:", e);
}

// --- Constants ---
const API_KEY_DOC_ID = 'user_api_key';

// --- Helper Functions ---
const generateSimulatedAPIKey = () => {
  return `hhc_live_${[...Array(32)].map(() => Math.floor(Math.random() * 16).toString(16)).join('')}`;
};

const simulateHHC_Calculation = (query) => {
  const baseConstant = "428.000000";
  const correctionMagnitude = (query.length % 7) * 0.0001;
  const correctedValue = parseFloat(baseConstant) + correctionMagnitude;
  const harmonicCorrection = Math.floor(Math.random() * 5) + 1;

  return {
    ASIN_HHC: correctedValue.toFixed(6),
    correction_score: harmonicCorrection,
    status: 'Coronal Alignment Achieved',
    timestamp: new Date().toLocaleString(),
  };
};

// --- Main App Component ---
export default function App() {
  // --- State ---
  const [isAuthReady, setIsAuthReady] = useState(false);
  const [userId, setUserId] = useState(null);
  const [apiKey, setApiKey] = useState('');
  const [query, setQuery] = useState('ASIN-B09XYZ1234');
  
  const [isLoading, setIsLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState('');
  
  const [usageData, setUsageData] = useState([]);
  const [totalCalls, setTotalCalls] = useState(0);
  const [totalCostUnits, setTotalCostUnits] = useState(0);
  const [isApiKeyLoading, setIsApiKeyLoading] = useState(false);
  const [isRegenerating, setIsRegenerating] = useState(false);

  // --- Firestore Path Callbacks ---
  const getAPIKeyDocRef = useCallback(() => {
    if (!userId || !db) return null;
    return doc(db, 'artifacts', appId, 'users', userId, 'api_keys', API_KEY_DOC_ID);
  }, [userId]);

  const getUsageCollectionRef = useCallback(() => {
    if (!userId || !db) return null;
    return collection(db, 'artifacts', appId, 'users', userId, 'usage_log');
  }, [userId]);

  // --- Effects ---

  // 1. Firebase Authentication
  useEffect(() => {
    if (!auth) {
      setError("Firebase Auth failed to initialize.");
      return;
    }
    const unsubscribe = onAuthStateChanged(auth, async (user) => {
      if (user) {
        setUserId(user.uid);
        setIsAuthReady(true);
      } else {
        try {
          if (initialAuthToken) {
            await signInWithCustomToken(auth, initialAuthToken);
          } else {
            await signInAnonymously(auth);
          }
        } catch (e) {
          console.error("Auth error:", e);
          setError("Failed to authenticate user.");
        }
      }
    });
    return () => unsubscribe();
  }, []);

  // 2. Fetch/Create API Key
  const fetchApiKey = useCallback(async () => {
    if (!isAuthReady) return;
    const docRef = getAPIKeyDocRef();
    if (!docRef) return;

    setIsApiKeyLoading(true);
    try {
      const docSnap = await getDoc(docRef);
      if (docSnap.exists()) {
        setApiKey(docSnap.data().key);
      } else {
        const newKey = generateSimulatedAPIKey();
        await setDoc(docRef, { 
          key: newKey, 
          createdAt: Timestamp.now() 
        });
        setApiKey(newKey);
      }
    } catch (e) {
      console.error("Error fetching/creating API key:", e);
      setError("Failed to manage API Key.");
    } finally {
      setIsApiKeyLoading(false);
    }
  }, [isAuthReady, getAPIKeyDocRef]);

  useEffect(() => {
    fetchApiKey();
  }, [fetchApiKey]);

  // 3. Listen to Usage Logs
  useEffect(() => {
    if (!isAuthReady) return;
    const collectionRef = getUsageCollectionRef();
    if (!collectionRef) return;

    const q = query(collectionRef, orderBy('timestamp', 'desc'));

    const unsubscribe = onSnapshot(q, (querySnapshot) => {
      let cost = 0;
      const logs = querySnapshot.docs.map(doc => {
        const data = doc.data();
        cost += data.costUnit || 0;
        return { id: doc.id, ...data };
      });
      setUsageData(logs);
      setTotalCalls(logs.length);
      setTotalCostUnits(cost);
    }, (err) => {
      console.error("Snapshot error:", err);
      setError("Failed to load usage data.");
    });

    return () => unsubscribe();
  }, [isAuthReady, getUsageCollectionRef]);

  // --- Event Handlers ---

  const regenerateKey = async () => {
    const docRef = getAPIKeyDocRef();
    if (!docRef) return;
    
    // Use a custom modal here in a real app instead of window.confirm
    // For this environment, we'll skip confirmation.
    
    setIsRegenerating(true);
    setError('');
    try {
      const newKey = generateSimulatedAPIKey();
      await updateDoc(docRef, {
        key: newKey,
        lastRegeneratedAt: Timestamp.now()
      });
      setApiKey(newKey);
    } catch (e) {
      console.error("Error regenerating key:", e);
      setError("Failed to regenerate key.");
    } finally {
      setIsRegenerating(false);
    }
  };

  const callHHC_API = async () => {
    if (!apiKey || !query || !db) {
      setError('Please ensure API Key and Query are available.');
      return;
    }
    setIsLoading(true);
    setResult(null);
    setError('');

    try {
      // Simulate network latency
      await new Promise(res => setTimeout(res, 1500));
      const newResult = simulateHHC_Calculation(query);
      setResult(newResult);

      // Log usage to Firestore
      const usageRef = getUsageCollectionRef();
      if (!usageRef) throw new Error('Usage collection unavailable');
      
      const logEntry = {
        apiKeyUsed: apiKey,
        query: query,
        displayQuery: query.length > 50 ? query.substring(0, 50) + '...' : query,
        resultASIN_HHC: newResult.ASIN_HHC,
        correctionScore: newResult.correction_score,
        costUnit: newResult.correction_score * 0.01,
        timestamp: Timestamp.now(),
      };
      // Add a new document with an auto-generated ID
      await setDoc(doc(usageRef), logEntry);

    } catch (e) {
      console.error('Error in HHC API call:', e);
      setError(`Failed to process request: ${e.message}`);
    } finally {
      setIsLoading(false);
    }
  };
  
  const copyToClipboard = (text) => {
    // A fallback for environments where navigator.clipboard might be restricted
    try {
      const ta = document.createElement('textarea');
      ta.value = text;
      ta.style.position = 'absolute';
      ta.style.left = '-9999px';
      document.body.appendChild(ta);
      ta.select();
      document.execCommand('copy');
      document.body.removeChild(ta);
    } catch (err) {
      console.error('Failed to copy text: ', err);
    }
  };

  // --- Render ---
  return (
    <div className="min-h-screen p-4 sm:p-6 lg:p-10">
      <header className="mb-8">
        <h1 className="text-3xl sm:text-4xl font-bold text-gradient">
          ASIN-HHC API Dashboard
        </h1>
        <p className="text-slate-400 mt-2">
          Harmonic Constant Calculation (HHC) Service Client
        </p>
      </header>

      {error && (
        <div className="card mb-6 bg-red-900/30 border-red-700 p-4">
          <div className="flex items-center">
            <AlertTriangle className="h-5 w-5 text-red-400 mr-3 shrink-0" />
            <div>
              <p className="font-semibold text-red-300">An Error Occurred</p>
              <p className="text-sm text-red-400">{error}</p>
            </div>
          </div>
        </div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        
        {/* --- Column 1: API Key & Service --- */}
        <div className="lg:col-span-2 space-y-6">
          
          {/* API Key Management Card */}
          <div className="card p-5 sm:p-6">
            <h2 className="text-xl font-semibold mb-4 flex items-center text-indigo-400">
              <Key className="mr-2 h-5 w-5" /> API Key Management
            </h2>
            <div className="mb-4">
              <label className="block text-sm font-medium mb-2 text-slate-300" htmlFor="api-key">
                Your ASIN-HHC API Key
              </label>
              <div className="flex space-x-2">
                <input
                  id="api-key"
                  type="text"
                  value={isApiKeyLoading ? 'Loading API Key...' : apiKey}
                  readOnly
                  className="w-full p-3 bg-slate-900 border border-slate-700 rounded-lg font-mono text-sm text-yellow-300 placeholder-slate-500"
                  placeholder={isApiKeyLoading ? "Loading API Key..." : "No API Key Found"}
                />
                <button
                  onClick={() => copyToClipboard(apiKey)}
                  title="Copy API Key"
                  className="p-3 bg-slate-700 hover:bg-slate-600 rounded-lg transition-colors"
                >
                  <Database className="h-5 w-5" />
                </button>
              </div>
            </div>
            <button
              onClick={regenerateKey}
              disabled={isRegenerating}
              className="w-full sm:w-auto px-5 py-2.5 bg-pink-600 text-white rounded-lg hover:bg-pink-700 transition-colors duration-150 flex items-center justify-center glow-button disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {isRegenerating ? (
                <Loader2 className="h-5 w-5 mr-2 animate-spin" />
              ) : (
                <RefreshCcw className="h-5 w-5 mr-2" />
              )}
              {isRegenerating ? 'Regenerating...' : 'Regenerate Key'}
            </button>
          </div>

          {/* Harmonic Correction Service Card */}
          <div className="card p-5 sm:p-6">
            <h2 className="text-xl font-semibold mb-4 flex items-center text-purple-400">
              <Zap className="mr-2 h-5 w-5" /> Harmonic Correction Service
            </h2>
            
            <div className="mb-4">
              <label className="block text-sm font-medium mb-2 text-slate-300" htmlFor="query">
                ASIN or Query String
              </label>
              <input
                id="query"
                type="text"
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                className="w-full p-3 bg-slate-900 border border-slate-700 rounded-lg font-mono text-sm"
                placeholder="Enter ASIN..."
              />
            </div>

            <button
              onClick={callHHC_API}
              disabled={isLoading || !apiKey}
              className="w-full sm:w-auto px-6 py-3 bg-indigo-600 text-white rounded-lg hover:bg-indigo-700 transition-colors duration-150 flex items-center justify-center text-base font-medium glow-button disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {isLoading ? (
                <Loader2 className="h-5 w-5 mr-2 animate-spin" />
              ) : (
                <Zap className="h-5 w-5 mr-2" />
              )}
              {isLoading ? 'Processing...' : 'Execute HHC API Call'}
            </button>

            {/* API Result Display */}
            {result && (
              <div className="mt-6 p-4 bg-slate-900 rounded-lg border border-slate-700">
                <h3 className="text-lg font-semibold text-green-400 mb-3">Alignment Result</h3>
                <div className="space-y-2 text-sm font-mono">
                  <p><span className="text-slate-400">Status:</span> <span className="text-green-300">{result.status}</span></p>
                  <p><span className="text-slate-400">ASIN-HHC:</span> <span className="text-yellow-300">{result.ASIN_HHC}</span></p>
                  <p><span className="text-slate-400">Correction Score:</span> <span className="text-cyan-300">{result.correction_score}</span></p>
                  <p><span className="text-slate-400">Timestamp:</span> <span className="text-slate-500">{result.timestamp}</span></p>
                </div>
              </div>
            )}
          </div>
        </div>

        {/* --- Column 2: Usage & Logs --- */}
        <div className="lg:col-span-1 space-y-6">

          {/* Usage Metrics Card */}
          <div className="card p-5 sm:p-6">
            <h2 className="text-xl font-semibold mb-4 flex items-center text-teal-400">
              <BarChart3 className="mr-2 h-5 w-5" /> Usage Metrics
            </h2>
            <div className="space-y-3">
              <div className="flex justify-between items-center p-3 bg-slate-900 rounded-lg">
                <span className="text-slate-400">Total API Calls:</span>
                <span className="text-2xl font-bold text-indigo-400">{totalCalls}</span>
              </div>
              <div className="flex justify-between items-center p-3 bg-slate-900 rounded-lg">
                <span className="text-slate-400">Total Cost Units:</span>
                <span className="text-2xl font-bold text-purple-400">{totalCostUnits.toFixed(2)}</span>
              </div>
            </div>
          </div>
          
          {/* Usage Logs Card */}
          <div className="card p-5 sm:p-6">
            <h2 className="text-xl font-semibold mb-4 flex items-center text-yellow-400">
              <Clock className="mr-2 h-5 w-5" /> Usage Logs
            </h2>
            <div className="space-y-3 max-h-96 overflow-y-auto pr-2">
              {usageData.length === 0 ? (
                <p className="text-slate-500 text-sm text-center py-4">No usage data yet.</p>
              ) : (
                usageData.map((log) => (
                  <div key={log.id} className="p-3 bg-slate-900 rounded-lg border border-slate-700/50">
                    <p className="font-mono text-sm text-indigo-300 truncate" title={log.query}>
                      {log.displayQuery}
                    </p>
                    <div className="flex justify-between items-center mt-1 text-xs">
                      <span className="text-slate-400">
                        {log.timestamp?.toDate()?.toLocaleString() || 'N/A'}
                      </span>
                      <span className="text-yellow-400 font-medium">
                        Cost: {log.costUnit.toFixed(2)}
                      </span>
                    </div>
                  </div>
                ))
              )}
            </div>
          </div>
        </div>

      </div>
    </div>
  );
}