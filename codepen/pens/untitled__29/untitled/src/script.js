const canvas = document.getElementById("canvas");
const ctx = canvas.getContext("2d");

function resize() {
  canvas.width = canvas.clientWidth * devicePixelRatio;
  canvas.height = canvas.clientHeight * devicePixelRatio;
  ctx.setTransform(devicePixelRatio, 0, 0, devicePixelRatio, 0, 0);
}
window.addEventListener("resize", resize);
resize();

/* ===============================
   Crop Circle Dataset
   =============================== */

const formations = [
  {
    name: "Milk Hill Spiral",
    type: "spiral",
    rings: 7,
    spokes: 36,
    complexity: 0.92,
    harmonic: 432,
    phase: 0.3
  },
  {
    name: "Barbury Mandala",
    type: "mandala",
    rings: 9,
    spokes: 24,
    complexity: 0.85,
    harmonic: 528,
    phase: 1.1
  },
  {
    name: "Avebury Rings",
    type: "ringed",
    rings: 12,
    spokes: 12,
    complexity: 0.65,
    harmonic: 396,
    phase: 0.7
  },
  {
    name: "Fractal Julia",
    type: "fractal",
    rings: 10,
    spokes: 48,
    complexity: 0.97,
    harmonic: 741,
    phase: 2.0
  }
];

/* ===============================
   State
   =============================== */

let time = 0;
let hovered = null;

/* ===============================
   Controls
   =============================== */

const typeFilter = document.getElementById("typeFilter");
const animateToggle = document.getElementById("animateToggle");
const rotationGain = document.getElementById("rotationGain");
const inspector = document.getElementById("inspector");

/* ===============================
   Rendering
   =============================== */

function drawGlyph(cx, cy, radius, data, t) {
  const rot = t * data.complexity * rotationGain.value + data.phase;

  ctx.save();
  ctx.translate(cx, cy);
  ctx.rotate(rot);

  for (let r = 1; r <= data.rings; r++) {
    const rr = (r / data.rings) * radius;

    ctx.beginPath();
    ctx.strokeStyle = `hsla(${data.harmonic % 360}, 70%, 60%, 0.5)`;
    ctx.lineWidth = 1;
    ctx.arc(0, 0, rr, 0, Math.PI * 2);
    ctx.stroke();

    for (let s = 0; s < data.spokes; s++) {
      const angle = (s / data.spokes) * Math.PI * 2;
      const wave = Math.sin(angle * r + t * 2) * rr * 0.05;

      ctx.beginPath();
      ctx.moveTo(
        Math.cos(angle) * (rr - wave),
        Math.sin(angle) * (rr - wave)
      );
      ctx.lineTo(
        Math.cos(angle) * (rr + wave),
        Math.sin(angle) * (rr + wave)
      );
      ctx.stroke();
    }
  }

  ctx.restore();
}

function draw() {
  ctx.clearRect(0, 0, canvas.width, canvas.height);

  const filtered =
    typeFilter.value === "all"
      ? formations
      : formations.filter(f => f.type === typeFilter.value);

  const cols = Math.ceil(Math.sqrt(filtered.length));
  const spacingX = canvas.width / cols;
  const spacingY = canvas.height / cols;

  filtered.forEach((f, i) => {
    const x = spacingX * (i % cols + 0.5);
    const y = spacingY * (Math.floor(i / cols) + 0.5);
    const radius = Math.min(spacingX, spacingY) * 0.35;

    drawGlyph(x, y, radius, f, time);
  });

  if (animateToggle.checked) {
    time += 0.005;
  }

  requestAnimationFrame(draw);
}

/* ===============================
   Interaction
   =============================== */

canvas.addEventListener("mousemove", e => {
  const rect = canvas.getBoundingClientRect();
  const mx = e.clientX - rect.left;
  const my = e.clientY - rect.top;

  hovered = null;

  const filtered =
    typeFilter.value === "all"
      ? formations
      : formations.filter(f => f.type === typeFilter.value);

  const cols = Math.ceil(Math.sqrt(filtered.length));
  const spacingX = canvas.width / cols;
  const spacingY = canvas.height / cols;

  filtered.forEach((f, i) => {
    const x = spacingX * (i % cols + 0.5);
    const y = spacingY * (Math.floor(i / cols) + 0.5);
    const radius = Math.min(spacingX, spacingY) * 0.35;

    const dx = mx - x;
    const dy = my - y;
    if (Math.sqrt(dx * dx + dy * dy) < radius) {
      hovered = f;
    }
  });

  if (hovered) {
    inspector.textContent =
      `${hovered.name} | Type: ${hovered.type} | Rings: ${hovered.rings} | Spokes: ${hovered.spokes} | Harmonic: ${hovered.harmonic}Hz | Complexity: ${hovered.complexity}`;
  } else {
    inspector.textContent = "Hover a glyph to inspect";
  }
});

/* ===============================
   Start
   =============================== */

draw();