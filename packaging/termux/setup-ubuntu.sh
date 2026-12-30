#!/usr/bin/env bash
# Runs INSIDE proot-distro Ubuntu (arm64, glibc). Installs everything MathSpace Command Center uses.
# Mobile LIGHT by default: git, Python, OpenCV/Pillow/SymPy, Tesseract (ara/fra/eng), adb, Node + Claude/Codex/OpenCode CLIs.
# Optional: MS_OLLAMA=1 (local models, CPU) · MS_MODEL=<ollama model> (implies MS_OLLAMA) · MS_BROWSER=1 (Chromium for site capture)
#           MS_HEAVY=1 (Docling + PaddleOCR, several GB) · MS_REPO_URL=<git url>
set -uo pipefail
export DEBIAN_FRONTEND=noninteractive
OK=(); FAIL=()
step(){ echo; echo "=== $* ==="; }
try(){ local name="$1"; shift; if "$@"; then OK+=("$name"); else FAIL+=("$name"); echo "!! échec/فشل: $name"; fi; }

step "apt (proot fix + base packages)"
mkdir -p /etc/apt/apt.conf.d && echo 'APT::Sandbox::User "root";' > /etc/apt/apt.conf.d/99proot
apt-get update || { echo "apt update failed"; exit 1; }
try apt-base apt-get install -y --no-install-recommends \
  python3 python3-venv python3-pip python3-dev git curl ca-certificates gnupg build-essential xz-utils zstd unzip \
  tesseract-ocr tesseract-ocr-ara tesseract-ocr-fra tesseract-ocr-eng \
  android-tools-adb poppler-utils libglib2.0-0 procps

step "Node.js 22 (for Claude Code / Codex / OpenCode CLIs)"
if ! command -v node >/dev/null || [ "$(node -p 'process.versions.node.split(".")[0]')" -lt 20 ]; then
  try nodejs bash -c 'curl -fsSL https://deb.nodesource.com/setup_22.x | bash - && apt-get install -y nodejs'
else OK+=(nodejs); fi

step "AI command-line tools"
try claude-code npm install -g @anthropic-ai/claude-code
try codex       npm install -g @openai/codex
try opencode    npm install -g opencode-ai

step "Ollama (optional)"
if [ "${MS_OLLAMA:-0}" != "1" ] && [ -z "${MS_MODEL:-}" ]; then echo "skipped (Mobile Light). Use --ollama or --model=<name>."
elif ! command -v ollama >/dev/null; then
  try ollama bash -c 'curl -fL https://ollama.com/download/ollama-linux-arm64.tar.zst | zstd -d | tar -x -C /usr/local || curl -fL https://ollama.com/download/ollama-linux-arm64.tgz | tar -xz -C /usr/local'
else OK+=(ollama); fi

step "Workspace + Python environments (names expected by Command Center)"
mkdir -p /root/MathSpace && cd /root/MathSpace
if [ ! -x venv-math-test/bin/python ]; then python3 -m venv venv-math-test; fi
try math-venv venv-math-test/bin/pip install -q --upgrade pip sympy numpy pillow opencv-python-headless qrcode
if [ "${MS_BROWSER:-0}" = "1" ]; then
  try playwright venv-math-test/bin/pip install -q playwright
  try chromium  bash -c 'venv-math-test/bin/python -m playwright install-deps chromium && venv-math-test/bin/python -m playwright install chromium'
fi

if [ "${MS_HEAVY:-0}" = "1" ]; then
  step "Docling (heavy: PyTorch CPU)"
  [ -x venv-docling/bin/python ] || python3 -m venv venv-docling
  try docling venv-docling/bin/pip install -q --upgrade pip docling --extra-index-url https://download.pytorch.org/whl/cpu
  step "PaddleOCR (heavy)"
  [ -x venv-paddle/bin/python ] || python3 -m venv venv-paddle
  try paddleocr venv-paddle/bin/pip install -q --upgrade pip paddlepaddle paddleocr opencv-python-headless pillow numpy
fi

step "Project repository"
if [ -n "${MS_REPO_URL:-}" ] && [ ! -d /root/MathSpace/mathspace-next/.git ]; then
  try repo git clone "$MS_REPO_URL" /root/MathSpace/mathspace-next
fi

if [ -n "${MS_MODEL:-}" ] && command -v ollama >/dev/null; then
  step "Ollama model: $MS_MODEL"
  (ollama serve >/tmp/ollama.log 2>&1 &) ; sleep 6
  try model ollama pull "$MS_MODEL"
  pkill -f "ollama serve" || true
fi

step "Verification"
for c in python3 node npm claude codex opencode ollama tesseract adb git; do
  if command -v $c >/dev/null; then printf "  %-10s OK  %s\n" $c "$($c --version 2>&1 | head -1)"; else printf "  %-10s MISSING\n" $c; fi
done
/root/MathSpace/venv-math-test/bin/python - <<'PY' 2>&1 | sed 's/^/  /'
import cv2, numpy, PIL, sympy; print('opencv',cv2.__version__,'| numpy',numpy.__version__,'| pillow',PIL.__version__,'| sympy',sympy.__version__)
PY
echo; echo "OK: ${OK[*]:-none}"; echo "FAILED: ${FAIL[*]:-none}"
