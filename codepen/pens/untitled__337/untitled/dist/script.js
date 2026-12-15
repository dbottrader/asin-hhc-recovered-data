// --- Core Variables ---
let currentRoom = "Vault";

// --- Room Navigation ---
function roomSwitch(name){
  document.querySelectorAll('.room').forEach(r=>r.classList.remove('active'));
  document.getElementById(name).classList.add('active');
  currentRoom = name;
  document.getElementById('status').textContent = `Room: ${name} | Binary Key: ${generateBinaryStamp()}`;
}

// --- ASIN Generator ---
function generateASIN(){
  const date = new Date();
  const asin = {
    Anchor: date.toISOString(),
    Shape: "Flower of Life",
    Intention: "Harmonic Creation",
    Number: generateBinaryStamp()
  };
  document.getElementById('asinOutput').textContent = JSON.stringify(asin,null,2);
  return asin;
}

// --- Binary Stamp ---
function generateBinaryStamp(){
  const d = new Date();
  return (d.getFullYear().toString(2)+"."+ (d.getMonth()+1).toString(2)+"."+d.getDate().toString(2));
}

// --- Harmony Seal Drawing ---
function applySeal(){
  const canvas = document.getElementById("sealCanvas");
  const ctx = canvas.getContext("2d");
  ctx.clearRect(0,0,canvas.width,canvas.height);
  ctx.strokeStyle = "#00ffcc";
  ctx.globalAlpha = 0.8;
  const centerX = canvas.width/2, centerY = canvas.height/2, radius = 60;
  for(let i=0;i<6;i++){
    const angle = (Math.PI/3)*i;
    const x = centerX + radius*Math.cos(angle);
    const y = centerY + radius*Math.sin(angle);
    ctx.beginPath();
    ctx.arc(x,y,radius,0,Math.PI*2);
    ctx.stroke();
  }
  ctx.beginPath();
  ctx.arc(centerX,centerY,radius,0,Math.PI*2);
  ctx.stroke();
}

// --- Save Mock ---
function saveToVault(){
  const output = document.getElementById('asinOutput').textContent || "{}";
  const blob = new Blob([output],{type:"application/json"});
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href=url;a.download="ASIN_Artifact.json";a.click();
  URL.revokeObjectURL(url);
  alert("Saved to Vault (mock)");
}

// --- Bridge Export Mock ---
function Bridge_export(){
  document.getElementById('exportStatus').textContent="Packaging HarmonyOS Archive… (placeholder)";
  setTimeout(()=>{document.getElementById('exportStatus').textContent="✅ Export complete — mock archive ready.";},1500);
}