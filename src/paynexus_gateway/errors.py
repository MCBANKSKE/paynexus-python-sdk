"""PayNexus error types."""

from __future__ import annotations

from typing import Any


class PayNexusError(Exception):
    """Raised when the PayNexus API returns an error."""

    def __init__(
        self,
        message: str,
        *,
        status: int | None = None,
        code: str | None = None,
        errors: Any | None = None,
    ) -> None:
        super().__init__(message)
        self.status = status
        self.code = code
        self.errors = errors


class AuthenticationError(PayNexusError):
    """Raised for 401 responses."""

    def __init__(self, message: str = "Unauthorized") -> None:
        super().__init__(message, status=401, code="authentication_error")


class NotFoundError(PayNexusError):
    """Raised for 404 responses."""

    def __init__(self, message: str = "Not found") -> None:
        super().__init__(message, status=404, code="not_found")


class ValidationError(PayNexusError):
    """Raised for 422 responses."""

    def __init__(
        self,
        message: str = "Validation failed",
        *,
        errors: Any | None = None,
    ) -> None:
        super().__init__(message, status=422, code="validation_error", errors=errors)


class RateLimitError(PayNexusError):
    """Raised for 429 responses."""

    def __init__(self, message: str = "Rate limit exceeded") -> None:
        super().__init__(message, status=429, code="rate_limit_exceeded")
