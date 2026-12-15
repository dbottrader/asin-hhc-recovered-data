#!/bin/bash
# ═══════════════════════════════════════════════════════════════════
# ASIN-HHC ↔ CP8 + HARMONIC ALGEBRA — UNIFIED DEPLOYMENT v2.2-H
# 
# Deploys:
#   • unified_bridge_v2.2.py (core runtime)
#   • harmonic_algebra.py (resonant lattice engine)
#   • systemd service with telemetry, snapshots, auto-restart
#
# Run as root: chmod +x deploy.sh && ./deploy.sh
# ═══════════════════════════════════════════════════════════════════

set -e

BRIDGE_DIR="/opt/asin-hhc-bridge"
BRIDGE_FILE="unified_bridge_v2.2.py"
HARMONIC_FILE="harmonic_algebra.py"
USER="bridge"

mkdir -p "$BRIDGE_DIR"
cd "$BRIDGE_DIR"

echo ""
echo "═══════════════════════════════════════════════════════════════"
echo "  🌉 ASIN-HHC ↔ CP8 + HARMONIC ALGEBRA DEPLOYMENT v2.2-H"
echo "═══════════════════════════════════════════════════════════════"
echo ""

# ─── Create bridge user ──────────────────────────────────────
if ! id "$USER" &>/dev/null; then
    echo "👤 Creating $USER user..."
    useradd -r -s /bin/false -d "$BRIDGE_DIR" "$USER"
fi

# ─── Verify files ────────────────────────────────────────────
for file in "$BRIDGE_FILE" "$HARMONIC_FILE"; do
    if [ ! -f "$file" ]; then
        echo "❌ $file not found in $(pwd)"
        echo "   Copy both files to $BRIDGE_DIR first."
        exit 1
    fi
done

# ─── Set permissions ─────────────────────────────────────────
chown -R "$USER:$USER" "$BRIDGE_DIR"
chmod 750 "$BRIDGE_DIR"

# ─── Python check ──────────────────────────────────────────
if ! command -v python3 &> /dev/null; then
    echo "❌ python3 not found"
    exit 1
fi

PYVER=$(python3 -c 'import sys; print(sys.version_info.major * 10 + sys.version_info.minor)')
if [ "$PYVER" -lt 310 ]; then
    echo "❌ Python 3.10+ required"
    exit 1
fi

# ─── Virtual environment ───────────────────────────────────
if [ ! -d "venv" ]; then
    echo "📦 Creating venv..."
    python3 -m venv venv
fi
source venv/bin/activate
pip install -q --upgrade pip
pip install -q psutil openai anthropic 2>/dev/null || echo "⚠️  API packages optional"

# ─── Create .env ─────────────────────────────────────────────
if [ ! -f ".env" ]; then
    cat > .env << 'ENVFILE'
BRIDGE_INTERVAL=300
BRIDGE_STATE=/opt/asin-hhc-bridge/lattice_state.json
BRIDGE_LOG=/var/log/asin-hhc-bridge/bridge.log
BRIDGE_TELEMETRY=/dev/shm/bridge_telemetry.json
OPENAI_API_KEY=
ANTHROPIC_API_KEY=
GITHUB_TOKEN=
CP8_ENABLED=true
CP8_MINING=false
CP8_DIFFICULTY=4
ENVFILE
    echo "📝 .env created — EDIT BEFORE RESTART"
    chown "$USER:$USER" .env
    chmod 600 .env
fi

# ─── Create log dir ────────────────────────────────────────
mkdir -p /var/log/asin-hhc-bridge
chown "$USER:$USER" /var/log/asin-hhc-bridge

# ─── systemd service ─────────────────────────────────────────
cat > /etc/systemd/system/asin-cp8-bridge.service << EOF
[Unit]
Description=ASIN-HHC CP8 + Harmonic Bridge v2.2-H
After=network-online.target
Wants=network-online.target

[Service]
Type=simple
User=$USER
Group=$USER
WorkingDirectory=$BRIDGE_DIR
Environment=PYTHONUNBUFFERED=1
EnvironmentFile=$BRIDGE_DIR/.env
ExecStartPre=/usr/bin/install -d -o $USER -g $USER -m 755 /var/log/asin-hhc-bridge
ExecStartPre=/usr/bin/rm -f /dev/shm/bridge_telemetry.json
ExecStart=$BRIDGE_DIR/venv/bin/python $BRIDGE_DIR/$BRIDGE_FILE --run
ExecReload=/bin/kill -HUP $MAINPID
KillMode=mixed
KillSignal=SIGINT
TimeoutStopSec=30
Restart=always
RestartSec=10
StartLimitIntervalSec=60
StartLimitBurst=3
LimitNOFILE=65535
MemoryMax=1G
CPUQuota=200%

[Install]
WantedBy=multi-user.target
EOF

# ─── Validation ────────────────────────────────────────────
echo ""
echo "🧪 Running validation..."
set +e
venv/bin/python "$BRIDGE_FILE" --cp8-status > /dev/null 2>&1
if [ $? -ne 0 ]; then
    echo "⚠️  Bridge status check failed — check dependencies"
fi
set -e

# ─── Start daemon ──────────────────────────────────────────
echo ""
echo "🚀 Starting daemon..."
systemctl daemon-reload
systemctl enable asin-cp8-bridge
systemctl restart asin-cp8-bridge
sleep 2

if systemctl is-active --quiet asin-cp8-bridge; then
    echo "✅ Daemon ACTIVE"
else
    echo "⚠️  Check: systemctl status asin-cp8-bridge"
fi

echo ""
echo "═══════════════════════════════════════════════════════════════"
echo "  ✅ DEPLOYED"
echo "═══════════════════════════════════════════════════════════════"
echo ""
echo "  Service:  systemctl status asin-cp8-bridge"
echo "  Logs:     tail -f /var/log/asin-hhc-bridge/bridge.log"
echo "  Telemetry: cat /dev/shm/bridge_telemetry.json"
echo "  State:    cat /opt/asin-hhc-bridge/lattice_state.json"
echo "  Harmonic: python3 harmonic_algebra.py --context"
echo ""
echo "  SHA-256:"
echo "    bridge:    $(sha256sum $BRIDGE_FILE | awk '{print $1}')"
echo "    harmonic:  $(sha256sum $HARMONIC_FILE | awk '{print $1}')"
echo "═══════════════════════════════════════════════════════════════"
