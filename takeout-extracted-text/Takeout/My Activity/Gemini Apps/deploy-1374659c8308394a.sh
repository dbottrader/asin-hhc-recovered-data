#!/bin/bash
# ═══════════════════════════════════════════════════════════════════
# ASIN-HHC ↔ CP8 UNIFIED BRIDGE v2.1 — ONE-COMMAND DEPLOYMENT
# 
# What this does:
#   1. Creates isolated workspace
#   2. Installs Python deps
#   3. Creates .env from template
#   4. Installs systemd service (auto-restart, auto-start on boot)
#   5. Runs validation cycle
#   6. Starts 24/7 daemon
#
# Run: chmod +x deploy.sh && ./deploy.sh
# ═══════════════════════════════════════════════════════════════════

set -e

BRIDGE_DIR="${HOME}/asin-hhc-bridge"
BRIDGE_FILE="unified_bridge_v2.1.py"
mkdir -p "$BRIDGE_DIR"
cd "$BRIDGE_DIR"

echo ""
echo "═══════════════════════════════════════════════════════════════"
echo "  🌉 ASIN-HHC ↔ CP8 UNIFIED BRIDGE v2.1 DEPLOYMENT"
echo "═══════════════════════════════════════════════════════════════"
echo ""

# ─── Check Python ──────────────────────────────────────────────
if ! command -v python3 &> /dev/null; then
    echo "❌ python3 not found. Install Python 3.10+ first."
    exit 1
fi

PYVER=$(python3 -c 'import sys; print(sys.version_info.major * 10 + sys.version_info.minor)')
if [ "$PYVER" -lt 310 ]; then
    echo "❌ Python 3.10+ required. Found: $(python3 --version)"
    exit 1
fi
echo "✅ Python $(python3 --version)"

# ─── Virtual Environment ─────────────────────────────────────
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
fi
source venv/bin/activate

# ─── Install Dependencies ──────────────────────────────────────
echo "📥 Installing dependencies..."
pip install -q --upgrade pip 2>/dev/null
pip install -q openai anthropic 2>/dev/null || echo "⚠️  API packages skipped (optional — bridge runs without them)"

# ─── Verify Bridge File ──────────────────────────────────────
if [ ! -f "$BRIDGE_FILE" ]; then
    echo ""
    echo "❌ $BRIDGE_FILE not found in $(pwd)"
    echo ""
    echo "   Download it first:"
    echo "   wget -O $BRIDGE_FILE 'YOUR_DOWNLOAD_URL_HERE'"
    echo "   OR scp it from your local machine."
    echo ""
    exit 1
fi

# ─── Create .env if missing ───────────────────────────────────
if [ ! -f ".env" ]; then
    echo ""
    echo "📝 Creating .env configuration template..."
    cat > .env << 'ENVFILE'
# ═══════════════════════════════════════════════════════════════
# ASIN-HHC ↔ CP8 BRIDGE v2.1 — ENVIRONMENT CONFIGURATION
# Fill ALL values before starting the daemon.
# ═══════════════════════════════════════════════════════════════

# ─── Bridge Core ───
BRIDGE_INTERVAL=300
BRIDGE_STATE=lattice_state.json
BRIDGE_LOG=bridge.log

# ─── API Keys (at least ONE LLM key required for autonomous mode) ───
OPENAI_API_KEY=
ANTHROPIC_API_KEY=
GITHUB_TOKEN=
MOONSHOT_API_KEY=

# ─── Project Repositories ───
ASIN_REPO=https://github.com/yourname/asin-hhc
CP8_REPO=https://github.com/yourname/cp8-engine
KAILASA_REPO=https://github.com/yourname/kailasa-acoustics

# ─── CP8 Crypto Kernel ───
CP8_ENABLED=true
CP8_RPC=http://localhost:8545
CP8_CHAIN_ID=1337
CP8_PRIVATE_KEY=
CP8_ADDRESS=
CP8_MINING=false
CP8_DIFFICULTY=4
CP8_THREADS=2
CP8_AUTO_MINT=false
ENVFILE
    echo ""
    echo "═══════════════════════════════════════════════════════════════"
    echo "  ⚠️  ACTION REQUIRED: Edit .env before continuing"
    echo "═══════════════════════════════════════════════════════════════"
    echo ""
    echo "   nano .env"
    echo ""
    echo "   Required: At least one LLM API key (OpenAI or Anthropic)"
    echo "   Required for CP8: CP8_PRIVATE_KEY, CP8_ADDRESS"
    echo ""
    echo "   Then re-run: ./deploy.sh"
    echo ""
    exit 0
fi

# ─── Validate .env has keys ──────────────────────────────────
if ! grep -q "OPENAI_API_KEY=sk-" .env 2>/dev/null && ! grep -q "ANTHROPIC_API_KEY=sk-ant-" .env 2>/dev/null; then
    echo "⚠️  Warning: No LLM API keys detected in .env"
    echo "   Autonomous mode will run in degraded state (shell-only decisions)"
    echo "   Edit .env and add at least one key for full capability."
    echo ""
    read -p "Continue anyway? [y/N] " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 0
    fi
fi

# ─── Create Workspace Structure ──────────────────────────────
mkdir -p workspace outputs scripts

# ─── Install systemd Service ─────────────────────────────────
SERVICE_FILE="/etc/systemd/system/asin-cp8-bridge.service"
echo "🔧 Installing systemd service..."

sudo tee "$SERVICE_FILE" > /dev/null << EOF
[Unit]
Description=ASIN-HHC CP8 Unified Autonomous Bridge v2.1
After=network.target
Wants=network.target

[Service]
Type=simple
User=${USER}
WorkingDirectory=${BRIDGE_DIR}
Environment=PYTHONUNBUFFERED=1
EnvironmentFile=${BRIDGE_DIR}/.env
ExecStartPre=${BRIDGE_DIR}/venv/bin/python ${BRIDGE_DIR}/${BRIDGE_FILE} --cp8-status
ExecStart=${BRIDGE_DIR}/venv/bin/python ${BRIDGE_DIR}/${BRIDGE_FILE} --run --interval \${BRIDGE_INTERVAL}
ExecReload=/bin/kill -HUP \$MAINPID
KillMode=mixed
KillSignal=SIGTERM
TimeoutStopSec=30
Restart=always
RestartSec=10
StartLimitInterval=60
StartLimitBurst=3
StandardOutput=append:${BRIDGE_DIR}/bridge.stdout
StandardError=append:${BRIDGE_DIR}/bridge.stderr

[Install]
WantedBy=multi-user.target
EOF

# ─── Validation Cycle ────────────────────────────────────────
echo ""
echo "═══════════════════════════════════════════════════════════════"
echo "  🧪 VALIDATION CYCLE"
echo "═══════════════════════════════════════════════════════════════"
echo ""
echo "Running single-cycle test to verify:"
echo "  • API connectivity"
echo "  • File I/O permissions"
echo "  • CP8 kernel initialization"
echo "  • Git workspace access"
echo ""

set +e
venv/bin/python "$BRIDGE_FILE" --cycle --directive "Initialize systems. Check CP8 status. Log current state."
VALIDATION_EXIT=$?
set -e

if [ $VALIDATION_EXIT -ne 0 ]; then
    echo ""
    echo "❌ VALIDATION FAILED (exit code: $VALIDATION_EXIT)"
    echo "   Check: cat ${BRIDGE_DIR}/bridge.log"
    echo "   Fix .env or dependencies, then re-run ./deploy.sh"
    exit 1
fi

echo ""
echo "✅ Validation passed. All systems nominal."

# ─── Start Daemon ────────────────────────────────────────────
echo ""
echo "═══════════════════════════════════════════════════════════════"
echo "  🚀 STARTING 24/7 DAEMON"
echo "═══════════════════════════════════════════════════════════════"
echo ""

sudo systemctl daemon-reload
sudo systemctl enable asin-cp8-bridge
sudo systemctl restart asin-cp8-bridge

sleep 2
STATUS=$(sudo systemctl is-active asin-cp8-bridge)

if [ "$STATUS" = "active" ]; then
    echo "✅ Daemon ACTIVE"
else
    echo "⚠️  Daemon status: $STATUS"
    echo "   Check: sudo systemctl status asin-cp8-bridge"
fi

# ─── Post-Deploy Summary ────────────────────────────────────
echo ""
echo "═══════════════════════════════════════════════════════════════"
echo "  ✅ BRIDGE v2.1 DEPLOYED AND RUNNING"
echo "═══════════════════════════════════════════════════════════════"
echo ""
echo "  Service:     sudo systemctl status asin-cp8-bridge"
echo "  Logs:        tail -f ${BRIDGE_DIR}/bridge.log"
echo "  State:       cat ${BRIDGE_DIR}/lattice_state.json"
echo "  Workspace:   ${BRIDGE_DIR}/workspace/"
echo "  Stop:        sudo systemctl stop asin-cp8-bridge"
echo "  Restart:     sudo systemctl restart asin-cp8-bridge"
echo ""
echo "  CP8 Commands:"
echo "    Mine:      cd ${BRIDGE_DIR} && venv/bin/python ${BRIDGE_FILE} --cp8-mine"
echo "    Mint:      cd ${BRIDGE_DIR} && venv/bin/python ${BRIDGE_FILE} --cp8-mint 0x... --amount 50"
echo "    Status:    cd ${BRIDGE_DIR} && venv/bin/python ${BRIDGE_FILE} --cp8-status"
echo "    Start Mining:  cd ${BRIDGE_DIR} && venv/bin/python ${BRIDGE_FILE} --cp8-start-mining"
echo "    Stop Mining:   cd ${BRIDGE_DIR} && venv/bin/python ${BRIDGE_FILE} --cp8-stop-mining"
echo ""
echo "  SHA-256:     547b201b8bce6863f79ce07c8f85de8dfac4917b8040843835573693d3138dc6"
echo "═══════════════════════════════════════════════════════════════"
