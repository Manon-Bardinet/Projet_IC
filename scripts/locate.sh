#!/usr/bin/env bash

# Ce script permet de transformer un lieu (adresse, ville ou code postal) en coordonnées GPS, grâce à l'API de géocodage de l'IGN.
# Il vérifie d'abord qu'un seul lieu lui a été fourni, sinon il affiche son mode d'emploi et s'arrête.
# Si le lieu est un code postal, il précise à l'API qu'il cherche une commune, pour éviter de tomber sur une rue.
# Il interroge ensuite l'API en ne demandant que le résultat le plus pertinent, et abandonne au bout de 10 secondes sans réponse.
# La réponse, au format JSON, est affichée puis exploitée par geo.py.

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