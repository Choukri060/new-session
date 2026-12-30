#!/usr/bin/env bash
# Creates a minimal EMPTY MathSpace workspace if none exists (never overwrites anything).
# Usage: bootstrap-workspace.sh <repo-path>
set -eu
R="${1:?repo path}"
mkdir -p "$R/docs/mathspace-control/tasks" "$R/docs/mathspace-control/goals"
[ -f "$R/index.html" ] || printf '<!doctype html><meta charset="utf-8"><title>MathSpace (espace vide)</title><p>Espace de travail vide créé par Studio. Ajoutez/clonez votre dépôt MathSpace ici ou enregistrez un projet dans /projects.</p>\n' > "$R/index.html"
if command -v git >/dev/null 2>&1 && [ ! -d "$R/.git" ]; then
  git -C "$R" init -q && git -C "$R" add -A && git -C "$R" -c user.email=studio@local -c user.name=Studio commit -qm "workspace vide" || true
fi
