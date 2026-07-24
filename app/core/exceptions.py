"""
Custom, application-level exceptions.

Keeping these separate from FastAPI's HTTPException lets service-layer
code raise meaningful, domain-specific errors without importing FastAPI,
and lets the global exception handlers in main.py translate them into
consistent JSON responses.
"""


class AppException(Exception):
    """Base class for all custom application exceptions."""

    def __init__(self, message: str, status_code: int = 400):
        self.message = message
        self.status_code = status_code
        super().__init__(message)


class NotFoundError(AppException):
    def __init__(self, message: str = "Resource not found"):
        super().__init__(message, status_code=404)


class AlreadyExistsError(AppException):
    def __init__(self, message: str = "Resource already exists"):
        super().__init__(message, status_code=409)


class InvalidCredentialsError(AppException):
    def __init__(self, message: str = "Invalid email or password"):
        super().__init__(message, status_code=401)
