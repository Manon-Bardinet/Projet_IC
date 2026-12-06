#!/usr/bin/env bash
# Usage : ./scripts/geocode.sh "Tours"  -> affiche la réponse JSON de l'API de géocodage de l'IGN
# Accepte une adresse ("12 rue Nationale Tours"), une ville ("Tours") ou un code postal ("37000").
set -euo pipefail

if [ $# -ne 1 ]; then
    echo "Usage : $0 \"adresse, ville ou code postal\"" >&2
    exit 1
fi

# Un code postal seul (5 chiffres) : on demande la commune.
# Sinon, on laisse l'API trouver le meilleur résultat (adresse, rue ou commune).
FILTRES="limit=1"
if [[ "$1" =~ ^[0-9]{5}$ ]]; then
    FILTRES="limit=1&type=municipality"
fi

curl --fail --silent --show-error --compressed --max-time 10 --get \
    --data-urlencode "q=$1" \
    --data "$FILTRES" \
    "https://data.geopf.fr/geocodage/search"