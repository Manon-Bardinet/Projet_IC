"""
Ce fichier regroupe les éléments visuels de l'application, que main.py n'a plus qu'à assembler. 
Il met en forme les prix et attribue à chaque station une couleur selon son prix (vert, orange ou rouge). 
Il construit les encadrés des stations les moins et plus chères de France, la liste des résultats avec un lien d'itinéraire, et la carte interactive avec la zone de recherche et une légende.
"""


from html import escape
from math import cos, radians
from pathlib import Path

import folium
import streamlit as st

VERT, ORANGE, ROUGE = "#3f9b4c", "#e8822c", "#d0352b"
FICHIER_CSS = Path(__file__).with_name("style.css")


def charger_css():
    """Injecte le fichier style.css dans la page."""
    st.html(FICHIER_CSS)


def format_prix(prix):
    """1.975 -> '1,975 €/L'"""
    return f"{prix:.3f}".replace(".", ",") + " €/L"


def lien_itineraire(station):
    """Lien Google Maps qui calcule l'itinéraire jusqu'à la station."""
    url = (
        "https://www.google.com/maps/dir/?api=1&destination="
        f"{station['latitude']},{station['longitude']}"
    )
    return f'<a href="{url}" target="_blank">Itinéraire</a>'


def ajouter_couleurs(stations, carburant):
    """Ajoute une colonne 'couleur' : vert pour le tiers le moins cher, orange, puis rouge."""
    stations = stations.copy()
    if stations.empty:
        stations["couleur"] = []
        return stations
    seuil_bas = stations[carburant].quantile(1 / 3)
    seuil_haut = stations[carburant].quantile(2 / 3)

    def couleur(prix):
        if prix <= seuil_bas:
            return VERT
        if prix <= seuil_haut:
            return ORANGE
        return ROUGE

    stations["couleur"] = stations[carburant].apply(couleur)
    return stations


def carte_extreme(station, carburant, plus_chere):
    """Encadré 'La moins chère' (vert) ou 'La plus chère' (rouge)."""
    classe, badge = ("rouge", "La plus chère") if plus_chere else ("vert", "La moins chère")
    prix = f"{station[carburant]:.3f}".replace(".", ",")
    return (
        f'<div class="extreme {classe}">'
        '<div class="entete">'
        f'<span class="prix">{prix}<small>€/L</small></span>'
        f'<span class="badge">{badge}</span>'
        "</div>"
        f'<div class="ligne">{escape(str(station["adresse"]))}</div>'
        f'<div class="ligne">{escape(str(station["ville"]))} {escape(str(station["cp"]))}</div>'
        "</div>"
    )


def vignette_station(station, carburant):
    """Une ligne de la liste : adresse à gauche, prix en couleur à droite."""
    return (
        '<div class="station"><div>'
        f'<div class="adresse">{escape(str(station["adresse"]))}</div>'
        f'<div class="detail">{escape(str(station["cp"]))} {escape(str(station["ville"]))}'
        f' · à {station["distance_km"]:.1f} km · {lien_itineraire(station)}</div>'
        "</div>"
        f'<div class="prix" style="color:{station["couleur"]}">{format_prix(station[carburant])}</div>'
        "</div>"
    )


def fiche_station(station, carburant):
    """Fiche affichée au survol d'un point de la carte (même contenu que la vignette).

    La carte est dans un cadre séparé qui ne voit pas style.css : on met donc le style directement.
    """
    return (
        '<div style="font-family: sans-serif; min-width: 210px;">'
        f'<div style="font-weight: 700; color: #0f1b3d;">{escape(str(station["adresse"]))}</div>'
        f'<div style="color: #5b6478; font-size: 12px; margin: 4px 0;">'
        f'{escape(str(station["cp"]))} {escape(str(station["ville"]))} · à {station["distance_km"]:.1f} km</div>'
        f'<div style="font-weight: 700; font-size: 15px; color: {station["couleur"]};">{format_prix(station[carburant])}</div>'
        "</div>"
    )


def legende():
    """Légende des couleurs, posée en haut à gauche sur la carte (style écrit directement, comme pour la fiche)."""
    pastille = '<span style="display: inline-block; width: 10px; height: 10px; border-radius: 50%; background: {}; margin: 0 6px 0 14px;"></span>'
    return (
        '<div style="position: absolute; top: 12px; left: 60px; z-index: 1000;'
        " background: white; border-radius: 4px; padding: 6px 14px 6px 0;"
        ' box-shadow: 0 1px 4px rgba(0, 0, 0, 0.2); font-family: sans-serif; font-size: 13px;">'
        f"{pastille.format(VERT)}Prix bas"
        f"{pastille.format(ORANGE)}Prix moyen"
        f"{pastille.format(ROUGE)}Prix élevé"
        "</div>"
    )


def carte_stations(stations, carburant, latitude, longitude, rayon_km):
    """Carte avec un petit point coloré par station ; sa fiche s'affiche au survol."""
    carte = folium.Map(location=[latitude, longitude], tiles="OpenStreetMap")

    # Le cercle du rayon de recherche et le point recherché (en bleu)
    folium.Circle([latitude, longitude], radius=rayon_km * 1000, color="#2f5be0", weight=1, fill=False).add_to(carte)
    folium.CircleMarker([latitude, longitude], radius=7, color="white", weight=2,
                        fill=True, fill_color="#2f5be0", fill_opacity=1).add_to(carte)

    for _, station in stations.iterrows():
        folium.CircleMarker(
            location=[station["latitude"], station["longitude"]],
            radius=6,
            color="white",
            weight=1.5,
            fill=True,
            fill_color=station["couleur"],
            fill_opacity=1,
            tooltip=fiche_station(station, carburant),  # la fiche s'affiche au survol
        ).add_to(carte)

    # La légende, posée sur la carte
    carte.get_root().html.add_child(folium.Element(legende()))

    # Cadrer la carte sur le cercle de recherche (1° de latitude ≈ 111 km)
    d_lat = rayon_km / 111
    d_lon = rayon_km / (111 * cos(radians(latitude)))
    carte.fit_bounds([[latitude - d_lat, longitude - d_lon], [latitude + d_lat, longitude + d_lon]])
    return carte
