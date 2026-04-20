import pandas as pd

def get_recommendations(title, df, cosine_sim):
    """
    Get top 5 movie recommendations based on cosine similarity.
    """
    # Lowercase the title for case-insensitive matching
    title_lower = title.lower()
    df['title_lower'] = df['title'].str.lower()
    
    # Check if the title exists in the dataset
    if title_lower not in df['title_lower'].values:
        return {"error": "Movie not found in the dataset. Please try another title."}
    
    # Get the index of the movie that matches the title
    idx = df[df['title_lower'] == title_lower].index[0]
    
    # Get the pairwise similarity scores of all movies with that movie
    sim_scores = list(enumerate(cosine_sim[idx]))
    
    # Sort the movies based on the similarity scores
    sim_scores = sorted(sim_scores, key=lambda x: x[1], reverse=True)
    
    # Get the scores of the 5 most similar movies (ignoring the first one which is the movie itself)
    sim_scores = sim_scores[1:6]
    
    # Get the movie indices
    movie_indices = [i[0] for i in sim_scores]
    
    # Return the top 5 most similar movies as a list of dictionaries
    recommendations = df.iloc[movie_indices][['title', 'release_year', 'listed_in', 'description']].to_dict('records')
    return {"recommendations": recommendations}
