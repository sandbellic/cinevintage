import pandas as pd
import streamlit as st
from sklearn.neighbors import NearestNeighbors

# =========================
# KNN
# =========================

@st.cache_resource
def build_knn_model(df_features):
    X = df_features.drop(columns=["tconst"])
    knn = NearestNeighbors(metric="cosine")
    knn.fit(X.values)
    # mapping tconst -> index ligne
    id_to_idx = pd.Series(df_features.index, index=df_features["tconst"]).to_dict()
    return knn, X, id_to_idx


def recommend_by_tconst(tconst: str, df_features_encoded, knn, X: pd.DataFrame, id_to_idx: dict, n_reco: int = 5):
    if tconst not in id_to_idx:
        raise ValueError("tconst introuvable dans df_features_encoded.")
    idx = id_to_idx[tconst]

    distances, indices = knn.kneighbors([X.iloc[idx].values], n_neighbors=n_reco + 1)

    reco_idx = [i for i in indices[0] if i != idx][:n_reco]
    reco_dist = [d for i, d in zip(indices[0], distances[0]) if i != idx][:n_reco]

    #dataframe result contenant les identifiants des 5 films recommandés (tconst) + distance
    result = df_features_encoded.iloc[reco_idx][["tconst"]]
    result["distance_cosine"] = reco_dist
    return result
    #retourne les tconst et les distances

