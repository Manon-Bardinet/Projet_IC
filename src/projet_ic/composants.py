"""Morceaux d'interface : style, cartes HTML et carte interactive."""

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
    return (
        f'<div class="extreme {classe}">'
        f'<span class="badge">{badge}</span>'
        f'<span class="prix">{format_prix(station[carburant])}</span>'
        f'<div class="adresse">{escape(str(station["adresse"]))}</div>'
        f'<div class="detail">{escape(str(station["cp"]))} {escape(str(station["ville"]))}'
        f" · {lien_itineraire(station)}</div>"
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


def legende():
    """Légende des couleurs au-dessus de la carte."""
    return (
        '<div class="legende">'
        f'<span><b style="color:{VERT}">●</b> Prix bas</span>'
        f'<span><b style="color:{ORANGE}">●</b> Prix moyen</span>'
        f'<span><b style="color:{ROUGE}">●</b> Prix élevé</span>'
        "</div>"
    )


def carte_stations(stations, carburant, latitude, longitude, rayon_km):
    """Carte avec un petit point coloré par station ; le prix s'affiche au survol."""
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
            tooltip=f"{format_prix(station[carburant])} · {escape(str(station['adresse']))}",
        ).add_to(carte)

    # Cadrer la carte sur le cercle de recherche (1° de latitude ≈ 111 km)
    d_lat = rayon_km / 111
    d_lon = rayon_km / (111 * cos(radians(latitude)))
    carte.fit_bounds([[latitude - d_lat, longitude - d_lon], [latitude + d_lat, longitude + d_lon]])
    return carte