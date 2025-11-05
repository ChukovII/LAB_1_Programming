from typing import List
from .user import User
from .movie import Movie
from .base_model import BaseModel


class RecommendationSystem(BaseModel):
    @staticmethod
    def recommend_movies(user: User, available_movies: List[Movie]) -> List[Movie]: #List[Movie]) -> List[Movie] - означает, что вернется список типом класса Movie
        if not user.history:
            return []

        last_watched_movie = user.history[-1].movie
        last_movie_genre = last_watched_movie.genre

        return [
            movie for movie in available_movies
            if movie.genre == last_movie_genre and movie != last_watched_movie
        ]