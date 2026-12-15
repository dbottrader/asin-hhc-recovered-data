# GeoSymmetry AI

**An interactive research dashboard that visualizes and analyzes the emergence of mathematical structures and geometric symmetries discovered by transformer models.**

- **Live app:** https://geo-symmetry-flow.base44.app
- **Platform:** Built with the Base44 app builder
- **App ID:** `6a45a1a219eef3c8549b4699`

---

## Overview

GeoSymmetry AI is a single-page React application that documents, simulates, and visualizes the emergence of geometric and harmonic structure inside neural networks. It combines live simulators, invariant explorers, an evidence-based claims ledger, and a governance framework — all presented as an interactive research dashboard.

## Key Modules

### Invariant & Operator Systems
- **CP8 Invariant Explorer** — interactive browser of CP8 invariant definitions and the CP8 Operator, on a frozen CP8 Base
- **CP9 dual-stream architecture** — parameter budget explorer (254M total parameters)
- **ASIN-HHC Harmonic Algebra** — five-layer harmonic mapping with five functional transforms
- **ANU-28 Operators** — operator reference and specification browser

### Simulators & Visualizations
- **PhaseSpaceGate Simulator** — live gate-state simulator; PhaseSpaceGate invariants derived from harmonic ratios, with full gate history reconstructable from the delta trace
- **Kuramoto Phase Coupling** — order-parameter R(t) visualization with phase-lock monitoring ("Approaching lock", "Phase-Locked", "Near Collapse" states)
- **Attention Head Specialization Map** — tracks pre-emergence diffuse attention through phase transition (epochs 8–15)
- **Alignment Field Generator** — field visualization tool
- **Symmetry Auto-Clustering** — D6 symmetry auto-clustering plus dihedral family references (Dihedral-3 triangular, -4 square, -6 hexagonal, -8 octagonal)
- **Sacred geometry progression** — Seed of Life → Flower of Life → Fruit of Life, Golden Ratio scaling, and logarithmic spiral visualizations

### Verification & Evidence
- **Evidence Ladder** — explicit status tiers for every claim (NOT ESTABLISHED → REPRODUCED, etc.), with mottos like "Architecture is not evidence" and "Replay supersedes narration"
- **SPHINX Verification** — deterministic serialization and verification; SHA-256 hash per transition; canonical serialization with reference test vectors
- **Replay system** — local replay, multi-process replay, independent replay/reproduction, replayable receipts, and a persistent replay cache
- **Status of Claims** — hypothesis-pending-validation tracking across statistical probing, cross-layer verification, and independent witness requirements

### Governance Framework
- **Constitutional Doctrine & Governance** — Authority Kernel, Consensus Gate, and a permanent Hard VETO mechanism ("No retroactive gate changes")
- **Chronicle & Conductor** — append-only Chronicle semantics with a runtime conductor
- **Roadmap, Risk Register, and Open Research Questions** — living engineering documents

## Tech Stack

- **React** (single-page app) with **React Router**
- **Framer Motion** for animation
- **Axios** for HTTP
- **Base44 SDK** — authentication, entity data layer, and backend functions
- Deployed and hosted on Base44

## Deployment Structure

```
├── index.html                  # App shell (SPA entry point)
├── manifest.json               # PWA manifest
├── assets/
│   ├── index-DQ9VxhtP.js       # Main application bundle (all app logic)
│   └── index-CKo2yTyy.css      # Compiled styles
└── static/
    └── js/badge.js             # Supporting badge script
```

> **Note:** This repository documents the *deployed build* of the app. The editable source (per-page components, entity schemas, backend functions) is managed in the Base44 app editor at https://app.base44.com.

## Getting Started

The app runs directly at its hosted URL — no local setup required.

To review the deployed code offline:

1. Download and unzip the source archive
2. Open `index.html` in a code editor to inspect the shell
3. Review `assets/index-DQ9VxhtP.js` for the bundled application logic

## Related Work

GeoSymmetry AI sits alongside companion tools in this workspace, including the **CP8 Unified** dashboard (Delta Keyring decoder + Crop Circle analyzer) and the **Aether Resonance** crop-circle decoder experiments.

---

*README generated 2026-09-07 from the deployed application bundle.*
