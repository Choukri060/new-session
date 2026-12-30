#!/usr/bin/env bash
# Runs INSIDE proot Ubuntu (full mode): starts Ollama (if present) and the Command Center.
export MATHSPACE_PHONE=1 PYTHONUTF8=1
REPO="${MATHSPACE_REPO:-/root/MathSpace/mathspace-next}"
bash /opt/mathspace/bootstrap-workspace.sh "$REPO"
if command -v ollama >/dev/null && ! pgrep -f "ollama serve" >/dev/null; then (ollama serve >/tmp/ollama.log 2>&1 &); fi
trap 'pkill -f "ollama serve" 2>/dev/null' EXIT
cd /opt/mathspace
PY="$(ls /opt/mathspace/MathSpace-AI-Command-Center-V*.py | sort -V | tail -1)"
exec python3 "$PY" --repo "$REPO" --no-browser --port "${MATHSPACE_PORT:-8767}"
