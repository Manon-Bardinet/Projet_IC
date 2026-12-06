"""Interface Streamlit : trouver le carburant le moins cher autour de soi."""

import subprocess

import streamlit as st
from streamlit_folium import st_folium

from projet_ic.composants import (
    ajouter_couleurs,
    carte_extreme,
    carte_stations,
    charger_css,
    legende,
    vignette_station,
)
from projet_ic.data_loader import CARBURANTS, DATA_FILE, charger_stations, extremes_france
from projet_ic.geo import geocoder, stations_proches

st.set_page_config(page_title="Carburant moins cher", page_icon="⛽", layout="wide")
charger_css()


@st.cache_data(ttl=600)
def donnees():
    """Charge les stations une seule fois, puis les garde en mémoire 10 minutes."""
    return charger_stations()


# ---------- En-tête ----------
st.markdown(
    '<div class="titre">Trouver la meilleure station pour un <span>carburant moins cher</span></div>'
    '<div class="source">Source : prix-carburants.gouv.fr, données ouvertes.</div>',
    unsafe_allow_html=True,
)

if not DATA_FILE.exists():
    st.error("Pas encore de données : lance d'abord ./scripts/fetch_prices.sh")
    st.stop()
df = donnees()

# ---------- Ligne 1 : recherche (01) et stations du jour (02) ----------
col_recherche, col_jour = st.columns([3, 2])

with col_recherche, st.container(key="bloc_recherche"):
    st.markdown('<div class="section"><b>01</b>Recherche</div>', unsafe_allow_html=True)
    with st.form("formulaire_recherche", border=False):
        st.markdown("**Adresse, ville ou code postal**")
        with st.container(key="barre_recherche"):
            col_saisie, col_bouton = st.columns([4, 1], vertical_alignment="center")
            recherche = col_saisie.text_input(
                "Recherche", placeholder="ex. 12 rue Nationale Tours, Tours ou 37000",
                icon=":material/search:", label_visibility="collapsed",
            )
            lancer = col_bouton.form_submit_button("Rechercher", type="primary", width="stretch")
    if lancer:
        try:
            st.session_state["lieu"] = geocoder(recherche) if recherche.strip() else None
            if st.session_state["lieu"] is None:
                st.warning("Adresse, ville ou code postal introuvable.")
        except (subprocess.CalledProcessError, subprocess.TimeoutExpired):
            st.error("Le service de géocodage ne répond pas, réessaie dans un instant.")

    col_carburant, col_rayon = st.columns([2, 1])
    carburant = col_carburant.segmented_control("Type de carburant", CARBURANTS, default="Gazole")
    carburant = carburant or "Gazole"  # si on désélectionne tout, on revient au gazole
    rayon_km = col_rayon.slider("Rayon de recherche (km)", 1, 50, 10)

with col_jour, st.container(key="bloc_jour"):
    st.markdown('<div class="section"><b>02</b>Les stations du jour</div>', unsafe_allow_html=True)
    moins_chere, plus_chere = extremes_france(df, carburant)
    col_vert, col_rouge = st.columns(2)
    col_vert.markdown(carte_extreme(moins_chere, carburant, plus_chere=False), unsafe_allow_html=True)
    col_rouge.markdown(carte_extreme(plus_chere, carburant, plus_chere=True), unsafe_allow_html=True)
    st.caption(f"Dans toute la France, pour le {carburant}.")

# ---------- Ligne 2 : liste des stations et carte ----------
lieu = st.session_state.get("lieu")
if lieu is None:
    st.info("Saisis une ville ou un code postal, puis clique sur Rechercher.")
    st.stop()
latitude, longitude, nom = lieu

col_liste, col_carte = st.columns([2, 3])

with col_liste, st.container(key="bloc_liste"):
    col_titre, col_tri = st.columns([1, 1], vertical_alignment="center")
    tri = col_tri.segmented_control(
        "Tri", ["Le moins cher", "Le plus près"], default="Le moins cher", label_visibility="collapsed"
    )
    stations = stations_proches(
        df, latitude, longitude, rayon_km, carburant,
        tri="distance" if tri == "Le plus près" else "prix",
    )
    stations = ajouter_couleurs(stations, carburant)
    col_titre.markdown(f"#### {len(stations)} stations trouvées")
    st.caption(f"Autour de {nom}, dans un rayon de {rayon_km} km")
    with st.container(height=560, border=False):
        for _, station in stations.iterrows():
            st.markdown(vignette_station(station, carburant), unsafe_allow_html=True)

with col_carte, st.container(key="bloc_carte"):
    st.markdown(legende(), unsafe_allow_html=True)
    carte = carte_stations(stations, carburant, latitude, longitude, rayon_km)
    st_folium(carte, height=500, use_container_width=True, returned_objects=[], key="carte")