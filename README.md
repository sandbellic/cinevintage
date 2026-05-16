# CineVintage DataScope

Ce projet est une application Streamlit pour l'exploration et la recommandation de films.
Projet réalisé avec python.

Partie 1 - Traitement et préparation des données ML et streamlit (pipeline - main.py)
A partir des sources de films Imdb et Tmdb
   1. nettoyer et filtrer Tmdb
   2. nettoyer at filtrer title_basics (souces Imdb)
   3. merge des dataframes obtenus aux étapes 1 et 2 (6735 films)
   4. Enrichissement de notre dataframe 
      4.1. adresse complète chemin poster non nul
      4.2. ajout champs producteurs et acteurs
      4.3. ajout synopsis wikipédia
      4.4. ajout synopsis / chemin poster à partir API OMDB
   5. Traduction des synopsis en français
   6. Préparation des features pour le machine learning (KNN) et enregistrement données prétraitées dans fichier csv exploitable par streamlit (df_features_encoded.csv)
   7. Préparation et enregistrement du fichier csv contenant l'ensemble des données enrichies à afficher dans streamlit 
      (df_display_enriched.csv)
      (colonnes conservées : tconst;title;originalTitle;startYear;genres;actors;directors;poster_id;overview;origin_group;runtimeMinutes)


Partie 2 - Application Streamlit - app.py
L'application est disponible pour des utilisateurs préalablement enregistrés (pages/0_connexion.py, pages/3_inscription.py)
Elle permet la visualisation de films vintage, avec critères de sélection possibles (genres, origine, réalisateur, acteur, année, durée)
Affichage par défaut des vignettes correspondant aux films sélectionnés (pages/2_films.py)
La sélection d'une vignette affiche le détail du film + 5 films recommandés grâce à l'algorithme de Machine Learning KNN (basé sur la similarité)
Dashboard films (pages/2_visualisation) : principaux KPIs de la base
Améliorations prévues : possibilité de définir et consulter ses films préférés. 

## Configuration

1. **Créer un environnement virtuel** (recommandé) :

   ```powershell
   cd "C:\Users\VIDA\Desktop\WCS\Projet 2\projet2-datascope-cinevintage"
   python -m venv .venv
   ```

2. **Activer l'environnement virtuel** :

   - Sous Windows (PowerShell) :
     ```powershell
     .\.venv\Scripts\Activate.ps1
     ```
   - Sous Windows (Invite de commandes) :
     ```cmd
     .\.venv\Scripts\activate.bat
     ```

3. **Installer les dépendances** :

   ```powershell
   pip install --upgrade pip
   pip install -r requirements.txt
   ```

## Lancer l'application

Une fois les dépendances installées et l'environnement virtuel activé :

```powershell
streamlit run app.py
```

Cela démarrera le serveur Streamlit et ouvrira l'application dans votre navigateur (généralement à `http://localhost:8501`).

---

N'hésitez pas à explorer les répertoires `pages` et `utils` pour comprendre la structure du projet.

Bon développement ! 🚀