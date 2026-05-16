import pandas as pd
import streamlit as st
import sqlite3
import os
from utils.helpers import build_label

# chargement des 2 fichiers récupérés du pipeline, à savoir: fichier enrichi pour appli, et fichier préparé pour le ML
# et préparation des colonnes
@st.cache_data
def load_csvs():
    df_display = pd.read_csv("data_raw/df_display_enriched.csv", delimiter=";")
    df_features = pd.read_csv("data_raw/df_features_encoded.csv")

    #préparation des colonnes
    df_display["tconst"] = df_display["tconst"].astype(str)
    df_features["tconst"] = df_features["tconst"].astype(str)
    # création des labels titres juste après chargement : title (originalTitle)
    df_display["label"] = df_display.apply(build_label, axis=1)
    # transformation colonnes en numériques
    df_display['startYear'] = pd.to_numeric(df_display['startYear'], errors="coerce")
    df_display['runtimeMinutes'] = pd.to_numeric(df_display['runtimeMinutes'], errors="coerce")

    return df_display, df_features








#fonctions liées à BDD
#construction du chemin data_raw/users.db de manière compatible Windows / Mac / Linux.
DB_PATH_users = os.path.join("data_raw", "users.db")

# fonction servant à ouvrir une connexion à la base SQLite, pour table users
def get_conn_users():
    os.makedirs(os.path.dirname(DB_PATH_users), exist_ok=True)
    return sqlite3.connect(DB_PATH_users, check_same_thread=False)

@st.cache_resource
def init_db_users():
    conn = get_conn_users()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            email TEXT,
            password_hash TEXT NOT NULL,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()

@st.cache_resource
def register_user(username, password_hash):
    user = None
    conn = get_conn_users()
    cur = conn.cursor()
    try:
        cur.execute(
            "INSERT INTO users (username, password_hash) VALUES (?, ?)",
                    (username.strip(), password_hash)
        )
        conn.commit()
        user = username.strip()
    except sqlite3.IntegrityError:
        st.error("Nom d'utilisateur déjà existant ❌")
    except sqlite3.Error as e:
        st.error(f"Erreur SQLite: {e}")
    finally:
        conn.close()

    return user if user else None

@st.cache_resource
def login_user(username, password_hash):

    conn = get_conn_users()
    cur = conn.cursor()
    cur.execute(
        """
            SELECT id, username
            FROM users
            WHERE (username = ?)
                AND password_hash = ?
        """,
            (username.strip(), password_hash)
        )
    user = cur.fetchone()
    conn.close()

    return user[0] if user else None