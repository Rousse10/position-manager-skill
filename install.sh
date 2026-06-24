#!/bin/bash
#
# position-manager-skill — Standard Install
# Non-interactive, all defaults.
#

set -euo pipefail

SKILL_NAME="position-manager-skill"
DEFAULT_TARGET="${HOME}/.claude/skills/${SKILL_NAME}"
CLAUDE_DIR="${HOME}/.claude"

echo "📦 Installing position-manager-skill..."

# 1. Create target directory
mkdir -p "${DEFAULT_TARGET}"

# 2. Copy files (excluding install scripts themselves from the copy)
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cp -r "${SCRIPT_DIR}/skill" "${DEFAULT_TARGET}/"
cp -r "${SCRIPT_DIR}/agents" "${DEFAULT_TARGET}/"
cp -r "${SCRIPT_DIR}/commands" "${DEFAULT_TARGET}/"
cp -r "${SCRIPT_DIR}/references" "${DEFAULT_TARGET}/"
cp -r "${SCRIPT_DIR}/scripts" "${DEFAULT_TARGET}/"
cp "${SCRIPT_DIR}/SKILL.md" "${DEFAULT_TARGET}/"
cp "${SCRIPT_DIR}/CLAUDE.md" "${DEFAULT_TARGET}/"
cp "${SCRIPT_DIR}/README.md" "${DEFAULT_TARGET}/"
cp "${SCRIPT_DIR}/LICENSE" "${DEFAULT_TARGET}/"

# 3. Make scripts executable
chmod +x "${DEFAULT_TARGET}/scripts/"*.py 2>/dev/null || true

# 4. Symlink SKILL.md for discovery (optional)
mkdir -p "${CLAUDE_DIR}/skills"
if [ ! -L "${CLAUDE_DIR}/skills/${SKILL_NAME}" ]; then
  ln -sf "${DEFAULT_TARGET}" "${CLAUDE_DIR}/skills/${SKILL_NAME}"
fi

echo ""
echo "✅ Installed to: ${DEFAULT_TARGET}"
echo ""
echo "Next steps:"
echo "  1. Set your RPC endpoint: export RPC_ENDPOINT='https://your-rpc.com'"
echo "  2. Set tracked wallets: export POSITION_MANAGER_WALLETS='wallet1,wallet2'"
echo "  3. Try: @positions scan <wallet>"
echo ""
