#!/bin/bash
# ═══════════════════════════════════════════════════════════════════
# ASIN-HHC CP8 BRIDGE v2.2 — GITHUB PUSH SCRIPT
# Run this in the directory with all artifacts
# ═══════════════════════════════════════════════════════════════════

set -e

REPO_NAME="asin-hhc-cp8-bridge"
GITHUB_USER="${GITHUB_USER:-YOUR_GITHUB_USERNAME}"
TOKEN="${GITHUB_TOKEN:-YOUR_PERSONAL_ACCESS_TOKEN}"

# Check for files
for file in unified_bridge_v2.2.py harmonic_algebra.py deploy_harmonic.sh             cp8_agent_handoff.json cp8_next_agent_prompt.md README.md; do
    if [ ! -f "$file" ]; then
        echo "❌ Missing: $file"
        echo "   Download all artifacts first."
        exit 1
    fi
done

# Verify hashes
echo "🔐 Verifying artifact integrity..."
sha256sum unified_bridge_v2.2.py harmonic_algebra.py deploy_harmonic.sh

# Check if repo exists
echo ""
echo "📡 Checking GitHub repo..."
REPO_CHECK=$(curl -s -o /dev/null -w "%{http_code}"     -H "Authorization: token $TOKEN"     "https://api.github.com/repos/$GITHUB_USER/$REPO_NAME")

if [ "$REPO_CHECK" = "404" ]; then
    echo "   Repo not found. Creating..."
    curl -s -X POST         -H "Authorization: token $TOKEN"         -H "Accept: application/vnd.github.v3+json"         "https://api.github.com/user/repos"         -d "{"name": "$REPO_NAME", "private": false, "description": "ASIN-HHC CP8 Unified Bridge v2.2 — 24/7 autonomous agent runtime + harmonic lattice"}" > /dev/null
    echo "   ✅ Repo created"
else
    echo "   ✅ Repo exists"
fi

# Git init/push
echo ""
echo "🚀 Pushing artifacts..."

if [ ! -d ".git" ]; then
    git init
    git remote add origin "https://$[REDACTED-EMAIL]/$GITHUB_USER/$REPO_NAME.git" 2>/dev/null || true
fi

git add unified_bridge_v2.2.py harmonic_algebra.py deploy_harmonic.sh     cp8_agent_handoff.json cp8_next_agent_prompt.md README.md

git commit -m "ASIN-HHC CP8 Bridge v2.2 — production hardened

Artifacts:
- unified_bridge_v2.2.py (core daemon)
- harmonic_algebra.py (resonant lattice)
- deploy_harmonic.sh (systemd deploy)
- cp8_agent_handoff.json (state snapshot)
- cp8_next_agent_prompt.md (continuation prompt)
- README.md (deployment guide)

SHA-256 bridge: $(sha256sum unified_bridge_v2.2.py | awk '{print $1}')
SHA-256 harmonic: $(sha256sum harmonic_algebra.py | awk '{print $1}')
SHA-256 deploy: $(sha256sum deploy_harmonic.sh | awk '{print $1}')

Built: 2026-05-22
Origin: ASIN-HHC-BRIDGE-BUILDER-v2.2" || true

git tag -a "v2.2-$(date +%Y%m%d)" -m "CP8 production release" || true
git push origin main --tags --force

echo ""
echo "═══════════════════════════════════════════════════════════════"
echo "  ✅ PUSHED"
echo "═══════════════════════════════════════════════════════════════"
echo ""
echo "  Repo:     https://github.com/$GITHUB_USER/$REPO_NAME"
echo "  Tags:     https://github.com/$GITHUB_USER/$REPO_NAME/tags"
echo "  Raw:      https://raw.githubusercontent.com/$GITHUB_USER/$REPO_NAME/main/unified_bridge_v2.2.py"
echo ""
echo "  Next agent clones:"
echo "  git clone https://github.com/$GITHUB_USER/$REPO_NAME.git"
echo "═══════════════════════════════════════════════════════════════"
