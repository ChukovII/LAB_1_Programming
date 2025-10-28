from exceptions import DataValidationError
from .base_model import BaseModel

class HistoryEntry(BaseModel):
    def __init__(self, history_id: int, movie: 'Movie' = None, watched_at: str = None):
        if not isinstance(history_id, int) or history_id <= 0:
            raise DataValidationError(field="history_id", reason="must be a positive integer.")

        self.history_id = history_id
        self.movie = movie
        self.watched_at = watched_at