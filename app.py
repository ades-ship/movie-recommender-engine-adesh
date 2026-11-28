import time
import os
import streamlit as st
import pickle
import gzip
import pandas as pd
import requests

start_time = time.time()

# Get TMDB API key from environment variable (MUST be set in Streamlit Cloud secrets)
TMDB_API_KEY = os.getenv("TMDB_API_KEY")
if not TMDB_API_KEY:
    st.error("❌ TMDB_API_KEY not configured. Please add it to Streamlit Cloud secrets.")
    st.stop()

TMDB_BASE_URL = "https://api.themoviedb.org/3"
TMDB_IMAGE_BASE_URL = "https://image.tmdb.org/t/p/w185"

def fetch_poster(movie_id):
    try:
        url = f"{TMDB_BASE_URL}/movie/{movie_id}?api_key={TMDB_API_KEY}&language=en-US"
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        data = response.json()
        if data.get('poster_path'):
            return f"{TMDB_IMAGE_BASE_URL}{data['poster_path']}"
        return "https://via.placeholder.com/185x278?text=No+Poster"
    except requests.exceptions.RequestException as e:
        st.warning(f"Could not fetch poster for movie ID {movie_id}: {e}")
        return "https://via.placeholder.com/185x278?text=Error"

def recommend(movie):
    try:
        movie_index = movies[movies['title'] == movie].index[0]
        distances = similarity[movie_index]
        movies_list = sorted(list(enumerate(distances)), reverse=True, key=lambda x: x[1])[1:6]
        recommended_movies = []
        recommended_movies_posters = []
        for i in movies_list:
            movie_id = movies.iloc[i[0]].id
            recommended_movies.append(movies.iloc[i[0]].title)
            recommended_movies_posters.append(fetch_poster(movie_id))
        return recommended_movies, recommended_movies_posters
    except IndexError:
        st.error(f"Movie '{movie}' not found in database")
        return [], []
    except Exception as e:
        st.error(f"Error generating recommendations: {e}")
        return [], []

try:
    with open('movie_dict.pkl', 'rb') as movie_dict_file:
        movies_dict = pickle.load(movie_dict_file)
    movies = pd.DataFrame(movies_dict)
    with gzip.open('similarity.pkl.gz', 'rb') as similarity_file:
        similarity = pickle.load(similarity_file)
except FileNotFoundError as e:
    st.error(f"Required data file not found: {e}")
    st.stop()
except Exception as e:
    st.error(f"Error loading data files: {e}")
    st.stop()

st.title('🎬 Movie Recommender System')
selected_movie = st.selectbox('Select a movie to get recommendations:', movies['title'].values)

if st.button('Recommend', type="primary"):
    with st.spinner('Finding recommendations...'):
        names, posters = recommend(selected_movie)
    if names and posters:
        cols = st.columns(5)
        for idx, col in enumerate(cols):
            with col:
                st.text(names[idx])
                st.image(posters[idx], use_container_width=True)
    else:
        st.warning("No recommendations could be generated. Please try another movie.")

st.caption(f"Execution time: {time.time() - start_time:.2f} seconds")
