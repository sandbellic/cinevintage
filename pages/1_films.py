import pandas as pd
import math
from machine_learning.reco_engine import build_knn_model, recommend_by_tconst

import streamlit as st
from utils.style_utils import *
from utils.helpers import *
from utils.data_loaders import load_csvs
# ==============================
# chargement du CSS !!! à insérer avant tout widget streamlit
# ==============================
load_css("styles/style.css")

# ==============================
# DECLARATION CONSTANTES
# ==============================
#affichage des vignettes ou tiles 
POSTERS_PER_ROW = 5
POSTERS_PER_PAGE = 50

# ==============================
# VERIFICATION AUTHENTIFICATION
# ==============================
#if st.session_state.authenticated == False:
#    st.switch_page("pages/0_connexion.py")
st.set_page_config(page_title="Ciné Vintage", page_icon="📽", layout="wide")

# =========================
# chargement du BACKGROUND + SIDEBAR
# =========================
set_page_background("assets/main_background.png", True)


# =========================
# Chargement BANNIÈRE
# =========================
set_banner()


# =========================
# LOAD DATA CSVS
# =========================
df_display, df_ml = load_csvs()


# =========================
# KNN - chargement et entrainement du modèle
# =========================
knn, X_df, id_to_idx = build_knn_model(df_ml)


# =========================
# SESSION STATE
# =========================
#if "affichage_page" not in st.session_state:
#    st.session_state["affichage_page"] = 1

if "selected_movie" not in st.session_state:
    st.session_state.selected_movie = None
if "label_selected_movie" not in st.session_state:
    st.session_state.label_selected_movie = "Choisissez un film"


# =========================
# SIDEBAR - définition des FILTERS 
# =========================
filtres = construction_filtres(df_display)

# =========================
# APPLY FILTERS - recalcul du dataframe sous-jacent selon les filtres définis
# =========================
filtered_df = application_filtres(df_display, filtres)


# =========================
# RECHERCHE + SELECTBOX
# =========================

liste_label =  ["Choisissez un film"] + filtered_df["label"].dropna().tolist()

labels_film = st.selectbox("", liste_label, index=0, key="label_courant")
#la 1ère fois : crée la session_state["film_select"] et l'initialise à "Choisissez un film"

#if (selected_label != "Choisissez un film" and st.session_state.get("selected_movie") is None):
if st.session_state.get("label_courant") != "Choisissez un film" and st.session_state.get("label_courant") != st.session_state.get("label_selected_movie"):
    st.session_state.label_selected_movie = st.session_state.get("label_courant")

    #on a choisi un nouveau film dans la liste 
    new_movie = filtered_df.loc[
        filtered_df["label"] == st.session_state.get("label_courant"),
        "tconst"
    ].iloc[0]

    #  mise à jour uniquement du tconst selected_movie au cas où clic sur affiche
    if st.session_state.get("selected_movie") != new_movie:
        st.session_state.selected_movie = new_movie
        set_query_movie(new_movie)
        st.rerun()


movie_clicked = get_query_movie()   #regarde dans l'url si on a un tconst

if movie_clicked:
    if st.session_state.get("selected_movie") != movie_clicked:
        st.session_state.selected_movie = movie_clicked
        #st.rerun()

if st.session_state.selected_movie is None:
    #----------------------------
    # AFFICHAGE GRILLE FILMS (50 par écran)
    #-------show_grid()
    st.markdown(f"<h3>Films correspondants : {len(filtered_df)} films trouvés</h3>", unsafe_allow_html=True)

    # Etat pagination lié affichage vignette
    if "page" not in st.session_state:
        st.session_state.page = 0

    # Nombre total
    total_items = len(filtered_df)
    total_pages = math.ceil(total_items / POSTERS_PER_PAGE)

    # Bornes de la page courante
    start = st.session_state.page * POSTERS_PER_PAGE
    end = start + POSTERS_PER_PAGE

    page_df = filtered_df.iloc[start:end]

    # Affichage des posters
    for row_start in range(0, len(page_df), POSTERS_PER_ROW):
        row_df = page_df.iloc[row_start:row_start + POSTERS_PER_ROW]
        cols = st.columns(POSTERS_PER_ROW)
        for i, (_, r) in enumerate(row_df.iterrows()):
            with cols[i]:
                poster_tile(r)

    # Navigation entre les différentes pages d'affiches
    col1, col2, col3, col4, col5 = st.columns([1,1,2,1,1], vertical_alignment="center")
    with col1:
        if st.session_state.page > 0:            
            if st.button("⬅ Précédent"):
                st.session_state.page -= 1
                st.rerun()

    with col3:
        st.markdown(
            f"<div class='pagination-text'>Page {st.session_state.page + 1} / {total_pages}</div>",
            unsafe_allow_html=True
         )

    with col5:
        if st.session_state.page < total_pages - 1:
            if st.button("Suivant ➡"):
                st.session_state.page += 1
                st.rerun()


else:
    #------------------------
    # DÉTAIL FILM
    #---------show_detail(st.session_state.selected_movie)
       
    tconst_selected = st.session_state.selected_movie

    myct = st.container(key="movie-detail")
    with myct:
        #affichage détail film : poster  +  description complète
        detail_panel(df_display, tconst_selected)

        # Affichage bouton fermer
        col1, col2 = st.columns([4,2])  
        with col2:
            fermer = st.button("Fermer le détail", on_click=reset_liste_label, use_container_width=True )

    #calcul algo ML de recommandation du film
    reco_df = recommend_by_tconst(str(tconst_selected), df_ml, knn, X_df, id_to_idx, n_reco=5)
    reco_tconst = reco_df["tconst"].astype(str).tolist()

    #récupération des tconst des 5 voisins
    df_reco = df_display[df_display["tconst"].astype(str).isin(reco_tconst)].copy()
    df_reco["order"] = df_reco["tconst"].astype(str).apply(lambda x: reco_tconst.index(x))
    df_reco = df_reco.sort_values("order")

    #affichage des 5 posters voisins
    st.markdown('<h2 class="section-title" style="margin-top:18px;">Vous pourriez aussi aimer :</h2>', unsafe_allow_html=True)
    myct = st.container(key="poster-grid")
    grille = myct.columns(5)
    for i, (_, r) in enumerate(df_reco.iterrows()):
        with grille[i % 5]:
            poster_tile(r)

    if fermer:
        st.session_state.selected_movie = None
        st.query_params.clear()
        st.rerun()