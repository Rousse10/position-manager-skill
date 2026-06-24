#!/bin/bash
#
# position-manager-skill — Custom Install (Interactive)
# Full menu: choose location, skip core skill, configure paths.
#

set -euo pipefail

SKILL_NAME="position-manager-skill"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo "📦 position-manager-skill — Custom Install"
echo "========================================="
echo ""

# 1. Choose install location
echo "Where do you want to install the skill?"
echo "  1) Personal (~/.claude/skills/)"
echo "  2) Project (./.claude/skills/)"
echo "  3) Custom path"
read -rp "Choice [1-3]: " loc_choice

case "${loc_choice}" in
  1) TARGET_DIR="${HOME}/.claude/skills/${SKILL_NAME}" ;;
  2) TARGET_DIR=".claude/skills/${SKILL_NAME}" ;;
  3)
    read -rp "Enter custom path: " custom_path
    TARGET_DIR="${custom_path}/${SKILL_NAME}"
    ;;
  *)
    echo "Invalid choice. Defaulting to personal."
    TARGET_DIR="${HOME}/.claude/skills/${SKILL_NAME}"
    ;;
esac

mkdir -p "${TARGET_DIR}"

# 2. Install files
echo ""
echo "📋 Installing files to ${TARGET_DIR}..."

cp -r "${SCRIPT_DIR}/skill" "${TARGET_DIR}/"
cp -r "${SCRIPT_DIR}/agents" "${TARGET_DIR}/"
cp -r "${SCRIPT_DIR}/commands" "${TARGET_DIR}/"

if [ -d "${SCRIPT_DIR}/references" ]; then
  cp -r "${SCRIPT_DIR}/references" "${TARGET_DIR}/"
fi

cp -r "${SCRIPT_DIR}/scripts" "${TARGET_DIR}/"
cp "${SCRIPT_DIR}/SKILL.md" "${TARGET_DIR}/"
cp "${SCRIPT_DIR}/CLAUDE.md" "${TARGET_DIR}/"
cp "${SCRIPT_DIR}/README.md" "${TARGET_DIR}/"
cp "${SCRIPT_DIR}/LICENSE" "${TARGET_DIR}/"

chmod +x "${TARGET_DIR}/scripts/"*.py 2>/dev/null || true

echo "✅ Files installed."

# 3. Symlink for Claude Code discovery
read -rp $'\nCreate symlink in ~/.claude/skills/? [Y/n]: ' symlink_choice
if [[ "${symlink_choice}" =~ ^[Yy]?$ ]]; then
  mkdir -p "${HOME}/.claude/skills"
  ln -sf "${TARGET_DIR}" "${HOME}/.claude/skills/${SKILL_NAME}"
  echo "✅ Symlink created."
fi

echo ""
echo "🎉 Done! Position Manager Skill installed."
echo ""
echo "Next: export RPC_ENDPOINT='https://your-rpc.com'"
echo "       export POSITION_MANAGER_WALLETS='wallet1,wallet2'"
echo ""
