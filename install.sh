#!/usr/bin/env bash
# Installe l'application sans Docker (Linux, macOS, Windows avec Git Bash).
set -euo pipefail

cd "$(dirname "$0")"

for outil in curl uv; do
    if ! command -v "$outil" > /dev/null; then
        echo "Erreur : '$outil' n'est pas installé."
        [ "$outil" = uv ] && echo "Installation : https://docs.astral.sh/uv/getting-started/installation/"
        exit 1
    fi
done

echo "1/2 Installation des dépendances Python..."
uv sync --frozen

echo "2/2 Premier téléchargement des prix..."
./scripts/fetch_prices.sh

echo "Installation terminée. Lancez l'application avec : ./run.sh"