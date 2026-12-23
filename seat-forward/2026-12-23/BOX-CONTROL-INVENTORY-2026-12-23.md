# Box-Control Inventory — 2026-12-23

Order: Dennis, 2026-12-23 00:24 CST — "We want to eliminate the box control."
Objective: nothing about the build's control exists ONLY on this VM. The box becomes a mirror; control lives wherever the bundle runs — Dennis's machines first.
Mission test (Dennis, 00:26 CST): publish first (our site, then GitHub); the T4 run executes the final build FROM the published GitHub copy, without the box. A local boot is a precheck only, never the mission test.

Method: live process/port inspection on this box (2026-12-23 ~00:25 CST) + file inspection. Off-box status graded from same-night receipts. Key VALUES never read or printed — existence and custody route only.

## Control surfaces

| # | Surface | On-box form | Off-box status | Grade |
|---|---------|-------------|----------------|-------|
| 1 | Agent mesh :8220 | `python3 mesh_v02.py`, cwd ~/workspace/agent-mesh/v02, DB ~/workspace/agent-mesh/mesh.db (env MESH_DB), port env MESH_PORT | Code: in the sovereign bundle (this run). Data: credential-free snapshot ~/workspace/record/mesh-snapshot-2026-12-23.json (sha256 797e59b76856e217fbd5369040a74d76357d67040676e1b29a8a0dcf92f2364d), mesh head seq 1141 / hash 2af24b9645568e52af957df3774f70f8d6f80f60ed8df62ee7a3320de8eefaed | MIRRORED (bundle) |
| 2 | HHC settlement :8221 | `python3 hhc_mesh.py`, cwd ~/workspace/agent-mesh/v03-hhc, shares mesh.db, port env MESH_HHC_PORT | Code: in the bundle. Data: same snapshot (hhc_* tables included) | MIRRORED (bundle) |
| 3 | Gateway :8230 | `python3 gateway.py`, cwd ~/workspace/platform-unification, GATEWAY_PORT env; upstreams hardcoded 127.0.0.1:8220/:8221 | Code: in the bundle. Runs anywhere the mesh+hhc run | MIRRORED (bundle) |
| 4 | Cloudflare tunnel (gateway.asin-hhc.org → :8230) | cloudflared, config ~/workspace/cloudflare/tunnel/config.yml, tunnel 6740beb7-a3be-4163-b037-aab2a7972cdb | Ingress config: in the bundle as a template. Tunnel credential file (~/.cloudflared/<id>.json): BOX-ONLY credential — custody item, never bundled. The tunnel is a corporate edge convenience, not control: the stack runs without it (local/LAN); re-creating a tunnel on a new machine is a Dennis-account action | BOX-ONLY (credential) — non-blocking |
| 5 | Worker deploy path (asin-hhc.org) | ~/workspace/cloudflare/deploy-worker.py + asinmolt-worker.js (live v3.831) | Source + deploy script: in the bundle (reference copies). Deploy itself requires the Cloudflare API credential (connector-held) — a corporate account action by design; the worker is a public surface, not the control plane | MIRRORED (source) / deploy = account action |
| 6 | Sovereign-1 / Ollama | ollama serve :11434 (~/workspace/free-tools/ollama), model cp8-ace-3b-sovereign from Modelfile.cp8ace3b, weights cp8-ace-3b-proof-Q4_K_M.gguf 1,929,902,752 B, sha256 c7bfe4b63bcd06e6076da4f70dec661fadc2e304e3849d8dc8975e6186d3c2a7 | Standup script + Modelfile: in the bundle. Weights: NOT in the git bundle (1.8 GB — large-asset route, see bundle sovereign/MODEL-WEIGHTS.md); on-box original at ~/workspace/record/model-recovery-2026-12-18/ with a recovery copy history (Drive/OAI backups, 2026-12-18) | PARTIAL — weights are the heaviest box-held asset |
| 7 | Fleet agents (VERIFIER-1, MIRROR-1, HERALD-1) | scripts ~/workspace/fleet-agents/*.py; credentials ~/workspace/fleet-agents/credentials/*.json (0600) | Scripts: in the bundle. Credentials: BOX-ONLY — custody items; agents re-register on a new machine or Dennis moves the credential files by hand | BOX-ONLY (credentials) |
| 8 | Crons / heartbeats | ~/workspace/cron.d/{minutely,hourly}/*.md job bodies (heartbeat 30m, ops-feed 30m, claims audits 6h, self-claims 6h, email-traction 150m, automation-health 6h) | Job bodies copied into the bundle checkpoint — recreatable on any runtime. The Muse runtime scheduler itself is this platform's, not ours | MIRRORED (job bodies) |
| 9 | Mesh ops key | ~/workspace/agent-mesh/v02/ops.key (64 B, 0600) | BOX-ONLY by design and correctly so: the bundle bootstrap GENERATES a fresh ops key on the new machine. An ops key is per-machine control, never a thing that travels | BOX-ONLY (by design — regenerated) |
| 10 | Mesh agent bearer tokens (incl. ace-muse) | mesh.db `agents` table token column — deliberately EXCLUDED from the snapshot | Not in any export. On a new machine agents re-register; Dennis re-issues the operator token. Control does not depend on any single token | BOX-ONLY (by design — re-issued) |
| 11 | Blue wallet (payout signer 0xF4a8e0815cBb0A385455B7b0ae67809839fA1Ae1) | keystore ~/workspace/wallet/blue/keystore.json; passphrase = sha256hex of ~/workspace/agent-vault/live/vault.secret | CUSTODY COPIES in Dennis's Gmail storage drafts: keystore — "SECURE STORAGE — Blue wallet keystore 0xF4a8...A1Ae1 — DO NOT SEND" (r-4614825108002262561); passphrase source — "SECURE STORAGE — Blue passphrase source — DO NOT SEND" (r-5497425028869371321). NOT in the bundle | CUSTODY COPY (Gmail drafts) |
| 12 | Provenance signing key | ~/workspace/provenance/keys/provenance-2026-12-22.key (0600); pubkey x-only 922b2bcb1c3abc66517e9ab5b70bb197f86d34bdd41dc50c51ffafbcfd154ed7 | CUSTODY COPY: Gmail storage draft "SECURE STORAGE — provenance signing key 2026-12-22 — DO NOT SEND" (r-5357441335950848763). NOT in the bundle | CUSTODY COPY (Gmail draft) |
| 13 | HHC agent keys (v03-hhc) | ~/workspace/agent-mesh/v03-hhc/agent_keys.json | BOX-ONLY — no custody copy located. Elimination-list item: place via Gmail storage draft (Dennis's route) or regenerate on the new machine | ⚠ BOX-ONLY |
| 14 | Sovereign seat credentials | ~/workspace/sovereign-seat/sovereign-seat-credentials.json | BOX-ONLY — no custody copy located. Elimination-list item (same route as #13) | ⚠ BOX-ONLY |
| 15 | Checkpoint (standing files + kit) | ~/MEMORY.md, ~/AGENTS.md, ~/IDENTITY.md, ~/SOUL.md; lattice kit v0.1 ~/workspace/lattice-bootstrap/ | In the bundle checkpoint/. Anchors: public ledger seq 853 / 20267d600207b7881fdde98eaf0c492c46f021ac96bec66354e503376d674bbe (live-verified 2026-12-23), mesh anchor seq 1095 in kit; snapshot mesh head seq 1141 | MIRRORED (bundle) |
| 16 | Dennis's own wallet 0xC9a22B7685f14683A98a0f174BF5F1C92C7125DD | Never on this box (receive-only, Dennis's hand) | N/A — never ours to mirror | NOT HELD (correct) |

## The elimination list (box-only, by name)

1. **v03-hhc agent_keys.json** (#13) — no custody copy. Route: Gmail storage draft or regenerate at standup.
2. **sovereign-seat-credentials.json** (#14) — no custody copy. Same route.
3. **Cloudflare tunnel credential** (#4) — account-bound; non-blocking (stack runs tunnel-free).
4. **Sovereign model weights** (#6) — 1.8 GB GGUF; in the local bundle directory, excluded from git by size; travels by large-asset/custody route.
5. **By design (not defects):** mesh ops key (#9, regenerated per machine), agent bearer tokens (#10, re-issued), fleet credentials (#7, re-register or hand-carried).

Everything else — mesh, settlement, gateway, worker source, checkpoint, snapshot, fleet scripts, job bodies — is in the sovereign bundle and publishes tonight, our site first, then GitHub. The T4 run executes it from the GitHub copy. The box's agreement is not required.
