# harmonic_mapper_api.py

from fastapi import FastAPI

from pydantic import BaseModel

import math, sqlite3

app = FastAPI(title="HarmonyOS / Harmonic Universe Mapper API")

DB_FILE = "harmonic_nodes.db"

conn = sqlite3.connect(DB_FILE)

cur = conn.cursor()

cur.execute("""

CREATE TABLE IF NOT EXISTS nodes(

  id INTEGER PRIMARY KEY AUTOINCREMENT,

  binary_key TEXT,

  base_hz REAL,

  derived_freq REAL,

  phase REAL,

  color TEXT

)

""")

conn.commit()

class NodeInput(BaseModel):

    binary_key: str

    base_hz: float

@app.post("/map_node")

def map_node(data: NodeInput):

    # convert binary to decimal

    numeric = int(''.join(ch for ch in data.binary_key if ch in "01"), 2)

    derived_freq = data.base_hz + (numeric % 1000) / 10.0

    phase = (derived_freq % 360) * math.pi / 180.0

    hue = 120 * ((math.log10(derived_freq) - 1.3) / 2.3)

    color = f"hsl({hue:.1f},100%,60%)"

    cur.execute(

        "INSERT INTO nodes(binary_key, base_hz, derived_freq, phase, color) VALUES (?,?,?,?,?)",

        (data.binary_key, data.base_hz, derived_freq, phase, color)

    )

    conn.commit()

    return {

        "binary_key": data.binary_key,

        "numeric_value": numeric,

        "derived_frequency": derived_freq,

        "phase_radians": phase,

        "color_hue": hue,

        "color": color

    }

@app.get("/nodes")

def list_nodes():

    cur.execute("SELECT * FROM nodes ORDER BY id DESC LIMIT 50")

    rows = cur.fetchall()

    return [

        {"id": r[0], "binary_key": r[1], "base_hz": r[2], "derived_freq": r[3],

         "phase": r[4], "color": r[5]} for r in rows

    ]# extend harmonic_mapper_api.py

from fastapi.responses import FileResponse

from reportlab.pdfgen import canvas

from reportlab.lib.pagesizes import letter

import io, wave, struct

@app.get("/export_codex/{node_id}")

def export_codex(node_id: int):

    cur.execute("SELECT * FROM nodes WHERE id=?", (node_id,))

    r = cur.fetchone()

    if not r: return {"error":"not found"}

    buf = io.BytesIO()

    c = canvas.Canvas(buf, pagesize=letter)

    c.setFont("Helvetica",14)

    c.drawString(100,700,"HARMONIC UNIVERSE MAPPER — CODEX PAGE")

    c.setFont("Helvetica",12)

    c.drawString(100,670,f"Binary Key: {r[1]}")

    c.drawString(100,650,f"Base Hz: {r[2]}")

    c.drawString(100,630,f"Derived Frequency: {r[3]} Hz")

    c.drawString(100,610,f"Phase (rad): {r[4]}")

    c.drawString(100,590,f"Color: {r[5]}")

    c.showPage()

    c.save()

    buf.seek(0)

    return FileResponse(buf, media_type="application/pdf", filename=f"Codex_{node_id}.pdf")

@app.get("/audio_tone/{node_id}")

def audio_tone(node_id:int):

    cur.execute("SELECT derived_freq FROM nodes WHERE id=?", (node_id,))

    row=cur.fetchone()

    if not row: return {"error":"not found"}

    hz=row[0]

    rate=44100

    dur=2.0

    nframes=int(rate*dur)

    buf=io.BytesIO()

    wf=wave.open(buf,'wb')

    wf.setnchannels(1)

    wf.setsampwidth(2)

    wf.setframerate(rate)

    for i in range(nframes):

        val=int(32767*math.sin(2*math.pi*hz*i/rate))

        wf.writeframes(struct.pack('<h',val))

    wf.close()

    buf.seek(0)

    return FileResponse(buf, media_type="audio/wav", filename=f"tone_{hz:.2f}Hz.wav")
let lastNodeId = null;

document.getElementById("mapBtn").onclick = async () => {

  const key = document.getElementById("binaryKey").value;

  const baseHz = parseFloat(document.getElementById("baseHz").value);

  const res = await fetch("http://127.0.0.1:7001/map_node", {

    method: "POST",

    headers: {"Content-Type":"application/json"},

    body: JSON.stringify({binary_key: key, base_hz: baseHz})

  });

  const data = await res.json();

  lastNodeId = data.id || 1; // you can adjust this logic if needed

  const col = new THREE.Color(data.color);

  grid.children.forEach(n => n.material.emissive = col);

  readout.innerHTML = `

    <strong>Numeric:</strong> ${data.numeric_value}<br/>

    <strong>Derived:</strong> ${data.derived_frequency.toFixed(2)} Hz<br/>

    <strong>Color:</strong> ${data.color}`;

};

// audio + pdf

document.getElementById("toneBtn").onclick = () => {

  if (!lastNodeId) return;

  const audio = new Audio(`http://127.0.0.1:7001/audio_tone/${lastNodeId}`);

  audio.play();

};

document.getElementById("pdfBtn").onclick = () => {

  if (!lastNodeId) return;

  window.open(`http://127.0.0.1:7001/export_codex/${lastNodeId}`);

};