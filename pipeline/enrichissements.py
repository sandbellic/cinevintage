import pandas as pd
import numpy as np
import wikipediaapi
import time
import requests
from deep_translator import GoogleTranslator


def enrichissement_chemin_poster(df_films):
    chemin_a_ajouter = "https://image.tmdb.org/t/p/original"
    df_films['poster_path'] = df_films['poster_path'].apply(lambda x : x if pd.isna(x) or x == "" else chemin_a_ajouter + x)
    df_films.to_csv("data/dataframe/df_films_enrichis.csv", sep=";", index=False)
    return df_films
 

def enrichissement_producteurs_acteurs(df_films):

    # ---------------------------
    # --------- CHARGEMENT IDENTIFIANTS producteurs et acteurs/actrices ayant participés aux films retenus
    # ---------------------------

    set_films = set(df_films["tconst"].dropna())

    url = "https://datasets.imdbws.com/title.principals.tsv.gz"
    #comme le fichier contient beaucoup de lignes, on va les lire par blocs de 300000, d'où le chunksize. 
    # si la ligne est mal formatée, elle sera ignorée
    # on retiendra 3 champs : tconst (identifiant film), nconst(identifiant personne dont producteur/acteur/actrice) et category (dont producteur/acteur/actrice)
    # si l'identifiant du film fait partie du set de films retenus et que la personne est producteur/acteur/actrice, on ajoute l'enregistrement à liste_ident_prod_act
    liste_ident_prod_act = []

    for chunk in pd.read_csv(
        url,
        sep="\t",
        usecols=["tconst", "nconst", "category"],
        dtype={"tconst": "string", "nconst": "string", "category": "string"},
        chunksize=300_000,    
        on_bad_lines="skip"
    ):
        chunk = chunk[chunk["tconst"].isin(set_films)]
        chunk = chunk[chunk["category"].isin(["director", "actor", "actress"])]

        if not chunk.empty:
            liste_ident_prod_act.append(chunk)

    df_ident_prod_act = pd.concat(liste_ident_prod_act, ignore_index=True)    

    # ---------------------------
    # --------- CHARGEMENT NOMS producteurs et acteurs/actrices ayant participés aux films retenus
    # ---------------------------

    url_names = "https://datasets.imdbws.com/name.basics.tsv.gz" 
    df_names = pd.read_csv(url_names, sep="\t")

    df_named_prod_act = pd.merge(df_ident_prod_act, df_names, on="nconst", how="left")
    df_named_prod_act = df_named_prod_act.dropna(subset=["primaryName"])
    df_named_prod_act = df_named_prod_act.drop_duplicates(["tconst", "primaryName"])
    # création dataframe : directors et actors

    df_directors = (
        df_named_prod_act[df_named_prod_act["category"] == "director"]
        .groupby("tconst")["primaryName"]
        .agg(", ".join)
        .reset_index()
        .rename(columns={"primaryName": "directors"})
        )

    df_actors = (
        df_named_prod_act[df_named_prod_act["category"].isin(["actor", "actress"])]
        .groupby("tconst")["primaryName"]
        .agg(", ".join)
        .reset_index()
        .rename(columns={"primaryName": "actors"})
        )
    #merge des dataframes
    df_films = (
        df_films
        .merge(df_directors, on="tconst", how="left")
        .merge(df_actors, on="tconst", how="left")
    )
    df_films.to_csv("data/dataframe/df_films_enrichis.csv", sep=";", index=False)
    return df_films


# ------------------------
# -------------WIKIPEDIA
# ------------------------
#on cherche à enrichir le champ overview avec les données de wikipedia
def enrichissement_wikipedia(df_films):
     
    # Dictionnaire des sections susceptibles de contenir les résumés selon langue
    SECTION_BY_LANG = {
        "fr": ["Synopsis", "Résumé", "Intrigue"],
        "en": ["Plot", "Synopsis"],
        "it": ["Trama"],
        "es": ["Sinopsis", "Argumento", "Trama"],
        "pt": ["Enredo", "Sinopse"],
        "de": ["Handlung"],
        "nl": ["Verhaal", "Plot"],
    }

    # fonction récursive, recherche dans les sections d'une page et ses sous-sections, un titre de section correspondant 
    # au résumé (ie en fr c'est un titre appartenant à [synopsis, résumé ou intrigue])
    # si trouvé et que le texte lié au titre est non vide ou d'un contenu "conséquent", on renvoie le texte 
    # sinon on continue à explorer les sections 
    def find_section_text(sections, allowed_titles):
        allowed = {t.lower() for t in allowed_titles}
        for s in sections:
            if s.title and s.title.lower() in allowed and s.text and len(s.text.strip()) > 50:
                return s.text.strip()
            sub = find_section_text(s.sections, allowed_titles)
            if sub:
                return sub
        return None

    #A partir d'une page wiki chargé dans le bon langage, on va chercher si existence d'un résumé correspondant au titre du film
    # on le retourne si OK, sinon None
    def fetch_wiki_overview(lang, title):
        if not lang or pd.isna(lang) or not title or pd.isna(title):
            return None     #manque des infos => recherche inutile

        lang = str(lang).lower()                    #normalisation de la langue
        allowed_titles = SECTION_BY_LANG.get(lang)  #on charge les sections correspondant à la langue
        if not allowed_titles:                      #fin si pas de section
            return None
        #création du client wiki 
        wiki = wikipediaapi.Wikipedia(          
            user_agent="MovieRecoApp/1.0 (contact: team@example.com)",
            language=lang
        )
        #chargement de la page (si elle existe)
        page = wiki.page(str(title))
        if not page.exists():
            return None
        # recherche sur les sections de la page, d'une correspondant au résumé
        return find_section_text(page.sections, allowed_titles)
    
    #parmi les films sans résumé, on va rechercher s'il en existe un dans page WIKI
    mask_wiki = df_films["overview"].isna()  
    idxs = df_films.index[mask_wiki]  
    
    #on crée une colonne vide pour stocker les overview wiki trouvé
    df_films["wiki_overview"] = None
    #on boucle sur les index pour récupérer langue et titre et tente de récupérer le résumé dans wiki, si ok alimentation colonne wiki_overview
    for n, idx in enumerate(idxs, start=1):   #ajout compteur n à partir de 1, sert uniquement à afficher la progression du traitement
        #récupération de la langue origine et titre original
        lang = df_films.at[idx, "original_language"]
        title = df_films.at[idx, "originalTitle"]
        if pd.isna(title) or str(title).strip() == "":
            title = df_films.at[idx, "title"]    #fallback si le titre original manque on utilise le titre standard
        try:
            txt = fetch_wiki_overview(lang, title)
            if txt:
                df_films.at[idx, "wiki_overview"] = txt
        except:
            pass

        if n % 100 == 0:   #affichage et sauvegarde progressifs
            print(f"{n}/{len(idxs)} traités (Wiki)")
            df_films.to_csv("df_display_checkpoint_wiki.csv", index=False)    #
        time.sleep(0.2)  # important pour ne pas surcharger Wikipedia

        # Fusionner dans overview_final
        df_films["overview"] = df_films["overview"].fillna(df_films["wiki_overview"])

    df_films.to_csv("data/dataframe/df_films_enrichis.csv", sep=";", index=False)
    return df_films


# ------------------------
# API OMDB
# ------------------------
def enrichissement_API_OMDB(df_films):
    #l'enrichissement va se faire à l'aide d'un API. On va rechercher parmi les films ne possédant ni
    #poster_path ni overview, si on trouve la valeur correspondante via l'API
    OMDB_API_KEY = "575676ee"   # clé nécessaire pour accéder à l'API.
    #A noter: avec cette clé on ne dispose que de 1000 enregistrements par jour
    #on peut donc être amené à gérer cet enrichissement particulier sur plusieurs jours ou en définissant successivement 
    #plusieurs clés si le nb de posters manquants ou d'overview manquants sont > 1000

    #fonction de connexion à l'API avec la clé
    def fetch_omdb(imdb_id):
        url = "http://www.omdbapi.com/"
        params = {"apikey": OMDB_API_KEY, "i": tconst, "plot": "short", "r": "json"}
        r = requests.get(url, params=params, timeout=20)
        return r.json()
    
    # Boucle d’enrichissement (avec logs + sauvegarde intermédiaire)
    if ({'omdb_plot', 'omdb_poster', 'omdb_status'}.issubset(df_films.columns)):   
        pass
    else:
        #création de colonnes vides
        df_films["omdb_plot"] = np.nan
        df_films["omdb_poster"] = np.nan
        df_films["omdb_status"] = np.nan  # OK / erreur
    #on sélectionne les films dont les poster et / ou les résumés sont vides et/ou status sont vides (cas où on va passer sur x jours)
    mask = df_films["poster_path"].isna() | df_films["overview"].isna() | df_films["omdb_status"].isna()
    df_to_enrich = df_films[mask].copy()
    targets = df_to_enrich["tconst"].unique()

    for i, tconst in enumerate(targets, start=1):
        data = fetch_omdb(tconst)

        if data and data.get("Response") == "True":
            plot = data.get("Plot")
            poster = data.get("Poster")

            if plot and plot != "N/A":
                df_films.loc[df_films["tconst"] == tconst, "omdb_plot"] = plot
            if poster and poster != "N/A":
                df_films.loc[df_films["tconst"] == tconst, "omdb_poster"] = poster

            df_films.loc[df_films["tconst"] == tconst, "omdb_status"] = "OK"
        else:
            df_films.loc[df_films["tconst"] == tconst, "omdb_status"] = data.get("Error", "Unknown error") if data else "No response"

        # tous les 100 enregistrements affichage message + enregistrement intermédiare en cas d'incident
        if i % 100 == 0:
            print(f"{i}/{len(targets)} traités")
            df_films.to_csv("data/dataframe/df_display_checkpoint.csv", sep=";", index=False)
        time.sleep(0.12)  # pour éviter de se faire bloquer
    

        df_films.loc[df_films["poster_path"].isna(), "poster_path"] = df_films["omdb_poster"]
        df_films.loc[df_films["overview"].isna(), "overview"] = df_films["omdb_plot"]

        df_films.to_csv("data/dataframe/df_films_enrichis.csv", sep=";", index=False)
        return df_films
    


def traduction_overview(df_films):
    df_films['overview'] = df_films['overview'].apply(lambda x: x if pd.isna(x) else GoogleTranslator(source='auto', target='fr').translate(x) )
    df_films.to_csv("data/dataframe/df_films_enrichis.csv", sep=";", index=False)
    return df_films


def enrichi_pour_streamlit(df_films):
    # préparation et enregistrement du fichier csv contenant l'ensemble des données enrichies à afficher dans streamlit
    # colonnes conservées : tconst;title;originalTitle;startYear;genres;actors;directors;poster_id;overview;origin_group;runtimeMinutes
    colonnes_a_garder = ['tconst', 'title', 'originalTitle', 'startYear', 'genres', 'actors', 'directors', 'poster_path', 'overview', 'origine', 'runtimeMinutes']
    df_films = df_films[colonnes_a_garder]
    df_films = df_films.rename(columns={'poster_path': 'poster_id', 'origine': 'origin_group'})
    df_films.to_csv("../data_raw/df_features_encoded.csv", sep=";", index=False)
