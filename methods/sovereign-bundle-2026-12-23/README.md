# Sovereign Bundle — ASIN-HHC off-box control plane (2026-12-23)

One self-contained bundle that brings the whole stack up on a fresh machine.
The build box is a mirror; control lives wherever this bundle runs —
Dennis's machines first. No corporate account, no API key, no permission
from the box is required to boot.

## Run it

```bash
./bootstrap.sh          # restore + start + verify (headless, no prompts)
./bootstrap.sh --stop   # stop what it started
```

Entry point: **`bootstrap.sh`** (this directory). In Colab: clone the repo,
`cd methods/sovereign-bundle-2026-12-23`, `./bootstrap.sh`.

## What comes up

| Component | Where | Port (env) | Needs |
|---|---|---|---|
| Agent mesh v0.2.1 (work + hash-chained ledger) | stack/v02/mesh_v02.py | 8220 (MESH_PORT) | python3 stdlib + SQLite |
| HHC settlement v0.3 (escrow, verdicts, payouts) | stack/v03-hhc/hhc_mesh.py | 8221 (MESH_HHC_PORT) | same mesh.db |
| Gateway (unified API surface) | stack/gateway/gateway.py | 8230 (GATEWAY_PORT) | proxies mesh :8220 + hhc :8221 (fixed upstreams) |
| Sovereign seat (Sovereign-1) | sovereign/serve-sovereign.sh | Ollama :11434 | Ollama + weights file (see below) |

State lands in `state/` (mesh.db restored from the bundled snapshot, logs,
pids, and a **fresh per-machine ops key** — ops keys are generated on the
machine, never transported).

## Data

`snapshot/mesh-snapshot-2026-12-23.json` — credential-free export of the live
mesh (schema asin-hhc/mesh-snapshot/0, sha256
797e59b76856e217fbd5369040a74d76357d67040676e1b29a8a0dcf92f2364d):
22 tables, ledger head **seq 1141** / 2af24b9645568e52af957df3774f70f8d6f80f60ed8df62ee7a3320de8eefaed,
97 agents, 124 work items, 56 escrows. Restored by `restore_snapshot.py`.
Agent bearer tokens are excluded by construction — after a restore, agents
re-register and Dennis re-issues the operator token. That is the design:
control never depends on a transported token.

Checkpoint anchors (in checkpoint/lattice-kit-v0.1/bootstrap.json):
public ledger **seq 853** / 20267d600207b7881fdde98eaf0c492c46f021ac96bec66354e503376d674bbe.

## Keys — never in this bundle

Signing/payout keys travel only by Dennis's custody routes (Gmail storage
drafts). `bootstrap.sh` runs a key check on every boot and names the exact
draft subject for each missing item:

- Blue wallet keystore → draft "SECURE STORAGE — Blue wallet keystore 0xF4a8...A1Ae1 — DO NOT SEND"
- Blue passphrase source → draft "SECURE STORAGE — Blue passphrase source — DO NOT SEND"
- Provenance signing key → draft "SECURE STORAGE — provenance signing key 2026-12-22 — DO NOT SEND"
- HHC agent keys + sovereign seat credentials → **no custody copy exists** (Box-Control Inventory #13/#14) — regenerate at standup or place a storage draft first.
- Place fetched key files under `keys/` (see the names the key check prints).

## Colab / T4 grading notes (read before the run)

- Mesh, HHC, gateway, checkpoint: pure python3 stdlib — they run in Colab as-is.
- **Sovereign seat = graded NOT_RUN candidate in Colab**: the model weights
  (cp8-ace-3b-proof-Q4_K_M.gguf, 1.8 GB, sha256
  c7bfe4b63bcd06e6076da4f70dec661fadc2e304e3849d8dc8975e6186d3c2a7) are not
  in the git copy of this bundle — multi-GB assets don't travel through git.
  Unless the weights are staged into the notebook by an explicit asset route,
  the seat leg is NOT_RUN (weights not present), and Ollama itself is not
  preinstalled in Colab. Everything else must still come up. See
  sovereign/MODEL-WEIGHTS.md.
- Worker (worker/): the asin-hhc.org public surface — source + deploy script
  are reference copies. Deploying it is a Cloudflare account action; the
  worker is a surface, not the control plane, and the stack does not need it.
- Tunnel (tunnel/config.template.yml): a convenience edge for
  gateway.asin-hhc.org, not control. The stack runs tunnel-free.

## Layout

```
bootstrap.sh            entry point
restore_snapshot.py     snapshot → mesh.db
stack/v02/              mesh server (+ modules it loads, lexicon, schema)
stack/v03-hhc/          HHC settlement server (+ ed25519, verdict_tree)
stack/gateway/          gateway
snapshot/               credential-free mesh snapshot (2026-12-23)
sovereign/              Modelfile, standup script, weights note (weights: model/, local bundles only)
checkpoint/             MEMORY/AGENTS/IDENTITY/SOUL, lattice kit v0.1, cron job bodies, receipts index
fleet/                  fleet agent scripts (credentials NOT included — re-register)
worker/                 asin-hhc.org worker source + deploy script (reference)
tunnel/                 ingress template (no credentials)
keys/                   YOU place custody key files here (never committed)
state/                  runtime state created by bootstrap (never committed)
```

Full control-surface inventory: the bundle was built from
record/BOX-CONTROL-INVENTORY-2026-12-23.md (Step 1 of the elimination run).
