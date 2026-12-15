"""Tests du chargement des données des stations."""

import json

from projet_ic.data_loader import charger_stations, extremes_france, stations_avec_carburant


def ecrire_stations(dossier, stations):
    """Écrit un faux fichier stations.json et renvoie son chemin."""
    fichier = dossier / "stations.json"
    fichier.write_text(json.dumps(stations), encoding="utf-8")
    return fichier


def station(id, prix, latitude="4739500", longitude="69600"):
    """Fabrique une station au format de l'API (prix stockés en texte JSON)."""
    return {
        "id": id, "adresse": f"{id} rue Test", "ville": "Tours", "cp": "37000",
        "latitude": latitude, "longitude": longitude,
        "prix": json.dumps([{"@nom": nom, "@valeur": str(valeur)} for nom, valeur in prix.items()]),
    }


def test_coordonnees_divisees_par_100000(tmp_path):
    df = charger_stations(ecrire_stations(tmp_path, [station(1, {"Gazole": 1.9})]))
    assert df.loc[0, "latitude"] == 47.395
    assert df.loc[0, "longitude"] == 0.696


def test_prix_en_colonnes(tmp_path):
    df = charger_stations(ecrire_stations(tmp_path, [station(1, {"Gazole": 1.9, "SP98": 2.05})]))
    assert df.loc[0, "Gazole"] == 1.9
    assert df.loc[0, "SP98"] == 2.05


def test_station_sans_coordonnees_ignoree(tmp_path):
    stations = [station(1, {"Gazole": 1.9}), station(2, {"Gazole": 1.8}, latitude=None)]
    df = charger_stations(ecrire_stations(tmp_path, stations))
    assert list(df["id"]) == [1]


def test_prix_a_zero_ignore(tmp_path):
    df = charger_stations(ecrire_stations(tmp_path, [station(1, {"Gazole": 0, "SP98": 2.0})]))
    assert "Gazole" not in df.columns


def test_un_seul_carburant_sans_liste(tmp_path):
    brut = station(1, {})
    brut["prix"] = json.dumps({"@nom": "E85", "@valeur": "0.85"})  # un dict au lieu d'une liste
    df = charger_stations(ecrire_stations(tmp_path, [brut]))
    assert df.loc[0, "E85"] == 0.85


def test_stations_avec_carburant(tmp_path):
    stations = [station(1, {"Gazole": 1.9}), station(2, {"SP98": 2.0})]
    df = charger_stations(ecrire_stations(tmp_path, stations))
    assert list(stations_avec_carburant(df, "Gazole")["id"]) == [1]
    assert stations_avec_carburant(df, "GPLc").empty  # carburant absent : tableau vide


def test_extremes_france(tmp_path):
    stations = [station(1, {"Gazole": 1.9}), station(2, {"Gazole": 1.7}), station(3, {"Gazole": 2.1})]
    df = charger_stations(ecrire_stations(tmp_path, stations))
    moins_chere, plus_chere = extremes_france(df, "Gazole")
    assert moins_chere["id"] == 2
    assert plus_chere["id"] == 3

def test_extremes_france_sans_station(tmp_path):
    df = charger_stations(ecrire_stations(tmp_path, [station(1, {"Gazole": 1.9})]))
    assert extremes_france(df, "GPLc") == (None, None)
