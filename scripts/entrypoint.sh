#!/usr/bin/env bash
# Démarrage du conteneur : récupère les prix, les rafraîchit régulièrement, puis lance l'appli.
set -euo pipefail

INTERVALLE="${REFRESH_INTERVAL:-3600}"  # secondes entre deux mises à jour (3600 = 1 heure)

# 1) Premier téléchargement (si ça échoue, on garde les données déjà présentes)
./scripts/fetch_prices.sh || echo "Premier téléchargement raté, nouvel essai plus tard." >&2

# 2) Mise à jour en tâche de fond, toutes les INTERVALLE secondes
while true; do
    sleep "$INTERVALLE"
    ./scripts/fetch_prices.sh || true
done &

# 3) L'appli Streamlit, accessible depuis l'extérieur du conteneur
exec streamlit run src/projet_ic/main.py \
    --server.address=0.0.0.0 --server.port=8501 --server.headless=true