"""Géocodage d'une ville ou d'un code postal, et calcul des distances."""

import json
import subprocess
from pathlib import Path

import numpy as np

from projet_ic.data_loader import stations_avec_carburant

SCRIPT_GEOCODAGE = Path(__file__).resolve().parents[2] / "scripts" / "geocode.sh"
RAYON_TERRE_KM = 6371

def geocoder(recherche):
    """Renvoie (latitude, longitude, nom) d'une ville ou d'un code postal, ou None si introuvable."""
    resultat = subprocess.run(
        ["bash", str(SCRIPT_GEOCODAGE), recherche],
        capture_output=True, text=True, check=True, timeout=15,
    )
    resultats = json.loads(resultat.stdout)["features"]
    if not resultats:
        return None
    longitude, latitude = resultats[0]["geometry"]["coordinates"]
    nom = resultats[0]["properties"]["label"]
    return latitude, longitude, nom


def distance_km(lat1, lon1, lat2, lon2):
    """Distance à vol d'oiseau en km (formule de haversine)."""
    lat1, lon1, lat2, lon2 = map(np.radians, (lat1, lon1, lat2, lon2))
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = np.sin(dlat / 2) ** 2 + np.cos(lat1) * np.cos(lat2) * np.sin(dlon / 2) ** 2
    return 2 * RAYON_TERRE_KM * np.arcsin(np.sqrt(a))


def stations_proches(df, latitude, longitude, rayon_km, carburant, tri="prix"):
    """Stations vendant ce carburant dans le rayon, triées par prix ou par distance."""
    stations = stations_avec_carburant(df, carburant).copy()
    stations["distance_km"] = distance_km(
        latitude, longitude, stations["latitude"], stations["longitude"]
    )
    stations = stations[stations["distance_km"] <= rayon_km]
    colonne = carburant if tri == "prix" else "distance_km"
    return stations.sort_values(colonne)