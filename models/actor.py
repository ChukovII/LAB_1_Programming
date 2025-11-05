from exceptions import DataValidationError
from .base_model import BaseModel

class Actor(BaseModel):
    def __init__(self, actor_id: int, full_name: str):
        if not isinstance(actor_id, int) or actor_id <= 0: #isinstance проверяет actor_id совпадает с типом int или нет?
            raise DataValidationError(field="actor_id", reason="must be a positive integer.")
        if not full_name or not isinstance(full_name, str) or not full_name.strip():
            raise DataValidationError(field="full_name", reason="cannot be empty.")

        self.actor_id = actor_id
        self.full_name = full_name