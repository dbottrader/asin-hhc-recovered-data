#!/bin/bash
# Quick validation for ASIN-HHC ↔ CP8 Bridge v2.1
# Run after deploy.sh to verify everything is wired correctly

cd "${HOME}/asin-hhc-bridge"
source venv/bin/activate

echo "═══════════════════════════════════════════════════════════════"
echo "  🧪 BRIDGE v2.1 VALIDATION SUITE"
echo "═══════════════════════════════════════════════════════════════"
echo ""

# Test 1: Python environment
echo "[1/6] Python environment..."
python3 -c "import sys; assert sys.version_info >= (3, 10); print('  ✅ Python ' + sys.version.split()[0])"

# Test 2: Bridge file integrity
echo "[2/6] Bridge file integrity..."
EXPECTED_HASH="547b201b8bce6863f79ce07c8f85de8dfac4917b8040843835573693d3138dc6"
ACTUAL_HASH=$(sha256sum unified_bridge_v2.1.py | awk '{print $1}')
if [ "$ACTUAL_HASH" = "$EXPECTED_HASH" ]; then
    echo "  ✅ SHA-256 verified"
else
    echo "  ⚠️  Hash mismatch (expected: $EXPECTED_HASH, got: $ACTUAL_HASH)"
fi

# Test 3: CP8 kernel initialization
echo "[3/6] CP8 kernel init..."
python3 unified_bridge_v2.1.py --cp8-status > /dev/null 2>&1 && echo "  ✅ CP8 kernel loads" || echo "  ❌ CP8 kernel failed"

# Test 4: Single cycle execution
echo "[4/6] Single cycle execution..."
python3 unified_bridge_v2.1.py --cycle > /dev/null 2>&1 && echo "  ✅ Cycle executes" || echo "  ❌ Cycle failed"

# Test 5: State file persistence
echo "[5/6] State persistence..."
if [ -f "lattice_state.json" ]; then
    CYCLES=$(python3 -c "import json; d=json.load(open('lattice_state.json')); print(d.get('cycle_count', 0))")
    echo "  ✅ State file exists ($CYCLES cycles recorded)"
else
    echo "  ❌ State file missing"
fi

# Test 6: systemd service
echo "[6/6] systemd service..."
if systemctl is-active --quiet asin-cp8-bridge 2>/dev/null; then
    echo "  ✅ Daemon running"
else
    echo "  ⚠️  Daemon not active (run ./deploy.sh to start)"
fi

echo ""
echo "═══════════════════════════════════════════════════════════════"
echo "  VALIDATION COMPLETE"
echo "═══════════════════════════════════════════════════════════════"
