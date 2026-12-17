#!/usr/bin/env bash
# Copie les démos jouables depuis les cases (données d'exemple uniquement). À relancer après une mise à jour d'une case.
set -euo pipefail
ICI="$(cd "$(dirname "$0")/.." && pwd)"
( cd "$ICI/../../01-tournee-du-traineau" && python3 outils/construire_app.py --autonome >/dev/null )
cp "$ICI/../../01-tournee-du-traineau/dist/flotte-autonome.html" "$ICI/demos/tournee.html"
echo "démos importées"
