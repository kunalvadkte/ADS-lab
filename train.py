import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import joblib
import os

def clean_data(x):
    if isinstance(x, list):
        return [str.lower(i.replace(" ", "")) for i in x]
    else:
        if isinstance(x, str):
            return str.lower(x.replace(" ", ""))
        else:
            return ''

def process_and_train():
    print("Loading dataset...")
    # Read the dataset
    df = pd.read_csv('netflix_titles.csv')
    
    # Select relevant features
    features = ['title', 'director', 'cast', 'listed_in', 'description', 'release_year']
    
    # Fill missing values
    for feature in ['director', 'cast', 'listed_in', 'description']:
        df[feature] = df[feature].fillna('')
    
    # We will only keep the first few elements of cast, director, listed_in to reduce noise
    df['cast_list'] = df['cast'].apply(lambda x: [i.strip() for i in x.split(',')] if x else [])
    df['director_list'] = df['director'].apply(lambda x: [i.strip() for i in x.split(',')] if x else [])
    df['genre_list'] = df['listed_in'].apply(lambda x: [i.strip() for i in x.split(',')] if x else [])
    
    # Apply cleaning to remove spaces and convert to lowercase for the tags
    df['cast_cleaned'] = df['cast_list'].apply(clean_data)
    df['director_cleaned'] = df['director_list'].apply(clean_data)
    df['genre_cleaned'] = df['genre_list'].apply(clean_data)
    
    # Combine into a single tags string
    def create_tags(row):
        return ' '.join(row['cast_cleaned']) + ' ' + \
               ' '.join(row['director_cleaned']) + ' ' + \
               ' '.join(row['genre_cleaned']) + ' ' + \
               row['description'].lower()
               
    print("Engineering features...")
    df['tags'] = df.apply(create_tags, axis=1)
    
    # Initialize TF-IDF Vectorizer
    # We use stop_words='english' to remove common words
    tfidf = TfidfVectorizer(stop_words='english', max_features=5000)
    
    print("Vectorizing text data...")
    # Fit and transform the tags
    tfidf_matrix = tfidf.fit_transform(df['tags'])
    
    print("Calculating cosine similarity...")
    # Calculate Cosine Similarity
    # Using linear_kernel or dot product is same as cosine_similarity for normalized tf-idf vectors
    cosine_sim = cosine_similarity(tfidf_matrix, tfidf_matrix)
    
    print("Saving models to disk...")
    # Create the model directory if it doesn't exist
    os.makedirs('model', exist_ok=True)
    
    # We only need 'title', 'release_year', 'listed_in', 'description' for display
    movies_df = df[['title', 'release_year', 'listed_in', 'description']]
    
    joblib.dump(movies_df, 'model/movies.pkl')
    joblib.dump(cosine_sim, 'model/similarity.pkl')
    print("Training complete! Models saved in 'model/' directory.")

if __name__ == "__main__":
    process_and_train()
