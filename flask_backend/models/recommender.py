import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

df = pd.read_csv('data/movies.csv')

# Combine relevant text columns
df['combined_features'] = df['genres'] + " " + df['description']

# Create TF-IDF matrix
tfidf = TfidfVectorizer(stop_words='english')
tfidf_matrix = tfidf.fit_transform(df['combined_features'])

# Compute similarity matrix
similarity = cosine_similarity(tfidf_matrix)

# Recommendation function
def get_recommendations(movie_title):
    if movie_title not in df['title'].values:
        return ["Movie not found! Try another title."]
    
    idx = df.index[df['title'] == movie_title][0]
    sim_scores = list(enumerate(similarity[idx]))
    sim_scores = sorted(sim_scores, key=lambda x: x[1], reverse=True)
    sim_scores = sim_scores[1:6]  # top 5 similar movies
    movie_indices = [i[0] for i in sim_scores]
    return df['title'].iloc[movie_indices].tolist()
