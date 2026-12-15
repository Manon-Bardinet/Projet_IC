"""Tests du géocodage et des distances."""

import json
import subprocess

import pandas as pd
import pytest

from projet_ic import geo


def test_distance_paris_lyon():
    # Paris (48.857, 2.352) - Lyon (45.764, 4.836) : environ 392 km à vol d'oiseau
    assert geo.distance_km(48.857, 2.352, 45.764, 4.836) == pytest.approx(392, abs=3)


def test_distance_nulle():
    assert geo.distance_km(47.39, 0.69, 47.39, 0.69) == 0


def test_stations_proches_filtre_et_trie():
    df = pd.DataFrame({
        "id": [1, 2, 3],
        "latitude": [47.40, 47.41, 48.86],   # 3 est à Paris, loin de Tours
        "longitude": [0.69, 0.70, 2.35],
        "Gazole": [1.95, 1.85, 1.70],
    })
    par_prix = geo.stations_proches(df, 47.39, 0.69, 10, "Gazole", tri="prix")
    assert list(par_prix["id"]) == [2, 1]          # 3 est hors du rayon
    par_distance = geo.stations_proches(df, 47.39, 0.69, 10, "Gazole", tri="distance")
    assert list(par_distance["id"]) == [1, 2]


def faux_script(reponse):
    """Remplace l'appel au script bash par une réponse JSON fixe (pas d'Internet pendant les tests)."""
    def run(*args, **kwargs):
        return subprocess.CompletedProcess(args, 0, stdout=json.dumps(reponse))
    return run


def test_geocoder_lit_la_reponse(monkeypatch):
    reponse = {"features": [{"geometry": {"coordinates": [0.69, 47.39]}, "properties": {"label": "Tours"}}]}
    monkeypatch.setattr(subprocess, "run", faux_script(reponse))
    assert geo.geocoder("37000") == (47.39, 0.69, "Tours")  # attention : l'API donne [longitude, latitude]


def test_geocoder_introuvable(monkeypatch):
    monkeypatch.setattr(subprocess, "run", faux_script({"features": []}))
    assert geo.geocoder("zzzz") is None

def test_geocoder_service_indisponible(monkeypatch):
    def panne(*args, **kwargs):
        raise subprocess.TimeoutExpired(cmd="locate.sh", timeout=15)
    monkeypatch.setattr(subprocess, "run", panne)
    with pytest.raises(geo.ServiceIndisponible):
        geo.geocoder("Tours")
