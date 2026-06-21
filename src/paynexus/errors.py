"""PayNexus error types."""

from __future__ import annotations


class PayNexusError(Exception):
    """Base error for all PayNexus SDK errors."""

    def __init__(
        self,
        message: str,
        status: int | None = None,
        code: str | None = None,
    ) -> None:
        super().__init__(message)
        self.status = status
        self.code = code


class AuthenticationError(PayNexusError):
    """Raised on 401 — invalid or missing API key."""

    def __init__(self, message: str = "Invalid or missing API key") -> None:
        super().__init__(message, status=401, code="authentication_error")


class ValidationError(PayNexusError):
    """Raised on 422 — invalid input with field-level details."""

    def __init__(
        self,
        message: str,
        errors: dict[str, list[str]] | None = None,
    ) -> None:
        super().__init__(message, status=422, code="validation_error")
        self.errors = errors


class NotFoundError(PayNexusError):
    """Raised on 404 — resource not found."""

    def __init__(self, message: str = "Resource not found") -> None:
        super().__init__(message, status=404, code="not_found")


class RateLimitError(PayNexusError):
    """Raised on 429 — too many requests."""

    def __init__(self, message: str = "Rate limit exceeded") -> None:
        super().__init__(message, status=429, code="rate_limit_error")


class WebhookVerificationError(PayNexusError):
    """Raised when webhook signature verification fails."""

    def __init__(self, message: str = "Webhook signature verification failed") -> None:
        super().__init__(message, status=400, code="webhook_verification_error")
