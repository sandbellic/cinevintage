import hashlib
import streamlit as st
from utils.style_utils import *
from utils.data_loaders import init_db_users, login_user

# ==============================
# chargement du CSS !!! à insérer avant tout widget streamlit
# ==============================
load_css("styles/style.css")

# ==============================
# CONFIG
# ==============================
st.set_page_config(page_title="Connexion - Ciné Vintage", page_icon="📽", layout="wide")

# ==============================
# chargement BACKGROUND + HIDE SIDEBAR
# ==============================
set_page_background("assets/landing_background.png", False)


if "authenticated" not in st.session_state:
    st.session_state.authenticated = False

# ==============================
# DB - vérification existence / création
# ==============================
init_db_users()

# ==============================
# AUTH GUARD
# ==============================
if st.session_state.authenticated:
    st.switch_page("pages/1_films.py")

# ==============================
# UI (CARD CENTRÉE)
# ==============================
left, center, right = st.columns([1, 3, 1])

with center:
    # ✅ card native streamlit
    with st.container(border=True):
        st.markdown('<div class="auth-title">Accédez à votre espace Ciné Vintage</div>', unsafe_allow_html=True)

        with st.form("login_form", clear_on_submit=False):
            login = st.text_input("Nom d'utilisateur ou email")
            password = st.text_input("Mot de passe", type="password")
            submit = st.form_submit_button("Se connecter",use_container_width=True,type='primary')

        if submit:
            login_clean = (login or "").strip()
            password_clean = (password or "").strip()

            if not login_clean or not password_clean:
                st.warning("Merci de remplir les deux champs.")
            else:
                password_hash = hashlib.sha256(password_clean.encode()).hexdigest()
                user = login_user(login_clean, password_hash)
              
                if user is None:
                    st.error("Identifiant ou mot de passe incorrects.")
                else:
                    st.session_state["authenticated"] = True
                    st.session_state["username"] = user
                    st.session_state["affichage_page"] = 1
                    st.success(f"Heureux de vous revoir {user} ✅")
                    st.switch_page("pages/1_films.py")

        #st.divider()
        b1, b2 = st.columns(2)
        with b1:
            creer_compte = st.button("Créer un compte",use_container_width=True)
            if creer_compte:
                st.switch_page("pages/3_inscription.py")
        with b2:
            retour_accueil = st.button("Retour Accueil", use_container_width=True)
            if retour_accueil:
                st.switch_page("app.py")

