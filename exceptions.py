class DataValidationError(Exception):
    """Собственное исключение для ошибок валидации данных."""
    def __init__(self, field: str, reason: str):
        self.field = field
        self.reason = reason
        super().__init__(f"Validation error for '{field}': {reason}")