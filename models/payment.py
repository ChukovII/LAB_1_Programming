from exceptions import DataValidationError
from .base_model import BaseModel

class PaymentMethod(BaseModel):
    def __init__(self, method_id: int, type: str):
        if not isinstance(method_id, int) or method_id <= 0:
            raise DataValidationError(field="method_id", reason="must be a positive integer.")
        if not type or not isinstance(type, str) or not type.strip():
            raise DataValidationError(field="type", reason="cannot be empty.")

        self.method_id = method_id
        self.type = type