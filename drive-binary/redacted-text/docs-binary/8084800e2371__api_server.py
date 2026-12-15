#!/usr/bin/env python3
"""
ASIN-HHC Glyph-State API Server v1.1.0
FastAPI backend with /heartbeat, /state, /generate, /verify endpoints.

Usage:
    pip install fastapi uvicorn
    uvicorn api_server:app --host 0.0.0.0 --port 10000
"""

from fastapi import FastAPI, HTTPException, status
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from datetime import datetime, timezone
import hashlib
import json
import math

app = FastAPI(
    title="ASIN-HHC Glyph-State API",
    version="1.1.0",
    description="Deterministic procedural geometry runtime protocol"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

PROTOCOL_ID = "ASIN-HHC-GLYPH-STATE"
BASE_FREQ = 528.0
SYMBOLS = [
    "∿", "◇", "◈", "⊙", "◉", "◎", "✦", "✧", "✪", "✯",
    "✡", "⚛", "⚹", "⚶", "◐", "◑", "◒", "◓", "◔", "◕",
    "◖", "◗", "◙", "◚", "◛", "◜", "◝", "◞"
]


class GenerateRequest(BaseModel):
    seed: str


class VerifyRequest(BaseModel):
    state: dict


def generate_state(seed: str) -> dict:
    seed_hash = hashlib.sha256(seed.encode()).hexdigest()
    glyphs = []
    rings, per_ring = 4, 7
    for r in range(rings):
        for i in range(per_ring):
            idx = r * per_ring + i
            chunk = seed_hash[idx * 2:(idx + 1) * 2]
            entropy = int(chunk, 16) / 255.0
            angle = (2 * math.pi * i / per_ring) + (r * math.pi / 4)
            radius = 50 + (r * 35)
            glyphs.append({
                "id": f"GLY{idx:02d}",
                "symbol": SYMBOLS[idx],
                "frequency": round(BASE_FREQ * (1 + entropy * 0.1), 3),
                "phase": round((entropy * 360) % 360, 2),
                "coordinates": {
                    "x": round(radius * math.cos(angle), 4),
                    "y": round(radius * math.sin(angle), 4),
                    "z": round(r * 0.5, 2)
                },
                "entropy": round(entropy, 6),
                "ring": r,
                "index": i,
                "metadata": {
                    "provenance": f"asin-528-spiral-ring-{r}-node-{i}",
                    "seed_hash": seed_hash,
                    "render_engine": "canvas2d"
                }
            })
    canonical = json.dumps(
        sorted([{k: g[k] for k in ["id", "frequency", "phase", "coordinates", "entropy"]} for g in glyphs],
               key=lambda x: x["id"]),
        sort_keys=True
    )
    checksum = hashlib.sha256(canonical.encode()).hexdigest()
    return {
        "protocol_id": PROTOCOL_ID,
        "runtime_version": "v1.1.0",
        "state_vector": {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "seed": seed,
            "glyphs": glyphs,
            "checksum": checksum,
            "transition_log": ["genesis", "api-generated"]
        }
    }


def verify_state(state: dict) -> bool:
    glyphs = state.get("state_vector", {}).get("glyphs", [])
    expected = state.get("state_vector", {}).get("checksum", "")
    canonical = json.dumps(
        sorted([{k: g[k] for k in ["id", "frequency", "phase", "coordinates", "entropy"]} for g in glyphs],
               key=lambda x: x["id"]),
        sort_keys=True
    )
    return hashlib.sha256(canonical.encode()).hexdigest() == expected


@app.get("/", status_code=status.HTTP_200_OK)
def root():
    return {
        "service": "ASIN-HHC Glyph-State API",
        "version": "1.1.0",
        "protocol": PROTOCOL_ID,
        "status": "healthy"
    }


@app.get("/heartbeat")
def heartbeat():
    return {"status": "alive", "source": "ASIN-HHC ∿ CP8", "protocol": PROTOCOL_ID}


@app.post("/generate")
def generate(req: GenerateRequest):
    state = generate_state(req.seed)
    return state


@app.post("/verify")
def verify(req: VerifyRequest):
    ok = verify_state(req.state)
    return {
        "verified": ok,
        "expected_checksum": req.state.get("state_vector", {}).get("checksum", ""),
        "protocol": PROTOCOL_ID
    }


@app.get("/state/default")
def default_state():
    return generate_state("ASIN-HHC-CP8-BRIDGE-2026-05-24")


@app.get("/schema")
def schema():
    return {
        "protocol_id": PROTOCOL_ID,
        "runtime_version": "v1.1.0",
        "glyph_count": 28,
        "rings": 4,
        "glyphs_per_ring": 7,
        "base_frequency_hz": BASE_FREQ,
        "checksum_algorithm": "SHA-256",
        "canonical_serialization": "json.dumps(sorted_glyph_atoms, sort_keys=True)"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=10000)
