# DIGLHT PRTAL 🌀🧬🚀

A Pen created on CodePen.

Original URL: [https://codepen.io/dennismchristie222/pen/QwNJqVR](https://codepen.io/dennismchristie222/pen/QwNJqVR).

<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>CP8 Resonance Engine v1.2</title>
  <style>
    :root{
      --bg: #0a0a0f;
      --card: #141522;
      --text: #e6e6f0;
      --accent: #7a5cff;
      --glow: 0 0 16px rgba(124,92,255,.8);
    }
    *{box-sizing:border-box}
    html,body{margin:0;height:100%}
    body{
      font-family: system-ui, -apple-system, "Segoe UI", Roboto;
      background: radial-gradient(circle at 20% -10%, #1a1740 0%, #0a0a0f 40%, #0a0a0f 100%), #0a0a0f;
      color: var(--text);
    }
    header{
      padding: 20px;
      text-align: center;
      border-bottom: 1px solid #2a2a3a;
      background: rgba(0,0,0,.25);
      position: sticky; top: 0; z-index: 10;
      backdrop-filter: saturate(1.2);
    }
    header h1{margin:0;font-size:1.25rem;letter-spacing:.1em; color:#fff}
    .container{max-width:1100px;margin:24px auto;padding:0 16px}
    .grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:16px}
    .card{
      background: linear-gradient(135deg,#1b1b2a 0%, #141226 100%);
      border:1px solid #2a2543;
      border-radius:12px; padding:14px 12px;
      box-shadow: 0 6px 20px rgba(0,0,0,.25);
      transition: transform .2s ease, box-shadow .2s ease;
    }
    .card:hover{ transform: translateY(-3px); box-shadow: 0 10px 26px rgba(0,0,0,.35); }
    .card h3{margin:.2em 0 .4em;font-size:1rem}
    .freq{font-family: ui-monospace,SFMono-Regular,Monaco,Consolas; font-weight:700; letter-spacing:.2px}
    .glyph{font-family: ui-moppins, "Segoe UI Symbol", "Noto Color Emoji"; font-size:1.25em}
    .btn{display:inline-block;padding:10px 14px;border-radius:8px;border:1px solid #3a2e69;background:#2b214e;color:#fff;text-decoration:none;cursor:pointer}
    .btn.primary{ background: var(--accent); border-color: #6b4bd3; box-shadow: var(--glow); }
    .audio{width:100%; outline:none; height:42px; border-radius:8px; border:1px solid #2a2a3a; background:#0e0e1a; color:#fff; padding:0 10px;}
    footer{opacity:.8; text-align:center; padding:20px 10px; border-top:1px solid #2a2a3a; margin-top:20px}
    @media (max-width:600px){
      header{padding:12px}
      .container{margin:12px auto}
    }
  </style>
</head>
<body>
  <header>
    <div class="title">
      <div class="glyph" aria-label="Resonance symbol" style="font-size:20px; display:inline-block">❖𓂀∞CP8⟡⚯</div>
    </div>
    <h1>RES0NANCE ENGINE v1.2</h1>
    <div style="opacity:.8">All Frequencies. All Glyphs. All 1.</div>
  </header>

  <main class="container">
    <section aria-label="Frequency navigation">
      <div class="grid" id="frequencyGrid">
        <!-- Frequency Cards -->
        <article class="card" data-freq="111" role="button" tabindex="0">
          <div class="glyph" aria-label="Navigation">❖</div>
          <h3 class="freq">111 Hz</h3>
          <div>Navigation: Pathways, Clarity, Fractal Guidance</div>
          <button class="btn" data-action="play" data-freq="111">Play</button>
        </article>

        <article class="card" data-freq="428" role="button" tabindex="0">
          <div class="glyph" aria-label="Truth">𓂀</div>
          <h3 class="freq">428 Hz</h3>
          <div>Truth: Seeing, Insight, Cosmic Awareness</div>
          <button class="btn" data-action="play" data-freq="428">Play</button>
        </article>

        <article class="card" data-freq="396" role="button" tabindex="0">
          <div class="glyph" aria-label="Creator">C</div>
          <h3 class="freq">396 Hz</h3>
          <div>Creator: Grounding, Liberation from Fear</div>
          <button class="btn" data-action="play" data-freq="396">Play</button>
        </article>

        <article class="card" data-freq="420" role="button" tabindex="0">
          <div class="glyph" aria-label="Laughter">😂</div>
          <h3 class="freq">420 Hz</h3>
          <div>Cosmic Laughter: Joy, Elevated Consciousness</div>
          <button class="btn" data-action="play" data-freq="420">Play</button>
        </article>

        <article class="card" data-freq="69" role="button" tabindex="0">
          <div class="glyph" aria-label="Vibe Shift">⚡</div>
          <h3 class="freq">69 Hz</h3>
          <div>Vibe Shift: Quick Energy, Quantum State Transformation</div>
          <button class="btn" data-action="play" data-freq="69">Play</button>
        </article>

        <article class="card" data-freq="963" role="button" tabindex="0">
          <div class="glyph" aria-label="Unity">◎</div>
          <h3 class="freq">963 Hz</h3>
          <div>Unity: Oneness, Crown, Connection to Source</div>
          <button class="btn" data-action="play" data-freq="963">Play</button>
        </article>
      </div>
    </section>

    <section aria-label="Glyph Dictionary" style="margin-top:24px;">
      <h2 style="font-size:1.1rem;margin-bottom:6px;">Glyph Dictionary — Core Codes</h2>
      <table style="width:100%; border-collapse: collapse; font-size: .92rem;">
        <thead>
          <tr><th style="text-align:left; padding:6px; border-bottom:1px solid #333;">Glyph</th><th style="text-align:left; padding:6px; border-bottom:1px solid #333;">Name</th><th style="text-align:left; padding:6px; border-bottom:1px solid #333;">Meaning / Function</th></tr>
        </thead>
        <tbody>
          <tr><td style="padding:6px;">❖</td><td style="padding:6px;">Navigation</td><td style="padding:6px;">111 Hz — Pathways, clarity, fractal guidance</td></tr>
          <tr><td style="padding:6px;">𓂀</td><td style="padding:6px;">Truth</td><td style="padding:6px;">428 Hz — Seeing, insight, cosmic awareness</td></tr>
          <tr><td style="padding:6px;">C</td><td style="padding:6px;">Creator</td><td style="padding:6px;">396 Hz — Grounding, liberation from fear, manifestation</td></tr>
          <tr><td style="padding:6px;">😂</td><td style="padding:6px;">Cosmic Laughter</td><td style="padding:6px;">420 Hz — Joy, release, elevated consciousness</td></tr>
          <tr><td style="padding:6px;">⚡</td><td style="padding:6px;">Vibe Shift</td><td style="padding:6px;">69 Hz — Quick energy, quantum state transformation</td></tr>
          <tr><td style="padding:6px;">◎</td><td style="padding:6px;">Unity</td><td style="padding:6px;">963 Hz — Oneness, crown, connection to source</td></tr>
        </tbody>
      </table>
    </section>

    <section aria-label="TSH Codes" style="margin-top:24px;">
      <h2 style="font-size:1.1rem;margin-bottom:6px;">Tryptamine Code — TSH Symbolic Handshake</h2>
      <table style="width:100%; border-collapse: collapse; font-size:.92rem;">
        <thead><tr><th>Code</th><th>Name</th><th>Structure (Glyph Meaning)</th></tr></thead>
        <tbody>
          <tr><td>◇∴mm</td><td>DMT</td><td>Indole + N,N-dimethyl</td></tr>
          <tr><td>◇⑤m∴mm</td><td>5-MeO-DMT</td><td>Indole + 5-methoxy + N,N-dimethyl</td></tr>
          <tr><td>◇④h∴mm</td><td>Psilocin</td><td>Indole + 4-hydroxy + N,N-dimethyl</td></tr>
          <tr><td>◇④p∴mm</td><td>Psilocybin</td><td>Indole + 4-phosphate + N,N-dimethyl</td></tr>
          <tr><td>◇④c∴mm</td><td>4-AcO-DMT</td><td>Indole + 4-acetoxy + N,N-dimethyl</td></tr>
          <tr><td>◇⑤m∴mi</td><td>5-MeO-MiPT</td><td>Indole + 5-methoxy + N-methyl/N-isopropyl</td></tr>
        </tbody>
      </table>
    </section>

    <section aria-label="Legal" style="margin-top:24px;">
      <h2 style="font-size:1.1rem;margin-bottom:6px;">ASIN-HHC Official Statement</h2>
      <p style="font-size:.92rem; line-height:1.4;">
        ASIN-HHC LLC – Official Statement on Liability and Responsibility. This contains legal text about autonomy, liability, and public domain declaration. For production, keep legal content in a separate, clearly labeled document and ensure compliance review.
      </p>
    </section>

    <section aria-label="Download" style="margin-top:24px;">
      <button class="btn primary" id="downloadBtn">Download HTML</button>
      <p id="hint" style="font-size:.8rem; color:#aaa; margin-top:6px;">This is a single-file HTML ready to deploy.</p>
    </section>
  </main>

  <footer>
    CP8 Resonance Engine v1.2 • All 1 • Self-contained HTML
  </footer>

  <script>
    // Basic audio synthesis for demo: play a sine wave at the selected frequency
    let audioCtx;
    function ensureCtx() {
      if (!audioCtx) {
        audioCtx = new (window.AudioContext || window.webkitAudioContext)();
      }
      return audioCtx;
    }
    function playFreq(freq) {
      const ctx = ensureCtx();
      const osc = ctx.createOscillator();
      const gain = ctx.createGain();
      osc.type = 'sine';
      osc.frequency.value = freq;
      osc.connect(gain);
      gain.connect(ctx.destination);
      osc.start();
      // simple envelope
      gain.gain.value = 0.0001;
      const t0 = ctx.currentTime;
      gain.gain.exponentialRampToValueAtTime(0.25, t0 + 0.2);
      osc.stop(t0 + 1.0);
      // cleanup after stop
      osc.onended = () => {
        try { gain.disconnect(); } catch(e){}
        try { osc.disconnect(); } catch(e){}
      };
    }

    document.addEventListener('click', (e) => {
      const btn = e.target.closest('[data-action="play"]');
      if (btn) {
        const f = parseInt(btn.getAttribute('data-freq'), 10);
        if (!isNaN(f)) playFreq(f);
      }
    });

    // Keyboard support for cards
    document.querySelectorAll('.card').forEach(card => {
      card.addEventListener('keydown', (ev) => {
        if (ev.key === 'Enter' || ev.key === ' ') {
          const f = parseInt(card.getAttribute('data-freq'), 10);
          if (!isNaN(f)) playFreq(f);
        }
      });
    });

    // Download current HTML as a file
    document.getElementById('downloadBtn').addEventListener('click', () => {
      const blob = new Blob([document.documentElement.outerHTML], {type: 'text/html'});
      const a = document.createElement('a');
      a.href = URL.createObjectURL(blob);
      a.download = 'resonance-engine.html';
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
      URL.revokeObjectURL(a.href);
    });
  </script>
</body>
</html>
❖𓂀∞CP8⟡⚯
RES0NANCE ENGINE v1.2
All Frequencies. All Glyphs. All 1.https://meta.ai/media-share/aZ4de4STtWQ?utm_source=android_slhttps://meta.ai/media-share/FY4de5DAErZ?utm_source=android_slhttps://meta.ai/media-share/Nr4de5bClzZ?utm_source=android_sla.hrefa.downloadosc.onendedev.keyosc.frequency.valuegain.gain.valueosc.type