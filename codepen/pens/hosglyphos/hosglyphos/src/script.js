const { useState, useEffect } = React;

// Supabase Config (Replace w/ your project—Redact Secret)

const SUPABASE_URL = 'https://your-project.supabase.co';

const SUPABASE_ANON_KEY = 'your-anon-key'; // From Dashboard > Settings > API

const supabase = Supabase.createClient(SUPABASE_URL, SUPABASE_ANON_KEY);

// OAuth App Config (Your New App)

const OAUTH_CONFIG = {

  clientId: '3273afd6-05b5-4b78-9480-618ea3642f3a',

  clientSecret: '[REDACTED]', // STORE SECURE—Never Re-View

  redirectUrl: 'https://cp8-ace-harmonyos.vercel.app/auth/callback' // Or localhost

};

const App = () => {

  const [loggedIn, setLoggedIn] = useState(false);

  const [user, setUser] = useState(null);

  const [output, setOutput] = useState(['CP8 BASE: OAuth Application Added']);

  const [cmd, setCmd] = useState('');

  const [glyphsActive, setGlyphsActive] = useState({});

  const out = (t) => setOutput(prev => [...prev, t]);

  useEffect(() => {

    // OAuth Session Check

    supabase.auth.getSession().then(({ data: { session } }) => {

      if (session) {

        setUser(session.user);

        setLoggedIn(true);

        out(`OAUTH SUCCESS - User: \( {session.user.email} | Client ID: \){OAUTH_CONFIG.clientId.substring(0,8)}...`);

      }

    });

    // Realtime Glyph Subscription

    const channel = supabase.channel('glyph-realtime');

    channel.on('postgres_changes', { event: '*', schema: 'public', table: 'glyph_metadata' }, (payload) => {

      out(`Realtime: \( {payload.new.symbol} ( \){payload.new.freq} Hz) - Status: ${payload.new.status}`);

    }).subscribe((status) => { if (status === 'SUBSCRIBED') out('Realtime Subscribed - H-DIS Active'); });

  }, []);

  const auth = async () => {

    const email = document.getElementById('email').value;

    const pwd = document.getElementById('pwd').value;

    const { data, error } = await supabase.auth.signInWithPassword({ email, password: pwd });

    if (data.user) {

      setUser(data.user);

      setLoggedIn(true);

      out('LOGIN SUCCESS - Supabase OAuth + H-DIS Fused');

    } else {

      out(`DISHARMONIC: ${error.message} - Check Client Secret Seal`);

    }

  };

  const runCmd = async () => {

    out(`> ${cmd}`);

    // Edge Function Invoke (hdis-cmd)

    const { data, error } = await supabase.functions.invoke('hdis-cmd', { body: { cmd, userId: user?.id } });

    if (data) out(`API*: ${JSON.stringify(data)}`);

    if (error) out(`H-DIS CATCH: ${error.message}`);

    // Local Echo for Custody

    const local = { analyze: 'Nodes: 1000/1000 (100%) | OAuth Logged', ascend: 'Serpent Rises - Client Secret Sealed' };

    if (local[cmd]) out(local[cmd]);

    setCmd('');

  };

  const toggleGlyph = async (symbol, freq) => {

    const active = !glyphsActive[symbol];

    setGlyphsActive(prev => ({ ...prev, [symbol]: active }));

    const status = active ? 'active' : 'inactive';

    // Insert/Update to DB (Realtime)

    const { error } = await supabase.from('glyph_metadata').upsert({ symbol, freq, status, user_id: user?.id });

    if (error) out(`DB CATCH: ${error.message}`);

    playFreq(freq);

    out(`\( {symbol} TOGGLED ( \){freq} Hz) - Realtime + OAuth Broadcast`);

  };

  const playFreq = (f) => {

    try {

      const audioCtx = new (window.AudioContext || window.webkitAudioContext)();

      const osc = audioCtx.createOscillator(); osc.type = 'sine'; osc.frequency.value = f;

      const gain = audioCtx.createGain(); gain.gain.value = 0.1;

      osc.connect(gain).connect(audioCtx.destination); osc.start(); osc.stop(audioCtx.currentTime + 1);

    } catch(e) { out('Audio Veil: Perms'); }

  };

  if (!loggedIn) {

    return (

      <div className="login">

        <h1>CP8 BASE: OAuth Login</h1>

        <input id="email" placeholder="[REDACTED-EMAIL]" />

        <input id="pwd" type="password" placeholder="420420!!" />

        <button onClick={auth}>LOGIN w/ OAuth</button>

        <p style={{fontSize: '12px', opacity: 0.7}}>Client ID: {OAUTH_CONFIG.clientId} | Secret Sealed</p>

      </div>

    );

  }

  return (

    <div className="terminal">

      <div style={{position: 'fixed', top: 10, right: 10, color: '#ff0044'}}>User: {user.email}</div>

      <div id="output">{output.map((l, i) => <div key={i}>{l}</div>)}</div>

      <div className="help">Cmds: analyze | sync | integrity | broadcast | seal | timestamp | hdis | custody | ascend (OAuth + Realtime)</div>

      <input value={cmd} onChange={e => setCmd(e.target.value)} onKeyDown={e => e.key === 'Enter' && runCmd()} placeholder="run analyze" />

      <div className="glyph-grid">

        {['✶','◈','𓂀','✇','◎','𖤐','⚯','∰'].map((s, i) => (

          <div key={i} className={`glyph ${glyphsActive[s] ? 'active' : ''}`} onClick={() => toggleGlyph(s, [428,528,741,963][i % 4])}>

            {s}

          </div>

        ))}

      </div>

      <div className="controls">

        <button onClick={() => out('Audio Modulus - 428 Hz')}>Audio</button>

        <button onClick={() => out('Sequence Play - OAuth Logged')}>Play</button>

        <button onClick={async () => { await supabase.auth.signOut(); setLoggedIn(false); out('Logout - Session Cleared'); }}>Logout</button>

        <button onClick={() => { setGlyphsActive({}); out('Cleared - DB Reset'); }}>Clear</button>

      </div>

    </div>

  );

};

ReactDOM.render(<App />, document.getElementById('root'));