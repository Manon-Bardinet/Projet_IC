#!/usr/bin/env bash
# Télécharge les prix des carburants (flux instantané v2) depuis data.economie.gouv.fr
set -euo pipefail

API_URL="https://data.economie.gouv.fr/api/explore/v2.1/catalog/datasets/prix-des-carburants-en-france-flux-instantane-v2/exports/json"

# Dossier du projet = dossier parent de scripts/
PROJECT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
DATA_DIR="${DATA_DIR:-$PROJECT_DIR/data}"

# Journal : un fichier par exécution dans log/
LOG_DIR="${LOG_DIR:-$PROJECT_DIR/log}"
mkdir -p "$LOG_DIR"
LOG_FILE="$LOG_DIR/fetch_$(date +%Y-%m-%d_%H-%M-%S).log"
exec > >(tee -a "$LOG_FILE") 2>&1
echo "[$(date '+%Y-%m-%d %H:%M:%S')] Début du téléchargement"

# Supprime les journaux de plus de 7 jours
find "$LOG_DIR" -name 'fetch_*.log' -mtime +7 -delete
OUTPUT_FILE="$DATA_DIR/stations.json"
TMP_FILE="$OUTPUT_FILE.tmp"

mkdir -p "$DATA_DIR"

if curl --fail --silent --show-error --location --compressed \
        --retry 3 --retry-delay 5 --max-time 120 \
        --output "$TMP_FILE" "$API_URL"; then
    mv "$TMP_FILE" "$OUTPUT_FILE"
    echo "OK : données enregistrées dans $OUTPUT_FILE"
else
    rm -f "$TMP_FILE"
    echo "Erreur : impossible de joindre l'API" >&2
    exit 1
fi