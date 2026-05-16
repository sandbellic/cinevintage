import pandas as pd
import numpy as np

# -----------------------------
# tmdb
# -----------------------------

def nettoyer_tmdb(df_tmdb):

    #-----------DEFINITION VARIABLES (variables qui nous permettront de faire nos catégories)
    choices = ["unknown", "0", "indé pur", "cinéma indépendant", "blockbuster"]
    budget_a_supprimer = ["unknown"]    #correspond à isna

    lang_europe = {
        "de","es","pt","pl","sv","sk","it","ro","nl","da","no","is",
        "ru","cs","sl","hr","sr","be","uk","mk","bs","el","hy","sq", "et", "ca", "fi", "hu", "lv", "lt", "bg"}

    langages_retenus = ["français", "européen"]

    colonnes_a_garder = ['imdb_id', 'origine', 'budget_category','poster_path', 'overview','original_language', 'title']

    def classify(lang):
        if pd.isna(lang):
            return "isna"
        if lang == "fr":
            return "français"
        if lang == "en":
            return "langue anglaise"
        if lang in lang_europe:
            return "européen"
        return "unknown"
    
    #-----------NETTOYAGE
    # selon l'ORIGINAL_LANGUAGE, définition de 4 catégories : fr, en , européen, unknown(cf fonctions)
    df_tmdb["origine"] = df_tmdb["original_language"].apply(classify)
    # Dans cette version on choisit de ne garder que les langues fr et européen
    df_tmdb = df_tmdb[df_tmdb["origine"].isin(langages_retenus)]

    # on convertit les valeurs BUDGET en numérique
    df_tmdb["budget"] = pd.to_numeric(df_tmdb["budget"], errors="coerce")
    #selon les valeurs de budget , on définit 5 catégories, choices = ["unknown", "0", "indé pur", "cinéma indépendant", "blockbuster"]
    conditions = [
        df_tmdb["budget"].isna(),
        df_tmdb["budget"]==0,
        (df_tmdb["budget"] < 500_000) & (df_tmdb["budget"]>1),
        (df_tmdb["budget"] >= 500_000) & (df_tmdb["budget"] < 3_000_000),
        df_tmdb["budget"] >= 3_000_000
    ]
    df_tmdb["budget_category"] = np.select(conditions, choices, default="unknown")  
    # on supprime la catégorie unknown
    df_tmdb = df_tmdb[~df_tmdb["budget_category"].isin(budget_a_supprimer)]

    # on ne va garder que les colonnes qui pourront nous servir par la suite à savoir:
    # 'imdb_id'(pour jointure merge), 'origine', 'budget_category','poster_path', 'overview', 'original_language', 'title'
    df_tmdb = df_tmdb[colonnes_a_garder]

    return df_tmdb



def nettoyer_filtrer_tmdb():
    
    # -----1. LECTURE FICHIER ET CHARGEMENT DATAFRAME

    # on va importer les données de tmdb à partir d'un csv
    # * on va la charger dans un dataframe en ignorant les lignes corrompues  => enlève environ 85 % des valeurs
    # * on va ne garder que les colonnes qui nous intéresse et/ou qui nous servirons à la filtrer
    # * on va faire les catégories pour les budgets et pour le langage d'origine 
    #
    # * on filtre et ne garde que les budgets (0, indé pur, cinéma indépendant, blockbuster), et les films dont la langue d'origine est (français, européen)
    # il reste (92216, 6)

    # permet de lire les données "sales" et ignore les lignes corrompues
    #df_tmdb_full = pd.read_csv(
    #    "data/tmdb_full.csv",
    #    engine="python",
    #    dtype=str,
    #    on_bad_lines="skip"
    #)

    #--------2. NETTOYAGE SELON LES CRITERES RETENUS
    #df_tmdb_full = nettoyer_tmdb(df_tmdb_full)
    #on fait un fichier csv de ce 1er set de données
    #df_tmdb_full.to_csv("data/dataframe/df_tmdb_full.csv", sep=";", index=False)
    

    # -----------------
    # EN RAISON DE L ABSENCE DE L INTEGRALITE DU CODE SOURCE REALISE PAR UN DE MES COLLEGUES ON VA PARTIR NON PAS DE 
    # L INTEGRALITE DE LA BASE MAIS DU 1ER FICHIER FOURNI  
    # ----------------------

    # -----1. LECTURE FICHIER ET CHARGEMENT DATAFRAME
    df_tmdb = pd.read_csv("data/tmdb_init.csv")

    #--------2. NETTOYAGE SELON LES CRITERES RETENUS
    df_tmdb =  nettoyer_tmdb(df_tmdb)
    #on fait un fichier csv de ce set de données
    df_tmdb.to_csv("data/dataframe/df_tmdb.csv", sep=";", index=False)
    return df_tmdb


# -----------------------------
# title_basics
# -----------------------------
def nettoyer_filtrer_title_basics():
    url_basics =  "https://datasets.imdbws.com/title.basics.tsv.gz"   #création de la variable permettant de stocké le chemin d'accée
    df_basics = pd.read_csv(url_basics , sep='\t')

    #-----------------------
    #variables retenues pour nos filtres
    #-----------------------  
    # filtrage sur les années de sorties
    min_date = 1940
    max_date = 2025
    bins_periode = [0, 1980, 2000, 2015, 2100]
    labels_periode = ['Classiques', 'Modernes', 'Récents', 'Très récents']

    #filtrage sur les durées des films (en min)  - initialement on était sur 45, choix à porter à 60
    min_duree = 60
    max_duree = 210   #3h30
    bins_duree = [60, 90, 120, 210]
    labels_duree = ['Moyens métrages', 'Longs métrages', 'Très longs métrages']

    #filtrage sur les genres retenus
    genres_a_garder = ["Drama","Comedy","Documentary","Romance","Action"]

    #filtrage type film retenus
    #types_film = ["movie", "short"]   --- décision d'enlever les courts métrages
    types_film = ["movie"]


    #-----------------------
    # NETTOYAGE & FILTRES
    #-----------------------

    #Suppression des lignes mal formatées pour nos filtres
    df_basics.drop(df_basics[df_basics['genres'] == "\\N"].index, inplace=True)
    df_basics.drop(df_basics[df_basics['startYear'] == "\\N"].index, inplace=True)
    df_basics.drop(df_basics[df_basics['runtimeMinutes'] == "\\N"].index, inplace=True)

    #Conversion de startYear et runtimeMinutes en numéric pour pouvoir les exploiter
    df_basics['startYear'] = pd.to_numeric(df_basics['startYear'], errors="coerce")
    df_basics['runtimeMinutes'] = pd.to_numeric(df_basics['runtimeMinutes'], errors = "coerce")

    # Suppression des doublons
    df_basics.drop_duplicates()


    # filtres -------
    #on enlève les films pour adultes :  isAdult=1
    df_basics = df_basics[df_basics["isAdult"] == 0]

    #on ne garde que les films ou les courts-métrages
    df_basics = df_basics[df_basics["titleType"].isin(types_film)]

    # Filtre année de sortie comprise entre min_date et max_date (inclus)
    df_basics = df_basics[(df_basics['startYear'] >= min_date) & (df_basics['startYear'] <= max_date)]

    # Filtre durée film comprise entre min_duree et max_duree 
    df_basics = df_basics[(df_basics['runtimeMinutes'] >= min_duree) & (df_basics['runtimeMinutes'] <= max_duree)]

    # Filtre genre du film
    df_basics["genres"] = df_basics["genres"].str.split(",")
    df_basics = df_basics.explode("genres").reset_index(drop=True)
    df_basics["genres"] = df_basics["genres"].str.strip()
    # on ne garde que les genres correspondant aux éléments de la liste genres_a_garder
    df_basics = df_basics[df_basics['genres'].isin(genres_a_garder)]
    #on regroupe à nouveau par film après filtrage, en ne conservant que les colonnes intéressantes
    df_basics = df_basics.groupby(["tconst","titleType","originalTitle","startYear","runtimeMinutes"])["genres"].apply(list).reset_index()
    #retour au format string 
    df_basics["genres"] = df_basics["genres"].apply(lambda lst: ",".join(lst))

    df_basics['periode'] = pd.cut(df_basics['startYear'],bins=bins_periode, labels=labels_periode)
    df_basics['duree'] = pd.cut(df_basics['runtimeMinutes'],bins=bins_duree, labels=labels_duree)

    df_basics.to_csv("data/dataframe/df_basics.csv", sep=";", index=False)

    return df_basics


def merge_tmdb_basics(df_tmdb, df_basics):
    colonnes_a_garder = ['tconst', 'original_language', 'budget','poster_path', 'overview', 'title', 'originalTitle','startYear','runtimeMinutes','genres','period','duree']
    #merge
    df_merge = pd.merge(df_tmdb, df_basics, left_on= 'imdb_id', right_on = 'tconst', how='inner')
    df_merge = df_merge.drop(['imdb_id','titleType'], axis=1)
    #enregistrement dataframe
    df_merge.to_csv("data/dataframe/df_merge.csv", sep=";", index=False)
    return df_merge