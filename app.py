"""
Jeu de localisation des départements français sur une carte interactive.
"""

import random

import folium
import streamlit as st
from folium.features import GeoJsonTooltip
from streamlit_folium import st_folium

from utils import charger_geometries, liste_departements


# ──────────────────────────────────────────────
# Classe du jeu
# ──────────────────────────────────────────────
class JeuDepartements:
    """Gère l'état du jeu : département courant, score, tentatives."""

    def __init__(self):
        if "points" not in st.session_state:
            st.session_state.points = 0
        if "tentatives" not in st.session_state:
            st.session_state.tentatives = 0
        if "geojson" not in st.session_state:
            st.session_state.geojson = charger_geometries()
        if "departements" not in st.session_state:
            st.session_state.departements = liste_departements(
                st.session_state.geojson
            )
        if "defi" not in st.session_state:
            self.nouveau_defi()

    # ---- propriétés pratiques ----
    @property
    def points(self):
        return st.session_state.points

    @points.setter
    def points(self, v):
        st.session_state.points = v

    @property
    def tentatives(self):
        return st.session_state.tentatives

    @tentatives.setter
    def tentatives(self, v):
        st.session_state.tentatives = v

    @property
    def code_actuel(self):
        return st.session_state.defi["code"]

    @property
    def nom_actuel(self):
        return st.session_state.defi["nom"]

    # ---- logique ----
    def nouveau_defi(self):
        st.session_state.defi = random.choice(st.session_state.departements)

    # ──────────────────────────────────────────
    # Affichage principal
    # ──────────────────────────────────────────
    def vue_jeu(self):
        st.title("🗺️ Localisez le département")
        st.info(
            f"Où se trouve : **{self.nom_actuel}** (Code : {self.code_actuel}) ?"
        )

        # ---- Construction de la carte Folium ----
        carte = folium.Map(
            location=[46.5, 3.0],
            zoom_start=6,
            tiles="cartodbpositron",
            zoom_control=False,
            scrollWheelZoom=True,
            dragging=True,
            doubleClickZoom=True,
        )

        # ---- GeoJson avec highlight_function natif ----
        #
        # highlight_function est le mécanisme Folium/Leaflet officiel pour
        # le survol : il change le style au mouseenter et le restaure au
        # mouseleave, sans aucun JS custom fragile.
        #
        folium.GeoJson(
            st.session_state.geojson,
            name="departements",
            style_function=lambda feature: {
                "fillColor": "#3498db",
                "color": "#2c3e50",
                "weight": 1.5,
                "fillOpacity": 0.4,
            },
            highlight_function=lambda feature: {
                "fillColor": "#e74c3c",
                "color": "#c0392b",
                "weight": 4,
                "fillOpacity": 0.75,
            },
            tooltip=GeoJsonTooltip(
                fields=["nom", "code"],
                aliases=["Département :", "Code :"],
                style="font-size:14px; font-weight:bold;",
            ),
        ).add_to(carte)

        # ---- Rendu via st_folium (seul point de rendu) ----
        cle_carte = f"carte_france_{self.tentatives}"
        map_data = st_folium(
            carte,
            width=800,
            height=600,
            key=cle_carte,
            returned_objects=["last_active_drawing"],
            use_container_width=True,
        )

        # ---- Score ----
        st.sidebar.metric("Score", f"{self.points} / {self.tentatives}")

        # ---- Vérification du clic ----
        zone_msg = st.empty()

        if map_data and map_data.get("last_active_drawing"):
            props = map_data["last_active_drawing"].get("properties", {})
            code_clique = props.get("code")
            nom_clique = props.get("nom", "")

            if code_clique == self.code_actuel:
                st.balloons()
                zone_msg.success(f"✅ Gagné ! C'est bien **{self.nom_actuel}** !")
                if st.button("Suivant"):
                    self.points += 1
                    self.tentatives += 1
                    self.nouveau_defi()
                    st.rerun()
            else:
                zone_msg.error(
                    f"❌ Non, ça c'était **{nom_clique}** (code : {code_clique})…"
                )
                if st.button("Suivant"):
                    self.tentatives += 1
                    self.nouveau_defi()
                    st.rerun()


# ──────────────────────────────────────────────
# Point d'entrée
# ──────────────────────────────────────────────
def main():
    st.set_page_config(page_title="Jeu des départements", layout="wide")
    jeu = JeuDepartements()
    jeu.vue_jeu()


if __name__ == "__main__":
    main()
