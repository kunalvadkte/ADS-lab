from flask import Flask, render_template, request, jsonify
import joblib
import os
from utils.recommend import get_recommendations

app = Flask(__name__)

# Load models globally
movies_df = None
cosine_sim = None
movie_titles = []

def load_models():
    global movies_df, cosine_sim, movie_titles
    try:
        movies_df = joblib.load('model/movies.pkl')
        cosine_sim = joblib.load('model/similarity.pkl')
        movie_titles = movies_df['title'].tolist()
        print("Models loaded successfully!")
    except FileNotFoundError:
        print("Models not found. Please run train.py first.")

load_models()

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/recommend', methods=['POST'])
def recommend():
    data = request.get_json()
    title = data.get('title')
    
    if not title:
        return jsonify({"error": "Please provide a movie title."}), 400
        
    if movies_df is None or cosine_sim is None:
         return jsonify({"error": "Models are not loaded on the server."}), 500

    result = get_recommendations(title, movies_df, cosine_sim)
    return jsonify(result)

@app.route('/autocomplete', methods=['GET'])
def autocomplete():
    query = request.args.get('q', '').lower()
    if not query:
        return jsonify([])
    
    # Return top 10 matching titles
    matches = [t for t in movie_titles if query in str(t).lower()][:10]
    return jsonify(matches)

if __name__ == '__main__':
    app.run(debug=True, port=5000)
