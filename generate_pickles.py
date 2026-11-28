import gzip
import pickle
from pathlib import Path

import pandas as pd
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.metrics.pairwise import cosine_similarity


ROOT = Path(__file__).resolve().parent
MOVIES_PATH = ROOT / "movies.pkl"
MOVIE_DICT_PATH = ROOT / "movie_dict.pkl"
SIMILARITY_PATH = ROOT / "similarity.pkl.gz"


def main():
    movies = pd.read_pickle(MOVIES_PATH)
    required_columns = {"id", "title", "tags"}
    missing_columns = required_columns.difference(movies.columns)
    if missing_columns:
        raise ValueError(f"movies.pkl is missing required columns: {sorted(missing_columns)}")

    movie_dict = movies[["id", "title"]].to_dict()
    with MOVIE_DICT_PATH.open("wb") as movie_dict_file:
        pickle.dump(movie_dict, movie_dict_file, protocol=pickle.HIGHEST_PROTOCOL)

    vectors = CountVectorizer(max_features=5000, stop_words="english").fit_transform(movies["tags"])
    similarity = cosine_similarity(vectors)
    with gzip.open(SIMILARITY_PATH, "wb", compresslevel=9) as similarity_file:
        pickle.dump(similarity, similarity_file, protocol=pickle.HIGHEST_PROTOCOL)

    print(f"Generated {len(movies)} movie records and similarity matrix {similarity.shape}.")


if __name__ == "__main__":
    main()
