#!/data/data/com.termux/files/usr/bin/bash
# MathSpace Studio — installer for Android / Termux.
#   bash install-termux.sh                 QUICK: Studio runs directly in Termux (Python only, ~2 min). No AI CLIs.
#   bash install-termux.sh --full [opts]   QUICK + Ubuntu(proot) with git/OpenCV/Tesseract/adb/Node + Claude/Codex/OpenCode CLIs
#        opts: --ollama  --model=qwen2.5:1.5b  --browser  --heavy  --repo=<git-url>
set -euo pipefail
FULL=0; FLAGS=()
for a in "$@"; do case "$a" in --full) FULL=1;; --ollama|--browser|--heavy|--model=*|--repo=*) FLAGS+=("$a");; *) echo "option inconnue: $a"; exit 1;; esac; done
HERE="$(cd "$(dirname "$0")" && pwd)"
PREFIX="${PREFIX:-/data/data/com.termux/files/usr}"
APP="$HOME/mathspace"; WS="$HOME/MathSpace/mathspace-next"
PYF="$(ls "$HERE"/MathSpace-AI-Command-Center-V*.py 2>/dev/null | sort -V | tail -1 || true)"
[ -n "$PYF" ] || { echo "Placez install-termux.sh à côté de MathSpace-AI-Command-Center-V*.py"; exit 1; }

echo "== 1/3 Paquets Termux =="
pkg update -y
pkg install -y python git curl termux-api
command -v termux-wake-lock >/dev/null 2>&1 || echo "(!) Installez aussi l'application « Termux:API » (F-Droid) pour le wake-lock et l'ouverture automatique du navigateur."

echo "== 2/3 Application =="
mkdir -p "$APP" "$PREFIX/bin"
cp "$PYF" "$HERE/bootstrap-workspace.sh" "$APP/"
[ -f "$HERE/setup-ubuntu.sh" ] && cp "$HERE/setup-ubuntu.sh" "$HERE/run.sh" "$APP/" || true
chmod +x "$APP"/*.sh
[ -d "$HERE/selftest" ] && { rm -rf "$APP/selftest"; cp -r "$HERE/selftest" "$APP/selftest"; } || true
bash "$APP/bootstrap-workspace.sh" "$WS"

echo "== 3/3 Commandes =="
cat > "$PREFIX/bin/mathspace-start" <<'L1'
#!/data/data/com.termux/files/usr/bin/bash
APP="$HOME/mathspace"; REPO="${MATHSPACE_REPO:-$HOME/MathSpace/mathspace-next}"; PORT="${MATHSPACE_PORT:-8767}"
PYF="$(ls "$APP"/MathSpace-AI-Command-Center-V*.py | sort -V | tail -1)"
termux-wake-lock 2>/dev/null || true
bash "$APP/bootstrap-workspace.sh" "$REPO"
( sleep 6; termux-open-url "http://127.0.0.1:$PORT/" 2>/dev/null || true ) &
echo "Studio: http://127.0.0.1:$PORT/   (menu « Studio+ » = CONT, agents, isolation, aperçu · Projets: /projects)   Ctrl+C pour arrêter."
MATHSPACE_PHONE=1 PYTHONUTF8=1 exec python "$PYF" --repo "$REPO" --no-browser --port "$PORT"
L1
cat > "$PREFIX/bin/mathspace-stop" <<'L2'
#!/data/data/com.termux/files/usr/bin/bash
pkill -f MathSpace-AI-Command-Center && echo "arrêté" || echo "rien à arrêter"; termux-wake-unlock 2>/dev/null || true
L2
cat > "$PREFIX/bin/mathspace-doctor" <<'L3'
#!/data/data/com.termux/files/usr/bin/bash
PORT="${MATHSPACE_PORT:-8767}"
echo "python: $(python --version 2>&1)"; echo "git: $(git --version 2>&1)"
echo "fichiers: $(ls "$HOME"/mathspace/MathSpace-AI-Command-Center-V*.py 2>/dev/null | tail -1)"
echo "espace de travail: $HOME/MathSpace/mathspace-next -> $( [ -f "$HOME/MathSpace/mathspace-next/index.html" ] && echo OK || echo MANQUANT )"
python - "$PORT" <<'PY'
import sys,urllib.request
p=sys.argv[1]
try:
    r=urllib.request.urlopen(f'http://127.0.0.1:{p}/studio',timeout=3);print('serveur:',r.status,'sur le port',p)
except Exception as e:print('serveur: ARRÊTÉ ou injoignable (',e,')')
PY
for c in claude codex opencode ollama; do command -v $c >/dev/null 2>&1 && echo "$c: présent dans Termux" || echo "$c: absent de Termux (mode --full: dans Ubuntu via mathspace-shell)"; done
L3
cat > "$PREFIX/bin/mathspace-selftest" <<'L6'
#!/data/data/com.termux/files/usr/bin/bash
# Teste automatiquement toutes les routes (instance isolée, aucune donnée réelle touchée). Rapport: ~/selftest-report/api-report.md
python "$HOME/mathspace/selftest/selftest_api.py" --out "$HOME/selftest-report" && echo && cat "$HOME/selftest-report/api-report.md" | head -60
L6
chmod +x "$PREFIX"/bin/mathspace-{start,stop,doctor,selftest}

if [ "$FULL" = 1 ]; then
  echo "== Mode complet: Ubuntu (proot) + outils IA (10 à 40 min) =="
  pkg install -y proot-distro
  # Indépendant de l'emplacement interne de proot-distro: on LIE le dossier de l'application dans Ubuntu (/opt/mathspace).
  PD="proot-distro login ubuntu --bind $APP:/opt/mathspace"
  if ! proot-distro login ubuntu -- true >/dev/null 2>&1; then proot-distro install ubuntu; fi
  $PD -- test -f /opt/mathspace/setup-ubuntu.sh || { echo "ERREUR: le dossier $APP n'est pas visible dans Ubuntu (option --bind). Mettez à jour proot-distro: pkg upgrade proot-distro"; exit 1; }
  H=0; O=0; B=0; M=""; R=""
  for f in "${FLAGS[@]:-}"; do case "$f" in --heavy) H=1;; --ollama) O=1;; --browser) B=1;; --model=*) M="${f#*=}";; --repo=*) R="${f#*=}";; esac; done
  $PD -- env MS_HEAVY="$H" MS_OLLAMA="$O" MS_BROWSER="$B" MS_MODEL="$M" MS_REPO_URL="$R" bash /opt/mathspace/setup-ubuntu.sh
  cat > "$PREFIX/bin/mathspace-start-full" <<'L4'
#!/data/data/com.termux/files/usr/bin/bash
PORT="${MATHSPACE_PORT:-8767}"; termux-wake-lock 2>/dev/null || true
( sleep 8; termux-open-url "http://127.0.0.1:$PORT/" 2>/dev/null || true ) &
exec proot-distro login ubuntu --shared-tmp --bind "$HOME/mathspace:/opt/mathspace" -- env MATHSPACE_PORT="$PORT" bash /opt/mathspace/run.sh
L4
  cat > "$PREFIX/bin/mathspace-shell" <<'L5'
#!/data/data/com.termux/files/usr/bin/bash
# Shell Ubuntu: lancez `claude`, `codex login`, `opencode auth login`, `ollama pull <modèle>`
exec proot-distro login ubuntu --shared-tmp --bind "$HOME/mathspace:/opt/mathspace" -- env MATHSPACE_PHONE=1 bash -l
L5
  chmod +x "$PREFIX"/bin/mathspace-{start-full,shell}
  echo "Mode complet prêt: mathspace-shell (connexion aux IA) puis mathspace-start-full"
fi
echo; echo "Terminé. Lancer:  mathspace-start   (puis ouvrir http://127.0.0.1:8767/ dans Chrome)"
