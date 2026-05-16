import pandas as pd

#ne disposant pas de la version initiale 
df =  pd.read_csv("data/df_provisoire.csv")
colonnes_a_garder = [ 'imdb_id','originalTitle',  'budget',
       'original_language',  'overview',
       'popularity', 'poster_path', 'production_countries', 'release_date',
       'vote_average', 'vote_count', 'production_companies_name',
       'production_companies_country','title']
df = df[colonnes_a_garder]
df = df.drop_duplicates()
df.to_csv("data/tmdb_init.csv", index= False)
