// how many inner points are NOT part of the message
const SEED_POINTS = 18;        // tweak to match your nucleus size
const seedMode = 'neutral';    // 'neutral' | 'zero' | 'one' | 'encode'

// bit → color/tone
const COLORS = { one: 'lime', zero: 'cyan', neutral: 'rgba(255,255,255,.35)' };
const TONES  = { one: 864, zero: 432 };

function colorForIndex(i, bits){
  // handle inner/nucleus
  if (i < SEED_POINTS) {
    if (seedMode === 'neutral') return COLORS.neutral;  // visual only, no audio
    if (seedMode === 'zero')    return COLORS.zero;     // treat as 0s
    if (seedMode === 'one')     return COLORS.one;      // treat as 1s
    // 'encode' falls through to normal mapping
  }
  const bit = bits[(i - SEED_POINTS) % bits.length];    // start encoding after seed
  return bit ? COLORS.one : COLORS.zero;
}

function toneForIndex(i, bits){
  if (i < SEED_POINTS && seedMode === 'neutral') return null; // silent nucleus
  const bit = (i < SEED_POINTS && seedMode!=='encode')
    ? (seedMode === 'one' ? 1 : 0)
    : bits[(i - SEED_POINTS) % bits.length];
  return bit ? TONES.one : TONES.zero;
}{
  "asin_packet": "PS-1.0",
  "form": {
    "grid": "FlowerOfLife",
    "path": "phyllotaxis",
    "golden_angle_deg": 137.507764,
    "radius_rule": "r_k = a*sqrt(k)",
    "read": "center_to_outward_ccw"
  },
  "codec": {
    "map": {"green": 1, "blue": 0},
    "bitstream": "01001010010010100100101001001010",
    "framing": {"start": "11100", "end": "00111", "line_code": "NRZ-M"}
  },
  "frequency": {
    "base_hz": 432,
    "scale": "JustPentatonic",
    "degrees": ["1/1","9/8","5/4","3/2","5/3","2/1"],
    "advance_on": 1,
    "sustain_on": 0,
    "octave_lift_every_ones": 8,
    "tempo_bpm": 72,
    "adsr": {"attack_ms": 8, "decay_ms": 180, "sustain": 0.7, "release_ms": 220},
    "pan_drift": 0.12,
    "reverb_mix": 0.18
  },
  "safety": {
    "max_spl_db": 76,
    "slew_limit_cents_per_step": 300
  },
  "notes": "Initiation/selector circuit. Fibonacci-word ensures non-clashing advances."
}