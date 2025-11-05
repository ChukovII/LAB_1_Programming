from typing import List
from .genre import Genre
from .director import Director
from exceptions import DataValidationError #Иди к корню проекта, найди модуль exceptions и возьми из него DataValidationError
from .base_model import BaseModel #Оставайся в текущем пакете (models), найди модуль base_model и возьми из него BaseModel

class Movie(BaseModel):
    def __init__(self, movie_id: int, title: str,
                 genre: 'Genre' = None, director: 'Director' = None):
        # ... (логика валидации для movie_id и title)

        # NOTE: Логика валидации для genre и director должна быть удалена,
        # так как при десериализации они будут None.
        if not isinstance(movie_id, int) or movie_id <= 0:
            raise DataValidationError(field="movie_id", reason="must be a positive integer.")
        if not title or not isinstance(title, str) or not title.strip():
            raise DataValidationError(field="title", reason="cannot be empty.")

        self.movie_id = movie_id
        self.title = title
        self.genre = genre
        self.director = director
        self.reviews: List['Review'] = []
        self.actors: List['Actor'] = []