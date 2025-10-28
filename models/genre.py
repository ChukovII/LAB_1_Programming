from exceptions import DataValidationError
from .base_model import BaseModel

class Genre(BaseModel):
    def __init__(self, genre_id: int, name: str):
        if not isinstance(genre_id, int) or genre_id <= 0:
            raise DataValidationError(field="genre_id", reason="must be a positive integer.")
        if not name or not isinstance(name, str) or not name.strip():
            raise DataValidationError(field="name", reason="cannot be empty.")
        self.genre_id = genre_id
        self.name = name