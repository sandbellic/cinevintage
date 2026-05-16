import pandas as pd

from traitements_tmdb_imbd import nettoyer_filtrer_tmdb, nettoyer_filtrer_title_basics, merge_tmdb_basics
from enrichissements import *
from machine_learning import features_kmeans

def main():
    df_tmdb = nettoyer_filtrer_tmdb()
    print("df_tmdb contruit")
    df_title_basics = nettoyer_filtrer_title_basics()
    print("df_title_basics construit")
    df_merge = merge_tmdb_basics(df_tmdb, df_title_basics)
    print(f"merge principal réalisé : {df_merge.shape[0]} enregistrements")

    #enrichissement de notre fichier
    df_enrichi = enrichissement_chemin_poster(df_merge)
    print("df_enrichi, dataframe enrichi avec chemin complet poster")
    df_enrichi = enrichissement_producteurs_acteurs(df_enrichi)
    print("df_enrichi, dataframe enrichi avec acteurs et producteurs")
    df_enrichi = enrichissement_wikipedia(df_enrichi)
    print("df_enrichi, dataframe enrichi avec résumés/overview wikipédia")
    df_non_enrichi = df_enrichi[df_enrichi["poster_path"].isna() | df_enrichi["overview"].isna()]
    print(f"il reste {df_non_enrichi.shape[0]} enregistrements sans poster_path et/ou overview, à traiter avec API OMDB")
    df_enrichi = enrichissement_API_OMDB(df_enrichi)
    print("df_enrichi, dataframe enrichi avec poster_path/overview API OMDB")

    #une fois tous les enrichissements effectués, on va traduire l'ensemble des overview en français
    df_enrichi = traduction_overview(df_enrichi)
    print("overview traduites en français")
    print('/n')
    print('Traitements terminés: on va maintenant générer nos fichiers pour application streamlit')

    # préparation des features pour le machine learning et enregistrement données prétraitées dans
    # fichier csv exploitable par streamlit
    features_kmeans(df_enrichi)
    print("fichier pour machine learning généré")

    # préparation et enregistrement du fichier csv contenant l'ensemble des données enrichies à afficher dans streamlit
    # colonnes conservées : tconst;title;originalTitle;startYear;genres;actors;directors;poster_id;overview;origin_group;runtimeMinutes
    enrichi_pour_streamlit(df_enrichi)
    print("fichier pour affichage données streamlit généré")
    print("Traitement complet terminé!")

if __name__ == "__main__":
    main()