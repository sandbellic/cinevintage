import os
import sqlite3
import hashlib
import base64
import streamlit as st
from utils.style_utils import *
from utils.data_loaders import init_db_users, register_user


# ==============================
# chargement du CSS !!! à insérer avant tout widget streamlit
# ==============================
load_css("styles/style.css")

st.set_page_config(page_title="Inscription - Ciné Vintage", page_icon="📽", layout="wide")

# ==============================
# chargement BACKGROUND + HIDE SIDEBAR
# ==============================
set_page_background("assets/landing_background.png", False)

# ==============================
# DB - vérification existence / création
# ==============================
init_db_users()

# ==============================
# UI CENTRÉE
# ==============================
left, center, right = st.columns([1, 3, 1])

with center:
    # ✅ card native streamlit
    with st.container(border=True):
        st.markdown('<div class="auth-title">Créez votre compte Ciné Vintage</div>', unsafe_allow_html=True)
        #st.markdown("<p style='text-align:center;'>Créez votre compte Ciné Vintage</p>", unsafe_allow_html=True)

        #st.markdown("---")

        with st.form("register_form"):
            username = st.text_input("Nom d'utilisateur ou email", key="reg_username")
            password = st.text_input("Mot de passe", type="password", key="reg_password")
            submit = st.form_submit_button("Créer un compte", use_container_width=True,type='primary')

        if submit:
            if username.strip() and password.strip():
                password_hash = hashlib.sha256(
                    password.strip().encode()
                    ).hexdigest()
                row = register_user(username.strip(), password_hash)
                if row is None:
                    st.error("l'inscription a échoué.")
                else:
                    st.success("✅ Inscription réussie. Veuillez vous connecter.")
            else:
                st.error("Veuillez saisir tous les champs.")

        #st.markdown("---")

    # ==============================
    # Boutons navigation
    # ==============================

    b1, b2 = st.columns(2)

    with b1:
        connexion = st.button("Se connecter", use_container_width=True)
        if connexion:
            st.switch_page("pages/0_connexion.py")

    with b2:
        retour_accueil = st.button("Retour Accueil", use_container_width=True)
        if retour_accueil:
            st.switch_page("app.py")

