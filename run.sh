#!/usr/bin/env bash
# Lance l'application sans Docker et met à jour les prix en arrière-plan.
set -euo pipefail

cd "$(dirname "$0")"

INTERVALLE="${REFRESH_INTERVAL:-3600}"
PORT="${PORT:-8501}"

if [ ! -d .venv ]; then
    echo "Lancez d'abord ./install.sh"
    exit 1
fi

# Mise à jour des prix toutes les heures, en arrière-plan
while true; do
    sleep "$INTERVALLE"
    ./scripts/fetch_prices.sh || true
done &
PID_MAJ=$!

# Arrête la boucle de mise à jour quand on quitte (Ctrl+C)
trap 'kill "$PID_MAJ" 2> /dev/null' EXIT

echo "Application disponible sur http://localhost:$PORT"
mkdir -p log
uv run streamlit run src/projet_ic/main.py --server.port="$PORT" 2>&1 | tee -a log/webapp.log