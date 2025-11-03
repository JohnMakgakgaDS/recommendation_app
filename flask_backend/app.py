from flask import Flask, request, jsonify
from flask_cors import CORS
import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity

app = Flask(__name__)
CORS(app)  # Enable CORS for Flutter

# Load ratings dataset
df = pd.read_csv('data/ratings.csv')
df.columns = df.columns.str.strip()

# Create user-item matrix
user_movie_matrix = df.pivot_table(index='user_id', columns='movie', values='rating').fillna(0)

# Compute cosine similarity between users
user_similarity = cosine_similarity(user_movie_matrix)
user_similarity_df = pd.DataFrame(user_similarity, index=user_movie_matrix.index, columns=user_movie_matrix.index)

def get_recommendations(user_id, top_n=5):
    if user_id not in user_movie_matrix.index:
        return ["User not found! Try user_id 1–4."]
    
    # Find similar users
    similar_users = user_similarity_df[user_id].sort_values(ascending=False)[1:3]
    similar_user_ids = similar_users.index.tolist()
    
    # Aggregate ratings from similar users
    similar_users_ratings = user_movie_matrix.loc[similar_user_ids].mean(axis=0)
    
    # Exclude movies the current user already rated
    user_rated_movies = user_movie_matrix.loc[user_id]
    unrated_movies = similar_users_ratings[user_rated_movies == 0]
    
    # Recommend top N
    top_movies = unrated_movies.sort_values(ascending=False).head(top_n).index.tolist()
    
    return top_movies if top_movies else ["No new recommendations available."]

@app.route('/recommend', methods=['POST'])
def recommend():
    data = request.get_json()
    if not data or 'user_id' not in data:
        return jsonify({'error': 'Missing user_id'}), 400
    
    try:
        user_id = int(data['user_id'])
    except ValueError:
        return jsonify({'error': 'user_id must be integer'}), 400
    
    recommendations = get_recommendations(user_id)
    
    return jsonify({
        'user_id': user_id,
        'recommendations': recommendations
    })

if __name__ == '__main__':
    # Run on all interfaces so emulator/device can reach it
    app.run(host='0.0.0.0', port=5000, debug=True)
