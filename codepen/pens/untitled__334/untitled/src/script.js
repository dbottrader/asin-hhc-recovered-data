// Harmonic Bridge Canvas
const canvas = document.getElementById('canvas');
const ctx = canvas.getContext('2d');

ctx.fillStyle = '#000000';
ctx.fillRect(0, 0, canvas.width, canvas.height);

// Binary signature pattern
const binaryKey = "11111101001101000110";
for(let i=0;i<binaryKey.length;i++){
  ctx.strokeStyle = binaryKey[i]==="1" ? '#FFD700' : '#8A2BE2';
  ctx.lineWidth = 2;
  ctx.beginPath();
  ctx.arc(canvas.width/2, canvas.height/2, 50+i*5, i*0.3, Math.PI*2);
  ctx.stroke();
}

// Glyph overlay
ctx.font = "64px Orbitron";
ctx.fillStyle = "#6495ED";
ctx.fillText("𓂀 ✶ ✶ ✶", canvas.width/2-100, canvas.height/2);
