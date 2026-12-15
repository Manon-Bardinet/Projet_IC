#!/usr/bin/env bash
# Lance l'application (en local ou dans Docker) et met à jour les prix en arrière-plan.
set -uo pipefail

cd "$(dirname "$0")" || exit 1

INTERVALLE="${REFRESH_INTERVAL:-3600}"   # secondes entre deux mises à jour (3600 = 1 h)
PORT="${PORT:-8501}"
mkdir -p log data

# Streamlit installé dans .venv (par install.sh en local, par le Dockerfile dans Docker)
STREAMLIT=".venv/bin/streamlit"
if [ ! -x "$STREAMLIT" ]; then
    STREAMLIT=".venv/Scripts/streamlit"   # Windows (Git Bash)
fi
if [ ! -x "$STREAMLIT" ]; then
    echo "Lancez d'abord ./install.sh"
    exit 1
fi

# Pas encore de données : on attend le premier téléchargement
if [ ! -s data/stations.json ]; then
    ./scripts/collect.sh || echo "Premier téléchargement raté, nouvel essai plus tard." >&2
fi

# Mise à jour des prix en boucle, en arrière-plan
while true; do
    sleep "$INTERVALLE"
    ./scripts/collect.sh || true
done &
PID_MAJ=$!

# Ctrl+C arrête aussi la boucle de mise à jour
trap 'kill "$PID_MAJ" 2> /dev/null' EXIT

echo "Application disponible sur http://localhost:$PORT"
"$STREAMLIT" run src/projet_ic/main.py --server.port="$PORT" 2>&1 | tee -a log/webapp.log