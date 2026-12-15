// Input buttons
document.querySelector("#useText")?.addEventListener("click", () => {
  const text = "WE LOVE YOU";
  document.querySelector("#bitStream").value = textToBinary(text);
});

document.querySelector("#useBinary")?.addEventListener("click", () => {
  const binary = "0101010101"; // sample
  document.querySelector("#bitStream").value = binary;
});

document.querySelector("#clear")?.addEventListener("click", () => {
  document.querySelector("#bitStream").value = "";
});

// Simple text → binary converter
function textToBinary(text) {
  return text.split("").map(c => c.charCodeAt(0).toString(2).padStart(8,"0")).join(" ");
}

// Spiral Composer placeholder
document.querySelector("#renderSpiral")?.addEventListener("click", () => {
  const canvas = document.querySelector("#spiralCanvas");
  const ctx = canvas.getContext("2d");
  ctx.clearRect(0, 0, canvas.width, canvas.height);
  ctx.beginPath();
  for (let i = 0; i < 200; i++) {
    const angle = 0.1 * i;
    const x = (1 + angle) * Math.cos(angle) + canvas.width/2;
    const y = (1 + angle) * Math.sin(angle) + canvas.height/2;
    ctx.lineTo(x, y);
  }
  ctx.stroke();
});

// Playback buttons
let audioCtx;
document.querySelector("#play")?.addEventListener("click", () => {
  audioCtx = new (window.AudioContext || window.webkitAudioContext)();
  const oscillator = audioCtx.createOscillator();
  oscillator.type = "sine";
  oscillator.frequency.setValueAtTime(432, audioCtx.currentTime); // Seed Hz
  oscillator.connect(audioCtx.destination);
  oscillator.start();
  document.querySelector("#stop").onclick = () => oscillator.stop();
});<!-- 1) Input -->
<textarea id="inputText"></textarea>
<button data-action="useText">Use as Text</button>
<button data-action="useBinary">Use as Binary</button>
<button data-action="clear">Clear</button>
<textarea id="bitStream"></textarea>
<input id="seedHz" type="number" value="432" />

<!-- 2) Spiral Composer -->
<svg id="spiralSvg" width="320" height="320" viewBox="0 0 320 320"></svg>
<button data-action="renderSpiral">Render</button>

<!-- 3) Bundle + Truth-Seal -->
<textarea id="stfJson" readonly></textarea>
<button data-action="computeSeal">Compute Seal</button>
<div id="status"></div>
<div id="decoded"></div>
<input id="loadFile" type="file" accept="application/json" />
<button data-action="loadJson">Load JSON</button>
<button data-action="downloadJson">Download JSON</button>

<!-- 4) Playback -->
<button data-action="play">Play</button>
<button data-action="stop">Stop</button>
<span id="flashStatus">Flash: off</span>