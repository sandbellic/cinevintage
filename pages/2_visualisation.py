import streamlit as st
import pandas as pd
import plotly.express as px
from collections import Counter

from utils.style_utils import *
from utils.helpers import split_list_cell, construction_filtres, application_filtres
from utils.data_loaders import load_csvs

# ==============================
# chargement du CSS !!! à insérer avant tout widget streamlit
# ==============================
load_css("styles/style.css")

# =========================
# CONFIG
# =========================

st.set_page_config(page_title="Dashboard Films", page_icon="📽", layout="wide")

st.markdown('<div class="auth-title">🎬 Dashboard Films</div>', unsafe_allow_html=True)
#st.title("🎬 Dashboard Films")

# =========================
# chargement du BACKGROUND + SIDEBAR
# =========================
set_page_background("assets/main_background.png", True)



# =========================
# LOAD DATA CSVS
# =========================
df_display, df_ml = load_csvs()


# =========================
# SIDEBAR - définition des FILTERS 
# =========================
filtres = construction_filtres(df_display)

# =========================
# APPLY FILTERS - recalcul du dataframe sous-jacent selon les filtres définis
# =========================
filtered_df = application_filtres(df_display, filtres)

# =========================
# KPIs
# =========================

col1, col2, col3 = st.columns(3)

col1.metric("🎬 Nombre de films", len(filtered_df))

col2.metric(
    "⏱️ Durée moyenne",
    f"{filtered_df['runtimeMinutes'].mean():.1f} min"
)

col3.metric(
    "📅 Année médiane",
    f"{filtered_df['startYear'].median():.0f}"
)

st.divider()

# =========================
# GRAPHIQUES
# =========================

col1, col2 = st.columns(2)

# -------------------------
# HISTOGRAMME ANNEES
# -------------------------

with col1:

    fig_years = px.histogram(
        filtered_df,
        x="startYear",
        nbins=20,
        title="Répartition des films par année",
        color_discrete_sequence=["#ff4b4b"]
    )

    st.plotly_chart(fig_years, use_container_width=True)

# -------------------------
# ORIGINE
# -------------------------

with col2:

    origin_count = (
        filtered_df["origin_group"]
        .value_counts()
        .reset_index()
    )

    origin_count.columns = ["Origine", "Nombre"]

    fig_origin = px.pie(
        origin_count,
        names="Origine",
        values="Nombre",
        title="Répartition par origine"
    )

    st.plotly_chart(fig_origin, use_container_width=True)

# =========================
# GENRES
# =========================
# Genres en liste
filtered_df["genres_list"] = filtered_df["genres"].fillna("").apply(lambda x: x.split(","))
genre_counter = Counter()

for genres in filtered_df["genres_list"]:
    genre_counter.update(genres)

genre_df = pd.DataFrame(
    genre_counter.items(),
    columns=["Genre", "Count"]
).sort_values("Count", ascending=False)

fig_genres = px.bar(
    genre_df,
    x="Genre",
    y="Count",
    title="Genres représentés",
    color="Count",
    color_continuous_scale="reds"
)

st.plotly_chart(fig_genres, use_container_width=True)

# =========================
# TOP ACTEURS
# =========================

actor_counter = Counter()

for actors in filtered_df["actors"].dropna():
    actor_counter.update([a.strip() for a in actors.split(",")])

actor_df = pd.DataFrame(
    actor_counter.items(),
    columns=["Acteur", "Films"]
).sort_values("Films", ascending=False)

fig_actors = px.bar(
    actor_df.head(10),
    x="Films",
    y="Acteur",
    orientation="h",
    title="Acteurs les plus représentés",
    color="Films",
    color_continuous_scale="Reds"
)

st.plotly_chart(fig_actors, use_container_width=True)

# =========================
# TABLE FILMS
# =========================

st.subheader("🎞️ Films filtrés")
#pas de copy(), on veut continuer à pointer sur le même dtaframe, en cas modification filtres
renamed_df = filtered_df[
    [
        "title",
        "startYear",
        "genres",
        "directors",
        "runtimeMinutes",
        "origin_group"
    ]
]
renamed_df.rename(columns={
    "title": "Titre",
    "startYear": "Année",
    "genres": "Genres",
    "directors": "Réalisateur",
    "runtimeMinutes": "Durée (min)",
    "origin_group": "Origine"
})

st.dataframe(
    renamed_df[
        [
            "title",
            "startYear",
            "genres",
            "directors",
            "runtimeMinutes",
            "origin_group"
        ]
    ],
    use_container_width=True
)