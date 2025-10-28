from exceptions import DataValidationError
from .base_model import BaseModel

class SubscriptionPlan(BaseModel):
    def __init__(self, plan_id: int, name: str, price_per_month: float):
        if not isinstance(plan_id, int) or plan_id <= 0:
            raise DataValidationError(field="plan_id", reason="must be a positive integer.")
        if not isinstance(price_per_month, (int, float)) or price_per_month < 0:
            raise DataValidationError(field="price_per_month", reason="must be a non-negative number.")

        self.plan_id = plan_id
        self.name = name
        self.price_per_month = price_per_month