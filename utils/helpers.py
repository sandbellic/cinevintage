import streamlit as st

import pandas as pd
import numpy as np
import base64

#CONSTANTE
# poster de remplacement
PLACEHOLDER_POSTER = "assets/affiche_poster_indisponible.png"

#calcul image
def local_image_to_data_uri(path: str) -> str:
    with open(path, "rb") as f:
        encoded = base64.b64encode(f.read()).decode()
    return f"data:image/png;base64,{encoded}"

PLACEHOLDER_DATA_URI = local_image_to_data_uri(PLACEHOLDER_POSTER)


#fonction transforme une chaîne de texte séparée par des virgules en liste propre de chaînes
def split_list_cell(x):
    if not isinstance(x, str):
        return []
    return [t.strip().lower() for t in x.split(",") if t.strip()]

#fonction utilisée pour affichage du nom du film + (originalTitle) si les deux titres sont différents => utilisé pour choisir un film
def build_label(row) -> str:
    t = (row.get("title") or "").strip()
    o = (row.get("originalTitle") or "").strip()
    if t and o and t.lower() != o.lower():
        return f"{t} ({o})"
    return t or o or "Sans titre"


# =========================
# FONCTIONS HELPERS
# =========================
def get_query_movie():
    movie = st.query_params.get("movie")
    if movie is None:
        return None
    if isinstance(movie, list):
        movie = movie[0]
    return str(movie).replace('"', '').strip()


def set_query_movie(tconst):
    if tconst:
        st.query_params["movie"] = tconst
    else:
        st.query_params.clear()


def reset_liste_label():
    st.session_state["label_courant"] = "Choisissez un film"


#------------
#Affichage image poster et son titre , année, genre sous forme de vignette
#------------
def poster_tile(row):
    tconst = str(row.get("tconst"))
    title = row.get("title", "")
    year = row.get("startYear", "")
    genres = row.get("genres", "")

    poster_url = row.get("poster_id")    #, size="w342"
    img_src = (poster_url if pd.notna(poster_url) and str(poster_url).strip() != "" else PLACEHOLDER_DATA_URI)
    #img_src = poster_url if poster_url else PLACEHOLDER_DATA_URI

    st.markdown(
        f"""
        <a href="?movie={tconst}" target="_self" style="text-decoration:none;">
          <div class="poster-wrap">
            <img src="{img_src}" />
          </div>
        </a>
        <div class="poster-caption">{title} ({year})</div>
        <div class="poster-sub">{genres}</div>
        """,
        unsafe_allow_html=True,
    )



# =========================
# DETAIL PANEL - Affichage de la fiche détail du film sélectionné
# =========================
def detail_panel(df: pd.DataFrame, tconst: str):
    row = df[df["tconst"].astype(str) == tconst]
    if row.empty:
        st.warning("Film introuvable.")
        return

    r = row.iloc[0]
    #affectation des valeurs de row
    title = build_label(r)
    year = r.get("startYear", "")
    genres = r.get("genres", "")
    directors = r.get("directors", "")
    actors = r.get("actors", "")
    lang = r.get("original_language", r.get("origin_group", ""))
    runtime = r.get("runtimeMinutes", r.get("runtime", r.get("duration", "")))

    overview = r.get("overview_final") or r.get("overview") or ""
    overview = str(overview)

    poster_url = r.get("poster_id")    #, size="w500")

    st.markdown('<div class="glass">', unsafe_allow_html=True)
   
    col_img, col_info  = st.columns([1, 2])

    with col_img:
        if pd.notna(poster_url) and isinstance(poster_url, str):
            st.image(poster_url, use_container_width=True)
        else:
            st.image(PLACEHOLDER_POSTER, use_container_width=True)
        
    with col_info:
        if st.button("❤️" if st.session_state.get("liked", False) else "🤍", key="heart_btn", type="tertiary" ):
            st.session_state.liked = not st.session_state.get("liked", False)
            st.rerun()

        st.markdown(f"<h2>{title}</h2>", unsafe_allow_html=True)

        st.markdown(f"**{year} • {genres}**")

        if pd.isna(directors) or str(directors).strip() == "" or str(directors).strip() == "nan":
            st.markdown(f"**Réalisateur(s)** : - ")
        else:
            st.markdown(f"**Réalisateur(s)** : {directors}")
        if pd.isna(actors) or str(actors).strip() == "" or str(actors).strip() == "nan":
            st.markdown(f"**Acteurs** : - ")
        else:
            st.markdown(f"**Acteurs** : {actors}")
        if runtime:
            st.markdown(f"**Durée** : {runtime} min")
        if lang:
            st.markdown(f"**Langue / Origine** : {lang}")


    if pd.isna(overview) or str(overview).strip() == "" or str(overview).strip() == "nan":
        st.markdown("**Synopsis** : - ")
    else:
        st.markdown(f"**Synopsis** : {overview}")


    st.markdown('</div>', unsafe_allow_html=True)



#-----------------
#construction des widgets filtres de la sidebar
#-----------------
def construction_filtres(df_display):
    with st.sidebar:
        deconnexion = st.button("Déconnexion", use_container_width=True)
        if deconnexion:
            #st.write("A bientôt sur notre site")
            st.session_state["authenticated"] = False
            st.session_state["username"] = ""
            #st.success("A bientôt sur notre site 🙏")
            st.switch_page("pages/0_connexion.py")


        # filtres sidebar
        st.markdown("## Filtres")

        genre_selected = None
        if "genres" in df_display.columns:
            all_genres = sorted({g for cell in df_display["genres"].dropna().tolist() for g in split_list_cell(cell)})
            genre_selected = st.multiselect("Genre", all_genres, placeholder="Tous")
        
        origin_group_selected = st.selectbox("Origine", ["Tous", "Français", "Européen"], index=0)

        director_selected = None
        if "directors" in df_display.columns:
            all_directors = sorted({d for cell in df_display["directors"].dropna().tolist() for d in split_list_cell(cell)})
            director_selected = st.selectbox("Réalisateur", ["Tous"] + all_directors, index=0)

        actor_selected = None
        if "actors" in df_display.columns:
            all_actors = sorted({a for cell in df_display["actors"].dropna().tolist() for a in split_list_cell(cell)})
            actor_selected = st.selectbox("Acteur", ["Tous"] + all_actors, index=0)

        year_range = None
        if df_display['startYear'].notna().any():
            y_min = int(df_display['startYear'].min())
            y_max = int(df_display['startYear'].max())
            year_range = st.slider("Année", min_value=y_min, max_value=y_max, value=(y_min, y_max))

        dur_range = None
        if df_display['runtimeMinutes'].notna().any():
            d_min = int(df_display['runtimeMinutes'].min())
            d_max = int(df_display['runtimeMinutes'].max())
            dur_range = st.slider("Durée (minutes)", min_value=d_min, max_value=d_max, value=(d_min, d_max)) 
    
    return  {
        "genre": genre_selected,
        "origine": origin_group_selected,
        "réalisateur": director_selected,
        "acteur" : actor_selected,
        "année": year_range,
        "durée": dur_range,
    }

#-------------------------
# Application des filtres
#------------------------
def application_filtres(df_display, filtres):

    filtered_df = df_display.copy()

    if filtres.get("genre"):
        selected_genres_lower = [g.lower() for g in filtres.get("genre")]
        filtered_df = filtered_df[
            filtered_df["genres"].fillna("").apply(
                lambda x: any(g in split_list_cell(x) for g in selected_genres_lower)
            )
        ]

    if filtres.get("réalisateur") and filtres.get("réalisateur") != "Tous":
        filtered_df = filtered_df[
            filtered_df["directors"].fillna("").apply(
                lambda x: filtres.get("réalisateur").lower() in split_list_cell(x)
            )
        ]

    if filtres.get("acteur") and filtres.get("acteur") != "Tous":
        filtered_df = filtered_df[
            filtered_df["actors"].fillna("").apply(
                lambda x: filtres.get("acteur").lower() in split_list_cell(x)
            )
        ]

    if filtres.get("origine") != "Tous" :
        filtered_df = filtered_df[filtered_df["origin_group"] == filtres.get("origine").lower()]

    if filtres.get("année"):
        filtered_df = filtered_df[
            (filtered_df['startYear'] >= filtres.get("année")[0]) & (filtered_df['startYear'] <= filtres.get("année")[1])
        ]

    if filtres.get("durée"):
        filtered_df = filtered_df[
            (filtered_df['runtimeMinutes'] >= filtres.get("durée")[0]) & (filtered_df['runtimeMinutes'] <= filtres.get("durée")[1])
        ]
    return filtered_df