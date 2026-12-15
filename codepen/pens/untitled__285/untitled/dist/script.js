// Flower of Life grid (for broadcast overlay)
function drawFlower(alpha = 0.06, rad = 120 * DPR) {
  const cx = CENTER.x(), cy = CENTER.y();
  g.save();
  g.globalAlpha = alpha;
  g.strokeStyle = '#75eaff';
  g.lineWidth = 0.75;

  // draw 6-fold symmetry
  for (let a = 0; a < 6; a++) {
    const angle = a * Math.PI / 3;
    const x = cx + rad * Math.cos(angle);
    const y = cy + rad * Math.sin(angle);

    g.beginPath();
    g.arc(x, y, rad, 0, Math.PI * 2);
    g.stroke();
  }

  // central circle
  g.beginPath();
  g.arc(cx, cy, rad, 0, Math.PI * 2);
  g.stroke();

  g.restore();
}

// --- in your render loop call:
drawFlower(0.05 + 0.02 * Math.sin(time * 0.001));