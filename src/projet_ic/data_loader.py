"""Lecture et préparation des données des stations-service."""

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
    """Renvoie (station la moins chère, station la plus chère) de France pour un carburant."""
    stations = stations_avec_carburant(df, carburant)
    moins_chere = stations.loc[stations[carburant].idxmin()]
    plus_chere = stations.loc[stations[carburant].idxmax()]
    return moins_chere, plus_chere