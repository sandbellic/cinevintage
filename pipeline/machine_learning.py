import pandas as pd

from sklearn.preprocessing import OrdinalEncoder, MultiLabelBinarizer, Normalizer
from sklearn.neighbors import NearestNeighbors

def features_kmeans(df):
    colonnes_a_garder = ["tconst", "originalTitle", "startYear", "runtimeMinutes", "origine", "budget_category", "genres"]
    df_ml = df[colonnes_a_garder]

    # --------------
    # PREPROCESSING
    # --------------

    # encodage du GENRE avec encoder multilabel
    # on crée un df contenant en colonne le nom des différents genres, en index, l'index de df_ml
    df_ml["genres"] = df_ml["genres"].fillna("").str.split(",")  #On transforme en liste 
    mlb = MultiLabelBinarizer()

    df_genres_encoded = pd.DataFrame(
        mlb.fit_transform(df_ml["genres"]),
        columns='genre_' + mlb.classes_,
        index=df_ml.index
    )

    # encodage de l'ORIGINE -  get_dummies pour le OneHot (le OneHotEncoder aurait été plus propre) 
    # (Colonne européen implicite : comme uniquement 2 valeurs, si le vecteur ne part pas coté origine français il sera forcément européen)
    df_origine_encoded = pd.get_dummies(df_ml["origine"], drop_first=True).astype(int)

    #encodage du BUDGET avec un encoder ordinal puisque existence d'une relation de hiérarchie 
    encoder = OrdinalEncoder()
    df_ml["budget"] = encoder.fit_transform(df_ml[["budget_category"]]).astype(int)[:, 0]

    # encodage des features numériques. Nécessité de les normaliser pour que l'année ne domine pas
    num_features = df_ml[["startYear", "runtimeMinutes", "budget"]]
    normalizer = Normalizer()
    df_num_scaled = pd.DataFrame(
            normalizer.fit_transform(num_features),
            columns=num_features.columns,   # garde les noms d'origine
            index=df_ml.index
            )

    #Construction de X: on assemble les features numériques normalisées, origine encodée, genres multi-hot, avec le tconst du df_ml
    #Comme les DataFrames ont le même index (0, 1, 2, 3, ...), le plus simple est une concaténation horizontale.
    X =  pd.concat([df_ml[['tconst']], df_num_scaled, df_origine_encoded, df_genres_encoded], axis=1)

    # noms des colonnes pour fichier csv 
    #tconst,startYear,runtimeMinutes,budget,français,genre_Action,genre_Comedy,genre_Documentary,genre_Drama,genre_Romance
    #Export pour le ML de streamlit, on a une virgule en délimiter
    X.to_csv("../data_raw/df_features_encoded.csv",  index=False)
    #return X


# construction et entrainement du modele Kmeans
def build_train_model(df_features_encoded):            #le df ici est le fichier csv préparé pour le ML: df_features_encoded.csv
    X_df = df_features_encoded.drop(columns=["tconst"])            #on ne garde que les features numériques
    knn = NearestNeighbors(metric="cosine")
    knn.fit(X_df.values)                                   #Le modèle mémorise tous les vecteurs de films
    #on crée un dictionnaire de correspondance { 'ttc001':0, 'ttc002':1, 'ttc044':3, ...}
    id_to_idx = pd.Series(df_features_encoded.index, index=df_features_encoded["tconst"]).to_dict()
    return knn, X_df, id_to_idx    #la fonction renvoie : le modèle, les features, le dictionnaire


#fonction de recherche des n_reco recommandations à partir du tconst d'un film et du dataframe des films
def recommend_by_tconst(selected_tconst: str, df_features_encoded, knn, X_df, id_to_idx, n_reco: int = 5):

    if selected_tconst not in id_to_idx:
        raise ValueError(f"tconst introuvable: {selected_tconst}")
    #on récupère l'indice correspondant à la clé tconst
    idx = id_to_idx[selected_tconst]  
    # on recherche les n_reco + 1 films les + proches des valeurs de notre film (n+1 car le film fera partie de la sélection, car 
    # proche de lui-même - distance = 0, et on souhaite 5 recos) 
    # on obtient les indices de films recommandés + leur distance 
    distances, indices = knn.kneighbors([X_df.iloc[idx].values], n_neighbors=n_reco + 1)
    #liste des indices des 5 films recommandés
    reco_idx = [i for i in indices[0] if i != idx][:n_reco]
    #liste des distances des 5 films recommandés
    reco_dist = [d for i, d in zip(indices[0], distances[0]) if i != idx][:n_reco]

    #dataframe result contenant les identifiants des 5 films recommandés (tconst) + distance
    result = df_features_encoded.iloc[reco_idx][["tconst"]]
    result["distance_cosine"] = reco_dist
    return result

# test complet ML
#df_features = pd.read_csv("data/dataframe/df_films_enrichis.csv", sep=";")
#print("passe features chargement")
#features_kmeans(df_features)
#print('fin preprocessing')
#df_features_encoded = pd.read_csv("../data_raw/df_features_encoded.csv")
#knn, X_df, id_to_idx = build_train_model(df_features_encoded)
#result = recommend_by_tconst("tt6226408",df_features_encoded, knn, X_df, id_to_idx)
#print(result)