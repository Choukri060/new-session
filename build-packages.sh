#!/usr/bin/env bash
# Builds the phone (Termux) and PC (Windows) ZIPs into ./dist from the sources in studio/ and packaging/.
set -euo pipefail
cd "$(dirname "$0")"; rm -rf dist; mkdir -p dist
PY="$(ls studio/MathSpace-AI-Command-Center-V*.py | sort -V | tail -1)"; V="$(basename "$PY" .py | sed 's/.*-V//')"
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
mkdir -p "$T/mathspace-termux/selftest" "$T/mathspace-windows/selftest"
cp "$PY" packaging/termux/* "$T/mathspace-termux/"; cp studio/selftest/{ms_selftest_lib.py,selftest_api.py,selftest_ui.py,README-AR.md} "$T/mathspace-termux/selftest/"
cp "$PY" packaging/windows/* "$T/mathspace-windows/"; cp studio/selftest/{ms_selftest_lib.py,selftest_api.py,selftest_ui.py,README-AR.md} "$T/mathspace-windows/selftest/"
(cd "$T" && zip -qr "$OLDPWD/dist/MathSpace-Termux-V$V.zip" mathspace-termux && zip -qr "$OLDPWD/dist/MathSpace-Windows-V$V.zip" mathspace-windows)
(cd dist && sha256sum *.zip | tee SHA256SUMS.txt)
