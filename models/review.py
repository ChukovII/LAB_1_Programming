# movie_app/models/review.py
from exceptions import DataValidationError
from .base_model import BaseModel

class Review(BaseModel):
    def __init__(self, review_id: int, text: str, rating: float, reviewer: 'User' = None):
        if not isinstance(review_id, int) or review_id <= 0:
            raise DataValidationError(field="review_id", reason="must be a positive integer.")
        if not isinstance(rating, (int, float)) or not (0 <= rating <= 5):
            raise DataValidationError(field="rating", reason="must be a number between 0 and 5.")

        self.review_id = review_id
        self.text = text
        self.rating = rating
        self.reviewer = reviewer