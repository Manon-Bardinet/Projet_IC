#!/usr/bin/env bash
# Usage : ./scripts/geocode.sh "Tours"  -> affiche la réponse JSON de l'API de géocodage de l'IGN
set -euo pipefail

if [ $# -ne 1 ]; then
    echo "Usage : $0 \"ville ou code postal\"" >&2
    exit 1
fi

curl --fail --silent --show-error --compressed --max-time 10 --get \
    --data-urlencode "q=$1" \
    --data "type=municipality" \
    --data "limit=1" \
    "https://data.geopf.fr/geocodage/search"
    