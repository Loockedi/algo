"""
Utilitaires pour charger les géométries des départements français.
"""

import json
import requests
import streamlit as st


GEOJSON_URL = (
    "https://raw.githubusercontent.com/gregoiredavid/france-geojson/"
    "master/departements.geojson"
)


@st.cache_data(show_spinner="Chargement de la carte...")
def charger_geometries() -> dict:
    """Télécharge et met en cache le GeoJSON des départements français."""
    response = requests.get(GEOJSON_URL, timeout=30)
    response.raise_for_status()
    return response.json()


def liste_departements(geojson: dict) -> list[dict]:
    """Retourne la liste [{code, nom}, ...] depuis le GeoJSON."""
    deps = []
    for feature in geojson["features"]:
        props = feature["properties"]
        deps.append({"code": props["code"], "nom": props["nom"]})
    return deps
