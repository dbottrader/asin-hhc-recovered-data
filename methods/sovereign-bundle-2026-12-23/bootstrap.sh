#!/bin/bash
# ─────────────────────────────────────────────────────────────────────────────
# SOVEREIGN BUNDLE BOOTSTRAP — brings the whole ASIN-HHC stack up on a fresh
# machine. Headless: no prompts, no corporate account, no API key required.
# Components: python3 stdlib + SQLite only (mesh, HHC settlement, gateway),
# plus Ollama (open-source) for the sovereign seat.
#
#   ./bootstrap.sh           restore (if needed) + start + verify
#   ./bootstrap.sh --stop    stop the processes this bootstrap started
#
# Ports (env): MESH_PORT=8220  MESH_HHC_PORT=8221  GATEWAY_PORT=8230
# NOTE: gateway.py's upstreams are fixed at 127.0.0.1:8220/:8221 — if you move
# the mesh/hhc ports, the gateway's proxy legs will not follow (graded in the
# verify step, never hidden).
#
# Keys are NEVER in this bundle. The key check below names, for every missing
# custody item, the exact Gmail storage draft (Dennis's route) that holds it.
# Missing keys do NOT block boot: they gate signing/payout, not the stack.
# ─────────────────────────────────────────────────────────────────────────────
set -u
HERE="$(cd "$(dirname "$0")" && pwd)"
STACK="$HERE/stack"; STATE="$HERE/state"; KEYS="$HERE/keys"
mkdir -p "$STATE" "$KEYS"
MESH_PORT="${MESH_PORT:-8220}"; MESH_HHC_PORT="${MESH_HHC_PORT:-8221}"; GATEWAY_PORT="${GATEWAY_PORT:-8230}"
export MESH_DB="$STATE/mesh.db"
export MESH_OPS_KEY_FILE="$STATE/ops.key"
export MESH_PORT MESH_HHC_PORT GATEWAY_PORT

if [ "${1:-}" = "--stop" ]; then
  for f in "$STATE"/*.pid; do [ -f "$f" ] && kill "$(cat "$f")" 2>/dev/null && echo "stopped $(cat "$f") ($f)"; rm -f "$f"; done
  exit 0
fi

echo "══ sovereign bootstrap — $HERE"
echo "── key check (custody items; missing keys gate signing, not boot)"
keycheck() { # $1 = file, $2 = label, $3 = draft subject
  if [ -f "$KEYS/$1" ]; then echo "  FOUND   $2"
  else echo "  MISSING $2 — fetch from Gmail storage draft: \"$3\" and place at keys/$1"; fi
}
keycheck blue-keystore.json   "Blue wallet keystore (payout signer)"   "SECURE STORAGE — Blue wallet keystore 0xF4a8...A1Ae1 — DO NOT SEND"
keycheck vault.secret         "Blue passphrase source"                 "SECURE STORAGE — Blue passphrase source — DO NOT SEND"
keycheck provenance.key       "Provenance signing key"                 "SECURE STORAGE — provenance signing key 2026-12-22 — DO NOT SEND"
keycheck agent_keys.json      "HHC agent keys (v03-hhc)"               "NO CUSTODY COPY EXISTS — box-only item (Inventory #13): regenerate at standup or place a Gmail storage draft"
keycheck seat-credentials.json "Sovereign seat credentials"            "NO CUSTODY COPY EXISTS — box-only item (Inventory #14): regenerate at standup or place a Gmail storage draft"
# fleet agent credentials: any file under keys/fleet/
if ls "$KEYS"/fleet/*.json >/dev/null 2>&1; then echo "  FOUND   fleet agent credentials"; else echo "  MISSING fleet agent credentials — box-only (Inventory #7): agents re-register on this machine via fleet/register_fleet.py"; fi
# mesh ops key: per-machine, generated fresh — never travels
if [ ! -f "$MESH_OPS_KEY_FILE" ]; then
  python3 -c "import secrets;print(secrets.token_hex(32))" > "$MESH_OPS_KEY_FILE" && chmod 600 "$MESH_OPS_KEY_FILE"
  echo "  GENERATED fresh mesh ops key for THIS machine ($MESH_OPS_KEY_FILE)"
fi

echo "── database"
if [ -f "$MESH_DB" ]; then
  echo "  state/mesh.db exists — keeping it (restore is one-shot by design)"
else
  python3 "$HERE/restore_snapshot.py" "$HERE/snapshot/mesh-snapshot-2026-12-23.json" "$MESH_DB" || { echo "BOOTSTRAP FAIL: snapshot restore"; exit 1; }
fi

start() { # $1 name, $2 workdir, $3 logfile, rest = command
  local name="$1" wd="$2" log="$3"; shift 3
  if [ -f "$STATE/$name.pid" ] && kill -0 "$(cat "$STATE/$name.pid")" 2>/dev/null; then
    echo "  $name already running (pid $(cat "$STATE/$name.pid"))"; return 0
  fi
  (cd "$wd" && nohup "$@" >> "$STATE/$log" 2>&1 & echo $! > "$STATE/$name.pid")
  echo "  $name started (pid $(cat "$STATE/$name.pid"), log state/$log)"
}
waitport() { for i in $(seq 1 40); do curl -s -m 2 "http://127.0.0.1:$1$2" >/dev/null 2>&1 && return 0; sleep 0.5; done; return 1; }

echo "── services"
start mesh    "$STACK/v02"     mesh.log    python3 mesh_v02.py
waitport "$MESH_PORT" /health || { echo "BOOTSTRAP FAIL: mesh did not come up — see state/mesh.log"; exit 1; }
start hhc     "$STACK/v03-hhc" hhc.log     python3 hhc_mesh.py
waitport "$MESH_HHC_PORT" /hhc/health || { echo "BOOTSTRAP FAIL: hhc did not come up — see state/hhc.log"; exit 1; }
start gateway "$STACK/gateway" gateway.log python3 gateway.py
waitport "$GATEWAY_PORT" /api/status || echo "  gateway: process started but /api/status not answering yet — see state/gateway.log"

echo "── sovereign seat"
bash "$HERE/sovereign/serve-sovereign.sh"; SEAT_RC=$?

echo "── verify"
MESH_HEALTH="$(curl -s -m 5 "http://127.0.0.1:$MESH_PORT/health")"
echo "  mesh    : $MESH_HEALTH"
echo "  hhc     : $(curl -s -m 5 "http://127.0.0.1:$MESH_HHC_PORT/hhc/health")"
HEIGHT="$(echo "$MESH_HEALTH" | python3 -c "import json,sys; print(json.load(sys.stdin).get('ledger_height'))" 2>/dev/null)"
if [ "$HEIGHT" = "1141" ]; then echo "  HEAD    : PASS — restored mesh serves the snapshot head (ledger_height 1141)"; else echo "  HEAD    : CHECK — ledger_height=$HEIGHT (snapshot head is 1141)"; fi
if [ "$MESH_PORT" = "8220" ]; then
  curl -s -m 5 "http://127.0.0.1:$GATEWAY_PORT/api/status" >/dev/null && echo "  gateway : PASS — /api/status answering on $GATEWAY_PORT" || echo "  gateway : CHECK — see state/gateway.log"
else
  echo "  gateway : NOT_RUN (proxy legs) — gateway upstreams are fixed at :8220/:8221; mesh is on :$MESH_PORT in this run"
fi
case $SEAT_RC in
  0) echo "  seat    : PASS — sovereign model registered on local Ollama";;
  3) echo "  seat    : NOT_RUN — ollama not installed on this machine";;
  4) echo "  seat    : NOT_RUN — model weights not present (see sovereign/MODEL-WEIGHTS.md)";;
  *) echo "  seat    : FAIL rc=$SEAT_RC — see sovereign/ollama-serve.log";;
esac
echo "══ bootstrap done. Stop with: ./bootstrap.sh --stop"
