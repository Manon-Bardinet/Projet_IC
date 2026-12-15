#!/usr/bin/env bash

# Ce script récupère les prix des carburants de toutes les stations de France, à partir de l'API du ministère de l'Économie.
# À chaque lancement, il garde une trace de son exécution dans un fichier daté, rangé dans le dossier log/, et supprime au passage les logs de plus d'une semaine.
# Il lance ensuite le téléchargement des données. Si celui-ci échoue, on retente le téléchargement jusqu'à 3 fois.
# Une fois les données téléchargées, plutôt que d'écraser directement les anciennes données, elles sont d'abord enregistrées dans un fichier temporaire afin de vérifier que ce fichier n'est pas vide et bien au format JSON.
# Si le fichier est jugé valide, alors il remplace l'ancien (data/stations.json).
# En cas de problèmes (téléchargement impossible, fichier temporaire vide...), les anciennes données sont conservées pour que l'application continue de fonctionner avec celles-ci.

# Télécharge les prix des carburants depuis data.economie.gouv.fr
set -euo pipefail

API_URL="https://data.economie.gouv.fr/api/explore/v2.1/catalog/datasets/prix-des-carburants-en-france-flux-instantane-v2/exports/json"

# Dossier du projet = dossier parent de scripts/
PROJECT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
DATA_DIR="${DATA_DIR:-$PROJECT_DIR/data}"

# Journal : un fichier par exécution dans log/
LOG_DIR="${LOG_DIR:-$PROJECT_DIR/log}"
mkdir -p "$LOG_DIR"
LOG_FILE="$LOG_DIR/collect_$(date +%Y-%m-%d_%H-%M-%S).log"
exec > >(tee -a "$LOG_FILE") 2>&1
echo "[$(date '+%Y-%m-%d %H:%M:%S')] Début du téléchargement"

# Supprime les journaux de plus de 7 jours
find "$LOG_DIR" -name 'collect_*.log' -mtime +7 -delete
OUTPUT_FILE="$DATA_DIR/stations.json"
TMP_FILE="$OUTPUT_FILE.tmp"

mkdir -p "$DATA_DIR"

if curl --fail --silent --show-error --location --compressed \
        --retry 3 --retry-delay 5 --max-time 120 \
        --output "$TMP_FILE" "$API_URL"; then
    # On vérifie que la réponse est bien une liste JSON non vide avant de remplacer l'ancien fichier
    if [ -s "$TMP_FILE" ] && [ "$(head -c 1 "$TMP_FILE")" = "[" ]; then
        mv "$TMP_FILE" "$OUTPUT_FILE"
    else
        rm -f "$TMP_FILE"
        echo "Erreur : réponse de l'API vide ou invalide, anciennes données conservées" >&2
        exit 1
    fi
    echo "OK : données enregistrées dans $OUTPUT_FILE"
else
    rm -f "$TMP_FILE"
    echo "Erreur : impossible de joindre l'API" >&2
    exit 1
fi