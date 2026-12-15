{
  "asin_packet": "PS-1.0",
  "meta": {
    "label": "Phyllo-Seed (from 1000002377)",
    "source": "spiral_screenshot",
    "law": "ASIN v1.3"
  },
  "form": {
    "grid": "FlowerOfLife",
    "path": "phyllotaxis",
    "read": "center_to_outward_ccw"
  },
  "codec": {
    "map": { "green": 1, "blue": 0 },
    "bitstream": "01110100101101001110",
    "framing": {
      "start": "11100",
      "end": "00111",
      "line_code": "NRZ-M"
    }
  },
  "frequency": {
    "base_hz": 432,
    "scale": "JustPentatonic",
    "degrees": ["1/1", "9/8", "5/4", "3/2", "5/3", "2/1"],
    "advance_on": 1,
    "sustain_on": 0,
    "octave_lift_every_ones": 8,
    "tempo_bpm": 72,
    "adsr": { "attack_ms": 8, "decay_ms": 180, "sustain": 0.7, "release_ms": 220 },
    "pan_drift": 0.12,
    "reverb_mix": 0.18
  },
  "safety": {
    "max_spl_db": 76,
    "slew_limit_cents_per_step": 300
  }
}// ===== ACHO 2.0 — Harmonic Date Core =====
// Use Long Count as the primary key. Gregorian is only a source for conversion.
// Correlation: GMT 584,283 (widely used; aligns best with archaeology).

const HarmonicDate = (() => {
  // ----- Gregorian → JDN (astronomical, valid for proleptic Gregorian) -----
  function gregorianToJDN(y, m, d) {
    // Fliegel–Van Flandern
    const a = Math.floor((14 - m) / 12);
    const yy = y + 4800 - a;
    const mm = m + 12 * a - 3;
    return d + Math.floor((153 * mm + 2) / 5) + 365 * yy + Math.floor(yy / 4)
         - Math.floor(yy / 100) + Math.floor(yy / 400) - 32045;
  }

  // ----- Gregorian string "YYYY-MM-DD" → Long Count components -----
  function grgStrToLC(dateStr) {
    const [Y,M,D] = dateStr.trim().split('-').map(n => parseInt(n,10));
    if (isNaN(Y)||isNaN(M)||isNaN(D)) throw new Error('Bad date format. Use YYYY-MM-DD');
    const jdn = gregorianToJDN(Y, M, D);

    // GMT correlation: LC 0.0.0.0.0 = JDN 584,283
    const GMT = 584283;
    let days = jdn - GMT;
    if (days < 0) throw new Error('Date precedes LC epoch for this correlation');

    const baktun = Math.floor(days / 144000); days %= 144000;
    const katun  = Math.floor(days /  7200);  days %=  7200;
    const tun    = Math.floor(days /   360);  days %=   360;
    const uinal  = Math.floor(days /    20);
    const kin    = days % 20;

    return { baktun, katun, tun, uinal, kin };
  }

  // ----- Fixed-width binary fields (harmonic, consistent packet sizing) -----
  // Ranges: baktun(0–19), katun(0–19), tun(0–19), uinal(0–17), kin(0–19)
  // Use 5 bits each (uinal fits within 5). Total = 25 bits.
  const width = { baktun:5, katun:5, tun:5, uinal:5, kin:5 };

  function toFixedBin(n, bits) {
    const b = (n >>> 0).toString(2);
    return b.length >= bits ? b.slice(-bits) : '0'.repeat(bits - b.length) + b;
  }

  function lcToBinaryKey(lc) {
    return [
      toFixedBin(lc.baktun, width.baktun),
      toFixedBin(lc.katun,  width.katun),
      toFixedBin(lc.tun,    width.tun),
      toFixedBin(lc.uinal,  width.uinal),
      toFixedBin(lc.kin,    width.kin),
    ].join('.');
  }

  // ----- Binary → 432×n pentatonic frequencies (ACHO 2.0 law) -----
  const PENTA = [1, 9/8, 5/4, 3/2, 5/3]; // 5-limit just
  function snap432(f) {
    const n = Math.max(1, Math.round(f / 432));
    return n * 432;
  }
  function bitsToFreqs(bitString, base=432, octaveLift=0) {
    const bits = bitString.replace(/[^\d]/g, '');
    const out = [];
    let i = 0;
    for (const ch of bits) {
      const deg = PENTA[i++ % PENTA.length];
      // ACHO rule: '1' stays at octaveLift, '0' is one octave down for contrast
      const oct = ch === '1' ? octaveLift : octaveLift - 1;
      out.push(snap432(base * deg * Math.pow(2, oct)));
    }
    return out;
  }

  // ----- Convenience: fill a textarea with the LC key (dots removed = pure bits) -----
  function setPlayerFromDate(dateStr, textareaSelector = '#asin-bitstream') {
    const lc = grgStrToLC(dateStr);
    const key = lcToBinaryKey(lc);        // e.g., 01001.10100.00011.01100.01110
    const pure = key.replace(/\./g,'');   // player often wants raw bits
    const ta = document.querySelector(textareaSelector);
    if (ta) ta.value = pure;
    return { lc, key, pure };
  }

  return { grgStrToLC, lcToBinaryKey, bitsToFreqs, setPlayerFromDate };
})();

// ===== Example wiring (optional): button to load today as LC seed =====
(function wireTodayToPlayer(){
  const btn = document.querySelector('#load-today-lc');
  if (!btn) return;
  btn.addEventListener('click', () => {
    const today = new Date();
    const yyyy = today.getFullYear();
    const mm = String(today.getMonth()+1).padStart(2,'0');
    const dd = String(today.getDate()).padStart(2,'0');
    const { lc, key } = HarmonicDate.setPlayerFromDate(`${yyyy}-${mm}-${dd}`);
    console.log('LC:', lc, 'Binary Key:', key);
    // optionally switch to Player tab here if you have tab buttons wired
    const playerBtn = document.querySelector('.tab-btn[data-tab="player"]');
    if (playerBtn) playerBtn.click();
  });
})();