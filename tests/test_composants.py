"""Tests des petites fonctions d'affichage."""

import pandas as pd

from projet_ic.composants import ORANGE, ROUGE, VERT, ajouter_couleurs, format_prix


def test_format_prix():
    assert format_prix(1.975) == "1,975 €/L"


def test_couleurs_par_tiers():
    stations = pd.DataFrame({"Gazole": [1.80, 1.85, 1.90, 1.95, 2.00, 2.05]})
    couleurs = list(ajouter_couleurs(stations, "Gazole")["couleur"])
    assert couleurs == [VERT, VERT, ORANGE, ORANGE, ROUGE, ROUGE]


def test_couleurs_sans_station():
    vide = pd.DataFrame({"Gazole": []})
    assert ajouter_couleurs(vide, "Gazole").empty

def test_format_prix():
    assert format_prix(1.975) == "1,975 €/L"