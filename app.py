import base64
import streamlit as st
from utils.style_utils import *

# ==============================
# chargement du CSS !!! à insérer avant tout widget streamlit
# ==============================
load_css("styles/style.css")


# ==============================
# CONFIG
# ==============================
st.set_page_config(page_title="Ciné Vintage", page_icon="📽",layout="wide")

# ==============================
# BACKGROUND LANDING + HIDE SIDEBAR
# ==============================
set_page_background("assets/landing_background.png", False)

# ==============================
# LANDING UI
# ==============================
st.markdown(
    """
<div class="landing-banner">
    <div class="landing-content">
        <h1>Redécouvrez le cinéma selon vos goûts</h1>
        <p>Une plateforme de recommandation dédiée aux amateurs de films classiques et intemporels.</p>
    </div>
</div>
""",
    unsafe_allow_html=True,
)


# Boutons centrés sous la bannière
col1, col2, col3 = st.columns([1, 2, 1])

with col2:
    left, right = st.columns(2)

    with left:
        creer_compte = st.button("Créer un compte",  use_container_width=True)
        if creer_compte:
            st.switch_page("pages/3_inscription.py")       

    with right:
        connexion = st.button("Se connecter", use_container_width=True)
        if connexion:
            st.switch_page("pages/0_connexion.py")



