from typing import List, Optional
from exceptions import DataValidationError
from .base_model import BaseModel

class User(BaseModel):
    def __init__(self, user_id: int, name: str):
        if not isinstance(user_id, int) or user_id <= 0:
            raise DataValidationError(field="user_id", reason="must be a positive integer.")
        if not name or not isinstance(name, str) or not name.strip():
            raise DataValidationError(field="name", reason="cannot be empty.")

        self.user_id = user_id
        self.name = name
        self.subscription_plan: Optional['SubscriptionPlan'] = None
        self.history: List['HistoryEntry'] = []