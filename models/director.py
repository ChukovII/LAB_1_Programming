from exceptions import DataValidationError
from .base_model import BaseModel

class Director(BaseModel):
    def __init__(self, director_id: int, full_name: str):
        if not isinstance(director_id, int) or director_id <= 0:
            raise DataValidationError(field="director_id", reason="must be a positive integer.")
        if not full_name or not isinstance(full_name, str) or not full_name.strip():
            raise DataValidationError(field="full_name", reason="cannot be empty.")

        self.director_id = director_id
        self.full_name = full_name