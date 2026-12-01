#!/usr/bin/env bash
# Hatch your own RAPP brainstem.
#   bash install.sh <owner/your-private-repo> [memory-branch] [agents-branch]
# With a repo, your own agents/*_agent.py and soul.md are pulled from it on every hatch
# (from agents-branch, default: the repo's default branch). Memory syncs to memory-branch.
# Run without arguments for workspace memory (no account; carry it between cloud chats with a chat cartridge).
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
KERNEL="$HERE/plugins/hatch-brainstem/kernel"
DEST="${BRAINSTEM_HOME:-$HOME/brainstem}"
PORT="${PORT:-7071}"
command -v python3 >/dev/null || { echo "Needs python3 (3.9+)."; exit 1; }
command -v git >/dev/null || { echo "Needs git."; exit 1; }
ARGS=(--dest "$DEST" --port "$PORT" --start --force)
if [ "${1:-}" != "" ]; then ARGS+=(--sync "$1"); fi
if [ "${2:-}" != "" ]; then ARGS+=(--sync-branch "$2"); fi
if [ "${3:-}" != "" ]; then ARGS+=(--agents-branch "$3"); fi
python3 "$KERNEL/hatch.py" "${ARGS[@]}"
