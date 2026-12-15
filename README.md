# Comparateur de prix des carburants 
Cette application permet aux automobilistes de trouver les stations-service les moins chères selon le secteur géographique et le type de carburant recherchés. L'objectif est ainsi de leur permettre de comparer les prix plus facilement et de réaliser des économies sur leurs dépenses en carburant.

## Table des Matières
1. [Principales fonctionnalités](#principales-fonctionnalités)
2. [Données](#données)
3. [Lancer l'application avec Docker](#lancer-lapplication-avec-docker)
4. [Lancer l'application en local](#lancer-lapplication-en-local)
5. [Tests, CI/CD et supervision](#tests-cicd-et-supervision)
6. [Architecture du projet](#architecture-du-projet)
7. [Limites](#limites)
8. [Équipe](#équipe)


## Principales fonctionnalités 
- Recherche des stations-service à partir d'une adresse, d'un code postal ou d'une ville.
- Choix du type de carburant recherché (Gazole, SP95, SP98, E10, E85, GPLc).
- Définition du rayon de recherche autour du lieu renseigné.
- Les résultats peuvent être triés par prix croissant ou par distance.
- Les résultats sont affichés sous forme de liste contenant les principales informations de chaque station.
- Une carte interactive permet de visualiser les stations (code couleur facilitant la comparaison des prix) et de consulter leurs informations.
- Affichage de la station la moins chère et de la station la plus chère de France


## Données
Les données sont récupérées à partir d'API mises à disposition gratuitement. 

| Source | Fournisseur | Rôle dans l'appli | Mise à jour |
|---|---|---|---|
| [Prix des carburants en France – flux instantané v2](https://data.economie.gouv.fr/explore/dataset/prix-des-carburants-en-france-flux-instantane-v2/) | Ministère de l'Économie | Récupération des prix et de la localisation des stations-service | Toutes les 10 min environ |
| [Géoplateforme – géocodage](https://geoservices.ign.fr/documentation/services/services-geoplateforme/geocodage) | IGN | Conversion d'une adresse, d'une ville ou d'un code postal en coordonnées GPS | En temps réel |


## Lancer l'application avec Docker

1. Prérequis : [Docker Desktop](https://www.docker.com/products/docker-desktop/) doit être installé et lancé
2. Lancer l'application dans un terminal
   ```bash
   docker run -p 8501:8501 -v carburant_data:/app/data manonbardinet/carburant-app:latest
   ```
3. Ouvrir http://localhost:8501 dans un navigateur
4. Pour arrêter l'application : `Ctrl + C`.

Les données sont téléchargées automatiquement au démarrage. Si le téléchargement échoue, l'appli démarre quand même avec les dernières données enregistrées. 


## Lancer l'application en local
1. Prérequis : [uv](https://docs.astral.sh/uv/getting-started/installation/) doit être installé. Sous Windows, toutes les commandes se lancent dans Git Bash.
2. Cloner le dépôt et entrer dans le dossier :
   ```bash
   git clone https://github.com/Manon-Bardinet/Projet_Ingenierie_de_Code.git
   cd Projet_Ingenierie_de_Code
   ```
3. Installer l'application (une seule fois) :
   ```bash
   ./install.sh
   ```
   Ce script installe les dépendances Python et télécharge les premiers prix.
4. Lancer l'application :
   ```bash
   ./run.sh
   ```
5. Ouvrir http://localhost:8501 dans un navigateur.
6. Pour arrêter l'application : `Ctrl + C`.


## Tests, CI/CD et supervision

```bash
uv run pytest
```
Les tests (`tests/`) vérifient le chargement des données, le calcul des distances, le géocodage et l'affichage. Ils n'ont pas besoin d'Internet : l'API de géocodage est remplacée par une fausse réponse.

**CI/CD (GitHub Actions, `.github/workflows/ci.yml`)** : à chaque push sur `main`, GitHub
1. lance les tests et vérifie les scripts bash avec shellcheck ;
2. s'ils passent, construit l'image Docker, la démarre et vérifie qu'elle répond sur `/_stcore/health` ;
3. publie l'image (amd64 et arm64) sur [Docker Hub](https://hub.docker.com/r/manonbardinet/carburant-app), seulement si le secret `DOCKERHUB_TOKEN` est configuré (GitHub -> Settings -> Secrets and variables -> Actions).

Le résultat est visible dans l'onglet **Actions** du dépôt.

**Supervision** : Docker appelle `/_stcore/health` toutes les 30 s (`HEALTHCHECK` du `Dockerfile`) : `docker ps` affiche `healthy` ou `unhealthy`. Les journaux sont dans `log/` : un fichier par téléchargement des prix (`collect_*.log`, gardés 7 jours) et `webapp.log` pour l'application.


## Architecture du projet
```
.
├── src/projet_ic/
│   ├── main.py
│   ├── composants.py
│   ├── data_loader.py
│   ├── geo.py
│   └── style.css
├── scripts/
│   ├── collect.sh
│   └── locate.sh
├── tests/
│   ├── test_data_loader.py
│   ├── test_geo.py
│   └── test_composants.py
├── data/
│   └── stations.json
├── log/
├── .github/workflows/ci.yml
├── .streamlit/config.toml
├── install.sh
├── run.sh
├── Dockerfile
├── .dockerignore
├── pyproject.toml
├── uv.lock
└── DICTIONNAIRE_DONNEES.md
```

## Limites
- Les distances sont à vol d'oiseau, pas par la route.
- Les prix sont ceux déclarés par les stations : certaines ne mettent pas leurs prix à jour régulièrement.
- La recherche dépend de deux API publiques : si l'une est indisponible, l'appli affiche les dernières données connues mais ne peut pas géocoder de nouvelle adresse.

## Équipe
Ce projet a été réalisé en binôme par **Manon Bardinet** et **Aïssatou Sow** dans le cadre du cours d'Ingénierie de Code. 