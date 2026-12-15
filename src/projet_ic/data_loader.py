"""
Ce fichier lit les données téléchargées par collect.sh (data/stations.json) et les transforme en un tableau exploitable par l'application (une ligne par station).
Pour chaque station, il récupère l'adresse, la ville, le code postal et les coordonnées GPS, en convertissant celles-ci au bon format et en excluant les stations sans coordonnées.
Il extrait également le prix de chaque carburant, en ignorant les prix à zéro.
Enfin il définit 2 fonctions utilisées pour l'application : 
- stations_avec_carburant qui ne garde que les stations qui vendent le carburant choisit par l'automobiliste.
- extremes_france qui trouve la station la moins chère et la plus chère de France pour le carburant choisit.
"""

import json
import os
from pathlib import Path

import pandas as pd

# Dossier data/ : à la racine du projet par défaut, modifiable par variable d'environnement (Docker)
PROJECT_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = Path(os.environ.get("DATA_DIR", PROJECT_DIR / "data"))
DATA_FILE = DATA_DIR / "stations.json"

CARBURANTS = ["Gazole", "SP95", "SP98", "E10", "E85", "GPLc"]


def _lire_prix(texte):
    """Transforme le champ 'prix' (du JSON stocké en texte) en dict {carburant: prix}."""
    if not texte:
        return {}
    prix = json.loads(texte)
    if isinstance(prix, dict):  # une station avec un seul carburant n'a pas de liste
        prix = [prix]
    resultat = {}
    for p in prix:
        valeur = float(p["@valeur"])
        if valeur > 0:  # on ignore les prix à 0, qui sont des erreurs de saisie
            resultat[p["@nom"]] = valeur
    return resultat


def charger_stations(fichier=DATA_FILE):
    """Charge le fichier JSON et renvoie un DataFrame d'une ligne par station."""
    with open(fichier, encoding="utf-8") as f:
        brut = json.load(f)

    lignes = []
    for station in brut:
        try:
            latitude = float(station["latitude"]) / 100_000
            longitude = float(station["longitude"]) / 100_000
        except (KeyError, TypeError, ValueError):
            continue  # station sans coordonnées : inutilisable sur la carte
        ligne = {
            "id": station["id"],
            "adresse": station.get("adresse"),
            "ville": station.get("ville"),
            "cp": station.get("cp"),
            "latitude": latitude,
            "longitude": longitude,
        }
        ligne.update(_lire_prix(station.get("prix")))
        lignes.append(ligne)

    return pd.DataFrame(lignes)


def stations_avec_carburant(df, carburant):
    """Garde seulement les stations qui vendent ce carburant."""
    if carburant not in df.columns:
        return df.iloc[0:0]
    return df[df[carburant].notna()]


def extremes_france(df, carburant):
    """Renvoie (station la moins chère, station la plus chère) de France pour un carburant, ou (None, None)."""
    stations = stations_avec_carburant(df, carburant)
    if stations.empty:
        return None, None
    moins_chere = stations.loc[stations[carburant].idxmin()]
    plus_chere = stations.loc[stations[carburant].idxmax()]
    return moins_chere, plus_chere
