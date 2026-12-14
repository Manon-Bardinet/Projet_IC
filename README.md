# Comparateur de prix des carburants

Application web qui permet à chaque automobiliste de trouver le carburant le moins cher autour de lui et de comparer les stations-service.

## Lancer l'application en une commande

Prérequis : Docker (Docker Desktop sous Windows et Mac).

```bash
docker run -p 8501:8501 ghcr.io/manon-bardinet/projet_ic:latest
```

Puis ouvrir http://localhost:8501.

L'image est construite et publiée automatiquement par la CI à chaque push sur `main`, pour les processeurs Intel/AMD (amd64) et ARM (arm64 : Mac M1/M2/M3, Raspberry Pi).

## Lancer sans Docker

Prérequis : [uv](https://docs.astral.sh/uv/getting-started/installation/) et curl.

| Système | Terminal à utiliser | Commandes |
|---|---|---|
| Linux | Terminal | `./install.sh` puis `./run.sh` |
| macOS | Terminal | `./install.sh` puis `./run.sh` |
| Windows | Git Bash | `bash install.sh` puis `bash run.sh` |

L'application est alors disponible sur http://localhost:8501. Les prix sont mis à jour toutes les heures (modifiable avec la variable `REFRESH_INTERVAL`, en secondes) et le port peut être changé avec `PORT`, par exemple `PORT=8080 ./run.sh`.

## Fonctionnalités

- Recherche par adresse, ville ou code postal
- Choix du carburant (Gazole, SP95, SP98, E10, E85, GPLc) et du rayon de recherche
- Station la moins chère et la plus chère de France
- Liste des stations triée par prix ou par distance
- Carte interactive : points colorés selon le prix, fiche de la station au survol

## Lancer l'application (Docker)

Prérequis : Docker (Docker Desktop sous Windows et macOS, Docker Engine sous Linux).

```bash
git clone https://github.com/Manon-Bardinet/Projet_Ingenierie_de_Code.git
cd Projet_Ingenierie_de_Code
docker compose up --build
```

Puis ouvrir http://localhost:8501. Les prix sont téléchargés au démarrage, puis mis à jour toutes les heures (variable `REFRESH_INTERVAL` dans `docker-compose.yml`).

## Développement (uv)

```bash
uv sync                                  # installe l'environnement
./scripts/fetch_prices.sh                # télécharge les prix dans data/
uv run streamlit run src/projet_ic/main.py
uv run pytest                            # lance les tests
```

## Architecture

```
scripts/
  fetch_prices.sh    appel à l'API des prix des carburants (bash)
  geocode.sh         appel à l'API de géocodage de l'IGN (bash)
  entrypoint.sh      démarrage du conteneur : données, mise à jour, appli
src/projet_ic/
  data_loader.py     lecture et préparation des données
  geo.py             géocodage et calcul des distances
  composants.py      éléments d'interface et carte
  main.py            page Streamlit
  style.css          mise en forme
tests/               tests automatiques (pytest)
Dockerfile, docker-compose.yml
.github/workflows/   vérification automatique (tests + image amd64/arm64)
```

## Sources des données

- Prix : Prix des carburants en France, flux instantané v2 (data.economie.gouv.fr)
- Géocodage : API de géocodage de la Géoplateforme (IGN)
- Fond de carte : © contributeurs OpenStreetMap


## Comment ça marche

1. **Récupération des prix** : `scripts/fetch_prices.sh` télécharge le flux instantané des prix des carburants (data.economie.gouv.fr) dans `data/stations.json`. Le fichier est d'abord écrit dans un `.tmp`, puis remplacé seulement si le téléchargement a réussi : en cas de panne de l'API, on garde les dernières données.
2. **Mise à jour automatique** : le script est relancé toutes les heures en arrière-plan (`run.sh` sans Docker, `entrypoint.sh` dans Docker), car les prix changent en continu.
3. **Recherche d'un lieu** : `scripts/geocode.sh` interroge l'API de géocodage de l'IGN (Géoplateforme) pour transformer une adresse, une ville ou un code postal en coordonnées.
4. **Calcul** : Python lit le JSON, calcule la distance à vol d'oiseau de chaque station (formule de haversine), garde celles dans le rayon choisi et les trie par prix ou par distance.
5. **Affichage** : Streamlit affiche la liste, la carte (folium) et les stations la plus chère et la moins chère de France.

Les appels aux API sont faits uniquement en bash ; Python ne fait que lire et calculer.

## Limites

- Les distances sont à vol d'oiseau, pas par la route.
- Les prix sont ceux déclarés par les stations : certaines ne mettent pas leurs prix à jour régulièrement.
- La recherche dépend de deux API publiques : si l'une est indisponible, l'appli affiche les dernières données connues mais ne peut pas géocoder de nouvelle adresse.
- La France d'outre-mer est incluse dans les données mais la carte est centrée sur la métropole.

## Auteurs

- Manon Bardinet
- Aïssatou Sow

Projet réalisé dans le cadre du cours d'Ingénierie de code.