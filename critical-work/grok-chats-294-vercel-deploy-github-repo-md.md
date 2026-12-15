# 294 vercel deploy github repo

Redacted pertinent derivative (A-pass topic pass). Raw source withheld/stubbed; personal paragraphs dropped whole. Source: `grok/chats/294-vercel-deploy-github-repo.md` seat grok asin=141.

### Quick options
1. **Which GitHub repo** do you want deployed?  
   Recent/public ones under `dbottrader`:
   - `ASIN-HHC-HARMONYOS` (HTML + templates)
   - `ASIN-HHC-Collaboration`
   - `ASIN-HHC`
   - `Holbrook-CP8-HHC`
   - `ASIN-LOOM`
   - `cp8-provenance-workspace`
   - others…

### 1. ASIN-HHC (main Codex + Handshake)
### 2. ASIN-HHC-HARMONYOS (CP8 Workflow + Dashboard)

### 1. ASIN-HHC (Handshake + Codex entry)
- **Primary URL**: https://asin-hhc-dbottrader-7202s-projects.vercel.app  
- Also: https://asin-hhc-dbottrader-7202-dbottrader-7202s-projects.vercel.app  
- Contains the interactive Handshake Image (v0.1 + v0.2)

### 2. ASIN-HHC-HARMONYOS (CP8 Workflow + Dashboard)
- **Primary URL**: https://asin-hhc-harmonyos-dbottrader-7202s-projects.vercel.app  
- Also: https://asin-hhc-harmonyos-dbottrader-7202-dbottrader-7202s-projects.vercel.app  
- Contains the full CP8 Unified Workflow (Vault / Resonance / Workshop rooms) + Dashboard

**Core folders**
- `ACE_ASIN_HHC_CP8_PUBLIC_RELEASE_20260726`
- `ASIN-HHC_CP8_HANDOFFS` ← primary continuity packet
- `Asin-HHC zip test for ace`
- `Cp8 white papaper final`
- `codexskills`

**ASIN-NCEA handoff (exactly what you asked for)**  
Located in `ASIN-HHC_CP8_HANDOFFS`:

| File | Purpose |
|------|---------|
| `START_HERE_ASIN_NCEA_HANDOFF.md` | Continuity instructions + evidence boundary |
| `asin_ncea_integrated_harness_v0_1.zip` | Runnable local harness |
| `ARCHITECTURE_INTEGRATION_REPORT.md` | Layer mapping (PAL / NCEA crypto / HHC / ledger / simulated wallet) |
| `README.md` | How to run + claim boundaries |
| `CP8_SNAKE_HYPERCUBE_LAB_v1_1.html` | Interactive math lab |
| `CP8_SNAKE_HYPERCUBE_LAB_v1_1_RELEASE.zip` | Full release package + SHA256 |

**Status from the handoff (2026-07-23)**  
- Evidence level: `E3_LOCAL_INTEGRATION`  
- Promotion verdict: **HOLD**  
- Witness class: `MACHINE_EXECUTION_UNATTESTED`  
- Integrated core: PASS  
- HHC-SIM wallet: **simulation only** (no monetary authority)  
- Raw v2 runtime: blocked by Crypto/Cryptodome import mismatch

**Open GitHub draft PRs** (still open, do not merge unless you explicitly order it):
- [Holbrook-CP8-HHC #9](https://github.com/dbottrader/Holbrook-CP8-HHC/pull/9) — ASIN-NCEA integrated harness
- [Holbrook-CP8-HHC #10](https://github.com/dbottrader/Holbrook-CP8-HHC/pull/10) — Hugging Face Space package
- Earlier Ring Genesis import (#7)

1. **ASIN-HHC Handshake**  
   https://asin-hhc-dbottrader-7202s-projects.vercel.app

2. **ASIN-HHC-HARMONYOS (CP8 Workflow)**  
   https://asin-hhc-harmonyos-dbottrader-7202s-projects.vercel.app

3. **CP8 Snake // Hypercube Lab v1.1** (new — from the HANDOFFS folder)  
   https://cp8-snake-hypercube-lab-dbottrader-7202s-projects.vercel.app

1. Download the `asin_ncea_integrated_harness_v0_1.zip` + key MDs and push/update the Holbrook PR branch?
2. Deploy more specific HTML/JS artifacts?
3. Full inventory export of every ASIN/HHC/CP8 file (I can continue paging Drive)?
4. Something else (merge the drafts, create a new repo, etc.)?

1. A **conceptual / simulated** PoWP (Proof-of-Work-Process) wallet layer in ASIN-NCEA v2.0 prototypes.
2. A later **integrated harness** that deliberately treats the wallet as simulation-only and uses standard, reviewed crypto primitives.

- Adds `HHC_wallet_ledger.json`
- `mint_po_wp_token()` issues a floating-point reward (`BASE_PoWP_REWARD = 10.0`) only if integrity + Merkle audit pass
- Balance is a local JSON file keyed by node hash
- Uses Ed25519 identity keys written as PEM to disk
- Uses ChaCha20 (stream cipher, not AEAD in the raw prototype)
- Key derivation mixes deterministic harmonic constants with **fresh randomness** (`xp.random.random()`)

- Replaces the raw crypto path with:
  - **HKDF-SHA256** for key derivation
  - **ChaCha20-Poly1305** (authenticated encryption)
  - **Ed25519** for receipts
  - Deterministic nonces/seeds derived from lineage hash
  - Explicit tamper-rejection test
- Wallet reward is an integer simulation only (`10.000 HHC-SIM`)
- Hard boundary language: no monetary value, no consensus, no production authority

| Claim | Reality |
|-------|---------|
| “HHC is a live crypto wallet” | **False** |
| “Tokens have monetary value” | **False** – explicitly simulated |
| “Production-grade AEAD + signatures” | Only in the **integrated harness**, not the raw v2.0 prototype |
| “Ready for mainnet / users / value transfer” | **No** – still HOLD |
| “Local integrity + Merkle audit works” | Yes, within the harness |
| “Independent reproduction / formal audit done” | No |

1. **Never promote raw v2.0** crypto path. Keep it as lineage only.
2. Treat the integrated harness as the only reference implementation for any future work.
3. If a real wallet is ever desired:
   - Move key material to OS keystore / hardware
   - Use proper AEAD with unique nonces (already done in harness)
   - Separate “simulation ledger” from any future “value ledger”
   - Add external consensus / multi-party mint gates before any real issuance language
4. Keep the current HOLD / SIMULATED_ONLY language in every public surface.

**Bottom line:**  
HHC crypto wallet security is currently **intentionally non-production**. The architecture explores interesting integrity + attestation ideas, but the economic layer is a local simulation gated by local checks. The later harness correctly demotes frequency constants and uses standard primitives. Do not treat any HHC balance as real value.

| Platform | Status |
|----------|--------|
| **Vercel** | 3 production sites live |
| **GitHub** | Multiple repos + open draft PRs for ASIN-NCEA |
| **Google Drive** | Source of truth (HANDOFFS, recovery zips, etc.) |
| **X (@mankind_peace)** | No automated post capability from here |

**Live Vercel URLs**
- Handshake: https://asin-hhc-dbottrader-7202s-projects.vercel.app  
- HarmonyOS Workflow: https://asin-hhc-harmonyos-dbottrader-7202s-projects.vercel.app  
- CP8 Snake Hypercube Lab: https://cp8-snake-hypercube-lab-dbottrader-7202s-projects.vercel.app

Handshake → https://asin-hhc-dbottrader-7202s-projects.vercel.app
HarmonyOS Workflow → https://asin-hhc-harmonyos-dbottrader-7202s-projects.vercel.app
Snake Hypercube Lab → https://cp8-snake-hypercube-lab-dbottrader-7202s-projects.vercel.app
